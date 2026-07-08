from django.urls import path
from . import views

urlpatterns = [
    # Customer pages
    path('customer-ui/', views.CustomerDashboardView.as_view(), name='customer-dashboard'),
    path('customer-ui/search/', views.CustomerSearchView.as_view(), name='customer-search'),
    path('customer-ui/for-you/', views.CustomerForYouView.as_view(), name='customer-for-you'),
    path('customer-ui/cart/', views.CustomerCartView.as_view(), name='customer-cart'),
    path('customer-ui/product/<str:domain>/<int:id>/', views.CustomerProductView.as_view(), name='customer-product'),

    # Staff pages - specific routes BEFORE generic category route
    path('staff-ui/', views.StaffDashboardView.as_view(), name='staff-dashboard'),
    path('staff-ui/customer/', views.StaffCustomerView.as_view(), name='staff-customer'),
    path('staff-ui/orders/', views.StaffOrderView.as_view(), name='staff-order'),
    path('staff-ui/shipments/', views.StaffShipmentView.as_view(), name='staff-shipment'),
    path('staff-ui/<str:category>/', views.StaffCategoryView.as_view(), name='staff-category'),

    # Customer API
    path('api/customers/', views.CustomerListView.as_view(), name='customer-list'),
    path('api/customers/<int:customer_id>/', views.CustomerDetailView.as_view(), name='customer-detail'),

    # Products proxy
    path('api/products/', views.ProductsProxyView.as_view(), name='products-proxy'),
    path('api/products/<int:product_id>/', views.ProductDetailProxyView.as_view(), name='product-detail-proxy'),

    # Cart bridge
    path('api/cart/', views.CartBridgeView.as_view(), name='cart-bridge'),
    path('api/cart/item/<int:item_id>/', views.CartItemBridgeView.as_view(), name='cart-item-bridge'),

    # Checkout
    path('api/checkout/', views.CheckoutView.as_view(), name='checkout'),

    # Payment/Shipment history
    path('api/payments/', views.PaymentListView.as_view(), name='payment-list'),
    path('api/shipments/', views.ShipmentListView.as_view(), name='shipment-list'),
    path('api/orders/', views.OrderListView.as_view(), name='order-list'),

    # Events
    path('api/events/', views.EventsView.as_view(), name='events'),
]
