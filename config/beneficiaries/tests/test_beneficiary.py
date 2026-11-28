
import pytest

from beneficiaries.models import Beneficiary


@pytest.mark.django_db
def test_add_beneficiary(
    authenticated_client,
    receiver_account
):

    response = authenticated_client.post(
        '/api/beneficiaries/',
        {
            'nickname': 'My Friend',
            'account_number': receiver_account.account_number
        },
        format='json'
    )

    assert response.status_code == 201

    assert Beneficiary.objects.filter(
        nickname='My Friend'
    ).exists()


@pytest.mark.django_db
def test_user_can_list_own_beneficiaries(
    authenticated_client,
    beneficiary
):

    response = authenticated_client.get(
        '/api/beneficiaries/'
    )

    assert response.status_code == 200
    assert len(response.data) == 1


@pytest.mark.django_db
def test_user_cannot_access_another_users_beneficiary(
    api_client,
    another_user,
    beneficiary
):

    api_client.force_authenticate(user=another_user)

    response = api_client.get(
        f'/api/beneficiaries/{beneficiary.id}/'
    )

    assert response.status_code == 404
