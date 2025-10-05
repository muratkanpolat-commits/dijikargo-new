from django import forms
from core.models import Zone
from .models import Order
from .utils import get_available_currencies


class OrderCreateForm(forms.Form):
    """Sipariş oluşturma formu"""
    
    # Ölçü bilgileri
    length = forms.DecimalField(
        max_digits=6,
        decimal_places=2,
        min_value=0.1,
        max_value=999.99,
        label="Uzunluk (cm)",
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': 'Örnek: 30.50'
        })
    )
    
    width = forms.DecimalField(
        max_digits=6,
        decimal_places=2,
        min_value=0.1,
        max_value=999.99,
        label="Genişlik (cm)",
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': 'Örnek: 25.00'
        })
    )
    
    height = forms.DecimalField(
        max_digits=6,
        decimal_places=2,
        min_value=0.1,
        max_value=999.99,
        label="Yükseklik (cm)",
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': 'Örnek: 15.75'
        })
    )
    
    # Ağırlık bilgisi
    actual_weight = forms.DecimalField(
        max_digits=8,
        decimal_places=2,
        min_value=0.1,
        max_value=9999.99,
        label="Gerçek Ağırlık (kg)",
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': 'Örnek: 2.50'
        })
    )
    
    # Bölge bilgileri
    origin_zone = forms.ModelChoiceField(
        queryset=Zone.objects.filter(is_active=True),
        empty_label="Gönderi bölgesini seçin",
        label="Gönderi Bölgesi",
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    
    destination_zone = forms.ModelChoiceField(
        queryset=Zone.objects.filter(is_active=True),
        empty_label="Hedef bölgeyi seçin",
        label="Hedef Bölge",
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Form alanlarını sırala
        self.fields['length'].widget.attrs.update({'required': True})
        self.fields['width'].widget.attrs.update({'required': True})
        self.fields['height'].widget.attrs.update({'required': True})
        self.fields['actual_weight'].widget.attrs.update({'required': True})
        self.fields['origin_zone'].widget.attrs.update({'required': True})
        self.fields['destination_zone'].widget.attrs.update({'required': True})
    
    def clean(self):
        cleaned_data = super().clean()
        origin_zone = cleaned_data.get('origin_zone')
        destination_zone = cleaned_data.get('destination_zone')
        
        # Aynı bölge seçilmişse hata ver
        if origin_zone and destination_zone and origin_zone == destination_zone:
            raise forms.ValidationError("Gönderi ve hedef bölge aynı olamaz.")
        
        return cleaned_data
    
    def clean_length(self):
        length = self.cleaned_data.get('length')
        if length and length <= 0:
            raise forms.ValidationError("Uzunluk 0'dan büyük olmalıdır.")
        return length
    
    def clean_width(self):
        width = self.cleaned_data.get('width')
        if width and width <= 0:
            raise forms.ValidationError("Genişlik 0'dan büyük olmalıdır.")
        return width
    
    def clean_height(self):
        height = self.cleaned_data.get('height')
        if height and height <= 0:
            raise forms.ValidationError("Yükseklik 0'dan büyük olmalıdır.")
        return height
    
    def clean_actual_weight(self):
        weight = self.cleaned_data.get('actual_weight')
        if weight and weight <= 0:
            raise forms.ValidationError("Ağırlık 0'dan büyük olmalıdır.")
        return weight


class OrderSearchForm(forms.Form):
    """Sipariş arama formu"""
    
    search = forms.CharField(
        max_length=100,
        required=False,
        label="Sipariş No veya Açıklama",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Sipariş numarası girin...'
        })
    )
    
    status = forms.ChoiceField(
        choices=[('', 'Tüm Durumlar')] + Order.STATUS_CHOICES,
        required=False,
        label="Durum",
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    
    date_from = forms.DateField(
        required=False,
        label="Başlangıç Tarihi",
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    date_to = forms.DateField(
        required=False,
        label="Bitiş Tarihi",
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )


class PDFGenerateForm(forms.Form):
    """PDF oluşturma formu"""
    
    currency = forms.ChoiceField(
        choices=get_available_currencies(),
        label="Para Birimi",
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Varsayılan olarak USD seç
        if not self.initial.get('currency'):
            self.initial['currency'] = 'USD'
