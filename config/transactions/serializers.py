from decimal import Decimal
from rest_framework import serializers
from .models import Transaction


class MoneyTransactionSerializer(serializers.Serializer):
    """Validate a deposit or withdrawal request."""

    account_number = serializers.CharField(max_length=16)
    amount = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        min_value=Decimal('0.01'),
    )
    description = serializers.CharField(max_length=255, required=False, allow_blank=True)


class TransferSerializer(serializers.Serializer):
    """Validate a transfer request."""

    from_account_number = serializers.CharField(max_length=16)
    to_account_number = serializers.CharField(max_length=16)
    amount = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        min_value=Decimal('0.01'),
    )
    description = serializers.CharField(max_length=255, required=False, allow_blank=True)

    def validate(self, attrs):
        if attrs['from_account_number'] == attrs['to_account_number']:
            raise serializers.ValidationError(
                'Sender and receiver accounts cannot be the same.'
            )
        return attrs

class TransactionHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = '__all__'
        account_number = serializers.CharField(source='account.account_number',read_only=True)

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = [
            'id',
            'account',
            'transaction_type',
            'amount',
            'reference',
            'transfer_reference',
            'status',
            'description',
            'created_at',
        ]
        read_only_fields = fields

class BeneficiaryTransferSerializer(serializers.Serializer):

    from_account_number = serializers.CharField(
        max_length=12
    )

    beneficiary_id = serializers.IntegerField(
        min_value=1
    )

    amount = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        min_value=Decimal('0.01')
    )

    description = serializers.CharField(
        max_length=255,
        required=False,
        allow_blank=True
    )
