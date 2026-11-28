
import pytest
from decimal import Decimal

from transactions.models import Transaction


@pytest.mark.django_db
def test_successful_money_transfer(
    authenticated_client,
    sender_account,
    receiver_account
):

    response = authenticated_client.post(
        '/api/transactions/transfer/',
        {
            'from_account_number': sender_account.account_number,
            'to_account_number': receiver_account.account_number,
            'amount': '3000.00',
            'description': 'Test transfer'
        },
        format='json'
    )

    assert response.status_code == 200

    sender_account.refresh_from_db()
    receiver_account.refresh_from_db()

    assert sender_account.balance == Decimal('7000.00')
    assert receiver_account.balance == Decimal('5000.00')

    assert Transaction.objects.filter(
        transfer_reference__isnull=False,
        transaction_type='TRANSFER_OUT'
    ).count() == 1

    assert Transaction.objects.filter(
        transfer_reference__isnull=False,
        transaction_type='TRANSFER_IN'
    ).count() == 1


@pytest.mark.django_db
def test_transfer_insufficient_balance(
    authenticated_client,
    sender_account,
    receiver_account
):

    response = authenticated_client.post(
        '/api/transactions/transfer/',
        {
            'from_account_number': sender_account.account_number,
            'to_account_number': receiver_account.account_number,
            'amount': '50000.00'
        },
        format='json'
    )

    assert response.status_code == 400

    sender_account.refresh_from_db()
    receiver_account.refresh_from_db()

    assert sender_account.balance == Decimal('10000.00')
    assert receiver_account.balance == Decimal('2000.00')


@pytest.mark.django_db
def test_user_cannot_transfer_from_another_users_account(
    authenticated_client,
    another_user,
    sender_account,
    receiver_account
):

    # Create an account owned by another user.
    other_account = sender_account.__class__.objects.create(
        owner=another_user,
        account_type='SAVINGS',
        balance=Decimal('5000.00'),
        status='ACTIVE'
    )

    response = authenticated_client.post(
        '/api/transactions/transfer/',
        {
            'from_account_number': other_account.account_number,
            'to_account_number': receiver_account.account_number,
            'amount': '1000.00'
        },
        format='json'
    )

    assert response.status_code == 403
