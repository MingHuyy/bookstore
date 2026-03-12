from django.db import models


class Manager(models.Model):
    """
    Quản lý hệ thống. Mỗi Manager được liên kết với một Staff (qua staff_id
    từ Staff Service) và có một tập scope quyền quản trị riêng.
    """

    class Level(models.TextChoices):
        TEAM_LEAD    = 'TEAM_LEAD',    'Trưởng nhóm'
        DEPT_MANAGER = 'DEPT_MANAGER', 'Quản lý phòng ban'
        DIRECTOR     = 'DIRECTOR',     'Giám đốc'
        SUPER_ADMIN  = 'SUPER_ADMIN',  'Quản trị viên tối cao'

    staff_id = models.PositiveIntegerField(unique=True, db_index=True)
    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    level = models.CharField(max_length=20, choices=Level.choices, default=Level.TEAM_LEAD)
    department = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)
    appointed_at = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'managers'
        ordering = ['level', 'name']

    def __str__(self):
        return f"{self.name} [{self.get_level_display()}]"


class ApprovalRequest(models.Model):
    """
    Yêu cầu phê duyệt — dùng cho các hành động cần cấp quản lý xác nhận:
    huỷ đơn hàng lớn, thay đổi giá hàng loạt, hoàn tiền, v.v.
    """

    class RequestType(models.TextChoices):
        CANCEL_ORDER   = 'CANCEL_ORDER',   'Huỷ đơn hàng'
        BULK_PRICE     = 'BULK_PRICE',     'Thay đổi giá hàng loạt'
        REFUND         = 'REFUND',         'Hoàn tiền'
        STAFF_ROLE     = 'STAFF_ROLE',     'Thay đổi vai trò nhân viên'
        DISCOUNT       = 'DISCOUNT',       'Áp dụng khuyến mãi'
        OTHER          = 'OTHER',          'Khác'

    class Status(models.TextChoices):
        PENDING  = 'PENDING',  'Chờ phê duyệt'
        APPROVED = 'APPROVED', 'Đã phê duyệt'
        REJECTED = 'REJECTED', 'Đã từ chối'

    request_type = models.CharField(max_length=20, choices=RequestType.choices)
    requested_by = models.PositiveIntegerField(help_text='staff_id của người yêu cầu')
    assigned_to = models.ForeignKey(
        Manager, null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='assigned_requests',
    )
    resource_id = models.PositiveIntegerField(
        null=True, blank=True,
        help_text='ID của đối tượng cần phê duyệt (order_id, book_id, ...)',
    )
    description = models.TextField()
    payload = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    reviewed_by = models.ForeignKey(
        Manager, null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='reviewed_requests',
    )
    review_note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'approval_requests'
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.get_request_type_display()}] {self.get_status_display()}"


class ActivityLog(models.Model):
    """Ghi lại mọi hành động của manager để audit."""

    manager = models.ForeignKey(Manager, on_delete=models.CASCADE, related_name='activity_logs')
    action = models.CharField(max_length=200)
    target_service = models.CharField(max_length=50, blank=True)
    target_id = models.PositiveIntegerField(null=True, blank=True)
    detail = models.JSONField(default=dict, blank=True)
    performed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'manager_activity_logs'
        ordering = ['-performed_at']

    def __str__(self):
        return f"{self.manager.name} — {self.action} @ {self.performed_at:%Y-%m-%d %H:%M}"
