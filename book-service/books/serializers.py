from rest_framework import serializers
from .models import Book


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


class BookListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ('id', 'title', 'author', 'isbn', 'price', 'stock', 'category_id', 'cover_image', 'is_active')


class BookPriceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ('id', 'price')


class BookStockSerializer(serializers.ModelSerializer):
    stock_delta = serializers.IntegerField(write_only=True, required=False, default=0)

    class Meta:
        model = Book
        fields = ('id', 'stock', 'stock_delta')
        read_only_fields = ('id',)

    def update(self, instance, validated_data):
        delta = validated_data.pop('stock_delta', 0)
        instance.stock = max(0, instance.stock + delta)
        instance.save()
        return instance
