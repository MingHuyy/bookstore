from django.urls import path
from .views import (
    ManagerListCreateView, ManagerDetailView, ManagerDeactivateView,
    ApprovalRequestListCreateView, ApprovalRequestDetailView, ReviewApprovalView,
    ManagerActivityLogView, ManagerDashboardView,
)

urlpatterns = [
    # Dashboard
    path('dashboard/', ManagerDashboardView.as_view(), name='manager-dashboard'),

    # Manager CRUD
    path('', ManagerListCreateView.as_view(), name='manager-list-create'),
    path('<int:pk>/', ManagerDetailView.as_view(), name='manager-detail'),
    path('<int:pk>/deactivate/', ManagerDeactivateView.as_view(), name='manager-deactivate'),
    path('<int:manager_id>/activity/', ManagerActivityLogView.as_view(), name='manager-activity'),

    # Approval Requests
    path('approvals/', ApprovalRequestListCreateView.as_view(), name='approval-list-create'),
    path('approvals/<int:pk>/', ApprovalRequestDetailView.as_view(), name='approval-detail'),
    path('approvals/<int:pk>/review/', ReviewApprovalView.as_view(), name='approval-review'),
]
