"""
Inter-service calls thực hiện bởi Manager Service khi một ApprovalRequest
được APPROVED.
"""

import logging
import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def _patch(url: str, payload: dict) -> bool:
    try:
        resp = requests.patch(url, json=payload, timeout=8)
        return resp.status_code in (200, 204)
    except requests.RequestException as e:
        logger.error("Inter-service PATCH failed (%s): %s", url, e)
        return False


def _post(url: str, payload: dict) -> bool:
    try:
        resp = requests.post(url, json=payload, timeout=8)
        return resp.status_code in (200, 201)
    except requests.RequestException as e:
        logger.error("Inter-service POST failed (%s): %s", url, e)
        return False


def execute_approval(request_type: str, resource_id: int | None, payload: dict) -> dict:
    """
    Thực thi hành động tương ứng với loại yêu cầu được phê duyệt.
    Trả về {'success': bool, 'message': str}.
    """

    if request_type == 'CANCEL_ORDER':
        url = f"{settings.ORDER_SERVICE_URL}/api/orders/{resource_id}/status/"
        ok = _patch(url, {'status': 'CANCELLED'})
        return {'success': ok, 'message': 'Đã huỷ đơn hàng.' if ok else 'Không thể huỷ đơn hàng.'}

    if request_type == 'REFUND':
        url = f"{settings.PAYMENT_SERVICE_URL}/api/payments/order/{resource_id}/"
        try:
            resp = requests.get(url, timeout=5)
            if resp.status_code == 200:
                payment_id = resp.json()['id']
                ok = _patch(f"{settings.PAYMENT_SERVICE_URL}/api/payments/{payment_id}/confirm/",
                            {'status': 'REFUNDED'})
                return {'success': ok, 'message': 'Đã hoàn tiền.' if ok else 'Không thể hoàn tiền.'}
        except requests.RequestException:
            pass
        return {'success': False, 'message': 'Không thể kết nối Payment Service.'}

    if request_type == 'BULK_PRICE':
        # payload = {'books': [{'book_id': 1, 'price': '99000'}, ...]}
        results = []
        for item in payload.get('books', []):
            url = f"{settings.BOOK_SERVICE_URL}/api/books/{item['book_id']}/price/"
            ok = _patch(url, {'price': item['price']})
            results.append({'book_id': item['book_id'], 'success': ok})
        all_ok = all(r['success'] for r in results)
        return {'success': all_ok, 'message': 'Cập nhật giá hoàn tất.', 'details': results}

    if request_type == 'STAFF_ROLE':
        # payload = {'role': 'MANAGER'}
        url = f"{settings.STAFF_SERVICE_URL}/api/staff/{resource_id}/"
        ok = _patch(url, {'role': payload.get('role', 'STAFF')})
        return {'success': ok, 'message': 'Đã cập nhật vai trò nhân viên.' if ok else 'Không thể cập nhật vai trò.'}

    # OTHER hoặc DISCOUNT — chỉ ghi nhận, không tự động gọi service
    return {'success': True, 'message': 'Phê duyệt đã được ghi nhận.'}
