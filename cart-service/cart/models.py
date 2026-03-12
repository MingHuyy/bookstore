from django.db import models
from django.core.validators import MinValueValidator


class Cart(models.Model):
    customer_id = models.PositiveIntegerField(unique=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'carts'

    def get_total(self):
        return sum(item.subtotal for item in self.items.all())

    def __str__(self):
        return f"Cart of customer {self.customer_id}"


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    book_id = models.PositiveIntegerField()
    book_title = models.CharField(max_length=300, blank=True)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
    )
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'cart_items'
        unique_together = ('cart', 'book_id')

    @property
    def subtotal(self):
        return self.unit_price * self.quantity

    def __str__(self):
        return f"Book {self.book_id} x{self.quantity}"
