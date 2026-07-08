import json
import time

import jwt
import requests
from django.conf import settings
from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import TemplateView

from .models import Customer

CATEGORY_NAMES = {
    1: 'Electronics', 
    2: 'Books', 
    3: 'Cosmetics', 
    4: 'Fashion',
    5: 'Home & Kitchen',
    6: 'Sports',
    7: 'Toys',
    8: 'Food',
    9: 'Health Care',
    10: 'Office'
}
CATEGORY_VI = {1: 'Điện tử', 2: 'Sách', 3: 'Thời trang', 4: 'Mỹ phẩm'}
REQUEST_TIMEOUT = 5


# ─── JWT helpers ────────────────────────────────────────────────────────────

def _make_token(customer_id, role='customer'):
    payload = {
        'user_id': customer_id,
        'role': role,
        'type': 'access',
        'exp': int(time.time()) + 3600,
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm='HS256')


def _auth_headers(customer_id, role='customer'):
    return {
        'Authorization': f'Bearer {_make_token(customer_id, role)}',
        'Content-Type': 'application/json',
    }


# ─── Page Views ─────────────────────────────────────────────────────────────

class CustomerDashboardView(TemplateView):
    template_name = 'gateway_app/customer.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['page_key'] = 'dashboard'
        return ctx


class CustomerSearchView(TemplateView):
    template_name = 'gateway_app/customer_search.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['page_key'] = 'search'
        return ctx


class CustomerForYouView(TemplateView):
    """Page for personalized product recommendations"""
    template_name = 'gateway_app/customer_for_you.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['page_key'] = 'for-you'
        return ctx


class CustomerCartView(TemplateView):
    template_name = 'gateway_app/customer_cart.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['page_key'] = 'cart'
        return ctx


class CustomerProductView(TemplateView):
    template_name = 'gateway_app/customer_product.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['page_key'] = 'detail'
        ctx['product_domain'] = self.kwargs.get('domain', '')
        ctx['product_id'] = self.kwargs.get('id', '')
        return ctx


class StaffDashboardView(TemplateView):
    template_name = 'gateway_app/staff.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['active_menu'] = 'dashboard'
        ctx['stats'] = _build_staff_stats()
        return ctx


class StaffCategoryView(TemplateView):
    template_name = 'gateway_app/staff_category_dynamic.html'

    def get_context_data(self, **kwargs):
        import json
        ctx = super().get_context_data(**kwargs)
        category_slug = self.kwargs.get('category', 'electronics')
        
        # Extended mapping for 10 categories
        slug_to_id = {
            'electronics': 1,
            'books': 2,
            'cosmetics': 3,
            'fashion': 4,
            'home_kitchen': 5,
            'sports': 6,
            'toys': 7,
            'food': 8,
            'health_care': 9,
            'office': 10
        }
        
        cat_id = slug_to_id.get(category_slug, 1)
        ctx['active_menu'] = category_slug
        ctx['category_name'] = CATEGORY_NAMES.get(cat_id, category_slug.replace('_', ' ').title())
        ctx['category_slug'] = category_slug
        
        products = _fetch_products_by_category(cat_id)
        ctx['products'] = products
        ctx['products_json'] = json.dumps(products)  # Pass as JSON for JavaScript
        
        return ctx


class StaffCustomerView(TemplateView):
    template_name = 'gateway_app/staff_customer.html'

    def get_context_data(self, **kwargs):
        from .models import User
        ctx = super().get_context_data(**kwargs)
        ctx['active_menu'] = 'customer'
        # Load all customers from users table (role='customer')
        ctx['customers'] = list(User.objects.filter(role='customer').values(
            'id', 'username', 'email', 'role', 'created_at'
        ).order_by('-created_at'))
        return ctx


class StaffOrderView(TemplateView):
    template_name = 'gateway_app/staff_order.html'

    def get_context_data(self, **kwargs):
        from .models import Order, User
        ctx = super().get_context_data(**kwargs)
        ctx['active_menu'] = 'order'
        
        # Load all orders from PostgreSQL
        orders = list(Order.objects.all().values(
            'id', 'user_id', 'total_price', 'status', 'created_at'
        ).order_by('-created_at'))
        
        # Get user info for each order
        user_ids = [o['user_id'] for o in orders]
        users = {u.id: u for u in User.objects.filter(id__in=user_ids)}
        
        # Enrich orders with user information
        for order in orders:
            user = users.get(order['user_id'])
            if user:
                order['username'] = user.username
                order['email'] = user.email
            else:
                order['username'] = '--'
                order['email'] = '--'
        
        ctx['orders'] = orders
        return ctx


