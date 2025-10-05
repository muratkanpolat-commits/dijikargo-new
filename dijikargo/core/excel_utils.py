import os
from django.conf import settings
from django.core.files.base import ContentFile
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from io import BytesIO
from .models import Zone, Branch, BranchProfile
from pricing.models import PriceRule
from orders.models import Order
from django.contrib.auth.models import User


def create_excel_template(template_type):
    """
    Excel şablonu oluştur
    """
    wb = Workbook()
    ws = wb.active
    
    # Genel stil tanımları
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    if template_type == 'zone':
        ws.title = "Bölgeler"
        
        # Başlık satırı
        headers = ['Bölge Adı', 'Ülke Kodu', 'Aktif']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center')
            cell.border = border
        
        # Örnek veriler
        sample_data = [
            ['Türkiye', 'TR', 'Evet'],
            ['Almanya', 'DE', 'Evet'],
            ['Amerika', 'US', 'Evet'],
            ['İngiltere', 'GB', 'Evet'],
        ]
        
        for row, data in enumerate(sample_data, 2):
            for col, value in enumerate(data, 1):
                cell = ws.cell(row=row, column=col, value=value)
                cell.border = border
        
        # Sütun genişlikleri
        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 10
        
    elif template_type == 'branch':
        ws.title = "Bayiler"
        
        headers = ['Bayi Adı', 'Bayi Kodu', 'Adres', 'Telefon', 'E-posta', 'Bölge Adı']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center')
            cell.border = border
        
        sample_data = [
            ['İstanbul Merkez', 'IST001', 'Kadıköy, İstanbul', '+90 212 555 0101', 'istanbul@dijikargo.com', 'Türkiye'],
            ['Ankara Şube', 'ANK001', 'Çankaya, Ankara', '+90 312 555 0102', 'ankara@dijikargo.com', 'Türkiye'],
            ['Berlin Şube', 'BER001', 'Mitte, Berlin', '+49 30 555 0103', 'berlin@dijikargo.com', 'Almanya'],
        ]
        
        for row, data in enumerate(sample_data, 2):
            for col, value in enumerate(data, 1):
                cell = ws.cell(row=row, column=col, value=value)
                cell.border = border
        
        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 30
        ws.column_dimensions['D'].width = 20
        ws.column_dimensions['E'].width = 30
        ws.column_dimensions['F'].width = 20
        
    elif template_type == 'pricerule':
        ws.title = "Fiyat Kuralları"
        
        headers = ['Gönderi Bölgesi', 'Hedef Bölge', 'Min Ağırlık (kg)', 'Max Ağırlık (kg)', 
                  'Temel Fiyat', 'Kg Başına Fiyat', 'Volumetrik Bölücü', 'Para Birimi', 'Aktif']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center')
            cell.border = border
        
        sample_data = [
            ['Türkiye', 'Almanya', '0.5', '30', '25.00', '3.50', '5000', 'USD', 'Evet'],
            ['Türkiye', 'Amerika', '0.5', '30', '35.00', '4.50', '5000', 'USD', 'Evet'],
            ['Almanya', 'Türkiye', '0.5', '30', '28.00', '3.80', '5000', 'EUR', 'Evet'],
        ]
        
        for row, data in enumerate(sample_data, 2):
            for col, value in enumerate(data, 1):
                cell = ws.cell(row=row, column=col, value=value)
                cell.border = border
        
        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 20
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 15
        ws.column_dimensions['E'].width = 15
        ws.column_dimensions['F'].width = 15
        ws.column_dimensions['G'].width = 18
        ws.column_dimensions['H'].width = 12
        ws.column_dimensions['I'].width = 10
        
    elif template_type == 'order':
        ws.title = "Siparişler"
        
        headers = ['Bayi Kodu', 'Uzunluk (cm)', 'Genişlik (cm)', 'Yükseklik (cm)', 
                  'Gerçek Ağırlık (kg)', 'Gönderi Bölgesi', 'Hedef Bölge', 'Para Birimi']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center')
            cell.border = border
        
        sample_data = [
            ['IST001', '30', '20', '15', '2.5', 'Türkiye', 'Almanya', 'USD'],
            ['ANK001', '40', '30', '20', '5.0', 'Türkiye', 'Amerika', 'USD'],
            ['BER001', '25', '15', '10', '1.8', 'Almanya', 'Türkiye', 'EUR'],
        ]
        
        for row, data in enumerate(sample_data, 2):
            for col, value in enumerate(data, 1):
                cell = ws.cell(row=row, column=col, value=value)
                cell.border = border
        
        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 15
        ws.column_dimensions['E'].width = 18
        ws.column_dimensions['F'].width = 20
        ws.column_dimensions['G'].width = 20
        ws.column_dimensions['H'].width = 12
    
    # Tüm hücrelere border ekle
    for row in ws.iter_rows():
        for cell in row:
            if not cell.border:
                cell.border = border
    
    # Excel dosyasını buffer'a kaydet
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    
    return buffer


