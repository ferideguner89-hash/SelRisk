# SelRisk AWS EC2 performans ve işlevsellik testleri

Test tarihi: 28 Kasım 2026

## 1. Test ortamı

| Özellik | Değer |
| --- | --- |
| Bulut sağlayıcısı | Amazon Web Services (AWS) |
| Bulut hizmeti | Amazon EC2 |
| Bölge | eu-north-1 (Stockholm) |
| Sunucu adı | selrisk-server |
| Sunucu tipi | t3.small |
| İşletim sistemi | Ubuntu 24.04.5 LTS |
| Sanal işlemci | 2 vCPU |
| Kullanılabilir RAM kapasitesi | 1,9 GiB |
| Dosya sistemi kapasitesi | 19 GB |
| Sanallaştırma ortamı | Amazon EC2 |
| Konteyner teknolojisi | Docker 29.1.3 |
| Docker Compose | 2.40.3 |
| Frontend | React ve Nginx |
| Backend | FastAPI |
| Veri tabanı | PostgreSQL 17 |
| Kullanıcı erişimi | SSH tüneli |

Uygulama, AWS EC2 sanal sunucusunda üç Docker konteyneri
kullanılarak çalıştırılmıştır. Frontend, backend ve veri tabanı
servislerinin sağlıklı durumda olduğu doğrulanmıştır.

## 2. Test yöntemi

HTTP performans testleri Ubuntu terminalinde curl, xargs
ve awk araçları kullanılarak gerçekleştirilmiştir.

- Tek istek yanıt süresi ölçülmüştür.
- Frontend için 100 ardışık HTTP isteği gönderilmiştir.
- Frontend ve backend için 100 istek, 10 eş zamanlı
  bağlantı ile gerçekleştirilmiştir.
- Başarılı ve başarısız HTTP istekleri değerlendirilmiştir.
- Normal durumda ve yük altında Docker kaynak tüketimi
  docker stats komutuyla ölçülmüştür.

Testler EC2 sunucusu üzerinde 127.0.0.1:8080 adresi
kullanılarak yapılmıştır. Bu nedenle ölçülen süreler
internet bağlantısı veya SSH tüneli gecikmesini içermez.

## 3. HTTP performans sonuçları

| Test | İstek sayısı | Eş zamanlılık | Başarılı | Hatalı | Ortalama yanıt süresi |
| --- | ---: | ---: | ---: | ---: | ---: |
| Frontend tek istek | 1 | 1 | 1 | 0 | 0,784 ms |
| Frontend ardışık test | 100 | 1 | 100 | 0 | 0,640 ms |
| Frontend eş zamanlı test | 100 | 10 | 100 | 0 | 4,754 ms |
| Backend tek istek | 1 | 1 | 1 | 0 | 8,879 ms |
| Backend eş zamanlı test | 100 | 10 | 100 | 0 | 117,216 ms |

Frontend testlerinde / adresi, backend testlerinde ise
/api/v1/dashboard API adresi kullanılmıştır.

Başarılı istekler HTTP 200 durum kodu döndürmüştür.

### Hata oranı

Hata oranı aşağıdaki formülle hesaplanmıştır:

Hata oranı (%) = (Hatalı istek sayısı / Toplam istek sayısı) × 100

Durum kodları kaydedilen HTTP performans testlerinde
hata oranı %0 olarak ölçülmüştür.

## 4. Normal durumda kaynak tüketimi

| Konteyner | CPU kullanımı | RAM kullanımı | RAM sınırı | RAM kullanım oranı |
| --- | ---: | ---: | ---: | ---: |
| Frontend | %0,00 | 9,094 MiB | 64 MiB | %14,21 |
| Backend | %0,15 | 66,80 MiB | 256 MiB | %26,09 |
| PostgreSQL | %0,00 | 22,95 MiB | 256 MiB | %8,96 |

Toplam konteyner RAM tüketimi: 98,844 MiB.

Sunucu genelinde yaklaşık 638 MiB RAM kullanımda,
1,2 GiB RAM ise kullanılabilir durumdadır.

## 5. Yük altında kaynak tüketimi

Backend dashboard API adresine 10 eş zamanlı bağlantı
kullanılarak 1000 HTTP isteği gönderilmiş ve istekler
sürerken kaynak tüketimi ölçülmüştür.

| Konteyner | CPU kullanımı | RAM kullanımı | RAM sınırı | RAM kullanım oranı |
| --- | ---: | ---: | ---: | ---: |
| Frontend | %2,63 | 9,742 MiB | 64 MiB | %15,22 |
| Backend | %73,74 | 67,58 MiB | 256 MiB | %26,40 |
| PostgreSQL | %19,75 | 35,50 MiB | 256 MiB | %13,87 |