class StaffShipmentView(TemplateView):
    template_name = 'gateway_app/staff_shipment.html'

    def get_context_data(self, **kwargs):
        from .models import Shipment, Order, User
        ctx = super().get_context_data(**kwargs)
        ctx['active_menu'] = 'shipment'
        
        # Load all shipments from MySQL
        shipments = list(Shipment.objects.all().values(
            'id', 'order_id', 'address', 'status', 'shipped_at', 'delivered_at'
        ).order_by('-id'))
        
        # Get order info for each shipment
        order_ids = [s['order_id'] for s in shipments]
        orders = {o.id: o for o in Order.objects.filter(id__in=order_ids)}
        
        # Get user IDs from orders
        user_ids = [o.user_id for o in orders.values()]
        users = {u.id: u for u in User.objects.filter(id__in=user_ids)}
        
        # Enrich shipments with order and user information
        for shipment in shipments:
            order = orders.get(shipment['order_id'])
            if order:
                shipment['total_price'] = order.total_price
                shipment['order_status'] = order.status
                user = users.get(order.user_id)
                if user:
                    shipment['username'] = user.username
                else:
                    shipment['username'] = '--'
            else:
                shipment['total_price'] = 0
                shipment['order_status'] = '--'
                shipment['username'] = '--'
        
        ctx['shipments'] = shipments
        return ctx


# ─── Staff helpers ───────────────────────────────────────────────────────────

def _fetch_all_products():
    try:
        resp = requests.get(
            f"{settings.PRODUCT_SERVICE_URL}/api/products/?page_size=500",
            timeout=REQUEST_TIMEOUT,
        )
        if resp.ok:
            data = resp.json()
            if isinstance(data, list):
                return data
            if isinstance(data, dict):
                return data.get('results', data.get('data', []))
    except Exception:
        pass
    return []


def _fetch_products_by_category(cat_id):
    try:
        resp = requests.get(
            f"{settings.PRODUCT_SERVICE_URL}/api/products/?category={cat_id}&page_size=500",
            timeout=REQUEST_TIMEOUT,
        )
        if resp.ok:
            data = resp.json()
            if isinstance(data, list):
                return data
            if isinstance(data, dict):
                return data.get('results', data.get('data', []))
    except Exception:
        pass
    return []


def _build_staff_stats():
    products = _fetch_all_products()
    total = len(products)

    # Count all 10 categories
    cat_counts = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 7: 0, 8: 0, 9: 0, 10: 0}
    for p in products:
        cat = p.get('category') or p.get('category_id')
        if cat and int(cat) in cat_counts:
            cat_counts[int(cat)] += 1

    distribution = [
        {
            'label': CATEGORY_NAMES[cid],
            'count': cnt,
            'percent': round(cnt / total * 100) if total else 0,
        }
        for cid, cnt in cat_counts.items()
    ]

    # Count customers from users table (role='customer')
    from .models import User, Order, Shipment
    customer_count = User.objects.using('mysql').filter(role='customer').count()
    
    # Count orders and shipments (orders in PostgreSQL, shipments in MySQL)
    order_count = Order.objects.using('postgres').count()
    shipment_count = Shipment.objects.using('mysql').count()

    low_stock_rows = [
        {
            'domain_label': CATEGORY_NAMES.get(int(p.get('category') or 0), '--'),
            'name': p.get('name', '--'),
            'brand': p.get('brand', p.get('brand_name', '--')),
            'stock_qty': p.get('stock', p.get('stock_qty', 0)),
        }
        for p in products
        if int(p.get('stock', p.get('stock_qty', 999)) or 999) <= 5
    ]

    newest_rows = [
        {
            'id': p.get('id'),
            'domain_label': CATEGORY_NAMES.get(int(p.get('category') or 0), '--'),
            'name': p.get('name', '--'),
            'brand': p.get('brand', p.get('brand_name', '--')),
            'price': p.get('price', 0),
            'stock_qty': p.get('stock', p.get('stock_qty', 0)),
        }
        for p in sorted(products, key=lambda x: x.get('id', 0), reverse=True)[:20]
    ]

    return {
        'product_total': total,
        'customer_count': customer_count,
        'order_count': order_count,
        'shipment_count': shipment_count,
        'electronics_count': cat_counts[1],
        'books_count': cat_counts[2],
        'fashion_count': cat_counts[4],  # Fashion is category 4
        'cosmetics_count': cat_counts[3],  # Cosmetics is category 3
        'home_kitchen_count': cat_counts[5],
        'sports_count': cat_counts[6],
        'toys_count': cat_counts[7],
        'food_count': cat_counts[8],
        'health_care_count': cat_counts[9],
        'office_count': cat_counts[10],
        'active_customers': customer_count,
        'inactive_customers': 0,
        'distribution': distribution,
        'low_stock_rows': low_stock_rows,
        'newest_rows': newest_rows,
    }


