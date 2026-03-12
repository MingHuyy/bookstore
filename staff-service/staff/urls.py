from django.urls import path
from .views import StaffListCreateView, StaffDetailView, DepartmentListCreateView, StaffPermissionView

urlpatterns = [
    path('', StaffListCreateView.as_view(), name='staff-list-create'),
    path('<int:pk>/', StaffDetailView.as_view(), name='staff-detail'),
    path('departments/', DepartmentListCreateView.as_view(), name='department-list-create'),
    path('<int:staff_id>/permissions/', StaffPermissionView.as_view(), name='staff-permissions'),
]
