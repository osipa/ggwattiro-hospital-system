from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import MedicalDevice, Department, DeviceMaintenance

class LoginForm(forms.Form):
    username = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password'
        })
    )

class MedicalDeviceForm(forms.ModelForm):
    class Meta:
        model = MedicalDevice
        fields = ['name', 'model', 'manufacturer', 'serial_number', 'voltage', 'current', 
                  'power_wattage', 'power_kva', 'frequency', 'power_consumption', 'department', 
                  'status', 'purchase_date', 'last_maintenance_date', 'next_maintenance_date', 
                  'description', 'notes']
        exclude = ['created_by', 'created_at', 'updated_at', 'device_id']  # device_id is now auto-generated
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'model': forms.TextInput(attrs={'class': 'form-control'}),
            'manufacturer': forms.TextInput(attrs={'class': 'form-control'}),
            'serial_number': forms.TextInput(attrs={'class': 'form-control'}),
            'voltage': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'current': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'power_wattage': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'power_kva': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'frequency': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'power_consumption': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 500W, 2kVA'}),
            'department': forms.Select(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'purchase_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'last_maintenance_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'next_maintenance_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class MaintenanceForm(forms.ModelForm):
    class Meta:
        model = DeviceMaintenance
        fields = ['maintenance_date', 'maintenance_type', 'technician_name', 'cost', 'notes', 'next_maintenance_date']
        widgets = {
            'maintenance_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'maintenance_type': forms.TextInput(attrs={'class': 'form-control'}),
            'technician_name': forms.TextInput(attrs={'class': 'form-control'}),
            'cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'next_maintenance_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }