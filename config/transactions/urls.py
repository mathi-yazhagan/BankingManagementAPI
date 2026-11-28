from django.urls import path
from .views import (DepositAPIView, WithdrawalAPIView, MoneyTransferAPIView, TransactionHistoryAPIView,
                    TransactionDetailAPIView, AccountTransactionHistoryAPIView, BeneficiaryTransferAPIView, )


urlpatterns = [

    path('deposit/',DepositAPIView.as_view(),name='deposit'),
    path('withdraw/',WithdrawalAPIView.as_view(),name='withdraw'),
    path('transfer/', MoneyTransferAPIView.as_view(), name='transfer'),
    path('', TransactionHistoryAPIView.as_view(), name='transaction-history'),
    path('<int:pk>/', TransactionDetailAPIView.as_view(), name='transaction-detail'),
    path('accounts/<str:account_number>/',AccountTransactionHistoryAPIView.as_view(),name='account-transaction-history'),
    path('transfer/beneficiary/',BeneficiaryTransferAPIView.as_view(),name='beneficiary-transfer'),
]
