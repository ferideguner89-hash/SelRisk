# SelRisk PostgreSQL varlık-ilişki diyagramı

Bu diyagram, SelRisk’in istasyon izleme verilerini saklayan beş uygulama tablosunu ve PostgreSQL şemasının zorunlu kıldığı ilişki çokluklarını gösterir. Tablo ve sütun adları kaynak koddaki biçimleriyle verilmiştir. [SQLAlchemy modelleri](../backend/app/models.py) · [Alembic şema tanımı](../backend/migrations/versions/0001_monitoring.py)

```mermaid
erDiagram
    regions ||..o{ stations : "istasyon içerir"
    stations ||..o{ measurements : "ölçüm içerir"
    measurements ||..o| risk_assessments : "değerlendirmeye temel olur"
    risk_assessments ||..o| alerts : "uyarıya temel olur"

    regions {
        varchar(40) id PK
        varchar(120) name UK
    }

    stations {
        varchar(40) id PK
        varchar(40) region_id FK
        varchar(120) name
        float latitude
        float longitude
        float reference_water_m
        boolean connected
    }

    measurements {
        varchar(36) id PK
        varchar(40) station_id FK
        timestamptz observed_at
        float rain
        float water
        integer duration_minutes
    }

    risk_assessments {
        varchar(36) id PK
        varchar(36) measurement_id FK, UK
        varchar(12) level
        varchar(400) reason
        float rain_rate
        float water_ratio
        timestamptz created_at
    }

    alerts {
        varchar(36) id PK
        varchar(36) assessment_id FK, UK
        varchar(200) title
        timestamptz created_at
    }
```

*Şekil. SelRisk PostgreSQL şemasının varlık-ilişki diyagramı. PK birincil anahtarı, FK yabancı anahtarı, UK benzersizlik kısıtını gösterir. Kesikli çizgiler, yabancı anahtarın bağlı tablonun birincil anahtarına dahil olmadığı ilişkileri gösterir.*

## Tabloların görevleri

| Tablo | Görevi |
| --- | --- |
| `regions` | İzleme bölgelerini ve benzersiz bölge adlarını saklar. |
| `stations` | İstasyonun bağlı olduğu bölgeyi, adını, coğrafi koordinatlarını, metre cinsinden referans su seviyesini ve bağlantı durumunu saklar. |
| `measurements` | Bir istasyonun belirli bir zamanda kaydedilen yağış miktarını, su seviyesini ve dakika cinsinden ölçüm süresini saklar. |
| `risk_assessments` | Bir ölçümden hesaplanan risk düzeyini, değerlendirme gerekçesini, yağış hızını, su seviyesi oranını ve değerlendirme zamanını saklar. |
| `alerts` | Bir risk değerlendirmesine bağlı uyarının başlığını ve oluşturulma zamanını saklar. |

## İlişkiler ve çokluklar

| İlişki | Üst kayıt başına bağlı kayıt | Bağlı kayıt başına üst kayıt |
| --- | --- | --- |
| Bölge – istasyon | Bir bölgenin sıfır veya daha fazla istasyonu olabilir. | Her istasyon tam olarak bir bölgeye bağlıdır. |
| İstasyon – ölçüm | Bir istasyonun sıfır veya daha fazla ölçümü olabilir. | Her ölçüm tam olarak bir istasyona bağlıdır. |
| Ölçüm – risk değerlendirmesi | Bir ölçümün sıfır veya bir risk değerlendirmesi olabilir. | Her değerlendirme tam olarak bir ölçüme bağlıdır. |
| Risk değerlendirmesi – uyarı | Bir değerlendirmenin sıfır veya bir uyarısı olabilir. | Her uyarı tam olarak bir değerlendirmeye bağlıdır. |

Dört yabancı anahtarın tamamı `NOT NULL` olarak tanımlanır. `risk_assessments.measurement_id` ve `alerts.assessment_id` alanlarındaki `UNIQUE` kısıtları, ilgili üst kayıt için en fazla bir bağlı kayda izin verir. Uygulamanın ölçüm kayıt akışı her yeni ölçümle birlikte bir risk değerlendirmesi oluşturur ve yalnızca orta ya da yüksek risk düzeyinde uyarı oluşturur. [Alembic şema tanımı](../backend/migrations/versions/0001_monitoring.py) · [Ölçüm kayıt mantığı](../backend/app/service.py)

## Veri bütünlüğü

- `regions.name` tek başına benzersizdir. `measurements` tablosunda `(station_id, observed_at)` birleşik benzersizlik kısıtı aynı istasyon ve gözlem zamanı için ikinci bir ölçüm kaydını engeller.
- `CHECK` kısıtları istasyon koordinatlarını, referans su seviyesini ve ölçüm değerlerini tanımlanan aralıklarla sınırlar. Risk düzeyi `low`, `medium`, `high` veya `unknown` değerlerinden birini alır. [Alembic şema tanımı](../backend/migrations/versions/0001_monitoring.py)
