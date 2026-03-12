from django.urls import path
from .views import CustomerRegisterView, CustomerDetailView, CustomerListView

urlpatterns = [
    path('', CustomerListView.as_view(), name='customer-list'),
    path('register/', CustomerRegisterView.as_view(), name='customer-register'),
    path('<int:pk>/', CustomerDetailView.as_view(), name='customer-detail'),
]
