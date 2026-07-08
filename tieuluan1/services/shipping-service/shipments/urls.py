from django.urls import path
from .views import ShipmentView, ShipmentDetailView, ShipmentStatusView, OrderShipmentView

urlpatterns = [
    path('shipments', ShipmentView.as_view(), name='shipment-create'),
    path('shipments/<int:id>', ShipmentDetailView.as_view(), name='shipment-detail'),
    path('shipments/<int:id>/status', ShipmentStatusView.as_view(), name='shipment-status'),
    path('shipments/order/<int:order_id>', OrderShipmentView.as_view(), name='order-shipment'),
]
