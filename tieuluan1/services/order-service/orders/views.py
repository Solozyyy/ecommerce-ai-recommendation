from rest_framework import status, viewsets
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from django_filters.rest_framework import DjangoFilterBackend
from .models import Order
from .serializers import OrderDetailSerializer, CreateOrderSerializer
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

class OrderViewSet(viewsets.ModelViewSet):
    authentication_classes = [SimpleJWTAuthentication]
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status']

    def get_queryset(self):
        return Order.objects.filter(user_id=self.request.user.id).order_by('-created_at')

    def get_serializer_class(self):
        if self.action == 'create':
            return CreateOrderSerializer
        return OrderDetailSerializer

    def create(self, request, *args, **kwargs):
        print(f"🟢 VIEW: Create order called by user_id={request.user.id}")
        print(f"🟢 VIEW: Request data: {request.data}")
        serializer = self.get_serializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            print(f"🟢 VIEW: Serializer valid, calling save()")
            order = serializer.save()
            print(f"🟢 VIEW: Order saved, id={order.id}")
            
            # Manual Neo4j sync since serializer sync doesn't seem to work
            try:
                from .neo4j_sync import get_neo4j_sync
                neo4j_sync = get_neo4j_sync()
                product_ids = [item.product_id for item in order.items.all()]
                print(f"🟡 VIEW: Syncing to Neo4j - user={request.user.id}, order={order.id}, products={product_ids}")
                neo4j_sync.sync_purchase(
                    user_id=request.user.id,
                    order_id=order.id,
                    product_ids=product_ids
                )
                print(f"✅ VIEW: Neo4j sync successful")
            except Exception as e:
                print(f"❌ VIEW: Neo4j sync failed: {e}")
                import traceback
                traceback.print_exc()
            
            return Response(OrderDetailSerializer(order).data, status=status.HTTP_201_CREATED)
        print(f"🔴 VIEW: Serializer invalid: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, *args, **kwargs):
        order = self.get_object()
        if order.status != 'pending':
            return Response({'detail': 'Only pending orders can be cancelled'}, status=status.HTTP_400_BAD_REQUEST)
        
        order.status = 'cancelled'
        order.save()
        return Response(OrderDetailSerializer(order).data)

class OrderStatusView(APIView):
    authentication_classes = [SimpleJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def put(self, request, id):
        # In a real app we might check if user is admin
        try:
            order = Order.objects.get(id=id)
            new_status = request.data.get('status')
            valid_statuses = ['pending', 'confirmed', 'processing', 'shipped', 'delivered', 'cancelled', 'refunded']
            if new_status not in valid_statuses:
                return Response({'detail': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)
                
            order.status = new_status
            order.save()
            return Response(OrderDetailSerializer(order).data)
        except Order.DoesNotExist:
            return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)

class AdminOrderListView(APIView):
    authentication_classes = [SimpleJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role != 'admin' and request.user.role != 'staff':
            return Response({'detail': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
            
        queryset = Order.objects.all().order_by('-created_at')
        
        # Simple filtering
        user_id = request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(user_id=user_id)
            
        status_param = request.query_params.get('status')
        if status_param:
            queryset = queryset.filter(status=status_param)
            
        serializer = OrderDetailSerializer(queryset, many=True)
        return Response({'count': queryset.count(), 'results': serializer.data})
