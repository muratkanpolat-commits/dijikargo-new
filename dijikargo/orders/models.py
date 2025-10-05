from django.db import models
from django.contrib.auth.models import User
from core.models import Zone, Branch
from pricing.models import PriceRule
import uuid


class Order(models.Model):
    """Sipariş modeli"""
    STATUS_CHOICES = [
        ('created', 'Oluşturuldu'),
        ('processing', 'İşleniyor'),
        ('shipped', 'Kargoya Verildi'),
        ('delivered', 'Teslim Edildi'),
        ('cancelled', 'İptal Edildi'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Kullanıcı")
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, verbose_name="Bayi")
    
    # Gönderi bilgileri
    length = models.DecimalField(max_digits=6, decimal_places=2, verbose_name="Uzunluk (cm)")
    width = models.DecimalField(max_digits=6, decimal_places=2, verbose_name="Genişlik (cm)")
    height = models.DecimalField(max_digits=6, decimal_places=2, verbose_name="Yükseklik (cm)")
    actual_weight = models.DecimalField(max_digits=8, decimal_places=2, verbose_name="Gerçek Ağırlık (kg)")
    
    # Bölge bilgileri
    origin_zone = models.ForeignKey(
        Zone, 
        on_delete=models.CASCADE, 
        related_name='origin_orders',
        verbose_name="Gönderi Bölgesi"
    )
    destination_zone = models.ForeignKey(
        Zone, 
        on_delete=models.CASCADE, 
        related_name='destination_orders',
        verbose_name="Hedef Bölge"
    )
    
    # Hesaplanan değerler
    volumetric_weight = models.DecimalField(
        max_digits=8, 
        decimal_places=2, 
        null=True, 
        blank=True,
        verbose_name="Volumetrik Ağırlık (kg)"
    )
    charged_weight = models.DecimalField(
        max_digits=8, 
        decimal_places=2, 
        null=True, 
        blank=True,
        verbose_name="Ücretlendirilen Ağırlık (kg)"
    )
    
    # Fiyat bilgileri
    price_rule = models.ForeignKey(
        PriceRule, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        verbose_name="Kullanılan Fiyat Kuralı"
    )
    base_price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        null=True, 
        blank=True,
        verbose_name="Temel Fiyat"
    )
    price_per_kg = models.DecimalField(
        max_digits=8, 
        decimal_places=2, 
        null=True, 
        blank=True,
        verbose_name="Kilogram Başına Fiyat"
    )
    total_price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        null=True, 
        blank=True,
        verbose_name="Toplam Fiyat"
    )
    currency = models.CharField(
        max_length=3,
        choices=[
            ('USD', 'Amerikan Doları ($)'),
            ('EUR', 'Euro (€)'),
            ('TRY', 'Türk Lirası (₺)'),
        ],
        default='USD',
        verbose_name="Para Birimi"
    )
    
    # Durum ve dosya bilgileri
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='created',
        verbose_name="Durum"
    )
    pdf_file = models.FileField(
        upload_to='orders/pdfs/', 
        null=True, 
        blank=True,
        verbose_name="PDF Dosyası"
    )
    
    # Zaman bilgileri
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Oluşturulma Tarihi")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Güncellenme Tarihi")

    class Meta:
        verbose_name = "Sipariş"
        verbose_name_plural = "Siparişler"
        ordering = ['-created_at']

    def __str__(self):
        return f"Sipariş #{self.id} - {self.origin_zone} → {self.destination_zone}"

    def calculate_volumetric_weight(self, volumetric_divisor=5000):
        """Volumetrik ağırlığı hesapla"""
        volume = float(self.length) * float(self.width) * float(self.height)
        return round(volume / float(volumetric_divisor), 2)

    def calculate_charged_weight(self):
        """Ücretlendirilen ağırlığı hesapla (gerçek ağırlık ve volumetrik ağırlıktan büyük olan)"""
        if self.volumetric_weight is None:
            self.volumetric_weight = self.calculate_volumetric_weight()
        
        return max(float(self.actual_weight), float(self.volumetric_weight))

    def calculate_total_price(self):
        """Toplam fiyatı hesapla"""
        if not self.price_rule:
            return None
        
        charged_weight = self.calculate_charged_weight()
        excess_weight = max(0, charged_weight - float(self.price_rule.min_weight))
        
        total = float(self.price_rule.base_price)
        if excess_weight > 0:
            total += excess_weight * float(self.price_rule.price_per_kg)
        
        return round(total, 2)
    