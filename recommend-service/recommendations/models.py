from django.db import models


class PurchaseHistory(models.Model):
    """
    Ghi lại lịch sử mua hàng khi nhận event `order.created` từ RabbitMQ.
    Đây là nguồn dữ liệu duy nhất cho service này.
    """

    customer_id = models.PositiveIntegerField(db_index=True)
    book_id = models.PositiveIntegerField(db_index=True)
    book_title = models.CharField(max_length=300, blank=True)
    order_id = models.PositiveIntegerField()
    quantity = models.PositiveIntegerField(default=1)
    purchased_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'purchase_history'

    def __str__(self):
        return f"Customer {self.customer_id} — Book {self.book_id} (Order #{self.order_id})"
