from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        db_table = 'categories'
        managed = False

class Product(models.Model):
    name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    stock = models.IntegerField()
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, db_column='category_id')
    description = models.TextField(blank=True, null=True)  # Added for RAG - PHASE 1

    class Meta:
        db_table = 'products'
        managed = False

class Cosmetic(Product):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, parent_link=True, db_column='product_id', primary_key=True)
    brand = models.CharField(max_length=100, blank=True, null=True)
    skin_type = models.CharField(max_length=100, blank=True, null=True)
    expiry_date = models.DateField(blank=True, null=True)
    origin = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        db_table = 'cosmetics'
        managed = False

class Book(Product):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, parent_link=True, db_column='product_id', primary_key=True)
    author = models.CharField(max_length=255, blank=True, null=True)
    publisher = models.CharField(max_length=255, blank=True, null=True)
    isbn = models.CharField(max_length=20, blank=True, null=True)
    page = models.IntegerField(blank=True, null=True)
    language = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        db_table = 'books'
        managed = False

class Electronic(Product):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, parent_link=True, db_column='product_id', primary_key=True)
    brand = models.CharField(max_length=100, blank=True, null=True)
    warranty = models.IntegerField(blank=True, null=True)
    model = models.CharField(max_length=100, blank=True, null=True)
    power = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        db_table = 'electronics'
        managed = False

class Fashion(Product):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, parent_link=True, db_column='product_id', primary_key=True)
    size = models.CharField(max_length=10, blank=True, null=True)
    color = models.CharField(max_length=50, blank=True, null=True)
    material = models.CharField(max_length=100, blank=True, null=True)
    gender = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        db_table = 'fashion'
        managed = False

# ==================== NEW CATEGORIES (6) ====================

class HomeKitchen(Product):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, parent_link=True, db_column='product_id', primary_key=True)
    brand = models.CharField(max_length=100, blank=True, null=True)
    material = models.CharField(max_length=100, blank=True, null=True)
    capacity = models.CharField(max_length=50, blank=True, null=True)  # "1.8L", "5kg"
    warranty = models.IntegerField(blank=True, null=True)

    class Meta:
        db_table = 'home_kitchen'
        managed = False

class Sports(Product):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, parent_link=True, db_column='product_id', primary_key=True)
    brand = models.CharField(max_length=100, blank=True, null=True)
    size = models.CharField(max_length=20, blank=True, null=True)
    weight = models.CharField(max_length=50, blank=True, null=True)
    sport_type = models.CharField(max_length=50, blank=True, null=True)  # Football, Yoga, Running

    class Meta:
        db_table = 'sports'
        managed = False

class Toys(Product):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, parent_link=True, db_column='product_id', primary_key=True)
    brand = models.CharField(max_length=100, blank=True, null=True)
    age_range = models.CharField(max_length=20, blank=True, null=True)  # "3-5 years"
    material = models.CharField(max_length=100, blank=True, null=True)
    player_count = models.CharField(max_length=20, blank=True, null=True)  # "2-4 players"

    class Meta:
        db_table = 'toys'
        managed = False

class Food(Product):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, parent_link=True, db_column='product_id', primary_key=True)
    brand = models.CharField(max_length=100, blank=True, null=True)
    weight = models.CharField(max_length=50, blank=True, null=True)  # "500g", "1kg"
    expiry_date = models.DateField(blank=True, null=True)
    origin = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        db_table = 'food'
        managed = False

class HealthCare(Product):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, parent_link=True, db_column='product_id', primary_key=True)
    brand = models.CharField(max_length=100, blank=True, null=True)
    ingredient = models.TextField(blank=True, null=True)
    expiry_date = models.DateField(blank=True, null=True)
    usage = models.CharField(max_length=100, blank=True, null=True)  # "Daily", "As needed"

    class Meta:
        db_table = 'health_care'
        managed = False

class Office(Product):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, parent_link=True, db_column='product_id', primary_key=True)
    brand = models.CharField(max_length=100, blank=True, null=True)
    material = models.CharField(max_length=100, blank=True, null=True)
    color = models.CharField(max_length=50, blank=True, null=True)
    size = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        db_table = 'office'
        managed = False
