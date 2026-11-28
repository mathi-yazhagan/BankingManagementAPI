import csv
import calendar
from django.shortcuts import render
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.utils.dateparse import parse_date
from drf_spectacular.utils import extend_schema
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .models import BankAccount
from .permissions import IsAccountOwner
from .serializers import BankAccountSerializer
from .services import generate_account_statement


class BankAccountListCreateView(generics.ListCreateAPIView):

    serializer_class = BankAccountSerializer
    permission_classes = [IsAuthenticated]

    # It ensures that user cannot access another user's bank account by changing the account ID in the URL.
    def get_queryset(self):
        return BankAccount.objects.filter(owner=self.request.user)

    # The account owner is automatically taken from the authenticated user.
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class BankAccountDetailView(generics.RetrieveAPIView):
    serializer_class = BankAccountSerializer
    permission_classes = [IsAuthenticated,IsAccountOwner]

    def get_queryset(self):
        return BankAccount.objects.filter(owner=self.request.user)

def get_statement_dates(request):

        start_date = parse_date(request.query_params.get('start_date', ''))
        end_date = parse_date(request.query_params.get('end_date', ''))

        if not start_date or not end_date:
            return None, None, Response(
                {
                    'error': 'Both start_date and end_date are required. Use YYYY-MM-DD.'
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if start_date > end_date:
            return None, None, Response(
                {'error': 'start_date cannot be later than end_date.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        return start_date, end_date, None


class AccountStatementAPIView(APIView):

    permission_classes = [IsAuthenticated]

    # @extend_schema(
    #     responses={200: AccountStatementSerializer(many=True)}
    # )

    def get(self, request, account_number):

        start_date, end_date, error_response = get_statement_dates(request)

        if error_response:
            return error_response

        account = get_object_or_404(
            BankAccount,
            account_number=account_number,
            owner=request.user
        )

        statement = generate_account_statement(
            account,
            start_date,
            end_date
        )

        return Response({
            'account_number': account.account_number,
            'currency': account.currency,
            'start_date': str(start_date),
            'end_date': str(end_date),
            **statement,
        })


class MonthlyAccountSummaryAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, account_number):

        try:
            year = int(request.query_params.get('year', ''))
            month = int(request.query_params.get('month', ''))

            if not 1 <= month <= 12 or not 1 <= year <= 9999:
                raise ValueError

        except (ValueError, TypeError):
            return Response(
                {'error': 'Provide a valid year and month.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        account = get_object_or_404(
            BankAccount,
            account_number=account_number,
            owner=request.user
        )

        last_day = calendar.monthrange(year, month)[1]

        from datetime import date

        start_date = date(year, month, 1)
        end_date = date(year, month, last_day)

        statement = generate_account_statement(
            account,
            start_date,
            end_date
        )

        return Response({
            'account_number': account.account_number,
            'year': year,
            'month': month,
            'currency': account.currency,
            'opening_balance': statement['opening_balance'],
            'closing_balance': statement['closing_balance'],
            'transaction_count': statement['transaction_count'],
            'total_deposits': statement['deposits'],
            'total_withdrawals': statement['withdrawals'],
            'total_transfers_received': statement['transfers_received'],
            'total_transfers_sent': statement['transfers_sent'],
            'total_credits': statement['total_credits'],
            'total_debits': statement['total_debits'],
        })


class AccountStatementCSVAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, account_number):

        start_date, end_date, error_response = get_statement_dates(request)

        if error_response:
            return error_response

        account = get_object_or_404(
            BankAccount,
            account_number=account_number,
            owner=request.user
        )

        statement = generate_account_statement(
            account,
            start_date,
            end_date
        )

        response = HttpResponse(
            content_type='text/csv'
        )

        response['Content-Disposition'] = (
            f'attachment; filename="statement_{account.account_number}.csv"'
        )

        writer = csv.writer(response)

        writer.writerow([
            'Transaction ID',
            'Date',
            'Reference',
            'Transaction Type',
            'Description',
            'Credit',
            'Debit',
            'Balance After',
        ])

        for tx in statement['transactions']:

            description = tx['description'] or ''

            # Prevent spreadsheet formula injection in descriptions.
            if description.startswith(('=', '+', '-', '@', '\t', '\r')):
                description = "'" + description

            writer.writerow([
                tx['transaction_id'],
                tx['date'].isoformat(),
                tx['reference'],
                tx['transaction_type'],
                description,
                tx['credit'],
                tx['debit'],
                tx['balance_after'],
            ])

        return response