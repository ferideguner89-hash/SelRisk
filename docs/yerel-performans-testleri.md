# SelRisk yerel API ve performans testleri

**Deney tarihi:** 26 Kasım 2026

**Ortam:** 8 GB RAM sınıfında Windows ana makine, Docker Desktop Linux motoru 29.8.1. Docker motoru 2 mantıksal işlemci ve yaklaşık 2,84 GiB RAM görüyor.

## 1. API ve risk algoritması testleri

Testler PostgreSQL 17 (`postgres:17-alpine`) çalıştıran geçici bir konteynerde yürütüldü. `selrisk_test` veritabanı yalnızca dinamik bir `127.0.0.1` portundan erişilebiliyordu. PostgreSQL veri dizini geçici konteynerin `tmpfs` alanındaydı. Pytest fixture’ı veritabanı gerektiren her test için benzersiz bir şema oluşturdu, Alembic migration’ını o şemaya uyguladı ve test sonunda kendi şemasını temizledi. Mevcut SelRisk veritabanı bu çalıştırmaya bağlanmadı. [Test fixture’ı](../backend/tests/conftest.py) · [API testleri](../backend/tests/test_api.py) · [Risk testleri](../backend/tests/test_risk.py)

| Test grubu | Geçen | Başarısız | Atlanan |
| --- | ---: | ---: | ---: |
| PostgreSQL kullanan API ve veri bütünlüğü testleri | 5 | 0 | 0 |
| Risk algoritması birim testleri | 11 | 0 | 0 |
| **Toplam** | **16** | **0** | **0** |

Pytest, süreyi **2,63 saniye** olarak raporladı. FastAPI test istemcisinin kullandığı `httpx` ile ilgili bir Starlette kullanımdan kaldırma uyarısı oluştu. Beş PostgreSQL testi boş panel ve OpenAPI çıktısını, ölçüm ve risk kaydını, uyarı durumunu, eski ve sıra dışı zamanlarda gelen ölçümleri, geçersiz girdileri, yinelenen ölçümü ve veritabanı kısıtlarını kapsadı.

### Kullanılan komutlar

- `docker run -d --rm --memory 192m --cpus 0.5 --tmpfs /var/lib/postgresql/data:rw,size=96m -p 127.0.0.1::5432 … postgres:17-alpine -c shared_buffers=16MB -c max_connections=10` ile geçici PostgreSQL başlatıldı. Test veritabanı ve kullanıcısı konteynere ortam değişkenleriyle, parola ise test için üretilen rastgele bir değerle verildi.
- `pg_isready` tabanlı sağlık kontrolü tamamlandıktan sonra `docker port <test-konteyneri> 5432/tcp` ile bağlanılacak adres alındı. `SELRISK_TEST_DATABASE_URL` ve `SELRISK_DATABASE_URL` yalnızca bu çalıştırmada geçici veritabanını gösterdi.
- `backend/` dizininde `.\.venv\Scripts\python.exe -B -m pytest -q -ra -p no:cacheprovider` çalıştırıldı. `docker stop <test-konteyneri>` ile geçici PostgreSQL durduruldu.

## 2. Docker performans deneyi

Deney, `compose.yaml` üzerinden `selrisk-perf-006b0e` adlı bağımsız bir Compose projesinde yürütüldü. Hazır yerel imajlar kullanıldı. Geçici Compose ek dosyası yalnızca frontend ve backend için bu imaj adlarını belirledi. Ölçümden önce konteynerdeki `main.py`, `risk.py`, `service.py`, `config.py` ve `schemas.py` dosyalarının SHA-256 özetleri çalışma alanındaki dosyalarla eşleşti. Her üç servis de sağlıklı duruma geldikten sonra ölçüm başladı. Veri kümesinde 5 istasyon, 69 ölçüm ve 37 uyarı vardı. [Compose yapılandırması](../compose.yaml) · [Örnek veri yükleyicisi](../backend/app/seed.py)

### Ölçüm yöntemi

- Windows üzerinde Python `http.client.HTTPConnection` ile `127.0.0.1:18080` adresinden Nginx’e bağlanıldı. Nginx GET isteklerini Compose ağı üzerinden FastAPI’ye iletti.
- Bir istemci istekleri sırayla ve uçları dönüşümlü kullanarak gönderdi. Her isteğin sonunda 200 ms beklendi. İstek zaman aşımı 5 saniyeydi. Her uç için önce iki ısınma isteği gönderildi. Isınma istekleri sonuç tablosuna dahil edilmedi.
- `time.perf_counter()` ile HTTP isteğinin gönderilmesinden yanıt gövdesinin tamamen okunmasına kadar geçen süre ölçüldü. Gecikme istatistikleri 2xx yanıtlar üzerinden hesaplandı. p95, sıralı ölçümlerde `ceil(0,95 × n)` sıra numarasındaki değerdir. Başarı oranı 2xx yanıtların tüm ölçümlü isteklere oranıdır. HTTP 4xx ve 5xx yanıtları ile bağlantı ve zaman aşımı hataları ayrı sayıldı.
- `docker stats --no-stream` ile ısınmadan önce bir, ölçümlü istekler sırasında üç anlık CPU ve RAM örneği alındı. Windows’ta boş fiziksel bellek kontrol edildi. Ölçüm sırasında boş belleğin 256 MiB altına inmesi, bir konteynerin kendi bellek sınırının %90’ına ulaşması, HTTP 503 veya bağlantı hatası durdurma koşuluydu.

