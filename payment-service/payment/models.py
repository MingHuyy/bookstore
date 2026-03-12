from django.db import models


class Payment(models.Model):
    class Status(models.TextChoices):
        PENDING   = 'PENDING',   'Chờ thanh toán'
        SUCCESS   = 'SUCCESS',   'Thành công'
        FAILED    = 'FAILED',    'Thất bại'
        REFUNDED  = 'REFUNDED',  'Đã hoàn tiền'

    class Method(models.TextChoices):
        COD         = 'COD',         'Thanh toán khi nhận hàng'
        BANK_TRANSFER = 'BANK_TRANSFER', 'Chuyển khoản ngân hàng'
        MOMO        = 'MOMO',        'Ví MoMo'
        VNPAY       = 'VNPAY',       'VNPay'
        ZALOPAY     = 'ZALOPAY',     'ZaloPay'

    order_id = models.PositiveIntegerField(unique=True, db_index=True)
    customer_id = models.PositiveIntegerField(db_index=True)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    method = models.CharField(max_length=20, choices=Method.choices, default=Method.COD)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    transaction_ref = models.CharField(max_length=100, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'payments'
        ordering = ['-created_at']

    def __str__(self):
        return f"Payment for Order #{self.order_id} [{self.status}]"
