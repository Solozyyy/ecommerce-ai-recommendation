from django.db import models

class Shipment(models.Model):
    order_id = models.IntegerField()
    tracking_number = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=50, default='pending')
    estimated_delivery = models.DateField(blank=True, null=True)

    class Meta:
        db_table = 'shipments'
        managed = False
