from django.db import models
import uuid
from banking.models import BankAccount


class Transaction(models.Model):

    class TransactionType(models.TextChoices):
        DEPOSIT = 'DEPOSIT', 'Deposit'
        WITHDRAWAL = 'WITHDRAWAL', 'Withdrawal'
        TRANSFER_OUT = 'TRANSFER_OUT', 'Transfer Out'
        TRANSFER_IN = 'TRANSFER_IN', 'Transfer In'

    class TransactionStatus(models.TextChoices):
        SUCCESS = 'SUCCESS', 'Success'

    account = models.ForeignKey(BankAccount,on_delete=models.PROTECT,related_name='transactions')

    transaction_type = models.CharField(max_length=15,choices=TransactionType.choices)

    amount = models.DecimalField(max_digits=15,decimal_places=2)

    reference = models.UUIDField(default=uuid.uuid4,unique=True,editable=False)

    transfer_reference = models.UUIDField(null=True,blank=True,db_index=True)

    status = models.CharField(
        max_length=10,
        choices=TransactionStatus.choices,
        default=TransactionStatus.SUCCESS)

    description = models.CharField(
        max_length=255,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.transaction_type} - {self.amount}"

