from rest_framework import serializers
from .models import Cart, CartItem
import requests
import os

class CartItemSerializer(serializers.ModelSerializer):
    product_name = serializers.SerializerMethodField()
    unit_price = serializers.SerializerMethodField()
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ['id', 'product_id', 'quantity', 'product_name', 'unit_price', 'subtotal']

    def get_product_data(self, product_id):
        # Cache this per request or per serializer instance in production
        if not hasattr(self, '_product_cache'):
            self._product_cache = {}
            
        if product_id not in self._product_cache:
            try:
                product_url = os.getenv('PRODUCT_SERVICE_URL', 'http://localhost:8002')
                response = requests.get(f"{product_url}/api/products/{product_id}/", timeout=2)
                if response.status_code == 200:
                    self._product_cache[product_id] = response.json()
                else:
                    self._product_cache[product_id] = {'name': 'Unknown', 'price': 0}
            except requests.RequestException:
                self._product_cache[product_id] = {'name': 'Service Unavailable', 'price': 0}
                
        return self._product_cache[product_id]

    def get_product_name(self, obj):
        return self.get_product_data(obj.product_id).get('name')

    def get_unit_price(self, obj):
        return str(self.get_product_data(obj.product_id).get('price'))

    def get_subtotal(self, obj):
        price = float(self.get_product_data(obj.product_id).get('price', 0))
        return str(price * obj.quantity)

class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_items = serializers.SerializerMethodField()
    total_amount = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ['id', 'user_id', 'created_at', 'items', 'total_items', 'total_amount']

    def get_total_items(self, obj):
        return sum(item.quantity for item in obj.items.all())

    def get_total_amount(self, obj):
        serializer = CartItemSerializer(many=True)
        # Calculate from cached product data inside serializer to avoid N+1 if optimized
        total = 0
        item_serializer = CartItemSerializer()
        for item in obj.items.all():
            price = float(item_serializer.get_product_data(item.product_id).get('price', 0))
            total += price * item.quantity
        return str(total)
