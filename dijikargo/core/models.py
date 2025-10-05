from django.db import models
from django.contrib.auth.models import User


class Zone(models.Model):
    """Ülke/bölge bilgisi"""
    name = models.CharField(max_length=100, verbose_name="Bölge Adı")
    country_code = models.CharField(max_length=3, verbose_name="Ülke Kodu")
    is_active = models.BooleanField(default=True, verbose_name="Aktif")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Bölge"
        verbose_name_plural = "Bölgeler"
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.country_code})"


class Branch(models.Model):
    """Bayi/branch bilgisi"""
    name = models.CharField(max_length=200, verbose_name="Bayi Adı")
    code = models.CharField(max_length=10, unique=True, verbose_name="Bayi Kodu")
    address = models.TextField(verbose_name="Adres")
    phone = models.CharField(max_length=20, verbose_name="Telefon")
    email = models.EmailField(verbose_name="E-posta")
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE, verbose_name="Bölge")
    is_active = models.BooleanField(default=True, verbose_name="Aktif")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Bayi"
        verbose_name_plural = "Bayiler"
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"


class BranchProfile(models.Model):
    """Kullanıcı ile bayi arasındaki ilişki"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="Kullanıcı")
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, verbose_name="Bayi")
    role = models.CharField(
        max_length=50,
        choices=[
            ('admin', 'Yönetici'),
            ('staff', 'Personel'),
            ('viewer', 'Görüntüleyici'),
        ],
        default='staff',
        verbose_name="Rol"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Bayi Profili"
        verbose_name_plural = "Bayi Profilleri"

    def __str__(self):
        return f"{self.user.username} - {self.branch.name}"