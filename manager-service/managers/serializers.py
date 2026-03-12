from rest_framework import serializers
from .models import Manager, ApprovalRequest, ActivityLog


class ManagerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Manager
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


class ManagerCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Manager
        fields = ('staff_id', 'name', 'email', 'level', 'department', 'appointed_at')

    def validate_staff_id(self, value):
        if Manager.objects.filter(staff_id=value).exists():
            raise serializers.ValidationError("Nhân viên này đã là Manager.")
        return value


class ApprovalRequestSerializer(serializers.ModelSerializer):
    request_type_display = serializers.CharField(source='get_request_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    assigned_to_name = serializers.CharField(source='assigned_to.name', read_only=True)
    reviewed_by_name = serializers.CharField(source='reviewed_by.name', read_only=True)

    class Meta:
        model = ApprovalRequest
        fields = '__all__'
        read_only_fields = ('id', 'status', 'reviewed_by', 'review_note', 'created_at', 'reviewed_at')


class CreateApprovalRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApprovalRequest
        fields = ('request_type', 'requested_by', 'assigned_to', 'resource_id', 'description', 'payload')


class ReviewApprovalSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=[('APPROVED', 'Approved'), ('REJECTED', 'Rejected')])
    review_note = serializers.CharField(required=False, allow_blank=True, default='')
    reviewed_by = serializers.IntegerField(help_text='manager_id của người phê duyệt')


class ActivityLogSerializer(serializers.ModelSerializer):
    manager_name = serializers.CharField(source='manager.name', read_only=True)

    class Meta:
        model = ActivityLog
        fields = ('id', 'manager', 'manager_name', 'action', 'target_service', 'target_id', 'detail', 'performed_at')
        read_only_fields = ('id', 'performed_at')
