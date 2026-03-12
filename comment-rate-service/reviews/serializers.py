from rest_framework import serializers
from .models import Review


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = '__all__'
        read_only_fields = ('id', 'is_verified_purchase', 'created_at', 'updated_at')


class CreateReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ('customer_id', 'book_id', 'rating', 'title', 'comment')

    def validate(self, attrs):
        if Review.objects.filter(
            customer_id=attrs['customer_id'],
            book_id=attrs['book_id'],
        ).exists():
            raise serializers.ValidationError("Bạn đã đánh giá sách này rồi.")
        return attrs


class BookRatingSummarySerializer(serializers.Serializer):
    book_id = serializers.IntegerField()
    total_reviews = serializers.IntegerField()
    average_rating = serializers.FloatField()
    rating_distribution = serializers.DictField()
