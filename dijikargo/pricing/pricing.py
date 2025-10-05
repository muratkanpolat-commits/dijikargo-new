from decimal import Decimal
from .models import PriceRule


class PricingCalculator:
    """Fiyat hesaplama sınıfı"""
    
    @staticmethod
    def calculate_volumetric_weight(length, width, height, volumetric_divisor=5000):
        """
        Volumetrik ağırlığı hesapla
        Formül: (Uzunluk × Genişlik × Yükseklik) / Volumetrik Bölücü
        """
        volume = float(length) * float(width) * float(height)
        return round(volume / float(volumetric_divisor), 2)
    
    @staticmethod
    def calculate_charged_weight(actual_weight, volumetric_weight):
        """
        Ücretlendirilen ağırlığı hesapla
        Gerçek ağırlık ve volumetrik ağırlıktan büyük olanı al
        """
        return max(float(actual_weight), float(volumetric_weight))
    
    @staticmethod
    def find_applicable_price_rule(origin_zone, destination_zone, charged_weight):
        """
        Uygulanabilir fiyat kuralını bul
        """
        try:
            price_rule = PriceRule.objects.filter(
                origin_zone=origin_zone,
                destination_zone=destination_zone,
                min_weight__lte=charged_weight,
                max_weight__gte=charged_weight,
                is_active=True
            ).order_by('min_weight').first()
            
            return price_rule
        except PriceRule.DoesNotExist:
            return None
    
    @staticmethod
    def calculate_price(price_rule, charged_weight):
        """
        Fiyat hesapla
        Formül: Temel Fiyat + (Ücretlendirilen Ağırlık - Minimum Ağırlık) × Kilogram Başına Fiyat
        """
        if not price_rule:
            return None
        
        base_price = float(price_rule.base_price)
        min_weight = float(price_rule.min_weight)
        price_per_kg = float(price_rule.price_per_kg)
        
        # Minimum ağırlıktan fazla olan kısmı hesapla
        excess_weight = max(0, charged_weight - min_weight)
        
        # Toplam fiyatı hesapla
        total_price = base_price + (excess_weight * price_per_kg)
        
        return round(total_price, 2)
    
    @classmethod
    def calculate_order_price(cls, origin_zone, destination_zone, length, width, height, actual_weight):
        """
        Sipariş için tam fiyat hesaplama
        """
        # Volumetrik ağırlığı hesapla
        volumetric_weight = cls.calculate_volumetric_weight(length, width, height)
        
        # Ücretlendirilen ağırlığı hesapla
        charged_weight = cls.calculate_charged_weight(actual_weight, volumetric_weight)
        
        # Uygun fiyat kuralını bul
        price_rule = cls.find_applicable_price_rule(origin_zone, destination_zone, charged_weight)
        
        if not price_rule:
            return {
                'success': False,
                'error': 'Bu rota için uygun fiyat kuralı bulunamadı.',
                'volumetric_weight': volumetric_weight,
                'charged_weight': charged_weight,
                'price_rule': None,
                'total_price': None
            }
        
        # Fiyatı hesapla
        total_price = cls.calculate_price(price_rule, charged_weight)
        
        return {
            'success': True,
            'volumetric_weight': volumetric_weight,
            'charged_weight': charged_weight,
            'price_rule': price_rule,
            'total_price': total_price,
            'base_price': float(price_rule.base_price),
            'price_per_kg': float(price_rule.price_per_kg),
            'volumetric_divisor': float(price_rule.volumetric_divisor)
        }
