import uuid

from django.db import transaction
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from banking.models import BankAccount
from beneficiaries.models import Beneficiary
from .models import Transaction
from .serializers import MoneyTransactionSerializer, TransferSerializer, BeneficiaryTransferSerializer

from rest_framework import generics, filters
from django_filters.rest_framework import DjangoFilterBackend
from django.shortcuts import get_object_or_404
from .filters import TransactionFilter
from .pagination import TransactionPagination
from .serializers import TransactionHistorySerializer
from drf_spectacular.utils import extend_schema, OpenApiResponse


class MoneyTransactionAPIView(APIView):
    permission_classes = [IsAuthenticated]
    transaction_type = None
    throttle_scope = 'money_transaction'

    @extend_schema(
        summary="Deposit money into a bank account",
        description="""
        Deposit money into an active bank account.

        The authenticated user can only deposit into
        their own bank account.

        The account balance and transaction history
        are updated after a successful deposit.
        """,
        request=MoneyTransactionSerializer,
        responses={
            200: OpenApiResponse(
                description="Deposit completed successfully."
            ),
            400: OpenApiResponse(
                description="Invalid amount or insufficient balance."
            ),
            404: OpenApiResponse(
                description="Active bank account not found."
            ),
        },
        tags=["Transactions"],
    )

    def post(self, request):
        serializer = MoneyTransactionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            with transaction.atomic():
                account = (
                    BankAccount.objects.select_for_update()
                    .filter(
                        account_number=data['account_number'],
                        status=BankAccount.AccountStatus.ACTIVE,
                    )
                    .first()
                )
                if account is None:
                    return Response(
                        {'error': 'Active bank account not found.'},
                        status=status.HTTP_404_NOT_FOUND,
                    )
                if account.owner_id != request.user.id:
                    return Response(
                        {'error': 'You do not have permission to use this account.'},
                        status=status.HTTP_403_FORBIDDEN,
                    )

                amount = data['amount']
                if self.transaction_type == Transaction.TransactionType.DEPOSIT:
                    account.balance += amount
                elif self.transaction_type == Transaction.TransactionType.WITHDRAWAL:
                    if account.balance < amount:
                        return Response(
                            {'error': 'Insufficient balance.'},
                            status=status.HTTP_400_BAD_REQUEST,
                        )
                    account.balance -= amount
                else:
                    return Response(
                        {'error': 'Unsupported transaction type.'},
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    )

                account.save(update_fields=['balance', 'updated_at'])
                record = Transaction.objects.create(
                    account=account,
                    transaction_type=self.transaction_type,
                    amount=amount,
                    description=data.get('description', ''),
                )
                return Response(
                    {
                        'message': 'Transaction successful.',
                        'transaction': {
                            'id': record.id,
                            'reference': str(record.reference),
                            'transaction_type': record.transaction_type,
                            'amount': str(record.amount),
                        },
                        'available_balance': str(account.balance),
                    },
                    status=status.HTTP_200_OK,
                )
        except Exception:
            # Let Django REST Framework handle unexpected errors after rollback.
            raise


class DepositAPIView(MoneyTransactionAPIView):
    transaction_type = Transaction.TransactionType.DEPOSIT


class WithdrawalAPIView(MoneyTransactionAPIView):
    transaction_type = Transaction.TransactionType.WITHDRAWAL


