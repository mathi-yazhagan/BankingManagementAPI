
import pytest
from decimal import Decimal
from datetime import date

from transactions.models import Transaction
from banking.services import generate_account_statement


@pytest.mark.django_db
def test_account_statement_calculation(sender_account):

    Transaction.objects.create(
        account=sender_account,
        transaction_type='DEPOSIT',
        amount=Decimal('5000.00'),
        description='Test deposit'
    )

    Transaction.objects.create(
        account=sender_account,
        transaction_type='WITHDRAWAL',
        amount=Decimal('2000.00'),
        description='Test withdrawal'
    )

    statement = generate_account_statement(
        sender_account,
        date.today(),
        date.today()
    )

    assert statement['opening_balance'] == Decimal('0.00')

    assert statement['deposits'] == Decimal('5000.00')

    assert statement['withdrawals'] == Decimal('2000.00')

    assert statement['closing_balance'] == Decimal('3000.00')

    assert statement['transaction_count'] == 2
