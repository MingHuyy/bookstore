from django.urls import path, include

urlpatterns = [
    path('api/payments/', include('payment.urls')),
]
