
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

from rest_framework import serializers

User = get_user_model()


class UserRegistrationSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password]
    )

    class Meta:
        model = User

        fields = [
            'id',
            'email',
            'first_name',
            'last_name',
            'phone_number',
            'password',
        ]

        extra_kwargs = {
            'email': {'required': True},
        }

    def create(self, validated_data):
        # Use the model manager so the password is hashed before it is saved.
        return User.objects.create_user(**validated_data)


class UserProfileSerializer(serializers.ModelSerializer):

    class Meta:
        model = User

        fields = [
            'id',
            'email',
            'first_name',
            'last_name',
            'phone_number',
            'date_joined',
        ]

        read_only_fields = [
            'id',
            'email',
            'date_joined',
        ]
