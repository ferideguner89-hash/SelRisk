# SelRisk – Bulut Tabanlı Sel Riski İzleme Sistemi

Kocaeli Üniversitesi Bilişim Sistemleri Mühendisliği Bölümü, TBL345 – Bulut Bilişimde Sanallaştırma Teknolojilerine Giriş dersi için geliştirilmiştir.

SelRisk, yağış ve su seviyesi ölçümlerinin web üzerinden izlenmesini, eşik tabanlı risk değerlendirmesi yapılmasını ve uyarıların PostgreSQL veri tabanında saklanmasını sağlar. Uygulama eğitim amaçlıdır; gerçek sel tahmini yapmaz ve resmi erken uyarı sistemi yerine kullanılamaz.

## Proje özellikleri

- Genel izleme paneli, istasyon envanteri, harita, analiz grafikleri ve uyarılar
- Yağış ve su seviyesi ölçümü ekleme, otomatik risk sınıflandırma
- Düşük, orta, yüksek ve belirsiz risk durumları
- Yerel simülasyon ve API · PostgreSQL veri modları
- Docker Compose ile servis yönetimi ve kalıcı veri depolama

## Uygulama ekran görüntüleri

### Genel izleme paneli

![SelRisk genel izleme paneli](docs/screenshots/dashboard.png)

### İzleme istasyonları

![SelRisk istasyon envanteri ve ölçüm kayıtları](docs/screenshots/stations.png)

### Risk ve uyarılar

![SelRisk risk ve uyarılar sayfası](docs/screenshots/warnings.png)

## Kullanılan teknolojiler

| Katman | Teknolojiler |
| --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS, Leaflet, OpenStreetMap |
| Backend | Python, FastAPI, SQLAlchemy, Alembic |
| Veri tabanı | PostgreSQL 17 |
| Web sunucusu | Nginx |
| Bulut ve sanallaştırma | AWS EC2, Ubuntu, Docker, Docker Compose |

## Bulut dağıtımı ve sistem mimarisi

SelRisk, 28 Kasım 2026 tarihinde AWS EC2 üzerinde başarıyla çalıştırılmıştır. Uygulama ve veri tabanı aynı sanal makinede, üç ayrı Docker konteynerinde çalışmaktadır. EC2 sunucu sanallaştırmasını, Docker ise uygulama sanallaştırmasını sağlar.

| Altyapı | Özellik |
| --- | --- |
| AWS bölgesi | eu-north-1 (Stockholm) |
| EC2 örneği | t3.small – 2 vCPU, 1,9 GiB RAM (işletim sisteminde görülen) |
| İşletim sistemi | Ubuntu 24.04.5 LTS |
| Erişim | SSH tüneli |
| Kalıcı depolama | `selrisk_postgres_data` Docker volume |

```mermaid
flowchart LR
    U["Tarayıcı"] <-->|"SSH tüneli"| N["Nginx / Frontend"]
    subgraph EC2["AWS EC2 · Docker Compose"]
        N <-->|"HTTP"| A["FastAPI / Risk algoritması"]
        A <-->|"SQL"| D[("PostgreSQL")]
        D --- V[("Docker volume")]
    end
```

Frontend, EC2 üzerinde `127.0.0.1:8080` adresine bağlıdır. Backend ve veri tabanı portları dış ağa yayımlanmaz. Uygulamaya SSH port yönlendirmesiyle erişilir. Ayrıntılar: [Sistem mimarisi ve ağ topolojisi](docs/sistem-mimarisi.md).

## Çalıştırma

### Docker Compose ile yerel kurulum

Docker Engine veya Docker Desktop (Linux konteyner modu) gereklidir. Proje kök dizininde aşağıdaki komutları sırasıyla çalıştırın:

```powershell
docker compose config --quiet
docker compose up -d --wait db
docker compose up -d --build --wait backend
docker compose build frontend
docker compose up -d --no-build --wait frontend
docker compose ps
```

