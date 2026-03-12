from rest_framework import serializers
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = ('id', 'status', 'paid_at', 'created_at', 'updated_at')


class CreatePaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ('order_id', 'customer_id', 'amount', 'method')


class PaymentStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ('id', 'status', 'transaction_ref', 'paid_at', 'updated_at')
        read_only_fields = ('id', 'updated_at')
