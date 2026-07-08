from rest_framework import serializers
from .models import (
    Category, Product, Cosmetic, Book, Electronic, Fashion,
    HomeKitchen, Sports, Toys, Food, HealthCare, Office
)

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

class CosmeticSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cosmetic
        fields = '__all__'
        read_only_fields = ['id', 'product']

class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = '__all__'
        read_only_fields = ['id', 'product']

class ElectronicSerializer(serializers.ModelSerializer):
    class Meta:
        model = Electronic
        fields = '__all__'
        read_only_fields = ['id', 'product']

class FashionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Fashion
        fields = '__all__'
        read_only_fields = ['id', 'product']

class HomeKitchenSerializer(serializers.ModelSerializer):
    class Meta:
        model = HomeKitchen
        fields = '__all__'
        read_only_fields = ['id', 'product']

class SportsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sports
        fields = '__all__'
        read_only_fields = ['id', 'product']

class ToysSerializer(serializers.ModelSerializer):
    class Meta:
        model = Toys
        fields = '__all__'
        read_only_fields = ['id', 'product']

class FoodSerializer(serializers.ModelSerializer):
    class Meta:
        model = Food
        fields = '__all__'
        read_only_fields = ['id', 'product']

class HealthCareSerializer(serializers.ModelSerializer):
    class Meta:
        model = HealthCare
        fields = '__all__'
        read_only_fields = ['id', 'product']

class OfficeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Office
        fields = '__all__'
        read_only_fields = ['id', 'product']

class ProductPolymorphicSerializer(serializers.ModelSerializer):
    details = serializers.SerializerMethodField()
    type = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ['id', 'name', 'price', 'stock', 'category', 'type', 'details']

    def get_type(self, obj):
        if hasattr(obj, 'cosmetic'):
            return 'cosmetic'
        elif hasattr(obj, 'book'):
            return 'book'
        elif hasattr(obj, 'electronic'):
            return 'electronic'
        elif hasattr(obj, 'fashion'):
            return 'fashion'
        elif hasattr(obj, 'homekitchen'):
            return 'home_kitchen'
        elif hasattr(obj, 'sports'):
            return 'sports'
        elif hasattr(obj, 'toys'):
            return 'toys'
        elif hasattr(obj, 'food'):
            return 'food'
        elif hasattr(obj, 'healthcare'):
            return 'health_care'
        elif hasattr(obj, 'office'):
            return 'office'
        return 'base'

    def get_details(self, obj):
        if hasattr(obj, 'cosmetic'):
            return CosmeticSerializer(obj.cosmetic).data
        elif hasattr(obj, 'book'):
            return BookSerializer(obj.book).data
        elif hasattr(obj, 'electronic'):
            return ElectronicSerializer(obj.electronic).data
        elif hasattr(obj, 'fashion'):
            return FashionSerializer(obj.fashion).data
        elif hasattr(obj, 'homekitchen'):
            return HomeKitchenSerializer(obj.homekitchen).data
        elif hasattr(obj, 'sports'):
            return SportsSerializer(obj.sports).data
        elif hasattr(obj, 'toys'):
            return ToysSerializer(obj.toys).data
        elif hasattr(obj, 'food'):
            return FoodSerializer(obj.food).data
        elif hasattr(obj, 'healthcare'):
            return HealthCareSerializer(obj.healthcare).data
        elif hasattr(obj, 'office'):
            return OfficeSerializer(obj.office).data
        return {}
