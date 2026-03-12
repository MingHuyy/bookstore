import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'order-service-secret-key')
DEBUG = os.environ.get('DEBUG', 'True') == 'True'
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.contenttypes',
    'django.contrib.auth',
    'rest_framework',
    'orders',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.middleware.common.CommonMiddleware',
]

ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.environ.get('DB_NAME', 'order_db'),
        'USER': os.environ.get('DB_USER', 'bookstore'),
        'PASSWORD': os.environ.get('DB_PASSWORD', 'bookstore123'),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '3306'),
        'OPTIONS': {'charset': 'utf8mb4'},
    }
}

REST_FRAMEWORK = {
    'DEFAULT_RENDERER_CLASSES': ['rest_framework.renderers.JSONRenderer'],
    'DEFAULT_PARSER_CLASSES': ['rest_framework.parsers.JSONParser'],
}

CART_SERVICE_URL    = os.environ.get('CART_SERVICE_URL',    'http://localhost:8003')
PAYMENT_SERVICE_URL = os.environ.get('PAYMENT_SERVICE_URL', 'http://localhost:8006')
SHIP_SERVICE_URL    = os.environ.get('SHIP_SERVICE_URL',    'http://localhost:8007')
BOOK_SERVICE_URL    = os.environ.get('BOOK_SERVICE_URL',    'http://localhost:8002')
RABBITMQ_URL        = os.environ.get('RABBITMQ_URL',        'amqp://admin:admin123@localhost:5672/')

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Ho_Chi_Minh'
USE_TZ = True
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
