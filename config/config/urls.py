from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import (TokenObtainPairView,TokenRefreshView)
from drf_spectacular.views import (SpectacularAPIView,SpectacularSwaggerView,SpectacularRedocView,)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('users.urls')),
    path('api/auth/token/',TokenObtainPairView.as_view(),name='token_obtain_pair'),
    path('api/auth/token/refresh/',TokenRefreshView.as_view(),name='token_refresh'),

    # Banking
    path('api/banking/',include('banking.urls')),

    # Transactions
    path('api/transactions/',include('transactions.urls')),

    # Beneficiaries
    path('api/beneficiaries/', include('beneficiaries.urls')),

    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/',SpectacularSwaggerView.as_view(url_name='schema'),name='swagger-ui',),
    path('api/redoc/',SpectacularRedocView.as_view(url_name='schema'),name='redoc',),


]
