from django.urls import path
from .views import CartView, CartItemView, CartItemDetailView, CheckoutPreviewView

urlpatterns = [
    path('cart', CartView.as_view(), name='cart-detail'),
    path('cart/items', CartItemView.as_view(), name='cart-items'),
    path('cart/items/<int:product_id>', CartItemDetailView.as_view(), name='cart-item-detail'),
    path('cart/checkout-preview', CheckoutPreviewView.as_view(), name='cart-checkout-preview'),
]
