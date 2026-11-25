# SelRisk API ve PostgreSQL

SelRisk eğitim projesinin ölçüm kayıt servisi. API, PostgreSQL'deki örnek ve elle girilmiş kayıtları sunar. Risk değerlendirmesi ve uyarılar eğitim amaçlıdır.

## Yerel kurulum (Windows / PowerShell)

Python 3.11+ ve çalışan bir PostgreSQL sunucusu gerekir. PostgreSQL yönetici oturumunda uygulama için bir rol ve veritabanı oluşturun. `\password` komutu parolayı terminalde gizli olarak ister.

```sql
CREATE ROLE selrisk LOGIN;
\password selrisk
CREATE DATABASE selrisk OWNER selrisk;
```

Proje kökünden:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

`.env` içindeki `SELRISK_DATABASE_URL` değerini düzenleyin. Parolanın URL özel karakterlerini yüzde kodlamasıyla yazın. Ardından:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m app.seed
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Örnek veri komutu Rize çevresinde beş bölge, beş istasyon ve 69 ölçüm yükler. Örnek ölçüm zamanları ilk çalıştırmada belirlenir. Komut mevcut kayıtları güncellemeden tekrarlanabilir. Güncellik süresi dolduğunda örnek istasyonların da güncel riski belirsiz olur. Yeni güncel ölçümler arayüzden veya API'den eklenebilir.

API belgesi [Swagger UI](http://127.0.0.1:8000/docs), [ReDoc](http://127.0.0.1:8000/redoc) ve [OpenAPI JSON](http://127.0.0.1:8000/openapi.json) üzerinden erişilebilir.

Frontend için ayrı bir terminalde proje kökünden `cd frontend`, `npm ci`, `Copy-Item .env.example .env.local` ve `npm run dev` komutlarını çalıştırın. Tarayıcıda [SelRisk](http://localhost:5173) adresini açın. API adresini `VITE_API_BASE_URL` ayarlar. Backend, varsayılan Vite adreslerine CORS izni verir. Farklı bir origin için `SELRISK_ORIGINS` değerini JSON dizisi olarak ayarlayın.

## API uçları

Tüm yolların öneki `/api/v1`. Kimlikler metindir. Ölçümler gözlem zamanına göre artan sırada döner. Uyarılar oluşturulma zamanına göre yeniden eskiye sıralanır.

| Yöntem | Yol | İşlev |
|---|---|---|
| GET | `/regions` | Bölgeler |
| GET | `/stations` | İstasyonlar, koordinatlar, su referansı ve güncel risk |
| GET | `/stations/{station_id}/measurements` | İstasyonun ölçüm geçmişi |
| POST | `/stations/{station_id}/measurements` | Ölçüm, risk kaydı ve varsa uyarıyı tek işlemde kaydeder |
| GET | `/alerts?station_id=SR-01` | Uyarı geçmişi ve güncel aktiflik. Filtre isteğe bağlıdır. |
| GET | `/risk-assessments?station_id=SR-01` | Risk geçmişi ve değerlendirme gerekçesi. Filtre isteğe bağlıdır. |
| GET | `/dashboard` | Son ölçüm gününün en yüksek değerleri, aktif uyarı ve izlenen bölge sayısı |
| GET | `/overview` | Beş sayfanın kullandığı istasyon, ölçüm, uyarı ve özet görünümü |

Ölçüm gövdesi örneği. Deneme sırasında `observedAt` alanına geçmişteki güncel bir saat yazın.

```json
{
  "observedAt": "2026-11-22T09:30:00+03:00",
  "durationMinutes": 60,
  "rain": 26.5,
  "water": 1.4
}
```

`rain` ölçüm süresince biriken mm, `water` metre, `durationMinutes` tam dakika cinsindendir. Kabul edilen aralıklar sırasıyla 0–10000, 0–1000 ve 1–1440'tır. Bunlar giriş doğrulama sınırlarıdır. Zaman damgası saat dilimli ISO 8601 biçiminde, 1970-01-01 UTC ile kayıt anı arasında olmalıdır. API zamanları UTC olarak saklar. Tablolardaki `date` ve `time` alanları İstanbul saatine göre gösterilir.

Başarılı kayıt `201` ile `measurement`, `assessment` ve `alert` alanlarını döndürür. `alert` boş olabilir. Bilinmeyen istasyon `404`, aynı istasyon ve gözlem anı için ikinci kayıt `409`, doğrulama hatası `422` ve veritabanı erişim hatası `503` döndürür.

## Eğitim amaçlı risk kuralları

Yağış hızı `toplam mm × 60 / süre (dakika)`, su seviyesi oranı `ölçülen metre / istasyon referansı` olarak hesaplanır. İlk dönüşüm farklı süreleri saatlik birime getirir. İkincisi su seviyesini her istasyonun kendi referansıyla karşılaştırır. İki göstergeden yüksek olan risk seviyesi seçilir. Sınır değerleri ilgili sınıfa dahildir.

| Risk | Saatlik yağış | Su seviyesi / referans |
|---|---:|---:|
| Yüksek | ≥ 25 mm/saat | veya ≥ 1,00 |
| Orta | ≥ 10 mm/saat | veya ≥ 0,75, yüksek risk koşulu oluşmadıysa |
| Düşük | < 10 mm/saat | ve < 0,75 |
| Belirsiz (güncel durum) | Çevrimdışı istasyon, ölçüm yok veya son ölçüm 120 dakikadan eski | |

Eşikler `SELRISK_RAIN_MEDIUM`, `SELRISK_RAIN_HIGH`, `SELRISK_WATER_MEDIUM`, `SELRISK_WATER_HIGH` ve `SELRISK_FRESHNESS_MINUTES` ile ayarlanır. Varsayılanlar bilimsel olarak doğrulanmış sel tahmin eşikleri değildir. Yapılandırma değişikliği yeni risk kayıtlarına uygulanır. Her değerlendirmede kullanılan hesaplanmış değerler ve gerekçe kaydedilir.

Orta ve yüksek değerlendirmelerde her ölçüm için bir uyarı üretilir. Uyarı, istasyon çevrimiçiyken ve ilgili ölçüm istasyonun en yeni, güncel ölçümüyken aktiftir. Geçmişe dönük ölçümler değerlendirme ve gerekirse geçmiş uyarı oluşturur. Daha yeni bir ölçümün riskini değiştirmez. Çevrimdışı istasyona kaydedilen ölçümün değerlendirmesi belirsizdir. Güncellik süresi geçmiş risk kayıtlarını değiştirmez.

## Testler

Ayrı bir PostgreSQL test veritabanı oluşturun. Test rolü bu veritabanında şema oluşturabilmelidir. Testler kendi şemalarını oluşturup kaldırır.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
$env:SELRISK_TEST_DATABASE_URL = 'postgresql+psycopg://selrisk:PAROLA@127.0.0.1:5432/selrisk_test'
.\.venv\Scripts\python.exe -m pytest -q
```

Test URL'si verilmezse risk birim testleri çalışır ve PostgreSQL testleri atlanır. Senaryolar eşik sınırlarını, ölçüm süresi ve su referansı etkisini, yapılandırmayı, eski/eksik ölçümleri, çevrimdışı istasyonu, geçersiz girişleri, tekrar kayıtları, kayıt ilişkilerini, migration geri alma ve yeniden uygulamayı ve örnek verinin tekrarlanabilirliğini kapsar.