# ─── Customer API ────────────────────────────────────────────────────────────

@method_decorator(csrf_exempt, name='dispatch')
class CustomerListView(View):
    def get(self, request):
        customers = list(Customer.objects.values(
            'id', 'full_name', 'email', 'phone', 'address'
        ))
        return JsonResponse(customers, safe=False)

    def post(self, request):
        try:
            body = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

        email = body.get('email', '').strip()
        full_name = body.get('full_name', '').strip()
        phone = body.get('phone', '').strip()
        address = body.get('address', '').strip()

        if not email:
            return JsonResponse({'error': 'Email is required'}, status=400)

        # Return existing customer if email already registered
        existing = Customer.objects.filter(email=email).first()
        if existing:
            return JsonResponse(existing.to_dict())

        customer = Customer.objects.create(
            full_name=full_name or email.split('@')[0],
            email=email,
            phone=phone,
            address=address,
        )
        return JsonResponse(customer.to_dict(), status=201)


@method_decorator(csrf_exempt, name='dispatch')
class CustomerDetailView(View):
    def get(self, request, customer_id):
        customer = Customer.objects.filter(id=customer_id).first()
        if not customer:
            return JsonResponse({'error': 'Not found'}, status=404)
        return JsonResponse(customer.to_dict())


# ─── Cart API Bridge ──────────────────────────────────────────────────────────

