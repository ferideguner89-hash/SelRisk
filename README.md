# SelRisk

Bulut Bilişim ve Sanallaştırma dersi için geliştirilen sel riski izleme uygulaması. Arayüz sabit örnek verileri veya FastAPI üzerinden PostgreSQL kayıtlarını gösterir. Risk değerlendirmesi eğitim amaçlıdır.

## Yerelde çalıştırma

Node.js 20.19+ veya 22.12+ ve npm ile proje kökünden aşağıdaki komutları çalıştırın.

```powershell
cd frontend
npm ci
npm run dev
```

Terminalde gösterilen adresi açın. Varsayılan adres `http://localhost:5173`. OpenStreetMap harita katmanı için internet bağlantısı gerekir.

Bu kurulum yerel simülasyonla başlar. PostgreSQL kurulumu, migration, örnek veri komutu ve API uçları için [Backend kılavuzu](backend/README.md) bölümünü izleyin. Backend çalışırken üst menüden **API · PostgreSQL** seçilebilir. `frontend/.env.local` içinde `VITE_API_BASE_URL` tanımlandığında uygulama API modunda açılır. API modunda **İzleme İstasyonları** sayfasından yeni ölçüm girilebilir.

```powershell
npm run lint
npm run build
```

Üretim çıktısı `frontend/dist/` dizinine yazılır. Statik sunucuda doğrudan sayfa adreslerinin açılması için bilinmeyen uygulama yollarını `index.html` dosyasına yönlendirin.

## Klasör yapısı

- `frontend/src/pages/` beş arayüz sayfasını içerir.
- `frontend/src/components/` kart, harita, grafik, risk etiketi ve tablo bileşenlerini içerir.
- `frontend/src/data/monitoring.ts` istasyon, ölçüm ve uyarı veri modellerini tanımlar.
- `frontend/src/data/simulation.ts` sabit tarayıcı verilerini, `frontend/src/data/api.ts` sunucu bağlantısını sağlar.
- `backend/app/` FastAPI, SQLAlchemy modelleri, risk kuralları ve örnek veri komutunu içerir.
- `backend/migrations/` veritabanı şeması değişikliklerini, `backend/tests/` risk ve PostgreSQL testlerini içerir.

## Docker Compose ile yerel geliştirme

Docker Engine Linux konteyner modundayken proje kökünden servisleri sırayla başlatın. Backend açılırken Compose veritabanına Alembic şemasını uygular ve örnek verileri yükler.

```powershell
docker compose config --quiet
docker compose up -d --wait db
docker compose up -d --build --wait backend
docker compose build frontend
docker compose up -d --no-build --wait frontend
docker compose ps
```

Uygulama [127.0.0.1:8080](http://127.0.0.1:8080) adresinde API modunda açılır. Üst menüden simülasyon moduna geçilebilir. API belgelerine [Swagger UI](http://127.0.0.1:8080/docs) üzerinden erişilir. 8080 doluysa başlatmadan önce PowerShell'de `$env:SELRISK_PORT = '8081'` ayarlayın.

Üç konteynerin toplam çalışma sınırı 576 MiB RAM ve 1,75 CPU'dur. İmaj derleme aşaması ile Docker ve WSL giderleri bu sınıra dahil değildir. React derlemesi çok aşamalı imajda yapılır ve Nginx statik çıktıyı sunar. Backend tek Uvicorn worker kullanır. PostgreSQL 32 MB paylaşımlı bellek ve en fazla 20 bağlantı ile çalışır.

PostgreSQL yalnızca Compose iç ağına bağlıdır. Compose kendi `selrisk_postgres_data` volume'unu kullanır. Yereldeki PostgreSQL kurulumu bağımsızdır. `docker compose stop` servisleri durdurur ve verileri saklar. Başlatma sırasında bellek yetersizliği görülürse sonraki servise geçmeden `docker compose ps -a` ve `docker compose logs --tail 50` çıktısını kontrol edin.

## Lisans ve atıflar

Panel ve uygulama yerleşimi [TailAdmin Free React](https://github.com/TailAdmin/free-react-tailwind-admin-dashboard/tree/486ed748b21e032a4432effeca4ef3684fa223d3) bileşenlerinden uyarlanmıştır. TailAdmin telif bildirimi ve MIT lisansı [frontend/LICENSE-TailAdmin.md](frontend/LICENSE-TailAdmin.md) dosyasındadır. Harita Leaflet ile gösterilir ve OpenStreetMap katkıcılarına atıf haritada yer alır.
