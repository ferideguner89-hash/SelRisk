# SelRisk risk hesaplama algoritması

SelRisk, bir istasyonda kaydedilen yağış ve su seviyesi ölçümlerini eşiklere göre sınıflandırır. Algoritma eğitim amaçlıdır ve gerçek sel tahmini yapmaz.

## Ölçümden risk kaydına

```mermaid
flowchart TD
    START(["Ölçüm isteğini al"])
    VALID{"Ölçüm girdisi geçerli mi?"}
    INVALID(["422 · Geçersiz ölçüm"])
    STATION{"İstasyon bulundu mu?"}
    MISSING(["404 · İstasyon bulunamadı"])
    METRICS["Yağış hızını ve su seviyesi oranını hesapla"]
    ONLINE{"İstasyon bağlı mı?"}
    HIGH_Q{"Göstergelerden biri yüksek eşiğe<br/>ulaştı mı?"}
    MID_Q{"Göstergelerden biri orta eşiğe<br/>ulaştı mı?"}
    UNKNOWN["Bilinmiyor"]
    HIGH["Yüksek"]
    MID["Orta"]
    LOW["Düşük"]
    RECORD["Ölçüm ve gerekçeli risk değerlendirmesi<br/>kayıtlarını hazırla"]
    ALERT_Q{"Risk orta veya yüksek mi?"}
    ALERT["Değerlendirmeye bağlı uyarı kaydı oluştur"]
    SAVE["Kayıtları tek PostgreSQL işleminde yaz"]
    DUP{"Aynı istasyon ve zamanda<br/>ölçüm zaten var mı?"}
    CONFLICT(["İşlemi geri al · 409"])
    DONE(["İşlem onaylanır · 201"])

    START --> VALID
    VALID -->|Hayır| INVALID
    VALID -->|Evet| STATION
    STATION -->|Hayır| MISSING
    STATION -->|Evet| METRICS
    METRICS --> ONLINE
    ONLINE -->|Hayır| UNKNOWN
    ONLINE -->|Evet| HIGH_Q
    HIGH_Q -->|Evet| HIGH
    HIGH_Q -->|Hayır| MID_Q
    MID_Q -->|Evet| MID
    MID_Q -->|Hayır| LOW
    UNKNOWN --> RECORD
    HIGH --> RECORD
    MID --> RECORD
    LOW --> RECORD
    RECORD --> ALERT_Q
    ALERT_Q -->|Evet| ALERT
    ALERT --> SAVE
    ALERT_Q -->|Hayır| SAVE
    SAVE --> DUP
    DUP -->|Evet| CONFLICT
    DUP -->|Hayır| DONE
```

*Şekil 1. Ölçüm isteğinin doğrulanmasından risk değerlendirmesinin ve varsa uyarının PostgreSQL’e kaydedilmesine kadar izlenen akış. Şekilde kayıt yolundaki girdi, istasyon ve yinelenen ölçüm kontrolleri gösterilmiştir.*

FastAPI, `POST /api/v1/stations/{station_id}/measurements` isteğinde zaman dilimi içeren ve gelecekte olmayan bir gözlem zamanı, 0–10.000 mm aralığında yağış, 0–1.000 m aralığında su seviyesi ve 1–1.440 dakika aralığında tam sayı ölçüm süresi bekler. İstasyon bulunduğunda kayıt işlemi boyunca istasyon satırı kilitlenir. İstasyon kaydı, bağlantı durumunu ve pozitif referans su seviyesini sağlar. Ölçüm, değerlendirme ve varsa uyarı aynı işlemde kaydedilir. Aynı istasyon ve gözlem zamanına ait ikinci kayıt benzersizlik kısıtını ihlal eder. [İstek şeması](../backend/app/schemas.py) · [API kayıt yolu](../backend/app/main.py) · [Kayıt mantığı](../backend/app/service.py) · [Veritabanı kısıtları](../backend/migrations/versions/0001_monitoring.py)

## Göstergeler ve eşikler

| Gösterge | Hesaplama | Varsayılan orta eşik | Varsayılan yüksek eşik |
| --- | --- | ---: | ---: |
| Yağış hızı | Toplam yağış (mm) × 60 / ölçüm süresi (dakika) | 10 mm/saat | 25 mm/saat |
| Su seviyesi oranı | Ölçülen su seviyesi (m) / istasyonun referans su seviyesi (m) | 0,75 | 1,0 |

Yağışın saatlik hıza çevrilmesi farklı sürelerdeki ölçümlerin aynı eşiklerle karşılaştırılmasını sağlar. Örneğin 30 dakikada 12,5 mm yağış, 25 mm/saat değerine karşılık gelir. Su seviyesi oranı boyutsuzdur. Referansı 2 m olan bir istasyonda 1,5 m ölçüm, orta eşikteki 0,75 oranını verir.

Bağlı istasyonda göstergelerden biri yüksek eşiğe ulaşırsa sonuç **yüksek** (`high`) olur. Yüksek eşiklerin ikisi de karşılanmadığında göstergelerden birinin orta eşiğe ulaşması **orta** (`medium`) sonucunu verir. İki gösterge de orta eşiklerinin altındaysa sonuç **düşük** (`low`) olur. Karşılaştırmalar eşitliği içerir. İstasyon kayıt sırasında çevrimdışıysa değerlendirme **bilinmiyor** (`unknown`) olarak saklanır ve hesaplanan iki gösterge de kayda eklenir. Orta ve yüksek risk gerekçesi, seçilen düzeyin eşiğini karşılayan göstergeleri belirtir. Eşikler `SELRISK_` önekli ayarlardan değiştirilebilir ve her orta eşik karşılık gelen yüksek eşikten küçük olmalıdır. [Risk kuralları](../backend/app/risk.py) · [Varsayılan ayarlar](../backend/app/config.py)

