from django.db.models import Sum
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import PurchaseHistory
from .serializers import PurchaseHistorySerializer


class PopularBooksView(APIView):
    """
    GET /api/recommendations/popular/?limit=10
    Top sách được mua nhiều nhất toàn hệ thống.
    """

    def get(self, request):
        limit = min(int(request.query_params.get('limit', 10)), 50)
        popular = (
            PurchaseHistory.objects
            .values('book_id', 'book_title')
            .annotate(total_sold=Sum('quantity'))
            .order_by('-total_sold')[:limit]
        )
        return Response(list(popular))


class CustomerRecommendView(APIView):
    """
    GET /api/recommendations/<customer_id>/
    Gợi ý sách cho khách hàng dựa trên lịch sử mua của NHỮNG KHÁCH KHÁC
    cũng đã mua những cuốn mà khách này đã mua.
    """

    def get(self, request, customer_id):
        limit = min(int(request.query_params.get('limit', 10)), 50)

        # Sách khách hàng này đã mua
        bought = set(
            PurchaseHistory.objects
            .filter(customer_id=customer_id)
            .values_list('book_id', flat=True)
        )

        if not bought:
            # Chưa có lịch sử → trả về top phổ biến
            popular = (
                PurchaseHistory.objects
                .values('book_id', 'book_title')
                .annotate(total_sold=Sum('quantity'))
                .order_by('-total_sold')[:limit]
            )
            return Response({'source': 'popular', 'recommendations': list(popular)})

        # Sách phổ biến mà khách chưa mua
        suggestions = (
            PurchaseHistory.objects
            .exclude(book_id__in=bought)
            .values('book_id', 'book_title')
            .annotate(total_sold=Sum('quantity'))
            .order_by('-total_sold')[:limit]
        )
        return Response({'source': 'collaborative', 'recommendations': list(suggestions)})


class CustomerHistoryView(APIView):
    """
    GET /api/recommendations/<customer_id>/history/
    Lịch sử mua hàng của khách.
    """

    def get(self, request, customer_id):
        history = PurchaseHistory.objects.filter(customer_id=customer_id).order_by('-purchased_at')
        return Response(PurchaseHistorySerializer(history, many=True).data)
