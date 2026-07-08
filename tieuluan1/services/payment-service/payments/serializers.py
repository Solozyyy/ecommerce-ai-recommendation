from rest_framework import serializers
from .models import Payment

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['id', 'order_id', 'amount', 'method', 'status', 'created_at']

class CreatePaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['order_id', 'amount', 'method']

    def create(self, validated_data):
        payment = Payment.objects.create(
            order_id=validated_data['order_id'],
            amount=validated_data['amount'],
            method=validated_data['method'],
            status='pending'
        )
        return payment
