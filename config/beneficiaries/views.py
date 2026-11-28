from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import Beneficiary
from .serializers import BeneficiarySerializer


class BeneficiaryListCreateAPIView(generics.ListCreateAPIView):

    serializer_class = BeneficiarySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            Beneficiary.objects
            .filter(owner=self.request.user)
            .select_related('bank_account')
            .order_by('-created_at')
        )


class BeneficiaryDetailAPIView(generics.RetrieveUpdateDestroyAPIView):

    serializer_class = BeneficiarySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            Beneficiary.objects
            .filter(owner=self.request.user)
            .select_related('bank_account')
        )
