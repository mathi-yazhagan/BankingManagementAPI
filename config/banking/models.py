import secrets
from django.db import models
from django.conf import settings


def generate_account_number():
    # Generate a random 12-digit account number.
    return str(secrets.randbelow(900_000_000_000) + 100_000_000_000)


class BankAccount(models.Model):

    # Account type choices
    class AccountType(models.TextChoices):
        SAVINGS = 'SAVINGS', 'Savings Account'
        CURRENT = 'CURRENT', 'Current Account'

    # Account status choices
    class AccountStatus(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        ACTIVE = 'ACTIVE', 'Active'
        BLOCKED = 'BLOCKED', 'Blocked'
        CLOSED = 'CLOSED', 'Closed'

    # Account owner
    owner = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name='bank_accounts')

    # Unique account number
    account_number = models.CharField(max_length=16,unique=True,default=generate_account_number,editable=False)

    # Account type
    account_type = models.CharField(max_length=10,choices=AccountType.choices)

    # Account balance
    balance = models.DecimalField(max_digits=15,decimal_places=2,default=0.00)

    # Account currency
    currency = models.CharField(max_length=3,default='INR')

    # Account status
    status = models.CharField(max_length=10,choices=AccountStatus.choices,default=AccountStatus.PENDING)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.account_number} - {self.account_type}"