class MoneyTransferAPIView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_scope = 'money_transfer'

    def post(self, request):
        serializer = TransferSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        from_number = data['from_account_number']
        to_number = data['to_account_number']
        amount = data['amount']
        description = data.get('description', '')

        with transaction.atomic():
            accounts = list(
                BankAccount.objects.select_for_update()
                .filter(
                    account_number__in=[from_number, to_number],
                    status=BankAccount.AccountStatus.ACTIVE,
                )
                .order_by('id')
            )
            if len(accounts) != 2:
                return Response(
                    {'error': 'One or both active accounts were not found.'},
                    status=status.HTTP_404_NOT_FOUND,
                )

            account_map = {account.account_number: account for account in accounts}
            sender = account_map[from_number]
            receiver = account_map[to_number]

            if sender.owner_id != request.user.id:
                return Response(
                    {'error': 'You do not have permission to use this account.'},
                    status=status.HTTP_403_FORBIDDEN,
                )
            if sender.currency != receiver.currency:
                return Response(
                    {'error': 'Transfers between different currencies are not supported.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if sender.balance < amount:
                return Response(
                    {'error': 'Insufficient balance.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            sender.balance -= amount
            receiver.balance += amount
            sender.save(update_fields=['balance', 'updated_at'])
            receiver.save(update_fields=['balance', 'updated_at'])

            transfer_reference = uuid.uuid4()
            Transaction.objects.create(
                account=sender,
                transaction_type=Transaction.TransactionType.TRANSFER_OUT,
                amount=amount,
                transfer_reference=transfer_reference,
                description=description or 'Money transferred out',
            )
            Transaction.objects.create(
                account=receiver,
                transaction_type=Transaction.TransactionType.TRANSFER_IN,
                amount=amount,
                transfer_reference=transfer_reference,
                description=description or 'Money received',
            )

            return Response(
                {
                    'message': 'Money transferred successfully.',
                    'transfer_reference': str(transfer_reference),
                    'from_account': sender.account_number,
                    'to_account': receiver.account_number,
                    'transferred_amount': str(amount),
                    'sender_balance': str(sender.balance),
                    'receiver_balance': str(receiver.balance),
                },
                status=status.HTTP_200_OK,
            )

class TransactionHistoryAPIView(generics.ListAPIView):

    serializer_class = TransactionHistorySerializer
    permission_classes = [IsAuthenticated]
    pagination_class = TransactionPagination

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_class = TransactionFilter

    search_fields = [
        'reference',
        'transfer_reference',
        'account__account_number',
        'description',
    ]

    ordering_fields = ['created_at', 'amount']
    ordering = ['-created_at']

    def get_queryset(self):

        if getattr(self, 'swagger_fake_view', False):
            return Transaction.objects.none()

        if not self.request.user.is_authenticated:
            return Transaction.objects.none()

        return (
            Transaction.objects
            .filter(account__owner=self.request.user)
            .select_related('account')
        )


class TransactionDetailAPIView(generics.RetrieveAPIView):

    serializer_class = TransactionHistorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            Transaction.objects
            .filter(account__owner=self.request.user)
            .select_related('account')
        )


class AccountTransactionHistoryAPIView(generics.ListAPIView):

    serializer_class = TransactionHistorySerializer
    permission_classes = [IsAuthenticated]
    pagination_class = TransactionPagination

    filter_backends = [
        DjangoFilterBackend,
        filters.OrderingFilter,
    ]

    filterset_class = TransactionFilter
    ordering_fields = ['created_at', 'amount']
    ordering = ['-created_at']

    def get_queryset(self):

        account_number = self.kwargs['account_number']

        account = get_object_or_404(
            BankAccount,
            account_number=account_number,
            owner=self.request.user
        )

        return (
            Transaction.objects
            .filter(account=account)
            .select_related('account')
        )


class BeneficiaryTransferAPIView(APIView):

    permission_classes = [IsAuthenticated]
    throttle_scope = 'money_transfer'

    def post(self, request):

        serializer = BeneficiaryTransferSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        from_number = serializer.validated_data['from_account_number']
        beneficiary_id = serializer.validated_data['beneficiary_id']
        amount = serializer.validated_data['amount']
        description = serializer.validated_data.get('description', '')

        with transaction.atomic():

            # 1. Find a beneficiary belonging to this user.
            try:
                beneficiary = Beneficiary.objects.select_for_update().get(
                    id=beneficiary_id,
                    owner=request.user
                )
            except Beneficiary.DoesNotExist:
                return Response(
                    {'error': 'Beneficiary not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )

            # 2. Get the receiver account from the beneficiary.
            to_number = beneficiary.bank_account.account_number

            # Prevent transferring to the same account.
            if from_number == to_number:
                return Response(
                    {'error': 'Sender and receiver accounts cannot be the same.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # 3. Lock both active accounts in a consistent order.
            accounts = list(
                BankAccount.objects
                .select_for_update()
                .filter(
                    account_number__in=[from_number, to_number],
                    status=BankAccount.AccountStatus.ACTIVE
                )
                .order_by('id')
            )

            if len(accounts) != 2:
                return Response(
                    {'error': 'One or both active accounts were not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )

            account_map = {
                account.account_number: account
                for account in accounts
            }

            sender = account_map[from_number]
            receiver = account_map[to_number]

            # 4. Verify sender ownership.
            if sender.owner_id != request.user.id:
                return Response(
                    {'error': 'You do not own the sender account.'},
                    status=status.HTTP_403_FORBIDDEN
                )

            # 5. Check available balance.
            if sender.balance < amount:
                return Response(
                    {'error': 'Insufficient balance.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # 6. Update both account balances.
            sender.balance -= amount
            receiver.balance += amount

            sender.save(update_fields=['balance', 'updated_at'])
            receiver.save(update_fields=['balance', 'updated_at'])

            # 7. Generate one reference for both transaction records.
            transfer_id = uuid.uuid4()

            Transaction.objects.create(
                account=sender,
                transaction_type=Transaction.TransactionType.TRANSFER_OUT,
                amount=amount,
                transfer_reference=transfer_id,
                description=description or 'Beneficiary transfer - Sent'
            )

            Transaction.objects.create(
                account=receiver,
                transaction_type=Transaction.TransactionType.TRANSFER_IN,
                amount=amount,
                transfer_reference=transfer_id,
                description=description or 'Beneficiary transfer - Received'
            )

            # 8. Return the result.
            return Response(
                {
                    'message': 'Beneficiary transfer successful',
                    'transfer_reference': str(transfer_id),
                    'beneficiary': beneficiary.nickname,
                    'from_account': sender.account_number,
                    'to_account': receiver.account_number,
                    'transferred_amount': str(amount),
                    'sender_balance': str(sender.balance),
                    'receiver_balance': str(receiver.balance)
                },
                status=status.HTTP_200_OK
            )
