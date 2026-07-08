from django.db import models


class Customer(models.Model):
    full_name = models.CharField(max_length=255)
    email = models.CharField(max_length=255, unique=True)
    phone = models.CharField(max_length=50, blank=True, default='')
    address = models.CharField(max_length=500, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'gateway_customers'

    def to_dict(self):
        return {
            'id': self.id,
            'full_name': self.full_name,
            'email': self.email,
            'phone': self.phone,
            'address': self.address,
        }


class User(models.Model):
    """
    Maps to 'users' table in MySQL (from user-service)
    Contains all users including customers
    """
    id = models.AutoField(primary_key=True)
    username = models.CharField(max_length=255)
    password = models.CharField(max_length=255)
    email = models.CharField(max_length=255)
    role = models.CharField(max_length=50)  # 'customer' or 'admin'
    created_at = models.DateTimeField()

    class Meta:
        db_table = 'users'
        managed = False  # Don't let Django manage this table


class Order(models.Model):
    """
    Maps to 'orders' table in PostgreSQL (from order-service)
    """
    id = models.AutoField(primary_key=True)
    user_id = models.IntegerField()
    total_price = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=50)
    created_at = models.DateTimeField()

    class Meta:
        db_table = 'orders'
        managed = False


class Shipment(models.Model):
    """
    Maps to 'shipments' table in MySQL (from shipping-service)
    """
    id = models.AutoField(primary_key=True)
    order_id = models.IntegerField()
    address = models.TextField()
    status = models.CharField(max_length=50)
    shipped_at = models.DateTimeField(null=True)
    delivered_at = models.DateTimeField(null=True)

    class Meta:
        db_table = 'shipments'
        managed = False