Toplam konteyner RAM tüketimi: 112,822 MiB.

Bu ölçümler yük testi sırasında alınan anlık değerlerdir.
Ortalama veya maksimum kaynak tüketimini temsil etmez.

1000 istekli test kaynak tüketimi gözlemi amacıyla
gerçekleştirilmiştir. Bu testte HTTP durum kodları
ayrıca kaydedilmemiştir.

## 6. İşlevsellik testleri

| Test | Sonuç |
| --- | --- |
| EC2 sunucusuna SSH bağlantısı | Başarılı |
| Docker servislerinin başlatılması | Başarılı |
| PostgreSQL bağlantısı | Başarılı |
| Frontend HTTP erişimi | Başarılı |
| Backend API erişimi | Başarılı |
| SSH tüneli ile tarayıcı erişimi | Başarılı |
| Yeni ölçüm kaydedilmesi | Başarılı |
| Risk seviyesinin hesaplanması | Başarılı |
| Kaydedilen ölçümün tekrar görüntülenmesi | Başarılı |

### Örnek ölçüm testi

İzleme İstasyonları sayfasından eğitim amaçlı yeni
bir ölçüm girilmiştir.

| Alan | Değer |
| --- | --- |
| İstasyon | Fırtına Deresi (SR-01) |
| Konum | Ardeşen, Rize |
| Ölçüm zamanı | 28.11.2026 - 21:07 TSİ |
| Yağış miktarı | 5 mm |
| Su seviyesi | 6 m |
| Hesaplanan risk | Yüksek |

Uygulama, ölçümün başarıyla kaydedildiğini ve risk
seviyesinin yüksek olduğunu bildirmiştir. Yeni ölçüm
ve risk sonucu istasyon envanterinde görüntülenmiştir.

## 7. Karşılaşılan sorunlar ve çözümler

- AWS sunucusuna ilk bağlantıda SSH anahtar dosyasının
  Windows erişim izinleriyle ilgili sorun yaşanmıştır.
  Dosya izinleri düzenlenerek bağlantı sağlanmıştır.

- Uygulamanın frontend portu yalnızca sunucunun
  yerel adresine bağlı olduğu için tarayıcı erişimi
  SSH port yönlendirme yöntemiyle sağlanmıştır.

- Test sırasında bağlantı kesintisi yaşanmış ve
  uygulamaya erişilememiştir. SSH tüneli yeniden
  kurulduktan sonra uygulama erişimi ve ölçüm kaydı
  başarıyla gerçekleştirilmiştir.

## 8. Deneysel sonuçların değerlendirilmesi

Frontend, statik dosyaların Nginx üzerinden sunulması
nedeniyle düşük yanıt süreleri göstermiştir.

Backend tarafında veri tabanı sorguları ve uygulama
işlemleri nedeniyle daha yüksek yanıt süreleri
gözlemlenmiştir.

Eş zamanlı istekler arttığında backend CPU kullanımının
yükseldiği görülmüştür. Konteynerlerin ölçülen bellek
tüketimleri tanımlanan kaynak sınırlarının altında
kalmıştır.

Sonuçlar, SelRisk uygulamasının test edilen yük ve
donanım koşullarında AWS EC2 üzerinde çalışabildiğini
göstermektedir.

## 9. Testlerin sınırlılıkları

- Testler tek bir EC2 sanal sunucusunda yapılmıştır.
- İnternet üzerinden uçtan uca gecikme ölçülmemiştir.
- Uzun süreli dayanıklılık testi yapılmamıştır.
- Ölçülen kaynak değerleri anlık gözlemlerdir.
- Sıfır HTTP hata oranı yalnızca ilgili performans
  testlerinin sonuçlarını ifade etmektedir.
- SelRisk eğitim amaçlı eşik tabanlı bir uygulamadır.
  Gerçek sel tahmin doğruluğu değerlendirilmemiştir.

## 10. Sonuç

SelRisk uygulamasının AWS EC2 üzerinde Docker
konteynerleriyle dağıtımı başarıyla gerçekleştirilmiştir.

Frontend, backend ve PostgreSQL servislerinin çalışması,
HTTP performansı, kaynak tüketimi ve ölçüm kaydetme
işlevleri doğrulanmıştır.

Elde edilen sonuçlar, projenin bulut bilişim,
sanallaştırma, veri tabanı entegrasyonu ve deneysel
performans değerlendirmesi kapsamında kullanılacaktır.