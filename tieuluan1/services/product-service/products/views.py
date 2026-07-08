from rest_framework import viewsets, status
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from rest_framework.permissions import IsAuthenticatedOrReadOnly, AllowAny
from .models import (
    Category, Product, Cosmetic, Book, Electronic, Fashion,
    HomeKitchen, Sports, Toys, Food, HealthCare, Office
)
from .serializers import (
    CategorySerializer, ProductPolymorphicSerializer,
    CosmeticSerializer, BookSerializer, ElectronicSerializer, FashionSerializer,
    HomeKitchenSerializer, SportsSerializer, ToysSerializer, FoodSerializer,
    HealthCareSerializer, OfficeSerializer
)
from .filters import ProductFilter
import jwt
from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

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
            # Mock user for permission
            class DummyUser:
                is_authenticated = True
                id = payload.get('user_id')
                role = payload.get('role')
            return (DummyUser(), token)
        except Exception:
            raise AuthenticationFailed('Invalid or expired token')

from rest_framework.permissions import IsAuthenticatedOrReadOnly, AllowAny

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    authentication_classes = [SimpleJWTAuthentication]
    permission_classes = [AllowAny]  # Allow all operations without auth

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductPolymorphicSerializer
    authentication_classes = [SimpleJWTAuthentication]
    permission_classes = [AllowAny]  # Allow all operations without auth for staff
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_class = ProductFilter  # Use custom filter
    search_fields = ['name', 'description']  # Search in both name and description

    def create(self, request, *args, **kwargs):
        data = request.data
        p_type = data.get('type')
        
        serializer_map = {
            'cosmetic': CosmeticSerializer,
            'book': BookSerializer,
            'electronic': ElectronicSerializer,
            'fashion': FashionSerializer,
            'home_kitchen': HomeKitchenSerializer,
            'sports': SportsSerializer,
            'toys': ToysSerializer,
            'food': FoodSerializer,
            'health_care': HealthCareSerializer,
            'office': OfficeSerializer
        }

        if p_type not in serializer_map:
            return Response({'detail': 'Invalid product type'}, status=status.HTTP_400_BAD_REQUEST)

        serializer_class = serializer_map[p_type]
        serializer = serializer_class(data=data)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        data = request.data
        p_type = None
        
        # Detect product type
        if hasattr(instance, 'cosmetic'): p_type = 'cosmetic'; sub_instance = instance.cosmetic
        elif hasattr(instance, 'book'): p_type = 'book'; sub_instance = instance.book
        elif hasattr(instance, 'electronic'): p_type = 'electronic'; sub_instance = instance.electronic
        elif hasattr(instance, 'fashion'): p_type = 'fashion'; sub_instance = instance.fashion
        elif hasattr(instance, 'homekitchen'): p_type = 'home_kitchen'; sub_instance = instance.homekitchen
        elif hasattr(instance, 'sports'): p_type = 'sports'; sub_instance = instance.sports
        elif hasattr(instance, 'toys'): p_type = 'toys'; sub_instance = instance.toys
        elif hasattr(instance, 'food'): p_type = 'food'; sub_instance = instance.food
        elif hasattr(instance, 'healthcare'): p_type = 'health_care'; sub_instance = instance.healthcare
        elif hasattr(instance, 'office'): p_type = 'office'; sub_instance = instance.office
        else:
            # No child table, just update base Product
            return super().update(request, *args, **kwargs)

        # Map type to serializer
        serializer_map = {
            'cosmetic': CosmeticSerializer,
            'book': BookSerializer,
            'electronic': ElectronicSerializer,
            'fashion': FashionSerializer,
            'home_kitchen': HomeKitchenSerializer,
            'sports': SportsSerializer,
            'toys': ToysSerializer,
            'food': FoodSerializer,
            'health_care': HealthCareSerializer,
            'office': OfficeSerializer
        }

        serializer_class = serializer_map[p_type]
        serializer = serializer_class(sub_instance, data=data, partial=True)
        
        if serializer.is_valid():
            serializer.save()
            # Refresh instance to get updated data
            instance.refresh_from_db()
            return Response(ProductPolymorphicSerializer(instance).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
