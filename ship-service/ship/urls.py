from django.urls import path
from .views import (
    ShipmentCreateView, ShipmentDetailView, ShipmentByOrderView,
    ShipmentTrackView, ShipmentStatusUpdateView,
)

urlpatterns = [
    path('', ShipmentCreateView.as_view(), name='shipment-create'),
    path('<int:pk>/', ShipmentDetailView.as_view(), name='shipment-detail'),
    path('<int:pk>/status/', ShipmentStatusUpdateView.as_view(), name='shipment-status'),
    path('order/<int:order_id>/', ShipmentByOrderView.as_view(), name='shipment-by-order'),
    path('track/<str:tracking_number>/', ShipmentTrackView.as_view(), name='shipment-track'),
]
