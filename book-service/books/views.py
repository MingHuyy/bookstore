from rest_framework import status, filters
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.generics import (
    ListCreateAPIView, RetrieveUpdateAPIView,
)
from django.shortcuts import get_object_or_404

from .models import Book
from .serializers import (
    BookSerializer, BookListSerializer,
    BookPriceSerializer, BookStockSerializer,
)


class BookListCreateView(ListCreateAPIView):
    """
    GET  /api/books/          — Danh sách sách (hỗ trợ search ?search=, ?category_id=).
    POST /api/books/          — Tạo sách mới.
    """

    queryset = Book.objects.filter(is_active=True)
    filter_backends = [filters.SearchFilter]
    search_fields = ['title', 'author', 'isbn']

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return BookListSerializer
        return BookSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        category_id = self.request.query_params.get('category_id')
        if category_id:
            qs = qs.filter(category_id=category_id)
        return qs


class BookDetailView(RetrieveUpdateAPIView):
    """
    GET   /api/books/<id>/ — Chi tiết sách.
    PUT   /api/books/<id>/ — Cập nhật thông tin sách.
    PATCH /api/books/<id>/ — Cập nhật một phần.
    """

    queryset = Book.objects.all()
    serializer_class = BookSerializer


class BookPriceUpdateView(APIView):
    """PATCH /api/books/<id>/price/ — Cập nhật giá sách."""

    def patch(self, request, pk):
        book = get_object_or_404(Book, pk=pk)
        serializer = BookPriceSerializer(book, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BookStockUpdateView(APIView):
    """
    PATCH /api/books/<id>/stock/ — Giảm/tăng tồn kho.
    Body: { "stock_delta": -2 }  (âm = giảm, dương = tăng)
    """

    def patch(self, request, pk):
        book = get_object_or_404(Book, pk=pk)
        serializer = BookStockSerializer(book, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(BookSerializer(book).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
