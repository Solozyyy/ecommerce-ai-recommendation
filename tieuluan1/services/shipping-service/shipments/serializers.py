from rest_framework import serializers
from .models import Shipment

class ShipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shipment
        fields = ['id', 'order_id', 'tracking_number', 'status', 'estimated_delivery']

class CreateShipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shipment
        fields = ['order_id']
