from django.contrib import admin
from .models import Department, MedicalDevice, DeviceMaintenance

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']

@admin.register(MedicalDevice)
class MedicalDeviceAdmin(admin.ModelAdmin):
    list_display = ['device_id', 'name', 'department', 'status', 'power_consumption', 'last_maintenance_date']
    list_filter = ['department', 'status']
    search_fields = ['device_id', 'name', 'serial_number']

@admin.register(DeviceMaintenance)
class DeviceMaintenanceAdmin(admin.ModelAdmin):
    list_display = ['device', 'maintenance_date', 'maintenance_type', 'technician_name']
    list_filter = ['maintenance_date', 'maintenance_type']