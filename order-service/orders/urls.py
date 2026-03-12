from django.urls import path
from .views import OrderCreateView, OrderDetailView, OrderStatusUpdateView, CustomerOrderListView

urlpatterns = [
    path('', OrderCreateView.as_view(), name='order-create'),
    path('<int:pk>/', OrderDetailView.as_view(), name='order-detail'),
    path('<int:pk>/status/', OrderStatusUpdateView.as_view(), name='order-status-update'),
    path('customer/<int:customer_id>/', CustomerOrderListView.as_view(), name='customer-orders'),
]
