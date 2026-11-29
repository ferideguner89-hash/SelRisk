# SelRisk – Bulut Tabanlı Sel Riski İzleme Sistemi

Kocaeli Üniversitesi Bilişim Sistemleri Mühendisliği Bölümü, TBL345 – Bulut Bilişimde Sanallaştırma Teknolojilerine Giriş dersi kapsamında geliştirilmiştir.

SelRisk, yağış ve akarsu seviyesi ölçümlerinin merkezi bir web arayüzünde izlenmesini, eşik tabanlı risk değerlendirmelerinin yapılmasını ve uyarı kayıtlarının PostgreSQL veri tabanında saklanmasını sağlar. Projenin amacı, bu işlevleri bulut altyapısı ve sanallaştırma teknolojileriyle bütünleştirmektir.

Sistem örnek ve elle girilen ölçümlerle çalışır; gerçek zamanlı sel tahmini veya resmî erken uyarı hizmeti sunmaz.

## Proje özellikleri

- Genel izleme paneli, bölgesel risk haritası ve veri analizi grafikleri
- İstasyon envanteri, bağlantı durumu ve yeni ölçüm kaydı
- Yağış hızı ve su seviyesi oranına göre otomatik risk sınıflandırması (düşük, orta, yüksek, belirsiz)
- Bölge, tarih ve risk seviyesine göre uyarı filtreleme

## Kullanılan teknolojiler

| Katman | Teknolojiler |
| --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS, Leaflet, OpenStreetMap |
| Backend | Python, FastAPI, SQLAlchemy, Alembic |
| Veri tabanı | PostgreSQL 17 |
| Web sunucusu | Nginx |
| Bulut ve sanallaştırma | AWS EC2, Ubuntu, Docker, Docker Compose |

## Bulut dağıtımı ve sistem mimarisi

Uygulama ve veri tabanı 28 Kasım 2026 tarihinde AWS EC2 sanal makinesinde üç ayrı Docker konteyneri olarak çalıştırılmıştır. EC2 sunucu sanallaştırmasını, Docker ise uygulamaların birbirinden yalıtılmış ortamlarda çalışmasını sağlar.

| Altyapı | Özellik |
| --- | --- |
| AWS bölgesi | eu-north-1 (Stockholm) |
| Sunucu | t3.small – 2 vCPU, 1,9 GiB RAM (işletim sisteminde görülen toplam) |
| İşletim sistemi | Ubuntu 24.04.5 LTS |
| Kalıcı depolama | `selrisk_postgres_data` Docker volume |

```mermaid
flowchart LR
    U["Tarayıcı · localhost:8081"] <--> T["SSH yerel port yönlendirmesi"]
    subgraph EC2["AWS EC2 · Ubuntu"]
        H["127.0.0.1:8080"]
        subgraph C["Docker Compose"]
            N["Nginx / Frontend"] <-->|"HTTP"| A["FastAPI / Risk algoritması"]
            A <-->|"SQL"| D[("PostgreSQL")]
            D --- V[("Docker volume")]
        end
        H <--> N
    end
    T <-->|"SSH · TCP 22"| H
```

Frontend yalnızca sunucunun yerel adresinde yayımlanır. Backend ve veri tabanı portları doğrudan dış ağa açılmaz. Bulut erişimi ve ağ yapılandırması için [sistem mimarisi](docs/sistem-mimarisi.md) dokümanına bakın.

## Uygulama ekran görüntüleri

AWS üzerinde API · PostgreSQL modunda alınmıştır.

### Genel izleme paneli

![SelRisk genel izleme paneli](docs/screenshots/dashboard.png)

### İzleme istasyonları

![SelRisk istasyon envanteri ve ölçüm kayıtları](docs/screenshots/stations.png)

### Risk ve uyarılar

![SelRisk risk ve uyarılar sayfası](docs/screenshots/warnings.png)

## Çalıştırma

### Docker Compose

Docker Engine veya Docker Desktop (Linux konteyner modu) ile proje kök dizininde aşağıdaki komutları sırasıyla çalıştırın:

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

Backend başlangıçta Alembic ile veri tabanı şemasını günceller ve örnek verileri yükler. Servisleri verileri koruyarak durdurmak için `docker compose stop` kullanın.

