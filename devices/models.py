from django.db import models
from django.contrib.auth.models import User

class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']

class MedicalDevice(models.Model):
    STATUS_CHOICES = [
        ('operational', 'Operational'),
        ('maintenance', 'Under Maintenance'),
        ('repair', 'Needs Repair'),
        ('out_of_service', 'Out of Service'),
    ]
    
    # Device Information
    device_id = models.CharField(max_length=50, unique=True, verbose_name="Device ID", blank=True, null=True)
    name = models.CharField(max_length=200, verbose_name="Device Name")
    model = models.CharField(max_length=100, blank=True, null=True)
    manufacturer = models.CharField(max_length=100, blank=True, null=True)
    serial_number = models.CharField(max_length=100, unique=True, blank=True, null=True)
    
    # Power Rating Information
    voltage = models.DecimalField(max_digits=10, decimal_places=2, help_text="Voltage in Volts (V)", blank=True, null=True)
    current = models.DecimalField(max_digits=10, decimal_places=2, help_text="Current in Amperes (A)", blank=True, null=True)
    power_wattage = models.DecimalField(max_digits=12, decimal_places=2, help_text="Power in Watts (W)", blank=True, null=True)
    power_kva = models.DecimalField(max_digits=12, decimal_places=2, help_text="Power in kVA", blank=True, null=True)
    frequency = models.DecimalField(max_digits=10, decimal_places=2, help_text="Frequency in Hz", blank=True, null=True)
    power_consumption = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., 500W, 2kVA")
    
    # Department Information
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='devices')
    
    # Status Information
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='operational')
    purchase_date = models.DateField(blank=True, null=True)
    last_maintenance_date = models.DateField(blank=True, null=True)
    next_maintenance_date = models.DateField(blank=True, null=True)
    
    # Additional Information
    description = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    def save(self, *args, **kwargs):
        # Auto-generate device_id if not provided
        if not self.device_id:
            # Get the last device with GH prefix
            last_device = MedicalDevice.objects.filter(device_id__startswith='GH').order_by('device_id').last()
            if last_device and last_device.device_id:
                # Extract the number part (e.g., 'GH005' -> 5)
                last_number = int(last_device.device_id[2:])
                new_number = last_number + 1
            else:
                new_number = 1
            
            # Format with leading zeros (GH001, GH002, etc.)
            self.device_id = f"GH{new_number:03d}"
        
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.name} - {self.device_id}"
    
    class Meta:
        ordering = ['department', 'name']

class DeviceMaintenance(models.Model):
    device = models.ForeignKey(MedicalDevice, on_delete=models.CASCADE, related_name='maintenance_records')
    maintenance_date = models.DateField()
    maintenance_type = models.CharField(max_length=100)
    technician_name = models.CharField(max_length=100)
    cost = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    next_maintenance_date = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.device.name} - {self.maintenance_date}"
    
    class Meta:
        ordering = ['-maintenance_date']