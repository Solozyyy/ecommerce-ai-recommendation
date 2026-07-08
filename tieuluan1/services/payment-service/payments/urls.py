from django.urls import path
from .views import PaymentView, PaymentDetailView, PaymentConfirmView, OrderPaymentView

urlpatterns = [
    path('payments', PaymentView.as_view(), name='payment-create'),
    path('payments/<int:id>', PaymentDetailView.as_view(), name='payment-detail'),
    path('payments/<int:id>/confirm', PaymentConfirmView.as_view(), name='payment-confirm'),
    path('payments/order/<int:order_id>', OrderPaymentView.as_view(), name='order-payment'),
]
