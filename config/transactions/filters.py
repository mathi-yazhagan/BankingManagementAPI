
import django_filters
from .models import Transaction


class TransactionFilter(django_filters.FilterSet):

    start_date = django_filters.DateFilter(
        field_name='created_at',
        lookup_expr='date__gte'
    )

    end_date = django_filters.DateFilter(
        field_name='created_at',
        lookup_expr='date__lte'
    )

    transaction_type = django_filters.ChoiceFilter(
        choices=Transaction.TransactionType.choices
    )

    class Meta:
        model = Transaction
        fields = ['transaction_type', 'start_date', 'end_date']
