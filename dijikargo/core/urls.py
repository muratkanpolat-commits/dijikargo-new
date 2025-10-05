from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('excel/', views.excel_management, name='excel_management'),
    path('excel/template/<str:template_type>/', views.download_excel_template, name='download_excel_template'),
    path('excel/upload/', views.upload_excel_data, name='upload_excel_data'),
    path('excel/export-orders/', views.export_orders_excel, name='export_orders_excel'),
]