def import_zones_from_excel(file):
    """
    Excel'den bölge verilerini içe aktar
    """
    wb = load_workbook(file)
    ws = wb.active
    
    results = {'success': [], 'errors': []}
    
    for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
        if not any(row):  # Boş satırları atla
            continue
            
        try:
            name, country_code, is_active = row[:3]
            
            if not name or not country_code:
                results['errors'].append(f"Satır {row_num}: Bölge adı ve ülke kodu zorunludur")
                continue
            
            # Aktif durumu kontrolü
            active = str(is_active).lower() in ['evet', 'yes', 'true', '1', 'e']
            
            zone, created = Zone.objects.get_or_create(
                name=name,
                defaults={
                    'country_code': country_code,
                    'is_active': active
                }
            )
            
            if created:
                results['success'].append(f"Satır {row_num}: '{name}' bölgesi oluşturuldu")
            else:
                results['success'].append(f"Satır {row_num}: '{name}' bölgesi zaten mevcut")
                
        except Exception as e:
            results['errors'].append(f"Satır {row_num}: {str(e)}")
    
    return results


def import_branches_from_excel(file):
    """
    Excel'den bayi verilerini içe aktar
    """
    wb = load_workbook(file)
    ws = wb.active
    
    results = {'success': [], 'errors': []}
    
    for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
        if not any(row):
            continue
            
        try:
            name, code, address, phone, email, zone_name = row[:6]
            
            if not name or not code:
                results['errors'].append(f"Satır {row_num}: Bayi adı ve kodu zorunludur")
                continue
            
            # Bölgeyi bul
            try:
                zone = Zone.objects.get(name=zone_name)
            except Zone.DoesNotExist:
                results['errors'].append(f"Satır {row_num}: '{zone_name}' bölgesi bulunamadı")
                continue
            
            branch, created = Branch.objects.get_or_create(
                code=code,
                defaults={
                    'name': name,
                    'address': address or '',
                    'phone': phone or '',
                    'email': email or '',
                    'zone': zone
                }
            )
            
            if created:
                results['success'].append(f"Satır {row_num}: '{name}' bayisi oluşturuldu")
            else:
                results['success'].append(f"Satır {row_num}: '{name}' bayisi zaten mevcut")
                
        except Exception as e:
            results['errors'].append(f"Satır {row_num}: {str(e)}")
    
    return results


def import_pricerules_from_excel(file):
    """
    Excel'den fiyat kuralı verilerini içe aktar
    """
    wb = load_workbook(file)
    ws = wb.active
    
    results = {'success': [], 'errors': []}
    
    for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
        if not any(row):
            continue
            
        try:
            origin_zone_name, dest_zone_name, min_weight, max_weight, base_price, price_per_kg, volumetric_divisor, currency, is_active = row[:9]
            
            if not all([origin_zone_name, dest_zone_name, min_weight, max_weight, base_price, price_per_kg]):
                results['errors'].append(f"Satır {row_num}: Tüm zorunlu alanlar doldurulmalıdır")
                continue
            
            # Bölgeleri bul
            try:
                origin_zone = Zone.objects.get(name=origin_zone_name)
                dest_zone = Zone.objects.get(name=dest_zone_name)
            except Zone.DoesNotExist as e:
                results['errors'].append(f"Satır {row_num}: Bölge bulunamadı - {str(e)}")
                continue
            
            # Para birimi kontrolü
            currency = currency or 'USD'
            if currency not in ['USD', 'EUR', 'TRY']:
                currency = 'USD'
            
            # Aktif durumu
            active = str(is_active).lower() in ['evet', 'yes', 'true', '1', 'e']
            
            pricerule, created = PriceRule.objects.get_or_create(
                origin_zone=origin_zone,
                destination_zone=dest_zone,
                min_weight=float(min_weight),
                max_weight=float(max_weight),
                defaults={
                    'base_price': float(base_price),
                    'price_per_kg': float(price_per_kg),
                    'volumetric_divisor': int(volumetric_divisor or 5000),
                    'currency': currency,
                    'is_active': active
                }
            )
            
            if created:
                results['success'].append(f"Satır {row_num}: Fiyat kuralı oluşturuldu ({origin_zone_name} → {dest_zone_name})")
            else:
                results['success'].append(f"Satır {row_num}: Fiyat kuralı zaten mevcut")
                
        except Exception as e:
            results['errors'].append(f"Satır {row_num}: {str(e)}")
    
    return results


