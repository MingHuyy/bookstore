from django.urls import path
from .views import CartView, CartItemAddView, CartItemUpdateView, CartClearView

urlpatterns = [
    path('<int:customer_id>/', CartView.as_view(), name='cart-view'),
    path('<int:customer_id>/items/', CartItemAddView.as_view(), name='cart-item-add'),
    path('<int:customer_id>/items/<int:item_id>/', CartItemUpdateView.as_view(), name='cart-item-update'),
    path('<int:customer_id>/clear/', CartClearView.as_view(), name='cart-clear'),
]
