from django.contrib import admin
from django.utils.html import format_html
from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        'id_short', 'user', 'branch', 'origin_zone', 'destination_zone', 
        'actual_weight', 'charged_weight', 'total_price', 'status', 'created_at'
    ]
    list_filter = [
        'status', 'branch', 'origin_zone', 'destination_zone', 
        'created_at', 'updated_at'
    ]
    search_fields = [
        'id', 'user__username', 'user__email', 'branch__name', 
        'origin_zone__name', 'destination_zone__name'
    ]
    ordering = ['-created_at']
    list_editable = ['status']
    readonly_fields = [
        'id', 'volumetric_weight', 'charged_weight', 'total_price', 
        'created_at', 'updated_at'
    ]
    
    fieldsets = (
        ('Sipariş Bilgileri', {
            'fields': ('id', 'user', 'branch', 'status')
        }),
        ('Gönderi Bilgileri', {
            'fields': ('length', 'width', 'height', 'actual_weight')
        }),
        ('Bölge Bilgileri', {
            'fields': ('origin_zone', 'destination_zone')
        }),
        ('Hesaplanan Değerler', {
            'fields': ('volumetric_weight', 'charged_weight'),
            'classes': ('collapse',)
        }),
        ('Fiyat Bilgileri', {
            'fields': ('price_rule', 'base_price', 'price_per_kg', 'total_price'),
            'classes': ('collapse',)
        }),
        ('Dosya Bilgileri', {
            'fields': ('pdf_file',),
            'classes': ('collapse',)
        }),
        ('Zaman Bilgileri', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def id_short(self, obj):
        return str(obj.id)[:8]
    id_short.short_description = 'Sipariş No'
    id_short.admin_order_field = 'id'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'user', 'branch', 'origin_zone', 'destination_zone', 'price_rule'
        )
    
    def has_add_permission(self, request):
        # Siparişler sadece web arayüzünden oluşturulabilir
        return False
    
    def has_change_permission(self, request, obj=None):
        # Sadece durum değiştirilebilir
        return True
    
    def has_delete_permission(self, request, obj=None):
        # Siparişler silinemez
        return False