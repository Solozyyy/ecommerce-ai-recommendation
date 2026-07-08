from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from .models import Payment
from .serializers import PaymentSerializer, CreatePaymentSerializer
import jwt
from django.conf import settings
import requests
import os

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

class PaymentView(APIView):
    authentication_classes = [SimpleJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CreatePaymentSerializer(data=request.data)
        if serializer.is_valid():
            payment = serializer.save()
            return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class PaymentDetailView(APIView):
    authentication_classes = [SimpleJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, id):
        try:
            payment = Payment.objects.get(id=id)
            return Response(PaymentSerializer(payment).data)
        except Payment.DoesNotExist:
            return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)

class PaymentConfirmView(APIView):
    # This might be called by external gateways without Bearer token in real life,
    # but based on spec it requires BearerAuth.
    authentication_classes = [SimpleJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, id):
        try:
            payment = Payment.objects.get(id=id)
            new_status = request.data.get('status', 'success')
            
            if new_status not in ['success', 'failed', 'processing']:
                return Response({'detail': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)

            payment.status = new_status
            payment.save()
            
            # If success, notify order-service and trigger shipping
            if new_status == 'success':
                auth_header = request.headers.get('Authorization')
                headers = {'Authorization': auth_header} if auth_header else {}
                
                # 1. Update order status to 'processing'
                order_url = os.getenv('ORDER_SERVICE_URL', 'http://localhost:8004')
                try:
                    requests.put(
                        f"{order_url}/api/orders/{payment.order_id}/status",
                        json={'status': 'processing'},
                        headers=headers,
                        timeout=3
                    )
                except Exception as e:
                    print(f"Warning: Failed to update order status: {e}")
                
                # 2. Create shipment
                shipping_url = os.getenv('SHIPPING_SERVICE_URL', 'http://localhost:8006')
                try:
                    requests.post(
                        f"{shipping_url}/api/shipments/",
                        json={'order_id': payment.order_id},
                        headers=headers,
                        timeout=3
                    )
                except Exception as e:
                    print(f"Warning: Failed to create shipment: {e}")
                    
            return Response(PaymentSerializer(payment).data)
        except Payment.DoesNotExist:
            return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)

class OrderPaymentView(APIView):
    authentication_classes = [SimpleJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, order_id):
        payments = Payment.objects.filter(order_id=order_id).order_by('-created_at')
        if not payments.exists():
            return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
            
        return Response(PaymentSerializer(payments.first()).data)
