from django.urls import path
from .views import OrderViewSet, OrderStatusView, AdminOrderListView

urlpatterns = [
    path('orders', OrderViewSet.as_view({'get': 'list', 'post': 'create'}), name='order-list'),
    path('orders/<int:pk>', OrderViewSet.as_view({'get': 'retrieve', 'delete': 'destroy'}), name='order-detail'),
    path('orders/<int:id>/status', OrderStatusView.as_view(), name='order-status'),
    path('orders/admin/list', AdminOrderListView.as_view(), name='admin-order-list'),
]
