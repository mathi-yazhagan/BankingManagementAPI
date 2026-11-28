
from rest_framework import serializers
from banking.models import BankAccount
from .models import Beneficiary


class BeneficiarySerializer(serializers.ModelSerializer):

    account_number = serializers.CharField(write_only=True,max_length=12,required=True)
    bank_account_number = serializers.CharField(source='bank_account.account_number',read_only=True)

    class Meta:
        model = Beneficiary
        fields = [
            'id',
            'nickname',
            'account_number',
            'bank_account_number',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'bank_account_number',
            'created_at',
            'updated_at',
        ]

    def validate_account_number(self, value):

        # request = self.context.get('request')
        #
        # try:
        #     account = BankAccount.objects.get(
        #         account_number=value,
        #         status=BankAccount.AccountStatus.ACTIVE
        #     )
        # except BankAccount.DoesNotExist:
        #     raise serializers.ValidationError(
        #         "Active bank account not found."
        #     )
        #
        # if account.owner_id == request.user.id:
        #     raise serializers.ValidationError(
        #         "You cannot add your own account as a beneficiary."
        #     )
        #
        # self.account = account

        user = self.context['request'].user

        if BankAccount.objects.filter(
                owner=user,
                account_number=value
        ).exists():
            raise serializers.ValidationError(
                "You cannot add your own account as a beneficiary."
            )

        return value

    def create(self, validated_data):
        account_number = validated_data.pop('account_number')

        account = BankAccount.objects.get(
            account_number=account_number,
            status=BankAccount.AccountStatus.ACTIVE
        )

        return Beneficiary.objects.create(
            owner=self.context['request'].user,
            bank_account=account,
            **validated_data
        )

    def update(self, instance, validated_data):
        account_number = validated_data.pop('account_number', None)

        if account_number is not None:
            account = BankAccount.objects.get(
                account_number=account_number,
                status=BankAccount.AccountStatus.ACTIVE
            )

            if account.owner_id == self.context['request'].user.id:
                raise serializers.ValidationError(
                    "You cannot add your own account as a beneficiary."
                )

            instance.bank_account = account

        instance.nickname = validated_data.get(
            'nickname',
            instance.nickname
        )

        instance.save()
        return instance
