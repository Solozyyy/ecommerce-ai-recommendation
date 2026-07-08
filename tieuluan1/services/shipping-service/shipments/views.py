from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from .models import Shipment
from .serializers import ShipmentSerializer, CreateShipmentSerializer
import jwt
from django.conf import settings
import uuid
import datetime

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

class ShipmentView(APIView):
    authentication_classes = [SimpleJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CreateShipmentSerializer(data=request.data)
        if serializer.is_valid():
            # Generate dummy tracking number and delivery date
            tracking_number = f"VN{uuid.uuid4().hex[:8].upper()}"
            estimated = datetime.date.today() + datetime.timedelta(days=3)
            
            shipment = Shipment.objects.create(
                order_id=serializer.validated_data['order_id'],
                status='pending',
                tracking_number=tracking_number,
                estimated_delivery=estimated
            )
            return Response(ShipmentSerializer(shipment).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ShipmentDetailView(APIView):
    authentication_classes = [SimpleJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, id):
        try:
            shipment = Shipment.objects.get(id=id)
            return Response(ShipmentSerializer(shipment).data)
        except Shipment.DoesNotExist:
            return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)

class ShipmentStatusView(APIView):
    authentication_classes = [SimpleJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def put(self, request, id):
        try:
            shipment = Shipment.objects.get(id=id)
            new_status = request.data.get('status')
            
            valid_statuses = ['pending', 'picked_up', 'in_transit', 'delivered', 'failed', 'returned']
            if new_status not in valid_statuses:
                return Response({'detail': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)

            shipment.status = new_status
            shipment.save()
            return Response(ShipmentSerializer(shipment).data)
        except Shipment.DoesNotExist:
            return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)

class OrderShipmentView(APIView):
    authentication_classes = [SimpleJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, order_id):
        shipment = Shipment.objects.filter(order_id=order_id).last()
        if not shipment:
            return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response(ShipmentSerializer(shipment).data)
