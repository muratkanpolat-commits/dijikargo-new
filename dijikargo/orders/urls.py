from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('', views.order_create, name='order_create'),
    path('confirm/', views.confirm_order, name='confirm_order'),
    path('list/', views.order_list, name='order_list'),
    path('summary/<uuid:order_id>/', views.order_summary, name='order_summary'),
    path('detail/<uuid:order_id>/', views.order_detail, name='order_detail'),
    path('generate-pdf/<uuid:order_id>/', views.generate_pdf_view, name='generate_pdf'),
    path('send-email/<uuid:order_id>/', views.send_order_email_view, name='send_order_email'),
]
