from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-gateway-service-key-change-in-prod')

DEBUG = True

ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.contenttypes',
    'django.contrib.staticfiles',
    'gateway_app',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.middleware.common.CommonMiddleware',
]

ROOT_URLCONF = 'gateway_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
            ],
        },
    },
]

WSGI_APPLICATION = 'gateway_project.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.environ.get('MYSQL_DB', 'tieuluan1'),
        'USER': os.environ.get('MYSQL_USER', 'root'),
        'PASSWORD': os.environ.get('MYSQL_PASSWORD', ''),
        'HOST': os.environ.get('MYSQL_HOST', 'host.docker.internal'),
        'PORT': os.environ.get('MYSQL_PORT', '3306'),
    },
    'mysql': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.environ.get('MYSQL_DB', 'tieuluan1'),
        'USER': os.environ.get('MYSQL_USER', 'root'),
        'PASSWORD': os.environ.get('MYSQL_PASSWORD', ''),
        'HOST': os.environ.get('MYSQL_HOST', 'host.docker.internal'),
        'PORT': os.environ.get('MYSQL_PORT', '3306'),
    },
    'postgres': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('POSTGRES_DB', 'tieuluan1'),
        'USER': os.environ.get('POSTGRES_USER', 'postgres'),
        'PASSWORD': os.environ.get('POSTGRES_PASSWORD', ''),
        'HOST': os.environ.get('POSTGRES_HOST', 'host.docker.internal'),
        'PORT': os.environ.get('POSTGRES_PORT', '5432'),
    }
}

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

JWT_SECRET = os.environ.get('JWT_SECRET', 'replace-me-with-a-jwt-secret-key')

CART_SERVICE_URL   = os.environ.get('CART_SERVICE_URL',   'http://cart-service:8003')
ORDER_SERVICE_URL  = os.environ.get('ORDER_SERVICE_URL',  'http://order-service:8004')
PAYMENT_SERVICE_URL = os.environ.get('PAYMENT_SERVICE_URL','http://payment-service:8005')
SHIPPING_SERVICE_URL = os.environ.get('SHIPPING_SERVICE_URL','http://shipping-service:8006')
PRODUCT_SERVICE_URL = os.environ.get('PRODUCT_SERVICE_URL','http://product-service:8002')
USER_SERVICE_URL   = os.environ.get('USER_SERVICE_URL',   'http://user-service:8001')
AI_SERVICE_URL     = os.environ.get('AI_SERVICE_URL',     'http://ai-service:8007')
