from django.urls import path
from .views import BookListCreateView, BookDetailView, BookPriceUpdateView, BookStockUpdateView

urlpatterns = [
    path('', BookListCreateView.as_view(), name='book-list-create'),
    path('<int:pk>/', BookDetailView.as_view(), name='book-detail'),
    path('<int:pk>/price/', BookPriceUpdateView.as_view(), name='book-price-update'),
    path('<int:pk>/stock/', BookStockUpdateView.as_view(), name='book-stock-update'),
]