- Uygulama: [http://127.0.0.1:8080](http://127.0.0.1:8080)
- API belgeleri: [Swagger UI](http://127.0.0.1:8080/docs)

Backend başlangıçta veri tabanı şemasını oluşturur/günceller ve örnek verileri yükler. Servisleri verileri koruyarak durdurmak için `docker compose stop` komutunu kullanın. 8080 portu doluysa başlatmadan önce PowerShell'de `$env:SELRISK_PORT = '8081'` ayarlanabilir.

### Yalnızca frontend (simülasyon modu)

Node.js 20.19+ (20 serisi) veya 22.12+ ve npm gereklidir.

```powershell
cd frontend
npm ci
npm run dev
```

Varsayılan adres: [http://localhost:5173](http://localhost:5173). OpenStreetMap harita katmanı için internet bağlantısı gerekir. Geliştirme ve API yapılandırması için [Backend kılavuzu](backend/README.md) bölümüne bakın. Frontend kontrolleri `npm run lint` ve `npm run build` ile çalıştırılabilir.

## Testler ve deneysel sonuçlar

### Yerel yazılım ve API testleri

Önceki yerel testlerde 16 yazılım testi başarılı olmuştur. Örnek veri üzerinde 90 ardışık GET isteği başarılı olmuş, birleşik p95 gecikme 16,516 ms olarak ölçülmüştür. Ayrıntılar: [Yerel performans testleri](docs/yerel-performans-testleri.md).

### AWS performans ve kaynak tüketimi

| Test | Ortalama yanıt süresi |
| --- | ---: |
| Frontend – tek istek | 0,784 ms |
| Frontend – 100 ardışık istek | 0,640 ms |
| Frontend – 100 istek, eş zamanlılık 10 | 4,754 ms |
| Backend – tek istek | 8,879 ms |
| Backend – 100 istek, eş zamanlılık 10 | 117,216 ms |

| Diğer ölçümler | Sonuç |
| --- | ---: |
| Durum kodu kaydedilen HTTP performans testlerinde hata oranı | %0 |
| Normal durumda toplam konteyner RAM kullanımı | 98,844 MiB |
| Yük altında toplam konteyner RAM kullanımı | 112,822 MiB |
| Yük altında backend CPU kullanımı | %73,74 |
| Ölçüm kaydetme ve risk değerlendirmesi | Başarılı |

HTTP testleri EC2 sunucusu içinde yapılmıştır; internet ve SSH gecikmesi dahil değildir. CPU ve RAM değerleri anlık ölçümlerdir. Ayrıntılı yöntem, sonuçlar ve sınırlılıklar [AWS performans testleri](docs/aws-performans-testleri.md) dokümanında açıklanmıştır.

## Proje yapısı ve dokümantasyon

- `frontend/` – Web arayüzü ve Nginx yapılandırması
- `backend/` – API, risk algoritması, veri tabanı modelleri, migration ve testler
- `docs/` – Mimari, modelleme, literatür ve deneysel sonuçlar
- `compose.yaml` – Konteyner, ağ, kaynak sınırları ve depolama yapılandırması

| Doküman | İçerik |
| --- | --- |
| [Sistem mimarisi](docs/sistem-mimarisi.md) | Yerel ve AWS mimarisi, ağ topolojisi |
| [Risk algoritması](docs/risk-algoritmasi.md) | Akış şeması, sözde kod, UML durum diyagramı |
| [Veri tabanı ERD](docs/veritabani-erd.md) | Varlık-ilişki diyagramı |
| [Literatür taraması](docs/literatur-taramasi.md) | Akademik çalışmalar, karşılaştırma ve kaynakça |
| [Yerel performans testleri](docs/yerel-performans-testleri.md) | Yerel ortam deneysel sonuçları |
| [AWS performans testleri](docs/aws-performans-testleri.md) | Bulut ortamı performans ve işlevsellik testleri |

## Lisans ve atıflar

Panel ve uygulama yerleşimi [TailAdmin Free React](https://github.com/TailAdmin/free-react-tailwind-admin-dashboard/tree/486ed748b21e032a4432effeca4ef3684fa223d3) bileşenlerinden uyarlanmıştır. Telif bildirimi ve MIT lisansı [frontend/LICENSE-TailAdmin.md](frontend/LICENSE-TailAdmin.md) dosyasındadır. Harita Leaflet ile gösterilir; OpenStreetMap katkıcılarına atıf haritada yer alır.
