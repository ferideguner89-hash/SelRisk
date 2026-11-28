# SelRisk sistem mimarisi

SelRisk, Bulut Bilişim ve Sanallaştırma dersi için geliştirilen bir sel riski izleme uygulamasıdır. İstasyonların ölçümlerini, risk düzeylerini ve uyarılarını web arayüzünde sunar. Risk değerlendirmesi eğitim amaçlı, eşik tabanlı bir hesaplamadır.

## 1. Mevcut sistem mimarisi

```mermaid
flowchart TD
    UI["Kullanıcı tarayıcısı<br/>React uygulaması"]
    OSM["OpenStreetMap<br/>Harita karoları"]

    subgraph HOST["Yerel Docker sunucusu"]
        subgraph COMPOSE["Docker Compose · selrisk projesi"]
            NG["frontend<br/>Nginx · TCP 8080"]
            subgraph BE["backend · TCP 8000"]
                API["FastAPI / Uvicorn"]
                RISK["Risk hesaplama algoritması"]
            end
            DB[("db · PostgreSQL 17<br/>TCP 5432")]
            VOL[("postgres_data<br/>Kalıcı Docker volume")]

            NG <-->|"selrisk_default · HTTP /api/"| API
            API <-->|"Yerel fonksiyon çağrısı · ölçüm ve risk sonucu"| RISK
            API <-->|"selrisk_database · SQL / psycopg"| DB
            DB ---|"/var/lib/postgresql/data"| VOL
        end
    end

    UI <-->|"HTTP 127.0.0.1:8080 · React dosyaları ve JSON API"| NG
    UI <-->|"HTTPS · Harita karoları"| OSM
```

*Şekil 1. SelRisk'in mevcut Docker Compose mimarisi. Oklar bileşenler arasındaki iletişimi, PostgreSQL ile volume arasındaki çizgi ise depolama bağlantısını gösterir.*

### Bileşenler ve veri akışı

1. **Arayüzün yüklenmesi.** React uygulaması Vite ile derlenir. Çok aşamalı frontend imajı, derleme çıktısını Nginx'in `/usr/share/nginx/html` dizinine kopyalar. Nginx statik dosyaları sunar ve arayüz rotalarını `index.html` üzerinden karşılar. React tarayıcıda çalışır. Leaflet, OpenStreetMap karolarını doğrudan tarayıcıdan HTTPS ile ister. [Frontend Dockerfile](../frontend/Dockerfile) · [Nginx yapılandırması](../frontend/nginx.conf) · [Harita bileşeni](../frontend/src/components/RiskMap.tsx)
2. **İzleme verilerinin okunması.** Compose derlemesinde `VITE_API_BASE_URL=/api/v1` ayarı arayüzü API modunda başlatır. React, aynı origin üzerinden `GET /api/v1/overview` isteğini gönderir. Nginx, `/api/` isteklerini `backend:8000` adresine iletir. FastAPI, SQLAlchemy ve psycopg üzerinden PostgreSQL kayıtlarını okur ve istasyonları, ölçümleri, uyarıları ve panel özetini JSON olarak Nginx üzerinden tarayıcıya döndürür. Nginx ayrıca `/docs`, `/redoc` ve `/openapi.json` yollarını FastAPI'ye yönlendirir. [API istemcisi](../frontend/src/data/api.ts) · [Nginx yapılandırması](../frontend/nginx.conf) · [FastAPI uçları](../backend/app/main.py) · [Veritabanı bağlantısı](../backend/app/database.py)
3. **Ölçüm kaydı ve risk hesabı.** API modunda istasyon formu, ölçüm zamanını, yağış miktarını, su seviyesini ve ölçüm süresini JSON olarak `POST /api/v1/stations/{station_id}/measurements` yoluna gönderir. FastAPI girdiyi doğrular ve backend içindeki risk fonksiyonuna ölçüm değerleriyle birlikte istasyonun referans su seviyesini ve bağlantı durumunu iletir. Ölçüm ve risk değerlendirmesi, orta veya yüksek riskte oluşturulan uyarıyla birlikte tek veritabanı işleminde kaydedilir. Başarılı istek `201 Created` ile ölçümü, değerlendirmeyi ve varsa uyarıyı döndürür. [FastAPI uçları](../backend/app/main.py) · [Ölçüm ve uyarı iş mantığı](../backend/app/service.py)
4. **Yerel simülasyon.** Arayüzde simülasyon modu seçildiğinde React, izleme verilerini tarayıcıdaki sabit örnek veri kümesinden alır. Compose dışında, API adresi tanımlanmadan Vite ile başlatılan arayüz bu modda açılır. [Arayüz kaynak seçimi](../frontend/src/App.tsx) · [Simülasyon verileri](../frontend/src/data/simulation.ts) · [Proje README](../README.md)

