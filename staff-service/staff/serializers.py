from rest_framework import serializers
from .models import Staff, Department, Permission


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = '__all__'


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = '__all__'
        read_only_fields = ('id',)


class StaffSerializer(serializers.ModelSerializer):
    permissions = PermissionSerializer(many=True, read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)

    class Meta:
        model = Staff
        fields = (
            'id', 'name', 'email', 'phone', 'role',
            'department', 'department_name', 'is_active',
            'joined_at', 'permissions', 'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')


class StaffCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Staff
        fields = ('name', 'email', 'phone', 'role', 'department', 'joined_at')
