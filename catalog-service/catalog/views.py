from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from .models import Category
from .serializers import CategorySerializer, CategoryFlatSerializer


class CategoryListCreateView(ListCreateAPIView):
    """
    GET  /api/categories/ — Cây danh mục.
    POST /api/categories/ — Tạo danh mục mới.
    """

    def get_queryset(self):
        # Top-level categories only; children are nested in serializer
        return Category.objects.filter(parent__isnull=True, is_active=True)

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return CategorySerializer
        return CategoryFlatSerializer


class CategoryDetailView(RetrieveUpdateDestroyAPIView):
    """
    GET    /api/categories/<id>/ — Chi tiết danh mục.
    PUT    /api/categories/<id>/ — Cập nhật danh mục.
    PATCH  /api/categories/<id>/ — Cập nhật một phần.
    DELETE /api/categories/<id>/ — Vô hiệu hóa danh mục.
    """

    queryset = Category.objects.all()
    serializer_class = CategoryFlatSerializer

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save()
