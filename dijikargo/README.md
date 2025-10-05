# DijiKargo - Uluslararası Kargo Yönetim Sistemi

DijiKargo, uluslararası kargo firmaları için geliştirilmiş Django tabanlı bir yönetim sistemidir. Sistem, otomatik fiyat hesaplama, PDF fatura oluşturma ve e-posta gönderimi gibi özellikler sunar.

## Özellikler

### 🚚 Kargo Yönetimi
- **Otomatik Fiyat Hesaplama**: Volumetrik ağırlık ve gerçek ağırlık karşılaştırması
- **Çoklu Bölge Desteği**: Farklı ülke ve bölgeler için fiyat kuralları
- **Dinamik Fiyatlandırma**: Ağırlık aralıklarına göre esnek fiyatlandırma

### 👥 Kullanıcı Yönetimi
- **Bayi Bazlı Yetkilendirme**: Her bayi kendi kullanıcılarıyla sisteme erişim
- **Rol Tabanlı Erişim**: Admin, personel ve görüntüleyici rolleri
- **Güvenli Giriş**: Django'nun varsayılan auth sistemi

### 📄 PDF ve E-posta
- **Otomatik PDF Fatura**: WeasyPrint ile profesyonel fatura oluşturma
- **E-posta Entegrasyonu**: Sipariş onayı ve fatura gönderimi
- **Dosya Yönetimi**: PDF dosyalarının güvenli saklanması

### 🎯 Admin Panel
- **Kapsamlı Yönetim**: Tüm modeller için admin arayüzü
- **Fiyat Kuralı Yönetimi**: Kolay fiyat güncelleme ve düzenleme
- **Sipariş Takibi**: Detaylı sipariş görüntüleme ve durum yönetimi

## Kurulum

### Gereksinimler
- Python 3.9+
- Django 4.2+
- WeasyPrint
- Pillow

### Adım 1: Projeyi İndirin
```bash
git clone <repository-url>
cd dijikargo
```

### Adım 2: Sanal Ortam Oluşturun
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# veya
venv\Scripts\activate  # Windows
```

### Adım 3: Bağımlılıkları Yükleyin
```bash
pip install -r requirements.txt
```

### Adım 4: Veritabanını Oluşturun
```bash
python manage.py makemigrations
python manage.py migrate
```

### Adım 5: Süper Kullanıcı Oluşturun
```bash
python manage.py createsuperuser
```

### Adım 6: Sunucuyu Başlatın
```bash
python manage.py runserver
```

## Kullanım

### 1. İlk Kurulum
1. Admin paneline giriş yapın: `http://localhost:8000/admin/`
2. **Bölgeler** (Zones) oluşturun
3. **Bayiler** (Branches) oluşturun
4. **Fiyat Kuralları** (Price Rules) tanımlayın
5. **Kullanıcılar** oluşturun ve bayilere atayın

### 2. Sipariş Oluşturma
1. Ana sayfaya gidin: `http://localhost:8000/`
2. "Yeni Sipariş" butonuna tıklayın
3. Gönderi bilgilerini girin:
   - Boyutlar (uzunluk, genişlik, yükseklik)
   - Gerçek ağırlık
   - Gönderi ve hedef bölgeler
4. "Fiyat Hesapla ve Sipariş Oluştur" butonuna tıklayın

### 3. Sipariş Takibi
- Sipariş listesi: `http://localhost:8000/orders/list/`
- Sipariş detayları: Her siparişin detay sayfası
- PDF fatura indirme: Sipariş özet sayfasından

## Proje Yapısı

```
dijikargo/
├── core/                    # Temel modeller (Zone, Branch, BranchProfile)
├── orders/                  # Sipariş yönetimi
│   ├── models.py           # Order modeli
│   ├── views.py            # Sipariş view'ları
│   ├── forms.py            # Form tanımları
│   └── utils.py            # PDF ve e-posta işlemleri
├── pricing/                 # Fiyat hesaplama
│   ├── models.py           # PriceRule modeli
│   └── pricing.py          # Fiyat hesaplama mantığı
├── templates/               # HTML şablonları
│   ├── base.html           # Ana şablon
│   ├── core/               # Ana sayfa şablonları
│   └── orders/             # Sipariş şablonları
└── dijikargo/              # Proje ayarları
    ├── settings.py         # Django ayarları
    └── urls.py             # URL yapılandırması
```

## Model Yapısı

### Zone (Bölge)
- Bölge adı ve ülke kodu
- Aktiflik durumu

### Branch (Bayi)
- Bayi bilgileri (ad, kod, adres, iletişim)
- Bölge ilişkisi

### BranchProfile (Bayi Profili)
- Kullanıcı-bayi ilişkisi
- Rol tanımları

### PriceRule (Fiyat Kuralı)
- Gönderi ve hedef bölgeler
- Ağırlık aralığı
- Fiyat bilgileri
- Volumetrik bölücü

### Order (Sipariş)
- Gönderi bilgileri
- Hesaplanan değerler
- Fiyat bilgileri
- Durum takibi

## Fiyat Hesaplama

### Volumetrik Ağırlık
```
Volumetrik Ağırlık = (Uzunluk × Genişlik × Yükseklik) ÷ Volumetrik Bölücü
```

### Ücretlendirilen Ağırlık
```
Ücretlendirilen Ağırlık = max(Gerçek Ağırlık, Volumetrik Ağırlık)
```

### Toplam Fiyat
```
Toplam Fiyat = Temel Fiyat + (Ücretlendirilen Ağırlık - Min. Ağırlık) × Kg Başına Fiyat
```

## Geliştirme

### Yeni Özellik Ekleme
1. İlgili uygulamada model/view/form oluşturun
2. URL yapılandırmasını güncelleyin
3. Template'leri oluşturun
4. Admin paneli yapılandırmasını ekleyin

### Test
```bash
python manage.py test
```

### Veritabanı Yedekleme
```bash
python manage.py dumpdata > backup.json
```

### Veritabanı Geri Yükleme
```bash
python manage.py loaddata backup.json
```

## Üretim Dağıtımı

### Güvenlik Ayarları
- `DEBUG = False`
- `SECRET_KEY` güvenli hale getirin
- `ALLOWED_HOSTS` yapılandırın
- HTTPS kullanın

### E-posta Yapılandırması
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-password'
```

### Statik Dosyalar
```bash
python manage.py collectstatic
```

## Lisans

Bu proje MIT lisansı altında lisanslanmıştır.

## Destek

Herhangi bir sorun veya öneri için lütfen issue oluşturun.

## Katkıda Bulunma

1. Fork yapın
2. Feature branch oluşturun (`git checkout -b feature/amazing-feature`)
3. Commit yapın (`git commit -m 'Add amazing feature'`)
4. Push yapın (`git push origin feature/amazing-feature`)
5. Pull Request oluşturun
