
from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('devices/', views.device_list, name='device_list'),
    path('device/create/', views.device_create, name='device_create'),  # This MUST be before the detail URL
    path('device/<str:device_id>/', views.device_detail, name='device_detail'),
    path('device/<str:device_id>/edit/', views.device_edit, name='device_edit'),
    path('device/<str:device_id>/delete/', views.device_delete, name='device_delete'),
    path('device/<str:device_id>/maintenance/add/', views.maintenance_add, name='maintenance_add'),
]
urlpatterns = [
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('devices/', views.device_list, name='device_list'),
    path('device/create/', views.device_create, name='device_create'),
    path('device/<str:device_id>/', views.device_detail, name='device_detail'),
    path('device/<str:device_id>/edit/', views.device_edit, name='device_edit'),
    path('device/<str:device_id>/delete/', views.device_delete, name='device_delete'),
    path('device/<str:device_id>/maintenance/add/', views.maintenance_add, name='maintenance_add'),
    path('device/<str:device_id>/report/pdf/', views.device_report_pdf, name='device_report_pdf'), 
    path('setup/', views.setup_database, name='setup'), 
    path('migrate/', views.run_migrations, name='migrate'),
]