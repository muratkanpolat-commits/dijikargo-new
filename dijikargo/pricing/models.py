from django.db import models
from core.models import Zone


# Para birimi seçenekleri
CURRENCY_CHOICES = [
    ('USD', 'Amerikan Doları ($)'),
    ('EUR', 'Euro (€)'),
    ('TRY', 'Türk Lirası (₺)'),
]


class PriceRule(models.Model):
    """Fiyat kuralları"""
    origin_zone = models.ForeignKey(
        Zone, 
        on_delete=models.CASCADE, 
        related_name='origin_price_rules',
        verbose_name="Gönderi Bölgesi"
    )
    destination_zone = models.ForeignKey(
        Zone, 
        on_delete=models.CASCADE, 
        related_name='destination_price_rules',
        verbose_name="Hedef Bölge"
    )
    min_weight = models.DecimalField(
        max_digits=8, 
        decimal_places=2, 
        verbose_name="Minimum Ağırlık (kg)"
    )
    max_weight = models.DecimalField(
        max_digits=8, 
        decimal_places=2, 
        verbose_name="Maksimum Ağırlık (kg)"
    )
    base_price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name="Temel Fiyat"
    )
    price_per_kg = models.DecimalField(
        max_digits=8, 
        decimal_places=2, 
        verbose_name="Kilogram Başına Fiyat"
    )
    volumetric_divisor = models.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        default=5000,
        verbose_name="Volumetrik Bölücü (cm³/kg)"
    )
    currency = models.CharField(
        max_length=3,
        choices=CURRENCY_CHOICES,
        default='USD',
        verbose_name="Para Birimi"
    )
    is_active = models.BooleanField(default=True, verbose_name="Aktif")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Fiyat Kuralı"
        verbose_name_plural = "Fiyat Kuralları"
        ordering = ['origin_zone', 'destination_zone', 'min_weight']
        unique_together = ['origin_zone', 'destination_zone', 'min_weight', 'max_weight']

    def __str__(self):
        return f"{self.origin_zone} → {self.destination_zone} ({self.min_weight}-{self.max_weight}kg)"

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.min_weight >= self.max_weight:
            raise ValidationError("Minimum ağırlık maksimum ağırlıktan küçük olmalıdır.")