from django.contrib import admin
from .models import PriceRule


@admin.register(PriceRule)
class PriceRuleAdmin(admin.ModelAdmin):
    list_display = [
        'origin_zone', 'destination_zone', 'min_weight', 'max_weight', 
        'base_price', 'price_per_kg', 'currency', 'volumetric_divisor', 'is_active', 'created_at'
    ]
    list_filter = ['is_active', 'currency', 'origin_zone', 'destination_zone', 'created_at']
    search_fields = ['origin_zone__name', 'destination_zone__name']
    ordering = ['origin_zone', 'destination_zone', 'min_weight']
    list_editable = ['is_active', 'base_price', 'price_per_kg', 'currency']
    
    fieldsets = (
        ('Bölge Bilgileri', {
            'fields': ('origin_zone', 'destination_zone')
        }),
        ('Ağırlık Aralığı', {
            'fields': ('min_weight', 'max_weight')
        }),
        ('Fiyat Bilgileri', {
            'fields': ('base_price', 'price_per_kg', 'currency', 'volumetric_divisor')
        }),
        ('Durum', {
            'fields': ('is_active',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('origin_zone', 'destination_zone')