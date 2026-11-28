from django.db import models
from django.conf import settings
from banking.models import BankAccount


class Beneficiary(models.Model):

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='beneficiaries'
    )

    bank_account = models.ForeignKey(
        BankAccount,
        on_delete=models.PROTECT,
        related_name='beneficiary_entries'
    )

    nickname = models.CharField(
        max_length=100
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['owner', 'bank_account'],
                name='unique_beneficiary_per_owner'
            )
        ]

    def __str__(self):
        return f"{self.nickname} - {self.bank_account.account_number}"