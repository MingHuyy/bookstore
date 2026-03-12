import json
import logging
import requests
import pika
from django.conf import settings

logger = logging.getLogger(__name__)


def fetch_cart(customer_id: int) -> dict | None:
    try:
        url = f"{settings.CART_SERVICE_URL}/api/carts/{customer_id}/"
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200:
            return resp.json()
    except requests.RequestException as e:
        logger.error("Cart service error: %s", e)
    return None


def clear_cart(customer_id: int) -> bool:
    try:
        url = f"{settings.CART_SERVICE_URL}/api/carts/{customer_id}/clear/"
        resp = requests.delete(url, timeout=5)
        return resp.status_code in (200, 204)
    except requests.RequestException:
        return False


def reduce_book_stock(book_id: int, quantity: int) -> bool:
    try:
        url = f"{settings.BOOK_SERVICE_URL}/api/books/{book_id}/stock/"
        resp = requests.patch(url, json={'stock_delta': -quantity}, timeout=5)
        return resp.status_code == 200
    except requests.RequestException:
        return False


def publish_order_event(event_type: str, payload: dict):
    """Publish a domain event to RabbitMQ for downstream services."""
    try:
        params = pika.URLParameters(settings.RABBITMQ_URL)
        connection = pika.BlockingConnection(params)
        channel = connection.channel()
        channel.exchange_declare(exchange='bookstore.events', exchange_type='topic', durable=True)
        channel.basic_publish(
            exchange='bookstore.events',
            routing_key=f"order.{event_type}",
            body=json.dumps(payload),
            properties=pika.BasicProperties(content_type='application/json', delivery_mode=2),
        )
        connection.close()
        logger.info("Published event: order.%s", event_type)
    except Exception as e:
        logger.error("RabbitMQ publish failed: %s", e)
