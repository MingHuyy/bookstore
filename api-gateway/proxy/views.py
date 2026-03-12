import requests
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status


class GatewayProxyView(APIView):
    """
    Single entry point that routes incoming requests to the appropriate
    downstream microservice based on the first path segment.

    Route pattern: /api/<service>/<path>
    Example: /api/books/1/ → http://book-service:8002/api/books/1/
    """

    TIMEOUT = 10  # seconds

    def _get_service_url(self, service: str) -> str | None:
        return settings.SERVICE_URLS.get(service)

    def _forward(self, request, service: str, path: str):
        base_url = self._get_service_url(service)
        if not base_url:
            return Response(
                {'error': f"Service '{service}' not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        target_url = f"{base_url}/api/{service}/{path}"
        if request.META.get('QUERY_STRING'):
            target_url += f"?{request.META['QUERY_STRING']}"

        headers = {
            key: value
            for key, value in request.META.items()
            if key.startswith('HTTP_') and key != 'HTTP_HOST'
        }
        # Normalise header names: HTTP_CONTENT_TYPE -> Content-Type
        headers = {
            k[5:].replace('_', '-').title(): v
            for k, v in headers.items()
        }
        headers['Content-Type'] = request.content_type or 'application/json'

        try:
            response = requests.request(
                method=request.method,
                url=target_url,
                headers=headers,
                data=request.body,
                timeout=self.TIMEOUT,
            )
            return Response(
                data=response.json() if response.content else {},
                status=response.status_code,
            )
        except requests.exceptions.ConnectionError:
            return Response(
                {'error': f"Service '{service}' is unavailable."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except requests.exceptions.Timeout:
            return Response(
                {'error': f"Service '{service}' timed out."},
                status=status.HTTP_504_GATEWAY_TIMEOUT,
            )

    def get(self, request, service, path=''):
        return self._forward(request, service, path)

    def post(self, request, service, path=''):
        return self._forward(request, service, path)

    def put(self, request, service, path=''):
        return self._forward(request, service, path)

    def patch(self, request, service, path=''):
        return self._forward(request, service, path)

    def delete(self, request, service, path=''):
        return self._forward(request, service, path)
