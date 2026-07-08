from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer
import jwt
from django.conf import settings

class SimpleJWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return None
        try:
            prefix, token = auth_header.split(' ')
            if prefix.lower() != 'bearer':
                return None
            payload = jwt.decode(token, settings.JWT_SECRET, algorithms=['HS256'])
            class DummyUser:
                is_authenticated = True
                id = payload.get('user_id')
                role = payload.get('role')
            return (DummyUser(), token)
        except Exception:
            raise AuthenticationFailed('Invalid or expired token')

class CartView(APIView):
    authentication_classes = [SimpleJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get_cart(self, user_id):
        cart, created = Cart.objects.get_or_create(user_id=user_id)
        return cart

    def get(self, request):
        cart = self.get_cart(request.user.id)
        serializer = CartSerializer(cart)
        return Response(serializer.data)

    def delete(self, request):
        cart = self.get_cart(request.user.id)
        cart.items.all().delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class CartItemView(APIView):
    authentication_classes = [SimpleJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get_cart(self, user_id):
        cart, created = Cart.objects.get_or_create(user_id=user_id)
        return cart

    def post(self, request):
        product_id = request.data.get('product_id')
        quantity = int(request.data.get('quantity', 1))
        
        if not product_id or quantity < 1:
            return Response({'detail': 'Invalid data'}, status=status.HTTP_400_BAD_REQUEST)

        cart = self.get_cart(request.user.id)
        item, created = CartItem.objects.get_or_create(cart=cart, product_id=product_id)
        if not created:
            item.quantity += quantity
        else:
            item.quantity = quantity
        item.save()

        return Response(CartSerializer(cart).data, status=status.HTTP_201_CREATED)

class CartItemDetailView(APIView):
    authentication_classes = [SimpleJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def put(self, request, product_id):
        quantity = int(request.data.get('quantity', 0))
        if quantity < 1:
            return Response({'detail': 'Invalid quantity'}, status=status.HTTP_400_BAD_REQUEST)

        cart = Cart.objects.filter(user_id=request.user.id).first()
        if not cart:
            return Response({'detail': 'Cart not found'}, status=status.HTTP_404_NOT_FOUND)

        try:
            item = CartItem.objects.get(cart=cart, product_id=product_id)
            item.quantity = quantity
            item.save()
            return Response(CartSerializer(cart).data)
        except CartItem.DoesNotExist:
            return Response({'detail': 'Item not found'}, status=status.HTTP_404_NOT_FOUND)

    def delete(self, request, product_id):
        cart = Cart.objects.filter(user_id=request.user.id).first()
        if not cart:
            return Response({'detail': 'Cart not found'}, status=status.HTTP_404_NOT_FOUND)

        try:
            item = CartItem.objects.get(cart=cart, product_id=product_id)
            item.delete()
            return Response(CartSerializer(cart).data)
        except CartItem.DoesNotExist:
            return Response({'detail': 'Item not found'}, status=status.HTTP_404_NOT_FOUND)

class CheckoutPreviewView(APIView):
    authentication_classes = [SimpleJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cart = Cart.objects.filter(user_id=request.user.id).first()
        if not cart or not cart.items.exists():
            return Response({'items': [], 'subtotal': '0', 'estimated_shipping_fee': '30000', 'total': '30000'})
            
        serializer = CartSerializer(cart)
        subtotal = float(serializer.data['total_amount'])
        shipping = 30000
        
        return Response({
            'items': serializer.data['items'],
            'subtotal': str(subtotal),
            'estimated_shipping_fee': str(shipping),
            'total': str(subtotal + shipping)
        })
