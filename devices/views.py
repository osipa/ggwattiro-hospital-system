from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
import io
from datetime import datetime
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from .models import Department, MedicalDevice, DeviceMaintenance
from .forms import LoginForm, MedicalDeviceForm, DepartmentForm, MaintenanceForm
from datetime import datetime, timedelta
from django.utils import timezone

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            
            # Custom authentication for workshop account
            if username == 'ggwattiroworkshop' and password == 'ggwattiroworkshop':
                from django.contrib.auth.models import User
                user, created = User.objects.get_or_create(
                    username='ggwattiroworkshop',
                    defaults={'password': 'ggwattiroworkshop'}
                )
                if created:
                    user.set_password('ggwattiroworkshop')
                    user.save()
                
                login(request, user)
                messages.success(request, 'Welcome to Ggwattiro Hospital Medical Device Management System!')
                return redirect('dashboard')
            else:
                messages.error(request, 'Invalid username or password')
    else:
        form = LoginForm()
    
    return render(request, 'devices/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('login')

@login_required
def dashboard(request):
    total_devices = MedicalDevice.objects.count()
    departments = Department.objects.annotate(device_count=Count('devices'))
    
    status_counts = {
        'operational': MedicalDevice.objects.filter(status='operational').count(),
        'maintenance': MedicalDevice.objects.filter(status='maintenance').count(),
        'repair': MedicalDevice.objects.filter(status='repair').count(),
        'out_of_service': MedicalDevice.objects.filter(status='out_of_service').count(),
    }
    
    recent_devices = MedicalDevice.objects.order_by('-created_at')[:10]
    
    thirty_days_later = timezone.now().date() + timedelta(days=30)
    upcoming_maintenance = MedicalDevice.objects.filter(
        next_maintenance_date__lte=thirty_days_later,
        next_maintenance_date__isnull=False,
        status='operational'
    ).order_by('next_maintenance_date')[:10]
    
    context = {
        'total_devices': total_devices,
        'departments': departments,
        'status_counts': status_counts,
        'recent_devices': recent_devices,
        'upcoming_maintenance': upcoming_maintenance,
    }
    return render(request, 'devices/dashboard.html', context)

@login_required
def device_list(request):
    devices = MedicalDevice.objects.select_related('department').all()
    departments = Department.objects.all()
    
    department_filter = request.GET.get('department')
    if department_filter:
        devices = devices.filter(department_id=department_filter)
    
    status_filter = request.GET.get('status')
    if status_filter:
        devices = devices.filter(status=status_filter)
    
    search_query = request.GET.get('search')
    if search_query:
        devices = devices.filter(
            Q(name__icontains=search_query) |
            Q(device_id__icontains=search_query) |
            Q(serial_number__icontains=search_query)
        )
    
    context = {
        'devices': devices,
        'departments': departments,
        'current_department': department_filter,
        'current_status': status_filter,
        'search_query': search_query,
    }
    return render(request, 'devices/device_list.html', context)

@login_required
def device_detail(request, device_id):
    device = get_object_or_404(MedicalDevice, device_id=device_id)
    maintenance_records = device.maintenance_records.all().order_by('-maintenance_date')
    
    # Calculate total cost
    total_cost = sum(record.cost for record in maintenance_records if record.cost)
    
    context = {
        'device': device,
        'maintenance_records': maintenance_records,
        'total_cost': total_cost,
    }
    return render(request, 'devices/device_detail.html', context)

@login_required
def device_create(request):
    if request.method == 'POST':
        form = MedicalDeviceForm(request.POST)
        if form.is_valid():
            device = form.save(commit=False)
            device.created_by = request.user
            device.save()
            messages.success(request, f'Device "{device.name}" has been added successfully!')
            return redirect('device_detail', device_id=device.device_id)
    else:
        form = MedicalDeviceForm()
    
    return render(request, 'devices/device_form.html', {'form': form, 'title': 'Add New Device'})

@login_required
def device_edit(request, device_id):
    device = get_object_or_404(MedicalDevice, device_id=device_id)
    
    if request.method == 'POST':
        form = MedicalDeviceForm(request.POST, instance=device)
        if form.is_valid():
            form.save()
            messages.success(request, f'Device "{device.name}" has been updated successfully!')
            return redirect('device_detail', device_id=device.device_id)
    else:
        form = MedicalDeviceForm(instance=device)
    
    return render(request, 'devices/device_form.html', {'form': form, 'title': 'Edit Device', 'device': device})

@login_required
def device_delete(request, device_id):
    device = get_object_or_404(MedicalDevice, device_id=device_id)
    
    if request.method == 'POST':
        device_name = device.name
        device.delete()
        messages.success(request, f'Device "{device_name}" has been deleted successfully!')
        return redirect('device_list')
    
    return render(request, 'devices/device_confirm_delete.html', {'device': device})

@login_required
def maintenance_add(request, device_id):
    device = get_object_or_404(MedicalDevice, device_id=device_id)
    
    if request.method == 'POST':
        form = MaintenanceForm(request.POST)
        if form.is_valid():
            maintenance = form.save(commit=False)
            maintenance.device = device
            maintenance.save()
            
            device.last_maintenance_date = maintenance.maintenance_date
            if maintenance.next_maintenance_date:
                device.next_maintenance_date = maintenance.next_maintenance_date
            device.save()
            
            messages.success(request, f'Maintenance record added for "{device.name}"!')
            return redirect('device_detail', device_id=device.device_id)
    else:
        form = MaintenanceForm()
    
    return render(request, 'devices/maintenance_form.html', {'form': form, 'device': device})

@login_required
def device_report_pdf(request, device_id):
    device = get_object_or_404(MedicalDevice, device_id=device_id)
    maintenance_records = device.maintenance_records.all().order_by('-maintenance_date')
    
    # Create HTML content for PDF
    template_path = 'devices/device_report_pdf.html'
    context = {
        'device': device,
        'maintenance_records': maintenance_records,
        'generated_date': datetime.now(),
        'total_maintenance_cost': sum(r.cost for r in maintenance_records if r.cost),
        'total_maintenance_count': maintenance_records.count(),
    }
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="device_{device.device_id}_{device.name}_report.pdf"'
    
    # Render template to HTML
    template = get_template(template_path)
    html = template.render(context)
    
    # Convert HTML to PDF
    pisa_status = pisa.CreatePDF(io.BytesIO(html.encode('UTF-8')), dest=response)
    
    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response
    from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse

@csrf_exempt
def setup_database(request):
    secret = request.GET.get('secret')
    if secret != 'ggwattiro2024':
        return JsonResponse({'error': 'Invalid secret'}, status=403)
    
    from django.contrib.auth.models import User
    from devices.models import Department
    
    results = []
    
    # Create workshop user
    user, created = User.objects.get_or_create(username='ggwattiroworkshop')
    if created:
        user.set_password('ggwattiroworkshop')
        user.save()
        results.append(f"User created: {created}")
    
    # Add departments
    departments = ['OPD', 'Radiology', 'Neonate', 'Dental Department', 'Emergency and Trauma', 'Lab', 'PR1', 'PR2', 'PR3', 'PR4', 'Workshop', 'Lower Wing', 'Hospital Plant', 'Theatre']
    for dept in departments:
        obj, created = Department.objects.get_or_create(name=dept)
        results.append(f"Department {dept}: {'created' if created else 'exists'}")
    
    return JsonResponse({'status': 'success', 'results': results})
    from django.core.management import call_command
from io import StringIO

def run_migrations(request):
    secret = request.GET.get('secret')
    if secret != 'ggwattiro2024':
        return JsonResponse({'error': 'Invalid secret'}, status=403)
    
    out = StringIO()
    err = StringIO()
    
    try:
        call_command('migrate', stdout=out, stderr=err)
        return JsonResponse({
            'status': 'success',
            'output': out.getvalue(),
            'errors': err.getvalue()
        })
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'error': str(e)
        }, status=500)