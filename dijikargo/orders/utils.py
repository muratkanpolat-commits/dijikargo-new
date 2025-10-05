import os
from django.conf import settings
from django.template.loader import render_to_string
from django.core.mail import EmailMessage
from django.core.files.base import ContentFile
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import tempfile
from io import BytesIO
import os


def format_currency(amount, currency='USD'):
    """
    Para birimini formatla
    """
    if currency == 'USD':
        return f"${amount:.2f}"
    elif currency == 'EUR':
        return f"€{amount:.2f}"
    elif currency == 'TRY':
        return f"₺{amount:.2f}"
    else:
        return f"{amount:.2f} {currency}"


def get_available_currencies():
    """
    Mevcut para birimlerini döndür
    """
    return [
        ('USD', 'Amerikan Doları ($)'),
        ('EUR', 'Euro (€)'),
        ('TRY', 'Türk Lirası (₺)'),
    ]


def generate_order_pdf(order, currency=None):
    """
    Sipariş için PDF oluştur (ReportLab ile)
    
    Args:
        order: Order objesi
        currency: Para birimi (USD, EUR, TRY). None ise order.currency kullanılır
    """
    try:
        # Para birimi belirle
        if currency is None:
            currency = order.currency
        
        # PDF buffer oluştur
        buffer = BytesIO()
        
        # PDF dokümanı oluştur - dengeli margin'ler ile tek sayfaya sığdır
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=1.2*cm, leftMargin=1.2*cm, topMargin=1.2*cm, bottomMargin=1.2*cm)
        
        # Basit ve güvenilir font kullanımı - başlıkları garanti et
        font_name = 'Helvetica'  # Her zaman çalışır
        
        # Stil tanımları
        styles = getSampleStyleSheet()
        
        # Özel stiller - basit ve güvenilir
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=10,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=11,
            spaceAfter=8,
            textColor=colors.darkblue
        )
        
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=9
        )
        
        # PDF içeriği
        story = []
        
        # Başlık
        story.append(Paragraph("DijiKargo", title_style))
        story.append(Paragraph("Uluslararasi Kargo Hizmetleri", normal_style))
        story.append(Paragraph("Tel: +90 212 555 0123 | E-posta: info@dijikargo.com", normal_style))
        story.append(Spacer(1, 10))
        
        # Fatura başlığı
        story.append(Paragraph("KARGO FATURASI", heading_style))
        story.append(Spacer(1, 10))
        
        # Sipariş bilgileri tablosu
        order_data = [
            ['Siparis No:', str(order.id)],
            ['Tarih:', order.created_at.strftime('%d.%m.%Y')],
            ['Saat:', order.created_at.strftime('%H:%M')],
            ['Durum:', order.get_status_display()],
            ['Bayi:', f"{order.branch.name} ({order.branch.code})"],
        ]
        
        order_table = Table(order_data, colWidths=[3.8*cm, 5.2*cm])
        order_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('BACKGROUND', (1, 0), (1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(order_table)
        story.append(Spacer(1, 8))
        
        # Kargo bilgileri
        story.append(Paragraph("Kargo Bilgileri", heading_style))
        
        shipping_data = [
            ['Gonderi Bolgesi:', str(order.origin_zone)],
            ['Hedef Bolge:', str(order.destination_zone)],
            ['Boyutlar:', f"{order.length} x {order.width} x {order.height} cm"],
            ['Gercek Agirlik:', f"{order.actual_weight} kg"],
            ['Volumetrik Agirlik:', f"{order.volumetric_weight} kg"],
            ['Ucretlendirilen Agirlik:', f"{order.charged_weight} kg"],
        ]
        
        shipping_table = Table(shipping_data, colWidths=[3.8*cm, 5.2*cm])
        shipping_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('BACKGROUND', (1, 0), (1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(shipping_table)
        story.append(Spacer(1, 8))
        
        # Fiyat bilgileri - sadece temel bilgiler
        if order.price_rule:
            story.append(Paragraph("Fiyat Bilgileri", heading_style))
            
            price_data = [
                ['Temel Fiyat:', format_currency(float(order.base_price), currency)],
                ['Kilogram Basina:', format_currency(float(order.price_per_kg), currency)],
            ]
            
            price_table = Table(price_data, colWidths=[3.8*cm, 5.2*cm])
            price_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('BACKGROUND', (1, 0), (1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(price_table)
            story.append(Spacer(1, 8))
        
        # Toplam fiyat
        story.append(Paragraph("TOPLAM TUTAR", heading_style))
        total_style = ParagraphStyle(
            'TotalStyle',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=10,
            alignment=TA_CENTER,
            textColor=colors.darkgreen
        )
        story.append(Paragraph(format_currency(float(order.total_price), currency), total_style))
        
        # Alt bilgi
        story.append(Spacer(1, 10))
        story.append(Paragraph("Bu fatura DijiKargo sistemi tarafindan otomatik olarak olusturulmustur.", normal_style))
        story.append(Paragraph(f"Fatura Tarihi: {order.created_at.strftime('%d.%m.%Y %H:%M')}", normal_style))
        
        # PDF'i oluştur
        doc.build(story)
        
        # Buffer'ı başa al
        buffer.seek(0)
        
        # Dosya adı oluştur
        filename = f"order_{order.id}_invoice.pdf"
        
        # PDF'i ContentFile olarak kaydet
        pdf_file = ContentFile(buffer.getvalue(), name=filename)
        
        return pdf_file
        
    except Exception as e:
        print(f"PDF oluşturma hatası: {str(e)}")
        return None


def send_order_email(order, pdf_file):
    """
    Sipariş PDF'ini e-posta ile gönder
    """
    try:
        # E-posta içeriği
        subject = f"DijiKargo - Yeni Sipariş #{order.id}"
        
        message = f"""
        Merhaba,
        
        Yeni bir sipariş oluşturuldu:
        
        Sipariş No: {order.id}
        Gönderi: {order.origin_zone} → {order.destination_zone}
        Ağırlık: {order.actual_weight} kg
        Ücretlendirilen Ağırlık: {order.charged_weight} kg
        Toplam Fiyat: {order.total_price} TL
        
        Sipariş detayları ve fatura PDF'i ekte bulunmaktadır.
        
        İyi günler,
        DijiKargo Sistemi
        """
        
        # E-posta oluştur
        email = EmailMessage(
            subject=subject,
            body=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=['orders@dijikargo.example'],
        )
        
        # PDF'i ekle
        if pdf_file:
            email.attach(
                filename=f"order_{order.id}_invoice.pdf",
                content=pdf_file.read(),
                mimetype='application/pdf'
            )
        
        # E-postayı gönder
        email.send()
        
        return True
        
    except Exception as e:
        print(f"E-posta gönderme hatası: {str(e)}")
        return False


def process_order_pdf_and_email(order):
    """
    Sipariş için PDF oluştur ve e-posta gönder
    """
    try:
        # PDF oluştur
        pdf_file = generate_order_pdf(order)
        
        if not pdf_file:
            return False, "PDF oluşturulamadı"
        
        # PDF'i siparişe kaydet
        order.pdf_file.save(
            f"order_{order.id}_invoice.pdf",
            pdf_file,
            save=True
        )
        
        # E-posta gönder
        email_sent = send_order_email(order, order.pdf_file)
        
        if email_sent:
            return True, "PDF oluşturuldu ve e-posta gönderildi"
        else:
            return True, "PDF oluşturuldu ancak e-posta gönderilemedi"
            
    except Exception as e:
        return False, f"İşlem hatası: {str(e)}"
