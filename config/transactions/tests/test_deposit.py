
import pytest
from decimal import Decimal

from transactions.models import Transaction


@pytest.mark.django_db
def test_successful_deposit(
    authenticated_client,
    sender_account
):

    response = authenticated_client.post(
        '/api/transactions/deposit/',
        {
            'account_number': sender_account.account_number,
            'amount': '5000.00',
            'description': 'Test deposit'
        },
        format='json'
    )

    assert response.status_code == 200

    sender_account.refresh_from_db()

    assert sender_account.balance == Decimal('15000.00')

    assert Transaction.objects.filter(
        account=sender_account,
        transaction_type='DEPOSIT',
        amount=Decimal('5000.00')
    ).exists()


@pytest.mark.django_db
def test_deposit_rejects_negative_amount(
    authenticated_client,
    sender_account
):

    response = authenticated_client.post(
        '/api/transactions/deposit/',
        {
            'account_number': sender_account.account_number,
            'amount': '-500.00'
        },
        format='json'
    )

    assert response.status_code == 400

    sender_account.refresh_from_db()

    assert sender_account.balance == Decimal('10000.00')