## Türkçe sözde kod

```text
Ölçüm isteğini doğrula. Geçersizse 422 döndür.
İstasyon kaydını kilitleyerek getir. Bulunamazsa 404 döndür.

yağış_hızı ← toplam_yağış × 60 / ölçüm_süresi
su_oranı ← ölçülen_su_seviyesi / istasyon_referans_su_seviyesi

EĞER istasyon çevrimdışıysa
    risk ← bilinmiyor
    gerekçe ← istasyon kayıt sırasında çevrimdışı
DEĞİLSE EĞER yağış_hızı ≥ yüksek_yağış_eşiği VEYA su_oranı ≥ yüksek_su_eşiği
    risk ← yüksek
    gerekçe ← yüksek eşiğini karşılayan göstergeler
DEĞİLSE EĞER yağış_hızı ≥ orta_yağış_eşiği VEYA su_oranı ≥ orta_su_eşiği
    risk ← orta
    gerekçe ← orta eşiğini karşılayan göstergeler
DEĞİLSE
    risk ← düşük
    gerekçe ← iki gösterge de orta eşiklerinin altında

Ölçüm kaydını oluştur.
Ölçüme bağlı değerlendirmeye risk, gerekçe, yağış_hızı,
su_oranı ve değerlendirme zamanını ekle.

EĞER risk orta VEYA yüksek ise
    Değerlendirmeye bağlı uyarı kaydını oluştur.

Kayıtları tek işlem içinde PostgreSQL'e yaz.
Yinelenen ölçüm nedeniyle kayıt başarısızsa işlemi geri al ve 409 döndür.
Uyarı varsa güncel istasyon durumuna göre yanıttaki etkinlik bilgisini belirle.
İşlemi onayla ve 201 ile ölçümü, değerlendirmeyi ve varsa uyarıyı döndür.
```

## Kaydedilen değerlendirme ve güncel istasyon riski

**Kaydedilen risk değerlendirmesi**, ölçüm kayda alınırken mevcut bağlantı durumuna ve ölçüm değerlerine göre üretilen sonuçtur. Ölçümün yaşı bu sınıflandırmaya girmez.

**Güncel istasyon riski**, sorgu sırasında istasyonun mevcut bağlantı durumu ve gözlem zamanına göre en son ölçümü kullanılarak belirlenir. İstasyon bağlıysa, son ölçüm varsa ve ölçüm yaşı sıfır ile varsayılan **120 dakika** arasında ise, iki sınır dahil, o ölçümün kayıtlı risk düzeyi gösterilir. Bu koşullar sağlanmadığında veya son ölçümün değerlendirmesi bulunmadığında güncel risk bilinmiyor olur. Örneğin bağlı bir istasyon için 180 dakika önceki ölçüm yüksek risk ve uyarı kaydı üretebilir. Bu ölçüm istasyonun son ölçümü olsa bile güncel risk bilinmiyor olur ve uyarı etkin görünmez. Uyarı, güncel risk orta veya yüksek olduğunda ve uyarının değerlendirmesi son ölçüme ait olduğunda etkin gösterilir. [Güncellik kuralı](../backend/app/risk.py) · [İstasyon ve uyarı durumu](../backend/app/service.py) · [API testleri](../backend/tests/test_api.py)

## Doğrulama kapsamı

Birim testleri eşiklere eşit değerleri, ölçüm süresine ve referans seviyesine göre normalleştirmeyi, özel eşikleri, çevrimdışı durumu ve güncellik sınırını kapsar. PostgreSQL kullanan API testleri ölçüm, değerlendirme ve uyarı kayıtlarını, yinelenen ölçümü, eski ölçümü ve gözlem zamanı sırasından farklı gelen kayıtları kontrol eder. [Birim testleri](../backend/tests/test_risk.py) · [API testleri](../backend/tests/test_api.py)
## UML durum diyagramı

İstasyonun güncel risk durumu; bağlantı durumu,
son ölçümün güncelliği ve kayıtlı risk değerlendirmesine
göre belirlenir.

```mermaid
stateDiagram-v2
    state "Belirsiz" as Unknown
    state "Düşük risk" as Low
    state "Orta risk" as Medium
    state "Yüksek risk" as High
    state Decision <<choice>>

    [*] --> Decision

    Decision --> Unknown: Çevrimdışı veya güncel ölçüm yok
    Decision --> Low: Güncel değerlendirme düşük
    Decision --> Medium: Güncel değerlendirme orta
    Decision --> High: Güncel değerlendirme yüksek

    Unknown --> Decision: Durumu yeniden değerlendir
    Low --> Decision: Durumu yeniden değerlendir
    Medium --> Decision: Durumu yeniden değerlendir
    High --> Decision: Durumu yeniden değerlendir
```

*Şekil 2. SelRisk istasyon risk durumlarının UML
durum diyagramı.*

### Durumların açıklaması

| Durum | Açıklama |
| --- | --- |
| Belirsiz | İstasyon çevrimdışı veya geçerli güncel risk değerlendirmesi bulunmuyor. |
| Düşük | Her iki gösterge de orta risk eşiklerinin altında. |
| Orta | En az bir gösterge orta risk eşiğine ulaşıyor, yüksek risk eşiğine ulaşmıyor. |
| Yüksek | En az bir gösterge yüksek risk eşiğine ulaşıyor. |

Varsayılan ölçüm güncellik süresi 120 dakikadır.
Orta ve yüksek riskli ölçümler için uyarı kaydı
oluşturulur. Uyarının etkinliği güncel istasyon
durumuna göre belirlenir.

Diyagram, eğitim amaçlı risk sınıflandırma mantığını
temsil etmektedir.