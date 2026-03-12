import requests
from django.conf import settings


def fetch_book_info(book_id: int) -> dict | None:
    """Gọi Book Service để lấy thông tin sách trước khi thêm vào giỏ."""
    try:
        url = f"{settings.BOOK_SERVICE_URL}/api/books/{book_id}/"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            return response.json()
    except requests.RequestException:
        pass
    return None
