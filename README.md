# DijiKargo - Kargo Yönetim Sistemi

Modern kargo yönetim sistemi Django ile geliştirilmiştir.

## Özellikler

- 📦 Sipariş oluşturma ve yönetimi
- 💰 Dinamik fiyatlandırma sistemi
- 🌍 Çoklu para birimi desteği (USD, EUR, TRY)
- 📄 PDF fatura oluşturma
- 📧 Otomatik e-posta gönderimi
- 👥 Bayi yönetim sistemi
- 📊 Excel export özelliği
- 🔐 Güvenli kullanıcı yönetimi

## Teknolojiler

- **Backend**: Django 4.2.25
- **Database**: SQLite (Production için PostgreSQL önerilir)
- **PDF**: ReportLab
- **Frontend**: Bootstrap 5
- **Icons**: Font Awesome

## Kurulum

### Gereksinimler
- Python 3.9+
- pip

### Adımlar

1. **Repository'yi klonlayın**:
```bash
git clone https://github.com/YOUR_USERNAME/dijikargo.git
cd dijikargo
```

2. **Virtual environment oluşturun**:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# veya
venv\Scripts\activate  # Windows
```

3. **Bağımlılıkları yükleyin**:
```bash
pip install -r requirements.txt
```

4. **Veritabanı migrasyonlarını çalıştırın**:
```bash
python manage.py migrate
```

5. **Superuser oluşturun**:
```bash
python manage.py createsuperuser
```

6. **Sunucuyu başlatın**:
```bash
python manage.py runserver
```

## Kullanım

### Admin Panel
- URL: `/admin/`
- Varsayılan kullanıcı: `admin` / `admin123`

### Sipariş Yönetimi
- URL: `/orders/`
- Bayi kullanıcıları ile giriş yapın

### Fiyatlandırma
- Admin panelinden PriceRule'ları yönetin
- Para birimi seçenekleri: USD, EUR, TRY

## Deployment

### Railway.app
1. Railway.app hesabı oluşturun
2. GitHub repository'yi bağlayın
3. Otomatik deploy

### Environment Variables
```bash
SECRET_KEY=your-secret-key
DEBUG=False
ALLOWED_HOSTS=your-domain.com
```

## API Endpoints

- `GET /` - Ana sayfa
- `GET /orders/` - Sipariş listesi
- `POST /orders/create/` - Yeni sipariş
- `GET /orders/<id>/` - Sipariş detayı
- `GET /admin/` - Admin paneli

## Katkıda Bulunma

1. Fork yapın
2. Feature branch oluşturun (`git checkout -b feature/amazing-feature`)
3. Commit yapın (`git commit -m 'Add amazing feature'`)
4. Push yapın (`git push origin feature/amazing-feature`)
5. Pull Request oluşturun

## Lisans

Bu proje MIT lisansı altında lisanslanmıştır.

## İletişim

Proje hakkında sorularınız için issue açabilirsiniz.