### Risk hesaplama algoritması

Algoritma yağış hızını `yağış miktarı × 60 / süre (dakika)` ile mm/saat cinsinden, su seviyesi oranını `ölçülen su seviyesi / referans su seviyesi` olarak hesaplar. Çevrimiçi istasyonda iki göstergeden herhangi biri yüksek eşiğe ulaşırsa risk yüksek, yüksek eşik aşamasında sonuç oluşmazsa ve göstergelerden biri orta eşiğe ulaşırsa risk orta, kalan durumda risk düşüktür. Varsayılan orta ve yüksek eşikler yağış hızında sırasıyla **10 ve 25 mm/saat**, su seviyesi oranında **0,75 ve 1,0** değerleridir. Çevrimdışı istasyonda hesaplanan risk bilinmiyor olarak kaydedilir. Güncel görünümde bağlantısı kesik, ölçümü bulunmayan veya son ölçümü geçerli zaman aralığının dışında kalan istasyonun riski bilinmiyor olarak gösterilir. Varsayılan güncellik süresi 120 dakikadır. [Risk fonksiyonu](../backend/app/risk.py) · [Varsayılan ayarlar](../backend/app/config.py) · [Güncel istasyon durumu](../backend/app/service.py)

### Portlar, ağlar ve kalıcı depolama

| Bileşen | Port ve erişim | Docker ağı |
| --- | --- | --- |
| `frontend` / Nginx | Konteynerde TCP `8080`. Ana makinede varsayılan `127.0.0.1:8080`. Yayımlanan ana makine portu `SELRISK_PORT` ile değiştirilebilir. | Compose varsayılan ağı, `selrisk_default` |
| `backend` / FastAPI | Uvicorn konteynerde `0.0.0.0:8000` adresini dinler. Nginx için hedef `backend:8000`. Ana makineye port yayımlanmaz. | `selrisk_default` ve `selrisk_database` |
| `db` / PostgreSQL | Backend için hedef `db:5432`, veritabanı adı `selrisk`. Ana makineye port yayımlanmaz. | Yalnızca `internal: true` olarak tanımlanan `selrisk_database` |

`selrisk_default` ve `selrisk_database` adları, Compose dosyasındaki `selrisk` proje adıyla oluşturulur. Uygulama servisleri birbirlerine servis adları üzerinden bağlanır. Nginx, backend adresini çözümlemek için Docker DNS sunucusu `127.0.0.11` adresini kullanır. Backend, PostgreSQL sağlık kontrolü başarılı olduktan sonra başlatılır. Backend konteyneri önce Alembic şema değişikliklerini uygular ve örnek verileri yükler, ardından Uvicorn'u çalıştırır. Frontend servisi de backend sağlık kontrolünün sonucunu bekler. [Compose yapılandırması](../compose.yaml) · [Nginx yapılandırması](../frontend/nginx.conf) · [Backend Dockerfile](../backend/Dockerfile)

PostgreSQL veri dizini `/var/lib/postgresql/data`, Compose içindeki `postgres_data` adlı volume'a bağlanır. Varsayılan proje adıyla Docker'daki volume adı `selrisk_postgres_data` olur. Bölgeler, istasyonlar, ölçümler, risk değerlendirmeleri ve uyarılar PostgreSQL'de saklanır. Volume korunduğu sürece veriler konteyner durdurulduğunda ve yeniden oluşturulduğunda korunur. [Compose yapılandırması](../compose.yaml) · [Veritabanı modelleri](../backend/app/models.py) · [Proje README](../README.md)

## 2. AWS EC2 bulut dağıtımı

SelRisk uygulaması 28 Kasım 2026 tarihinde AWS EC2
sanal sunucusuna başarıyla dağıtılmıştır.

### Bulut altyapısı

