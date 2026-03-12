import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'api-gateway-secret-key-dev')

DEBUG = os.environ.get('DEBUG', 'True') == 'True'

ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.contenttypes',
    'django.contrib.auth',
    'rest_framework',
    'proxy',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.middleware.common.CommonMiddleware',
]

ROOT_URLCONF = 'gateway.urls'

WSGI_APPLICATION = 'gateway.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'gateway.db',
    }
}

REST_FRAMEWORK = {
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
}

# Service URLs
SERVICE_URLS = {
    'customers':    os.environ.get('CUSTOMER_SERVICE_URL', 'http://localhost:8001'),
    'books':        os.environ.get('BOOK_SERVICE_URL', 'http://localhost:8002'),
    'carts':        os.environ.get('CART_SERVICE_URL', 'http://localhost:8003'),
    'orders':       os.environ.get('ORDER_SERVICE_URL', 'http://localhost:8004'),
    'categories':   os.environ.get('CATALOG_SERVICE_URL', 'http://localhost:8005'),
    'payments':     os.environ.get('PAYMENT_SERVICE_URL', 'http://localhost:8006'),
    'shipments':    os.environ.get('SHIP_SERVICE_URL', 'http://localhost:8007'),
    'reviews':      os.environ.get('COMMENT_SERVICE_URL', 'http://localhost:8008'),
    'staff':        os.environ.get('STAFF_SERVICE_URL', 'http://localhost:8009'),
    'recommendations': os.environ.get('RECOMMEND_SERVICE_URL', 'http://localhost:8010'),
    'managers':        os.environ.get('MANAGER_SERVICE_URL',  'http://localhost:8011'),
}

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Ho_Chi_Minh'
USE_TZ = True
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
