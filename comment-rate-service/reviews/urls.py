from django.urls import path
from .views import ReviewCreateView, BookReviewListView, BookRatingSummaryView, ReviewDetailView

urlpatterns = [
    path('', ReviewCreateView.as_view(), name='review-create'),
    path('<int:pk>/', ReviewDetailView.as_view(), name='review-detail'),
    path('books/<int:book_id>/', BookReviewListView.as_view(), name='book-reviews'),
    path('books/<int:book_id>/summary/', BookRatingSummaryView.as_view(), name='book-rating-summary'),
]
