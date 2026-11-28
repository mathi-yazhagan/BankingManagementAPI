
import pytest
from decimal import Decimal

from transactions.models import Transaction


@pytest.mark.django_db
def test_successful_withdrawal(
    authenticated_client,
    sender_account
):

    response = authenticated_client.post(
        '/api/transactions/withdraw/',
        {
            'account_number': sender_account.account_number,
            'amount': '2000.00',
            'description': 'Test withdrawal'
        },
        format='json'
    )

    assert response.status_code == 200

    sender_account.refresh_from_db()

    assert sender_account.balance == Decimal('8000.00')

    assert Transaction.objects.filter(
        account=sender_account,
        transaction_type='WITHDRAWAL'
    ).exists()


@pytest.mark.django_db
def test_withdrawal_insufficient_balance(
    authenticated_client,
    sender_account
):

    response = authenticated_client.post(
        '/api/transactions/withdraw/',
        {
            'account_number': sender_account.account_number,
            'amount': '20000.00'
        },
        format='json'
    )

    assert response.status_code == 400

    sender_account.refresh_from_db()

    assert sender_account.balance == Decimal('10000.00')
