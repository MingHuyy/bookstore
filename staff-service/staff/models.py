from django.db import models


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = 'departments'

    def __str__(self):
        return self.name


class Staff(models.Model):
    class Role(models.TextChoices):
        STAFF   = 'STAFF',   'Nhân viên'
        SENIOR  = 'SENIOR',  'Nhân viên cấp cao'
        MANAGER = 'MANAGER', 'Quản lý'
        ADMIN   = 'ADMIN',   'Quản trị viên'

    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.STAFF)
    department = models.ForeignKey(
        Department, null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='members',
    )
    is_active = models.BooleanField(default=True)
    joined_at = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'staff'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} [{self.role}]"


class Permission(models.Model):
    """Fine-grained permissions assigned to staff members."""

    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='permissions')
    resource = models.CharField(max_length=100)  # e.g. 'books', 'orders'
    can_read   = models.BooleanField(default=True)
    can_create = models.BooleanField(default=False)
    can_update = models.BooleanField(default=False)
    can_delete = models.BooleanField(default=False)

    class Meta:
        db_table = 'staff_permissions'
        unique_together = ('staff', 'resource')

    def __str__(self):
        return f"{self.staff.name} → {self.resource}"
