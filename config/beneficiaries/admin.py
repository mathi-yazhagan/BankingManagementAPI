
from django.contrib import admin
from .models import Beneficiary


@admin.register(Beneficiary)
class BeneficiaryAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'owner',
        'nickname',
        'bank_account',
        'created_at',
    )

    search_fields = (
        'owner__email',
        'nickname',
        'bank_account__account_number',
    )

    list_filter = ('created_at',)