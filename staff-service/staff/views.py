from rest_framework import status
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateAPIView
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Staff, Department, Permission
from .serializers import (
    StaffSerializer, StaffCreateSerializer,
    DepartmentSerializer, PermissionSerializer,
)


class StaffListCreateView(ListCreateAPIView):
    """
    GET  /api/staff/          — Danh sách nhân viên.
    POST /api/staff/          — Thêm nhân viên mới.
    """

    queryset = Staff.objects.filter(is_active=True).select_related('department').prefetch_related('permissions')

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return StaffSerializer
        return StaffCreateSerializer


class StaffDetailView(RetrieveUpdateAPIView):
    """
    GET   /api/staff/<id>/ — Thông tin nhân viên.
    PATCH /api/staff/<id>/ — Cập nhật thông tin.
    """

    queryset = Staff.objects.all().select_related('department').prefetch_related('permissions')
    serializer_class = StaffSerializer


class DepartmentListCreateView(ListCreateAPIView):
    """GET / POST /api/staff/departments/"""

    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer


class StaffPermissionView(APIView):
    """
    GET  /api/staff/<staff_id>/permissions/ — Quyền của nhân viên.
    POST /api/staff/<staff_id>/permissions/ — Thêm/cập nhật quyền.
    """

    def get(self, request, staff_id):
        staff = get_object_or_404(Staff, pk=staff_id)
        perms = Permission.objects.filter(staff=staff)
        return Response(PermissionSerializer(perms, many=True).data)

    def post(self, request, staff_id):
        staff = get_object_or_404(Staff, pk=staff_id)
        data = request.data.copy()
        data['staff'] = staff.pk

        existing = Permission.objects.filter(staff=staff, resource=data.get('resource')).first()
        serializer = PermissionSerializer(existing, data=data) if existing else PermissionSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
