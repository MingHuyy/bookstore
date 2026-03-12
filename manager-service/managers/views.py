from django.utils import timezone
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateAPIView
from rest_framework.response import Response

from .models import Manager, ApprovalRequest, ActivityLog
from .serializers import (
    ManagerSerializer, ManagerCreateSerializer,
    ApprovalRequestSerializer, CreateApprovalRequestSerializer,
    ReviewApprovalSerializer, ActivityLogSerializer,
)
from .services import execute_approval


# ─── Manager CRUD ─────────────────────────────────────────────────────────────

class ManagerListCreateView(ListCreateAPIView):
    """
    GET  /api/managers/          — Danh sách quản lý.
    POST /api/managers/          — Bổ nhiệm quản lý mới.
    """
    queryset = Manager.objects.filter(is_active=True)

    def get_serializer_class(self):
        return ManagerCreateSerializer if self.request.method == 'POST' else ManagerSerializer


class ManagerDetailView(RetrieveUpdateAPIView):
    """
    GET   /api/managers/<id>/ — Xem thông tin quản lý.
    PATCH /api/managers/<id>/ — Cập nhật thông tin.
    """
    queryset = Manager.objects.all()
    serializer_class = ManagerSerializer


class ManagerDeactivateView(APIView):
    """DELETE /api/managers/<id>/ — Huỷ quyền quản lý (soft-delete)."""

    def delete(self, request, pk):
        manager = get_object_or_404(Manager, pk=pk)
        manager.is_active = False
        manager.save()
        ActivityLog.objects.create(
            manager=manager,
            action='DEACTIVATED',
            detail={'deactivated_by': request.data.get('requested_by')},
        )
        return Response({'detail': f"Quản lý '{manager.name}' đã bị huỷ quyền."})


# ─── Approval Requests ────────────────────────────────────────────────────────

class ApprovalRequestListCreateView(ListCreateAPIView):
    """
    GET  /api/managers/approvals/          — Danh sách tất cả yêu cầu phê duyệt.
    POST /api/managers/approvals/          — Tạo yêu cầu phê duyệt mới.
    """

    def get_queryset(self):
        qs = ApprovalRequest.objects.select_related('assigned_to', 'reviewed_by')
        req_status = self.request.query_params.get('status')
        if req_status:
            qs = qs.filter(status=req_status)
        manager_id = self.request.query_params.get('manager_id')
        if manager_id:
            qs = qs.filter(assigned_to_id=manager_id)
        return qs

    def get_serializer_class(self):
        return CreateApprovalRequestSerializer if self.request.method == 'POST' else ApprovalRequestSerializer


class ApprovalRequestDetailView(APIView):
    """GET /api/managers/approvals/<id>/ — Chi tiết yêu cầu phê duyệt."""

    def get(self, request, pk):
        approval = get_object_or_404(ApprovalRequest, pk=pk)
        return Response(ApprovalRequestSerializer(approval).data)


class ReviewApprovalView(APIView):
    """
    POST /api/managers/approvals/<id>/review/
    Quản lý phê duyệt hoặc từ chối một yêu cầu.
    Nếu APPROVED, tự động kích hoạt hành động liên service tương ứng.
    """

    def post(self, request, pk):
        approval = get_object_or_404(ApprovalRequest, pk=pk)

        if approval.status != ApprovalRequest.Status.PENDING:
            return Response(
                {'error': 'Yêu cầu này đã được xử lý rồi.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = ReviewApprovalSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        reviewer = get_object_or_404(Manager, pk=data['reviewed_by'])

        approval.status = data['status']
        approval.review_note = data.get('review_note', '')
        approval.reviewed_by = reviewer
        approval.reviewed_at = timezone.now()
        approval.save()

        execution_result = {}
        if data['status'] == ApprovalRequest.Status.APPROVED:
            execution_result = execute_approval(
                request_type=approval.request_type,
                resource_id=approval.resource_id,
                payload=approval.payload,
            )

        ActivityLog.objects.create(
            manager=reviewer,
            action=f"REVIEWED_{data['status']}",
            target_service='approval',
            target_id=approval.pk,
            detail={'note': approval.review_note, 'execution': execution_result},
        )

        return Response({
            'approval': ApprovalRequestSerializer(approval).data,
            'execution': execution_result,
        })


# ─── Activity Log ─────────────────────────────────────────────────────────────

class ManagerActivityLogView(APIView):
    """GET /api/managers/<manager_id>/activity/ — Lịch sử hành động của quản lý."""

    def get(self, request, manager_id):
        manager = get_object_or_404(Manager, pk=manager_id)
        logs = ActivityLog.objects.filter(manager=manager).order_by('-performed_at')[:50]
        return Response(ActivityLogSerializer(logs, many=True).data)


# ─── Dashboard (inter-service summary) ───────────────────────────────────────

class ManagerDashboardView(APIView):
    """
    GET /api/managers/dashboard/
    Tổng hợp số liệu từ các service: đơn hàng đang chờ, yêu cầu phê duyệt, v.v.
    """

    def get(self, request):
        pending_approvals = ApprovalRequest.objects.filter(status='PENDING').count()
        total_managers = Manager.objects.filter(is_active=True).count()

        return Response({
            'total_managers': total_managers,
            'pending_approvals': pending_approvals,
            'approval_breakdown': {
                t[0]: ApprovalRequest.objects.filter(request_type=t[0], status='PENDING').count()
                for t in ApprovalRequest.RequestType.choices
            },
        })
