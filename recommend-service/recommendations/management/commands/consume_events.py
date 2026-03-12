"""
python manage.py consume_events

Lắng nghe event `order.created` từ RabbitMQ.
Mỗi khi có đơn hàng mới → lưu vào bảng purchase_history.
"""

import json
import logging
import pika
from django.core.management.base import BaseCommand
from django.conf import settings

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Nhận event order.created từ RabbitMQ và lưu lịch sử mua hàng.'

    def handle(self, *args, **options):
        self.stdout.write('Đang kết nối RabbitMQ...')

        params = pika.URLParameters(settings.RABBITMQ_URL)
        connection = pika.BlockingConnection(params)
        channel = connection.channel()

        channel.exchange_declare(exchange='bookstore.events', exchange_type='topic', durable=True)
        channel.queue_declare(queue='recommend.orders', durable=True)
        channel.queue_bind(
            exchange='bookstore.events',
            queue='recommend.orders',
            routing_key='order.created',
        )

        channel.basic_qos(prefetch_count=1)
        channel.basic_consume(queue='recommend.orders', on_message_callback=self._on_message)

        self.stdout.write('Đang chờ event order.created...')
        channel.start_consuming()

    def _on_message(self, channel, method, properties, body):
        from recommendations.models import PurchaseHistory

        try:
            payload = json.loads(body)
            customer_id = payload['customer_id']
            order_id    = payload['order_id']

            for item in payload.get('items', []):
                PurchaseHistory.objects.create(
                    customer_id=customer_id,
                    book_id=item['book_id'],
                    book_title=item.get('book_title', ''),
                    order_id=order_id,
                    quantity=item.get('quantity', 1),
                )

            channel.basic_ack(delivery_tag=method.delivery_tag)
            self.stdout.write(f"Đã lưu {len(payload.get('items', []))} sách từ đơn #{order_id}")

        except Exception as exc:
            logger.error("Lỗi xử lý message: %s", exc)
            channel.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
