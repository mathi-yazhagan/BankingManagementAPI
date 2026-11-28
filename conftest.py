
import pytest

from decimal import Decimal
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from banking.models import BankAccount
from beneficiaries.models import Beneficiary


User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        email='mathi@example.com',
        password='TestPassword@123'
    )


@pytest.fixture
def another_user(db):
    return User.objects.create_user(
        email='another@example.com',
        password='TestPassword@123'
    )


@pytest.fixture
def authenticated_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


@pytest.fixture
def sender_account(user, db):
    return BankAccount.objects.create(
        owner=user,
        account_type='SAVINGS',
        balance=Decimal('10000.00'),
        status='ACTIVE'
    )


@pytest.fixture
def receiver_account(another_user, db):
    return BankAccount.objects.create(
        owner=another_user,
        account_type='SAVINGS',
        balance=Decimal('2000.00'),
        status='ACTIVE'
    )


@pytest.fixture
def beneficiary(user, receiver_account, db):
    return Beneficiary.objects.create(
        owner=user,
        bank_account=receiver_account,
        nickname='My Friend'
    )
