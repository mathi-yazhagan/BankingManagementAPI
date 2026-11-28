
from django.urls import path, include

from .views import (BankAccountListCreateView,BankAccountDetailView,AccountStatementAPIView,
    MonthlyAccountSummaryAPIView,
    AccountStatementCSVAPIView,)

urlpatterns = [

    path('accounts/',BankAccountListCreateView.as_view(),name='account-list-create'),
    path('accounts/<int:pk>/',BankAccountDetailView.as_view(), name='account-detail'),
    path('accounts/<str:account_number>/statement/',AccountStatementAPIView.as_view(), name='account-statement'),
    path('accounts/<str:account_number>/summary/',MonthlyAccountSummaryAPIView.as_view(),name='monthly-account-summary'),
    path('accounts/<str:account_number>/statement/csv/', AccountStatementCSVAPIView.as_view(),name='account-statement-csv'),
]