def import_orders_from_excel(file, user):
    """
    Excel'den sipariş verilerini içe aktar
    """
    wb = load_workbook(file)
    ws = wb.active
    
    results = {'success': [], 'errors': []}
    
    # Kullanıcının bayi bilgisini al
    try:
        branch_profile = BranchProfile.objects.get(user=user)
        default_branch = branch_profile.branch
    except BranchProfile.DoesNotExist:
        results['errors'].append("Kullanıcı profili bulunamadı")
        return results
    
    for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
        if not any(row):
            continue
            
        try:
            branch_code, length, width, height, actual_weight, origin_zone_name, dest_zone_name, currency = row[:8]
            
            if not all([length, width, height, actual_weight, origin_zone_name, dest_zone_name]):
                results['errors'].append(f"Satır {row_num}: Tüm zorunlu alanlar doldurulmalıdır")
                continue
            
            # Bayi kontrolü
            if branch_code:
                try:
                    branch = Branch.objects.get(code=branch_code)
                except Branch.DoesNotExist:
                    results['errors'].append(f"Satır {row_num}: '{branch_code}' bayisi bulunamadı")
                    continue
            else:
                branch = default_branch
            
            # Bölgeleri bul
            try:
                origin_zone = Zone.objects.get(name=origin_zone_name)
                dest_zone = Zone.objects.get(name=dest_zone_name)
            except Zone.DoesNotExist as e:
                results['errors'].append(f"Satır {row_num}: Bölge bulunamadı - {str(e)}")
                continue
            
            # Para birimi
            currency = currency or 'USD'
            if currency not in ['USD', 'EUR', 'TRY']:
                currency = 'USD'
            
            # Fiyat hesapla
            from pricing.pricing import PricingCalculator
            pricing_result = PricingCalculator.calculate_order_price(
                origin_zone=origin_zone,
                destination_zone=dest_zone,
                length=float(length),
                width=float(width),
                height=float(height),
                actual_weight=float(actual_weight)
            )
            
            if not pricing_result['success']:
                results['errors'].append(f"Satır {row_num}: {pricing_result['error']}")
                continue
            
            # Sipariş oluştur
            order = Order.objects.create(
                user=user,
                branch=branch,
                length=float(length),
                width=float(width),
                height=float(height),
                actual_weight=float(actual_weight),
                origin_zone=origin_zone,
                destination_zone=dest_zone,
                volumetric_weight=pricing_result['volumetric_weight'],
                charged_weight=pricing_result['charged_weight'],
                price_rule=pricing_result['price_rule'],
                base_price=pricing_result['base_price'],
                price_per_kg=pricing_result['price_per_kg'],
                total_price=pricing_result['total_price'],
                currency=currency,
                status='created'
            )
            
            results['success'].append(f"Satır {row_num}: Sipariş #{order.id} oluşturuldu")
                
        except Exception as e:
            results['errors'].append(f"Satır {row_num}: {str(e)}")
    
    return results


def export_orders_to_excel(orders):
    """
    Siparişleri Excel'e aktar
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "Siparişler"
    
    # Başlık satırı
    headers = ['Sipariş No', 'Bayi', 'Tarih', 'Gönderi Bölgesi', 'Hedef Bölge', 
              'Boyutlar (cm)', 'Gerçek Ağırlık (kg)', 'Volumetrik Ağırlık (kg)', 
              'Ücretlendirilen Ağırlık (kg)', 'Toplam Fiyat', 'Para Birimi', 'Durum']
    
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
        cell.border = border
    
    # Veri satırları
    for row_num, order in enumerate(orders, 2):
        data = [
            str(order.id),
            f"{order.branch.name} ({order.branch.code})",
            order.created_at.strftime('%d.%m.%Y'),
            str(order.origin_zone),
            str(order.destination_zone),
            f"{order.length}×{order.width}×{order.height}",
            order.actual_weight,
            order.volumetric_weight,
            order.charged_weight,
            order.total_price,
            order.currency,
            order.get_status_display()
        ]
        
        for col, value in enumerate(data, 1):
            cell = ws.cell(row=row_num, column=col, value=value)
            cell.border = border
    
    # Sütun genişlikleri
    column_widths = [15, 25, 12, 20, 20, 20, 18, 20, 25, 15, 12, 15]
    for i, width in enumerate(column_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = width
    
    # Excel dosyasını buffer'a kaydet
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    
    return buffer
