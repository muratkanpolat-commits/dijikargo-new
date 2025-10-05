from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserChangeForm, UserCreationForm
from django.contrib.auth import get_user_model
from django.utils.html import format_html
from django.urls import path, reverse
from django.shortcuts import redirect, render
from django.contrib import messages
from django.http import HttpResponseRedirect
from django import forms
from .models import Zone, Branch, BranchProfile


class PasswordChangeForm(forms.Form):
    """Admin panelinde şifre değiştirme formu"""
    new_password1 = forms.CharField(
        label="Yeni Şifre",
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        min_length=8,
        help_text="En az 8 karakter olmalıdır."
    )
    new_password2 = forms.CharField(
        label="Yeni Şifre (Tekrar)",
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        min_length=8
    )
    
    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('new_password1')
        password2 = cleaned_data.get('new_password2')
        
        if password1 and password2:
            if password1 != password2:
                raise forms.ValidationError("Şifreler eşleşmiyor.")
        
        return cleaned_data


@admin.register(Zone)
class ZoneAdmin(admin.ModelAdmin):
    list_display = ['name', 'country_code', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'country_code']
    ordering = ['name']
    list_editable = ['is_active']


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'zone', 'phone', 'email', 'is_active', 'created_at']
    list_filter = ['is_active', 'zone', 'created_at']
    search_fields = ['name', 'code', 'phone', 'email']
    ordering = ['name']
    list_editable = ['is_active']


@admin.register(BranchProfile)
class BranchProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'branch', 'role', 'created_at']
    list_filter = ['role', 'branch', 'created_at']
    search_fields = ['user__username', 'user__email', 'branch__name']
    ordering = ['-created_at']


# User modelini genişlet
class BranchProfileInline(admin.StackedInline):
    model = BranchProfile
    can_delete = False
    verbose_name_plural = 'Bayi Profili'


class CustomUserAdmin(UserAdmin):
    inlines = (BranchProfileInline,)
    list_display = ['username', 'email', 'first_name', 'last_name', 'is_staff', 'get_branch', 'password_change_link']
    list_filter = ['is_staff', 'is_superuser', 'is_active', 'date_joined', 'branchprofile__branch']
    
    def get_branch(self, obj):
        try:
            return obj.branchprofile.branch.name
        except:
            return '-'
    get_branch.short_description = 'Bayi'
    
    def password_change_link(self, obj):
        """Şifre değiştirme linki"""
        url = reverse('admin:password_change', args=[obj.pk])
        return format_html('<a href="{}" class="button">Şifre Değiştir</a>', url)
    password_change_link.short_description = 'Şifre İşlemleri'
    
    def get_urls(self):
        """Özel URL'ler ekle"""
        urls = super().get_urls()
        custom_urls = [
            path('<int:user_id>/password-change/', 
                 self.admin_site.admin_view(self.password_change_view), 
                 name='password_change'),
        ]
        return custom_urls + urls
    
    def password_change_view(self, request, user_id):
        """Şifre değiştirme view'ı"""
        user = User.objects.get(pk=user_id)
        
        if request.method == 'POST':
            form = PasswordChangeForm(request.POST)
            if form.is_valid():
                new_password = form.cleaned_data['new_password1']
                user.set_password(new_password)
                user.save()
                messages.success(request, f'{user.username} kullanıcısının şifresi başarıyla değiştirildi.')
                return redirect('admin:auth_user_change', user_id)
        else:
            form = PasswordChangeForm()
        
        context = {
            'title': f'{user.username} - Şifre Değiştir',
            'form': form,
            'user': user,
            'opts': self.model._meta,
            'has_change_permission': self.has_change_permission(request, user),
        }
        
        return render(request, 'admin/core/user/password_change.html', context)


# Mevcut User admin'ini kaldır ve yenisini kaydet
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)