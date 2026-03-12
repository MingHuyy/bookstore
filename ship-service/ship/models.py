import uuid
from django.db import models


def generate_tracking():
    return f"BSVN-{uuid.uuid4().hex[:10].upper()}"


class Shipment(models.Model):
    class Status(models.TextChoices):
        PENDING    = 'PENDING',    'Chờ lấy hàng'
        PICKED_UP  = 'PICKED_UP',  'Đã lấy hàng'
        IN_TRANSIT = 'IN_TRANSIT', 'Đang vận chuyển'
        DELIVERED  = 'DELIVERED',  'Đã giao hàng'
        FAILED     = 'FAILED',     'Giao thất bại'
        RETURNED   = 'RETURNED',   'Đã hoàn trả'

    order_id = models.PositiveIntegerField(unique=True, db_index=True)
    customer_id = models.PositiveIntegerField(db_index=True)
    tracking_number = models.CharField(max_length=50, unique=True, default=generate_tracking)
    shipping_address = models.TextField()
    carrier = models.CharField(max_length=100, default='BookStore Express')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    estimated_delivery = models.DateField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'shipments'
        ordering = ['-created_at']

    def __str__(self):
        return f"Shipment {self.tracking_number} [{self.status}]"
