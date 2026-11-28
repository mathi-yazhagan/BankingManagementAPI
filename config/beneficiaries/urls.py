from django.urls import path
from .views import (
    BeneficiaryListCreateAPIView,
    BeneficiaryDetailAPIView,
)

urlpatterns = [
    path('',BeneficiaryListCreateAPIView.as_view(),name='beneficiary-list-create'),
    path('<int:pk>/',BeneficiaryDetailAPIView.as_view(),name='beneficiary-detail'),
]