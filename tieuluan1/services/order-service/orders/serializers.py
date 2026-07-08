from rest_framework import serializers
from .models import Order, OrderItem
from django.db import transaction
import requests
import os
from .neo4j_sync import get_neo4j_sync

class OrderItemSerializer(serializers.ModelSerializer):
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ['id', 'product_id', 'quantity', 'price', 'subtotal']

    def get_subtotal(self, obj):
        return str(obj.price * obj.quantity)

class OrderDetailSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'user_id', 'status', 'total_price', 'items', 'created_at']

class CreateOrderItemSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)
    price = serializers.FloatField()

class CreateOrderSerializer(serializers.Serializer):
    items = CreateOrderItemSerializer(many=True)

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        user_id = self.context['request'].user.id
        request = self.context['request']
        
        # Calculate total
        total_price = sum(item['price'] * item['quantity'] for item in items_data)

        with transaction.atomic():
            order = Order.objects.create(
                user_id=user_id,
                total_price=total_price,
                status='pending'
            )
            
            for item_data in items_data:
                OrderItem.objects.create(
                    order=order,
                    product_id=item_data['product_id'],
                    quantity=item_data['quantity'],
                    price=item_data['price']
                )
        
        # Clear cart after order creation
        cart_url = os.getenv('CART_SERVICE_URL', 'http://localhost:8003')
        try:
            auth_header = request.META.get('HTTP_AUTHORIZATION', '')
            if auth_header:
                headers = {'Authorization': auth_header}
                requests.delete(
                    f"{cart_url}/api/cart/",
                    headers=headers,
                    timeout=3
                )
        except Exception as e:
            # Log but don't fail order creation if cart clear fails
            print(f"Warning: Failed to clear cart after order creation: {e}")
        
        # Sync purchase to Neo4j for AI recommendations
        print(f"🔵 DEBUG: About to sync to Neo4j - user_id={user_id}, order_id={order.id}, items={len(items_data)}")
        try:
            neo4j_sync = get_neo4j_sync()
            product_ids = [item['product_id'] for item in items_data]
            print(f"🔵 DEBUG: Product IDs to sync: {product_ids}")
            neo4j_sync.sync_purchase(
                user_id=user_id,
                order_id=order.id,
                product_ids=product_ids
            )
            print(f"✅ DEBUG: Neo4j sync completed successfully")
        except Exception as e:
            # Log but don't fail order creation if Neo4j sync fails
            print(f"❌ WARNING: Failed to sync to Neo4j: {e}")
            import traceback
            traceback.print_exc()
                
        return order
