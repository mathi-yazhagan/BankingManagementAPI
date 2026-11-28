
import pytest
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_user_can_login_with_valid_credentials(user):

    client = APIClient()

    response = client.post(
        '/api/auth/token/',
        {
            'email': 'mathi@example.com',
            'password': 'TestPassword@123'
        },
        format='json'
    )

    assert response.status_code == 200
    assert 'access' in response.data
    assert 'refresh' in response.data


@pytest.mark.django_db
def test_user_cannot_login_with_wrong_password(user):

    client = APIClient()

    response = client.post(
        '/api/auth/token/',
        {
            'email': 'mathi@example.com',
            'password': 'WrongPassword123'
        },
        format='json'
    )

    assert response.status_code == 401


@pytest.mark.django_db
def test_unauthenticated_user_cannot_access_profile(api_client):

    response = api_client.get('/api/auth/profile/')

    assert response.status_code == 401
