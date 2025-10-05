from django import forms
from .models import Zone, Branch, BranchProfile


class ZoneForm(forms.ModelForm):
    class Meta:
        model = Zone
        fields = ['name', 'country_code', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'country_code': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class BranchForm(forms.ModelForm):
    class Meta:
        model = Branch
        fields = ['name', 'code', 'address', 'phone', 'email', 'zone']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'code': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'zone': forms.Select(attrs={'class': 'form-select'}),
        }


class BranchProfileForm(forms.ModelForm):
    class Meta:
        model = BranchProfile
        fields = ['branch']
        widgets = {
            'branch': forms.Select(attrs={'class': 'form-select'}),
        }


class ExcelUploadForm(forms.Form):
    TEMPLATE_CHOICES = [
        ('zone', 'Bölgeler'),
        ('branch', 'Bayiler'),
        ('pricerule', 'Fiyat Kuralları'),
        ('order', 'Siparişler'),
    ]
    
    template_type = forms.ChoiceField(
        choices=TEMPLATE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Şablon Türü'
    )
    
    excel_file = forms.FileField(
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': '.xlsx,.xls'}),
        label='Excel Dosyası'
    )
    
    def clean_excel_file(self):
        file = self.cleaned_data.get('excel_file')
        if file:
            if not file.name.endswith(('.xlsx', '.xls')):
                raise forms.ValidationError('Sadece Excel dosyaları (.xlsx, .xls) yüklenebilir.')
            if file.size > 5 * 1024 * 1024:  # 5MB limit
                raise forms.ValidationError('Dosya boyutu 5MB\'dan büyük olamaz.')
        return file
