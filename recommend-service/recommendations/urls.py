from django.urls import path
from .views import PopularBooksView, CustomerRecommendView, CustomerHistoryView

urlpatterns = [
    path('popular/', PopularBooksView.as_view(), name='popular-books'),
    path('<int:customer_id>/', CustomerRecommendView.as_view(), name='customer-recommend'),
    path('<int:customer_id>/history/', CustomerHistoryView.as_view(), name='customer-history'),
]
