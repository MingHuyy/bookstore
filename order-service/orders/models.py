from django.db import models


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING    = 'PENDING',    'Chờ xác nhận'
        CONFIRMED  = 'CONFIRMED',  'Đã xác nhận'
        PROCESSING = 'PROCESSING', 'Đang xử lý'
        SHIPPED    = 'SHIPPED',    'Đang giao hàng'
        DELIVERED  = 'DELIVERED',  'Đã giao hàng'
        CANCELLED  = 'CANCELLED',  'Đã hủy'
        REFUNDED   = 'REFUNDED',   'Đã hoàn tiền'

    customer_id = models.PositiveIntegerField(db_index=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    total_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    shipping_address = models.TextField()
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'orders'
        ordering = ['-created_at']

    def __str__(self):
        return f"Order #{self.pk} [{self.status}]"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    book_id = models.PositiveIntegerField()
    book_title = models.CharField(max_length=300, blank=True)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = 'order_items'

    @property
    def subtotal(self):
        return self.unit_price * self.quantity

    def __str__(self):
        return f"OrderItem: Book {self.book_id} x{self.quantity}"
