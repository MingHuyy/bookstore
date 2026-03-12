from django.urls import path, re_path
from proxy.views import GatewayProxyView

urlpatterns = [
    re_path(r'^api/(?P<service>[^/]+)/(?P<path>.*)$', GatewayProxyView.as_view(), name='gateway-proxy'),
]