@method_decorator(csrf_exempt, name='dispatch')
class CartBridgeView(View):
    def get(self, request):
        customer_id = request.GET.get('customer_id')
        if not customer_id:
            return JsonResponse({'items': [], 'total_items': 0, 'total_amount': '0'})

        try:
            headers = _auth_headers(int(customer_id))
            resp = requests.get(
                f"{settings.CART_SERVICE_URL}/api/cart",
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
            if resp.status_code == 404:
                return JsonResponse({'items': [], 'total_items': 0, 'total_amount': '0'})
            data = resp.json()
            # Normalize items: use product_id as item identifier for frontend
            for item in data.get('items', []):
                item['id'] = item.get('product_id', item.get('id'))
                item['product_type'] = str(item.get('product_type', ''))
                item['brand'] = item.get('brand', '')
                item['product_name'] = item.get('product_name', item.get('name', ''))
                item['unit_price'] = float(item.get('unit_price', item.get('price', 0)) or 0)
            return JsonResponse(data, safe=False)
        except Exception as exc:
            return JsonResponse({'items': [], 'total_items': 0, 'total_amount': '0', '_error': str(exc)})

    def post(self, request):
        try:
            body = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

        customer_id = body.get('customer_id')
        if not customer_id:
            return JsonResponse({'error': 'customer_id required'}, status=400)

        product_id = body.get('product_id')
        quantity = int(body.get('quantity', 1))

        try:
            headers = _auth_headers(int(customer_id))
            resp = requests.post(
                f"{settings.CART_SERVICE_URL}/api/cart/items",
                json={'product_id': product_id, 'quantity': quantity},
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
            return JsonResponse(resp.json(), status=resp.status_code, safe=False)
        except Exception as exc:
            return JsonResponse({'error': str(exc)}, status=500)

    def delete(self, request):
        customer_id = request.GET.get('customer_id')
        try:
            body = json.loads(request.body) if request.body else {}
        except json.JSONDecodeError:
            body = {}
        customer_id = customer_id or body.get('customer_id')

        if not customer_id:
            return JsonResponse({'error': 'customer_id required'}, status=400)

        try:
            headers = _auth_headers(int(customer_id))
            resp = requests.delete(
                f"{settings.CART_SERVICE_URL}/api/cart",
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
            return JsonResponse({}, status=204 if resp.ok else resp.status_code)
        except Exception as exc:
            return JsonResponse({'error': str(exc)}, status=500)


@method_decorator(csrf_exempt, name='dispatch')
class CartItemBridgeView(View):
    def put(self, request, item_id):
        try:
            body = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

        customer_id = request.GET.get('customer_id') or body.get('customer_id')
        if not customer_id:
            return JsonResponse({'error': 'customer_id required'}, status=400)

        quantity = int(body.get('quantity', 1))
        try:
            headers = _auth_headers(int(customer_id))
            # item_id is product_id (we normalize it in GET)
            resp = requests.put(
                f"{settings.CART_SERVICE_URL}/api/cart/items/{item_id}",
                json={'quantity': quantity},
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
            return JsonResponse(resp.json(), status=resp.status_code, safe=False)
        except Exception as exc:
            return JsonResponse({'error': str(exc)}, status=500)

    def delete(self, request, item_id):
        customer_id = request.GET.get('customer_id')
        if not customer_id:
            return JsonResponse({'error': 'customer_id required'}, status=400)

        try:
            headers = _auth_headers(int(customer_id))
            resp = requests.delete(
                f"{settings.CART_SERVICE_URL}/api/cart/items/{item_id}",
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
            return JsonResponse({}, status=resp.status_code if resp.status_code != 204 else 200)
        except Exception as exc:
            return JsonResponse({'error': str(exc)}, status=500)


# ─── Products proxy (param transformation) ───────────────────────────────────

@method_decorator(csrf_exempt, name='dispatch')
class ProductsProxyView(View):
    def get(self, request):
        params = dict(request.GET)
        # Transform ?name=X → ?search=X
        if 'name' in params:
            params['search'] = params.pop('name')
        # Remove brand filter (not supported in product-service)
        params.pop('brand', None)

        from urllib.parse import urlencode
        query_string = urlencode(params, doseq=True)
        url = f"{settings.PRODUCT_SERVICE_URL}/api/products/"
        if query_string:
            url += '?' + query_string

        try:
            resp = requests.get(url, timeout=REQUEST_TIMEOUT)
            return JsonResponse(resp.json(), status=resp.status_code, safe=False)
        except Exception as exc:
            return JsonResponse({'error': str(exc)}, status=500)
    
    def post(self, request):
        """Create new product - No auth required for staff"""
        try:
            import json
            body = json.loads(request.body)
            
            # No authentication headers needed - product service should allow it
            # Or we can generate a mock staff token
            headers = {}
            
            resp = requests.post(
                f"{settings.PRODUCT_SERVICE_URL}/api/products/",
                json=body,
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
            if resp.status_code in [200, 201]:
                return JsonResponse(resp.json(), status=resp.status_code, safe=False)
            else:
                return JsonResponse({'error': 'Failed to create product', 'details': resp.text}, status=resp.status_code)
        except Exception as exc:
            return JsonResponse({'error': str(exc)}, status=500)


@method_decorator(csrf_exempt, name='dispatch')
class ProductDetailProxyView(View):
    def get(self, request, product_id):
        try:
            resp = requests.get(
                f"{settings.PRODUCT_SERVICE_URL}/api/products/{product_id}/",
                timeout=REQUEST_TIMEOUT,
            )
            return JsonResponse(resp.json(), status=resp.status_code, safe=False)
        except Exception as exc:
            return JsonResponse({'error': str(exc)}, status=500)
    
    def put(self, request, product_id):
        """Update product - No auth required for staff"""
        try:
            import json
            body = json.loads(request.body)
            
            headers = {}
            
            resp = requests.put(
                f"{settings.PRODUCT_SERVICE_URL}/api/products/{product_id}/",
                json=body,
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
            if resp.status_code in [200, 201]:
                return JsonResponse(resp.json(), status=resp.status_code, safe=False)
            else:
                return JsonResponse({'error': 'Failed to update product', 'details': resp.text}, status=resp.status_code)
        except Exception as exc:
            return JsonResponse({'error': str(exc)}, status=500)
    
    def delete(self, request, product_id):
        """Delete product - No auth required for staff"""
        try:
            headers = {}
            
            resp = requests.delete(
                f"{settings.PRODUCT_SERVICE_URL}/api/products/{product_id}/",
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
            if resp.status_code in [200, 204]:
                return JsonResponse({'success': True}, status=200)
            else:
                return JsonResponse({'error': 'Failed to delete product'}, status=resp.status_code)
        except Exception as exc:
            return JsonResponse({'error': str(exc)}, status=500)


# ─── Checkout orchestration ───────────────────────────────────────────────────

@method_decorator(csrf_exempt, name='dispatch')
class CheckoutView(View):
    def post(self, request):
        try:
            body = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

        customer_id = body.get('customer_id')
        if not customer_id:
            return JsonResponse({'error': 'customer_id required'}, status=400)

        customer_id = int(customer_id)
        headers = _auth_headers(customer_id)

        # 1. Get current cart
        try:
            cart_resp = requests.get(
                f"{settings.CART_SERVICE_URL}/api/cart",
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
            cart = cart_resp.json() if cart_resp.ok else {}
        except Exception:
            cart = {}

        items = cart.get('items', [])
        if not items:
            return JsonResponse({'error': 'Cart is empty'}, status=400)

        # 2. Create order
        order_items = [
            {
                'product_id': item.get('product_id', item.get('id')),
                'quantity': item.get('quantity', 1),
                'price': float(item.get('unit_price', item.get('price', 0)) or 0),
            }
            for item in items
        ]
        total_price = sum(i['price'] * i['quantity'] for i in order_items)

        try:
            order_resp = requests.post(
                f"{settings.ORDER_SERVICE_URL}/api/orders",
                json={'items': order_items},
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
            if not order_resp.ok:
                return JsonResponse({'error': 'Failed to create order', 'detail': order_resp.text}, status=502)
            order = order_resp.json()
        except Exception as exc:
            return JsonResponse({'error': f'Order service error: {exc}'}, status=502)

        order_id = order.get('id')

        # 3. Create payment
        payment_method = body.get('payment_method', 'card')
        try:
            pay_resp = requests.post(
                f"{settings.PAYMENT_SERVICE_URL}/api/payments",
                json={'order_id': order_id, 'amount': str(total_price), 'method': payment_method},
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
            payment = pay_resp.json() if pay_resp.ok else {'status': 'pending', 'id': None}
        except Exception:
            payment = {'status': 'pending', 'id': None}

        # 4. Create shipment
        try:
            ship_resp = requests.post(
                f"{settings.SHIPPING_SERVICE_URL}/api/shipments",
                json={'order_id': order_id},
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
            shipment = ship_resp.json() if ship_resp.ok else {'tracking_number': '--', 'id': None}
        except Exception:
            shipment = {'tracking_number': '--', 'id': None}

        # 5. Clear cart
        try:
            requests.delete(
                f"{settings.CART_SERVICE_URL}/api/cart",
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
        except Exception:
            pass

        shipping_fee = {'standard': 30000, 'express': 45000, 'pickup': 0}.get(
            body.get('shipping_method', 'standard'), 30000
        )

        return JsonResponse({
            'order': order,
            'payment': payment,
            'shipment': shipment,
            'summary': {
                'subtotal': total_price,
                'shipping_fee': shipping_fee,
                'grand_total': total_price + shipping_fee,
            },
        }, status=201)


# ─── Payment/Shipment history by customer ────────────────────────────────────

@method_decorator(csrf_exempt, name='dispatch')
class PaymentListView(View):
    def get(self, request):
        customer_id = request.GET.get('customer_id')
        if not customer_id:
            return JsonResponse([], safe=False)

        limit = int(request.GET.get('limit', 10))
        try:
            headers = _auth_headers(int(customer_id))
            # Get customer's orders first
            order_resp = requests.get(
                f"{settings.ORDER_SERVICE_URL}/api/orders",
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
            if not order_resp.ok:
                return JsonResponse([], safe=False)

            orders_data = order_resp.json()
            if isinstance(orders_data, dict):
                orders = orders_data.get('results', orders_data.get('data', []))
            else:
                orders = orders_data if isinstance(orders_data, list) else []

            payments = []
            for order in orders[:limit]:
                try:
                    p_resp = requests.get(
                        f"{settings.PAYMENT_SERVICE_URL}/api/payments/order/{order['id']}",
                        headers=headers,
                        timeout=REQUEST_TIMEOUT,
                    )
                    if p_resp.ok:
                        payments.append(p_resp.json())
                except Exception:
                    pass

            return JsonResponse(payments[:limit], safe=False)
        except Exception as exc:
            return JsonResponse([], safe=False)


@method_decorator(csrf_exempt, name='dispatch')
class ShipmentListView(View):
    def get(self, request):
        customer_id = request.GET.get('customer_id')
        if not customer_id:
            return JsonResponse([], safe=False)

        limit = int(request.GET.get('limit', 10))
        try:
            headers = _auth_headers(int(customer_id))
            order_resp = requests.get(
                f"{settings.ORDER_SERVICE_URL}/api/orders",
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
            if not order_resp.ok:
                return JsonResponse([], safe=False)

            orders_data = order_resp.json()
            if isinstance(orders_data, dict):
                orders = orders_data.get('results', orders_data.get('data', []))
            else:
                orders = orders_data if isinstance(orders_data, list) else []

            shipments = []
            for order in orders[:limit]:
                try:
                    s_resp = requests.get(
                        f"{settings.SHIPPING_SERVICE_URL}/api/shipments/order/{order['id']}",
                        headers=headers,
                        timeout=REQUEST_TIMEOUT,
                    )
                    if s_resp.ok:
                        shipments.append(s_resp.json())
                except Exception:
                    pass

            return JsonResponse(shipments[:limit], safe=False)
        except Exception as exc:
            return JsonResponse([], safe=False)


# ─── Events stub ──────────────────────────────────────────────────────────────

@method_decorator(csrf_exempt, name='dispatch')
@method_decorator(csrf_exempt, name='dispatch')
class OrderListView(View):
    def get(self, request):
        customer_id = request.GET.get('customer_id')
        if not customer_id:
            return JsonResponse([], safe=False)

        limit = int(request.GET.get('limit', 20))
        try:
            headers = _auth_headers(int(customer_id))
            order_resp = requests.get(
                f"{settings.ORDER_SERVICE_URL}/api/orders",
                headers=headers,
                params={'customer_id': customer_id, 'limit': limit},
                timeout=REQUEST_TIMEOUT,
            )
            if not order_resp.ok:
                return JsonResponse([], safe=False)

            data = order_resp.json()
            if isinstance(data, dict):
                orders = data.get('results', data.get('data', []))
            else:
                orders = data if isinstance(data, list) else []

            orders = orders[:limit]

            # Collect unique product IDs from all order items
            product_ids = set()
            for order in orders:
                for item in (order.get('items') or order.get('order_items') or []):
                    pid = item.get('product_id')
                    if pid:
                        product_ids.add(pid)

            CATEGORY_NAMES = {1: 'Electronics', 2: 'Books', 3: 'Fashion', 4: 'Cosmetics'}

            # Fetch product info from product-service
            product_info = {}
            for pid in product_ids:
                try:
                    prod_resp = requests.get(
                        f"{settings.PRODUCT_SERVICE_URL}/api/products/{pid}/",
                        timeout=REQUEST_TIMEOUT,
                    )
                    if prod_resp.ok:
                        prod = prod_resp.json()
                        cat_id = int(prod.get('category') or 0)
                        product_info[pid] = {
                            'name': prod.get('name') or prod.get('product_name'),
                            'domain': CATEGORY_NAMES.get(cat_id, 'Electronics'),
                        }
                except Exception:
                    pass

            # Inject product_name and product_domain into each item
            for order in orders:
                for item in (order.get('items') or order.get('order_items') or []):
                    pid = item.get('product_id')
                    if pid and pid in product_info:
                        item['product_name'] = product_info[pid]['name']
                        item['product_domain'] = product_info[pid]['domain']

            return JsonResponse(orders, safe=False)
        except Exception:
            return JsonResponse([], safe=False)


@method_decorator(csrf_exempt, name='dispatch')
class EventsView(View):
    def post(self, request):
        # Best-effort event logging stub
        return JsonResponse({'status': 'ok'})
