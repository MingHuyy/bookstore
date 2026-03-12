from django.db.models import Avg, Count
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Review
from .serializers import ReviewSerializer, CreateReviewSerializer, BookRatingSummarySerializer


class ReviewCreateView(APIView):
    """POST /api/reviews/ — Thêm đánh giá sách."""

    def post(self, request):
        serializer = CreateReviewSerializer(data=request.data)
        if serializer.is_valid():
            review = serializer.save()
            return Response(ReviewSerializer(review).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BookReviewListView(APIView):
    """GET /api/reviews/books/<book_id>/ — Danh sách đánh giá của một cuốn sách."""

    def get(self, request, book_id):
        reviews = Review.objects.filter(book_id=book_id, is_active=True)
        return Response(ReviewSerializer(reviews, many=True).data)


class BookRatingSummaryView(APIView):
    """GET /api/reviews/books/<book_id>/summary/ — Thống kê đánh giá sách."""

    def get(self, request, book_id):
        qs = Review.objects.filter(book_id=book_id, is_active=True)
        agg = qs.aggregate(avg=Avg('rating'), total=Count('id'))
        distribution = {
            str(i): qs.filter(rating=i).count()
            for i in range(1, 6)
        }
        data = {
            'book_id': book_id,
            'total_reviews': agg['total'] or 0,
            'average_rating': round(agg['avg'] or 0, 2),
            'rating_distribution': distribution,
        }
        return Response(BookRatingSummarySerializer(data).data)


class ReviewDetailView(APIView):
    """
    GET    /api/reviews/<id>/ — Chi tiết đánh giá.
    PATCH  /api/reviews/<id>/ — Chỉnh sửa đánh giá.
    DELETE /api/reviews/<id>/ — Xoá đánh giá (soft-delete).
    """

    def get(self, request, pk):
        review = get_object_or_404(Review, pk=pk, is_active=True)
        return Response(ReviewSerializer(review).data)

    def patch(self, request, pk):
        review = get_object_or_404(Review, pk=pk)
        serializer = ReviewSerializer(review, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        review = get_object_or_404(Review, pk=pk)
        review.is_active = False
        review.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