8080 portu doluysa başlatmadan önce PowerShell'de `$env:SELRISK_PORT = '8081'` ayarlayın ve bağlantı adresini buna göre değiştirin.

### Frontend geliştirme

Node.js 20.19+ (20 serisi) veya 22.12+ ve npm gereklidir.

```powershell
cd frontend
npm ci
npm run dev
```

Varsayılan adres: [http://localhost:5173](http://localhost:5173).

Bu yöntem tek başına yerel simülasyon modunu başlatır. Harita katmanı için internet bağlantısı gerekir.

API yapılandırması ve backend test komutları [Backend kılavuzunda](backend/README.md) açıklanmıştır. Frontend kontrolleri `npm run lint` ve `npm run build` ile yapılabilir.

## Testler ve deneysel sonuçlar

Yerel ortamda risk algoritması ve PostgreSQL entegrasyonunu kapsayan 16 yazılım testi başarıyla tamamlanmıştır. Ayrıca 90 ardışık GET isteğinin tamamı başarılı olmuş, birleşik p95 yanıt süresi 16,516 ms olarak ölçülmüştür.

### AWS HTTP performansı

| Test | Ortalama yanıt süresi |
| --- | ---: |
| Frontend – tek istek | 0,784 ms |
| Frontend – 100 ardışık istek | 0,640 ms |
| Frontend – 100 istek, eş zamanlılık 10 | 4,754 ms |
| Backend – tek istek | 8,879 ms |
| Backend – 100 istek, eş zamanlılık 10 | 117,216 ms |

### Kaynak tüketimi ve işlevsellik

| Ölçüm | Sonuç |
| --- | ---: |
| Durum kodu kaydedilen HTTP performans testlerinde hata oranı | %0 |
| Normal durumda toplam konteyner RAM kullanımı | 98,844 MiB |
| Yük altında toplam konteyner RAM kullanımı | 112,822 MiB |
| Yük altında backend CPU kullanımı | %73,74 |
| Ölçüm kaydetme ve risk değerlendirmesi | Başarılı |

HTTP testleri EC2 sunucusu içinde `/` ve `/api/v1/dashboard` uçlarında yapılmıştır; internet ve SSH gecikmesi dahil değildir. CPU ve RAM değerleri anlık ölçümlerdir.

Ayrıntılı test yöntemleri, değerlendirmeler ve sınırlılıklar ilgili test dokümanlarında açıklanmıştır.

## Proje yapısı

- `frontend/` – Web arayüzü ve Nginx yapılandırması
- `backend/` – API, risk algoritması, veri tabanı modelleri ve testler
- `compose.yaml` – Konteyner, ağ, kaynak sınırları ve depolama yapılandırması
- `docs/` – Teknik ve akademik dokümantasyon

## Proje dokümantasyonu

| Doküman | İçerik |
| --- | --- |
| [Sistem mimarisi](docs/sistem-mimarisi.md) | Yerel ve AWS mimarisi, ağ topolojisi |
| [Risk algoritması](docs/risk-algoritmasi.md) | Akış şeması, sözde kod, UML durum diyagramı |
| [Veri tabanı ERD](docs/veritabani-erd.md) | Varlık-ilişki diyagramı |
| [Literatür taraması](docs/literatur-taramasi.md) | Akademik çalışmalar, karşılaştırma ve kaynakça |
| [Yerel performans testleri](docs/yerel-performans-testleri.md) | Yerel ortam deneysel sonuçları |
| [AWS performans testleri](docs/aws-performans-testleri.md) | Bulut ortamı performans ve işlevsellik testleri |

## Lisans ve atıflar

Panel ve uygulama yerleşimi [TailAdmin Free React](https://github.com/TailAdmin/free-react-tailwind-admin-dashboard/tree/486ed748b21e032a4432effeca4ef3684fa223d3) bileşenlerinden uyarlanmıştır. Telif bildirimi ve MIT lisansı [frontend/LICENSE-TailAdmin.md](frontend/LICENSE-TailAdmin.md) dosyasındadır.

Harita Leaflet ile gösterilir; OpenStreetMap katkıcılarına atıf haritada yer alır.