| Özellik | Değer |
| --- | --- |
| Bulut sağlayıcısı | Amazon Web Services |
| Hizmet | Amazon EC2 |
| Bölge | eu-north-1 (Stockholm) |
| Sunucu adı | selrisk-server |
| Sunucu tipi | t3.small |
| İşletim sistemi | Ubuntu 24.04.5 LTS |
| İşlemci | 2 vCPU |
| RAM | 1,9 GiB |
| Dosya sistemi kapasitesi | 19 GiB |
| Konteyner teknolojisi | Docker ve Docker Compose |
| Erişim yöntemi | SSH tüneli |

### Bulut mimarisi ve ağ topolojisi

```mermaid
flowchart TD
    CLIENT["Windows kullanıcı bilgisayarı<br/>Chrome - localhost:8081"]
    SSH["SSH tüneli<br/>TCP 22"]
    OSM["OpenStreetMap"]

    subgraph AWS["AWS - eu-north-1"]
        subgraph EC2["EC2 t3.small - Ubuntu"]
            HOST["127.0.0.1:8080"]

            subgraph COMPOSE["Docker Compose"]
                WEB["Frontend - Nginx<br/>TCP 8080"]
                API["Backend - FastAPI<br/>TCP 8000"]
                RISK["Risk hesaplama algoritması"]
                DB[("PostgreSQL 17<br/>TCP 5432")]
                VOL[("selrisk_postgres_data")]

                WEB <-->|"selrisk_default - HTTP"| API
                API <--> RISK
                API <-->|"selrisk_database - SQL"| DB
                DB --- VOL
            end

            HOST <--> WEB
        end
    end

    CLIENT <-->|"Yerel port 8081"| SSH
    SSH <-->|"Şifreli SSH bağlantısı"| HOST
    CLIENT <-->|"HTTPS"| OSM
```

*Şekil 2. SelRisk uygulamasının AWS EC2 üzerinde
gerçekleştirilen bulut dağıtımı ve ağ topolojisi.*

### Sanallaştırma yaklaşımı

Projede iki sanallaştırma katmanı kullanılmaktadır:

- AWS EC2 ile sanal makine tabanlı altyapı.
- Docker ile konteyner tabanlı işletim sistemi
  seviyesinde sanallaştırma.

Frontend, backend ve PostgreSQL ayrı konteynerlerde
çalıştırılmaktadır. Servislerin başlatılması,
bağımlılıkları, ağ bağlantıları ve kaynak sınırları
Docker Compose ile yönetilmektedir.

### Ağ güvenliği ve kullanıcı erişimi

Frontend servisi EC2 sunucusunun 127.0.0.1:8080
adresine bağlıdır. Backend ve PostgreSQL portları
doğrudan dış ağa yayımlanmamaktadır.

Kullanıcı bilgisayarından SSH yerel port yönlendirmesi
kullanılarak uygulamaya erişilmektedir.

Windows PowerShell üzerinden örnek bağlantı:

```powershell
ssh -i "$HOME\Downloads\sel-risk-key.pem" -N -L 8081:127.0.0.1:8080 ubuntu@EC2_PUBLIC_IP
```

EC2_PUBLIC_IP alanı sunucunun güncel genel IPv4
adresiyle değiştirilmelidir.

SSH bağlantısı açıkken uygulamaya
http://localhost:8081 adresinden erişilebilir.

Özel SSH anahtarı GitHub deposunda paylaşılmaz.

### Kalıcı veri depolama

PostgreSQL verileri EC2 sunucusunda bulunan
selrisk_postgres_data adlı Docker volume içerisinde
saklanmaktadır.

Volume korunduğu sürece konteynerlerin durdurulması
ve yeniden oluşturulması veri kaybına neden olmaz.

### Dağıtımın doğrulanması

- EC2 sunucusuna SSH bağlantısı sağlanmıştır.
- Üç Docker konteyneri sağlıklı durumda çalıştırılmıştır.
- Frontend ve backend HTTP erişimi doğrulanmıştır.
- Tarayıcı üzerinden uygulamaya erişilmiştir.
- Yeni ölçüm kaydedilmiş ve risk değerlendirmesi yapılmıştır.
- Kaydedilen ölçüm istasyon envanterinde görüntülenmiştir.
- HTTP performansı, hata oranı, CPU ve RAM tüketimi
  ölçülmüştür.

Ayrıntılı deneysel sonuçlar:
[AWS performans ve işlevsellik testleri](aws-performans-testleri.md).

Uygulama eğitim amaçlıdır. Gerçek zamanlı sel tahmini
veya operasyonel erken uyarı hizmeti sunmaz.