### HTTP yanıt süreleri

| GET ucu | İstek | 2xx | HTTP hatası | Bağlantı/zaman aşımı | Başarı | Ortalama (ms) | Medyan (ms) | p95 (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `/api/v1/regions` | 30 | 30 | 0 | 0 | %100 | 5,842 | 5,918 | 7,012 |
| `/api/v1/dashboard` | 30 | 30 | 0 | 0 | %100 | 10,778 | 10,724 | 13,531 |
| `/api/v1/overview` | 30 | 30 | 0 | 0 | %100 | 14,999 | 14,607 | 19,148 |
| **Tüm uçlar** | **90** | **90** | **0** | **0** | **%100** | **10,540** | **10,724** | **16,516** |

Toplam satırındaki gecikme değerleri 90 başarılı yanıtın tamamından hesaplandı. Altı ısınma isteği de HTTP 200 döndürdü.

### Konteyner CPU ve RAM kullanımı

| Servis | Compose sınırı (CPU / RAM) | Isınma öncesi CPU | Isınma öncesi RAM (MiB) | Yük altında CPU (min–maks.) | Yük altında RAM (min–maks., MiB) | En yüksek RAM / sınır |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Frontend · Nginx | 0,25 / 64 MiB | %0,00 | 4,34 | %0,21–0,32 | 4,340–4,531 | %7,08 |
| Backend · FastAPI | 1,00 / 256 MiB | %0,18 | 108,4 | %3,25–4,47 | 108,6–109,0 | %42,59 |
| Veritabanı · PostgreSQL | 0,50 / 256 MiB | %0,03 | 51,49 | %0,78–4,27 | 52,22–52,36 | %20,45 |

CPU yüzdeleri Docker CLI’nin raporladığı değerlerdir. Yük altındaki aralıklar üç örneğin en küçük ve en büyük değerlerini gösterir. Ana makinenin isteklerden hemen önce ölçülen en düşük boş fiziksel belleği **410,4 MiB** idi. Durdurma koşullarından hiçbiri oluşmadı.

### Kullanılan komutlar

1. `docker info` ile motor sürümü ve kaynakları, `docker compose ps -a` ile mevcut projenin durumu kontrol edildi.
2. `SELRISK_PORT=18080` ayarıyla `docker compose -p selrisk-perf-006b0e -f compose.yaml -f <geçici-ek-dosya> config --quiet` çalıştırıldı. Aynı Compose seçenekleriyle `up -d --no-build --pull never --wait --wait-timeout 35 <servis>` komutu sırasıyla `db`, `backend` ve `frontend` için çalıştırıldı.
3. `Get-FileHash -Algorithm SHA256` ve konteyner içinde `sha256sum` ile backend dosyaları karşılaştırıldı. Python istemcisi proje kökünden `.\backend\.venv\Scripts\python.exe -B - 18080` komutuyla standart girdiden çalıştırıldı. İstemci `docker stats --no-stream --format "{{json .}}" <üç-konteyner>` komutuyla kaynak örneklerini topladı.
4. Deney servisleri `docker compose … stop` ile durduruldu. `docker volume ls` hem mevcut `selrisk_postgres_data` volume’unun hem de deney volume’unun korunduğunu, `docker compose ps -a` ise mevcut SelRisk servislerinin başlangıçtaki durdurulmuş durumunda kaldığını doğruladı.

## 3. Yorum ve sınırlamalar

`/overview` en yüksek gecikmeye sahip uçtu. Bu uç istasyon durumlarını, ölçümleri, uyarıları ve panel özetini tek yanıtta toplar. Deney, sorgu, JSON serileştirme ve aktarım sürelerinin göreli payını ölçmedi. FastAPI en yüksek RAM kullanımına sahip konteynerdi ve üç örnekte de 256 MiB sınırının %43’ünün altında kaldı. [API uçları](../backend/app/main.py) · [Panel veri birleştirme mantığı](../backend/app/service.py)

Sonuçlar tek bir yerel çalıştırmaya, küçük bir örnek veri kümesine ve tek istemcinin ardışık GET isteklerine aittir. İstemci gecikmesine Windows loopback bağlantısı ve Nginx üzerinden geçiş dahildir. Uzak ağ, TLS, eşzamanlı kullanıcılar, yazma yükü ve uzun süreli kullanım bu deneyin kapsamı dışındadır. Üç kaynak örneği kısa süreli sıçramaları kaçırabilir. Her uç için 30 istekle hesaplanan p95, bu çalıştırmanın örneklem değeridir.
