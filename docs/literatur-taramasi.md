# SelRisk literatür taraması

Bu anlatı tipi tarama, sel izleme ve erken uyarı sistemlerini veri toplama, değerlendirme, web üzerinden sunum ve altyapı açısından inceler. Seçilen altı akademik çalışma bir literatür incelemesi, hidrometeorolojik ve hidrodinamik modelleme örnekleri, saha sensörü uygulamaları ve bir sanallaştırma deneyini kapsar. Yayın künyeleri yayıncı kayıtlarından veya üniversite arşivlerindeki yayıncı nüshalarından doğrulanmıştır. Bulut bilişim ve konteyner kavramları için ayrıca iki NIST yayını kullanılmıştır. Çalışmalar farklı soruları ve ölçütleri ele aldığından sonuçları ortak bir başarı puanına dönüştürülmemiştir.

## 1. Sel izlemenin ve erken uyarının önemi

Erken uyarı, tehlike ortaya çıkmadan önce hazırlık ve müdahale kararlarına zaman kazandırmayı amaçlar. Alfieri ve arkadaşları, erken uyarının risk bilgisi, izleme ve uyarı hizmeti, bilginin iletilmesi ve müdahale kapasitesi olmak üzere dört bileşene dayandığını açıklar. Avrupa’daki operasyonel sistemleri inceleyen çalışma, sayısal hava tahminlerinin bazı sel türlerinde uyarı için kullanılabilir süreyi artırdığını ve sistemlerin tehlikenin zaman ve mekân ölçeğine göre tasarlandığını gösterir [1].

Thielen ve arkadaşlarının Avrupa Sel Uyarı Sistemi (EFAS) prototipi, orta vadeli hava tahmini kümelerinden hidrolojik tahminler üretir ve bunları ulusal hidroloji hizmetlerinin kullanımına sunar. Çalışmada anlatılan tasarım 3–10 günlük bir uyarı ufkunu hedefler. Bu süre, geleceğe dönük meteorolojik girdilere dayanan prototipin kapsamını ifade eder. Ölçüm akışındaki bir eşik ihlalini bildiren izleme sisteminde ise çıktı, gözlenen koşula bağlıdır [1], [2].

## 2. Yağış ve su seviyesi ölçümleri

Yağış gözlemi, havzaya gelen meteorolojik girdiyi, akarsu seviyesi ise istasyon kesitindeki hidrolojik durumu temsil eder. Colima–Villa de Álvarez çalışmasında yağış ve diğer meteorolojik değişkenler, akarsu seviyesi ve toprak nemi ile birlikte izlenmiştir. Mendoza-Cano ve arkadaşları, ağın 2019 sezonundaki üç tropikal fırtınada veri toplama ve aktarma işlevini incelemiştir. Bu saha örneği, yağış ve seviye zaman serilerinin aynı olay kapsamında değerlendirilebilmesini sağlar [3].

Zakaria ve arkadaşları, ultrasonik sensörle su seviyesini izleyen ve seviye değişimini de değerlendiren bir LoRaWAN prototipi geliştirmiştir. Sistem, ölçümleri ve su seviyesine bağlı durum sınıflarını ağ geçidi üzerinden IoT platformlarına gönderir. Burada iletim başarısı ve gecikme sensör ağının performansını değerlendirir. Bir uyarının taşkını ne kadar erken veya doğru bildirdiğini değerlendirmek ise gözlenen olaylarla uyarıların karşılaştırılmasını gerektirir [2]–[4].

## 3. Web tabanlı izleme ve uyarı

Colima örneğinde saha düğümlerinin gözlemleri 3G ve Wi-Fi üzerinden MQTT ile sunucuya ve web uygulamasına taşınır. Panelin kamuya açık bölümü su seviyesi ve meteorolojik verileri sunarken, tarihsel verilere erişim belirli paydaşlar için ayrıca düzenlenmiştir [3]. Zakaria ve arkadaşları, The Things Network üzerinden iletilen seviye ve durum verilerini TagoIO ve ThingSpeak panellerinde sunan bir yapı kullanmıştır. Çalışma, fiziksel ölçümden çevrimiçi görselleştirmeye kadar uzanan veri yolunu gösterir [4].

Web arayüzünde gözlenen değerlerin yanında model çıktıları da sunulabilir. Morsy ve arkadaşları, tahmini yağış verilerinden ulaştırma altyapısının hangi noktalarda su altında kalabileceğini hesaplayan ve model çıktılarını haritada gösteren bir karar destek prototipi geliştirmiştir. Bu örnekte harita geleceğe dönük bir modelin çıktısını, Colima örneğinde ise web ekranı saha gözlemlerini sunar [3], [5].

## 4. Bulut bilişim ve sanallaştırma

Morsy ve arkadaşlarının AWS prototipi tahmini yağışın alınmasını ve ön işlenmesini, iki boyutlu TUFLOW hidrodinamik modelinin çalıştırılmasını ve çıktıların haritalanmasını otomatikleştirir. Virginia kıyı ovasındaki vaka çalışmasında modelin GPU uygulaması, çalışmadaki CPU uygulamasına kıyasla 80 kata kadar hızlanma sağlamıştır. Bu ölçüm söz konusu model çalıştırmasına aittir [5].

Felter ve arkadaşları Docker konteynerlerini KVM sanal makineleriyle deneysel olarak karşılaştırmıştır. İncelenen iş yüklerinin çoğunda konteynerler benzer veya daha iyi performans göstermiştir. Yazarlar, yoğun girdi/çıktı kullanan uygulamalarda her iki yaklaşımın da yapılandırma ayarı gerektirebildiğini belirtir [6]. NIST, bulut bilişimi paylaşılan yapılandırılabilir kaynaklara isteğe bağlı ağ erişimi sağlayan bir hizmet modeli olarak tanımlar. Konteynerler ise işletim sistemi düzeyinde sanallaştırmayı uygulama paketleme ile birleştirir. Bu iki kavram SelRisk bağlamında sırasıyla AWS EC2 barındırma ortamını ve Docker tabanlı uygulama paketleme yöntemini açıklar [7], [8]. [SelRisk sistem mimarisi](sistem-mimarisi.md)

## 5. Akademik çalışmaların karşılaştırılması

| Çalışma | Yöntem ve değerlendirme | Avantaj | Sınırlama |
| --- | --- | --- | --- |
| Alfieri ve ark. (2012) [1] | Avrupa’daki operasyonel su kaynaklı tehlike uyarı sistemlerini ve kullanılan tahmin girdilerini inceler. | Tehlike türü ve ölçeği ile uyarı tasarımı arasındaki ilişkiyi ortaya koyar. | İncelenen sistemler farklı tehlike ve ölçeklere göre tasarlandığından tek bir doğruluk değeriyle karşılaştırılamaz. |
| Thielen ve ark. (2009) [2] | EFAS prototipinde meteorolojik tahmin kümelerini hidrolojik benzetim ve olasılıklı uyarı ürünlerine dönüştürür. | Sınır aşan havzalarda kurumlara önceden hazırlık bilgisi sağlar. | Avrupa geneli prototip 5 km çözünürlüktedir. Bu makale sistem tasarımını ele alır ve ayrıntılı istatistiksel performans değerlendirmesini ikinci bölüme bırakır. |
| Mendoza-Cano ve ark. (2021) [3] | Kablosuz sensör ağı ve web uygulamasını Colima bölgesindeki üç tropikal fırtına üzerinden inceler. | Yağış ve akarsu seviyesi gibi birlikte yorumlanabilecek saha gözlemlerini web ortamına taşır. | Saha değerlendirmesi bir kentsel bölge ve üç olayla sınırlıdır. |
| Zakaria ve ark. (2023) [4] | Ultrasonik seviye sensörü, LoRaWAN ağ geçidi ve IoT panelleri kullanır. SF7 ve SF12 ayarlarıyla haberleşmeyi ölçer. | Uzak seviye izlemesini panel ve uyarı işlevleriyle bir araya getirir. | Haberleşme ölçümleri test edilen ağ ve radyo ayarlarına aittir. Paket teslimi ve gecikme, hidrolojik tahmin doğruluğunu ölçmez. |
| Morsy ve ark. (2018) [5] | AWS üzerinde tahmini yağış verisini, TUFLOW modelini ve harita çıktısını otomatik iş akışında birleştirir. | Hesaplama yoğun model çıktısını ulaştırma altyapısı kararlarına yönelik sunar. | Gösterim Virginia kıyı ovasındaki vaka çalışmasına dayanır. GPU hızlanması kullanılan model ve donanım koşullarına bağlıdır. |
| Felter ve ark. (2015) [6] | Docker konteynerleri ile KVM sanal makinelerinin performansını karşılaştırır. | Yerel kaynak kullanımı ve sanallaştırma seçimini tartışmak için deneysel dayanak sağlar. | Deney sanallaştırma performansını ölçer. Sel izleme veya uyarı doğruluğunu değerlendirmez. |

## 6. SelRisk’in konumu ve eğitim katkısı

SelRisk, Colima ve LoRaWAN örnekleriyle istasyon verisinin web arayüzünde sunulması ve ölçüm durumunun kullanıcıya aktarılması bakımından benzerlik taşır [3], [4]. Mevcut prototipte arayüz sabit simülasyon verilerini veya FastAPI üzerinden PostgreSQL kayıtlarını gösterir. Kullanıcı API modunda formdan yeni ölçüm girebilir. Saha sensör ağı ve gerçek zamanlı telemetri proje kapsamında doğrulanmamıştır. Ölçüm, risk değerlendirmesi ve uyarı kayıtları veritabanında birbirine bağlanır. [README](../README.md) · [Sistem mimarisi](sistem-mimarisi.md) · [Veritabanı ERD](veritabani-erd.md)

SelRisk, ölçülen yağışı mm/saat cinsinden hıza dönüştürür ve su seviyesini istasyonun referans seviyesine böler. Varsayılan orta ve yüksek eşikler yağış hızı için sırasıyla 10 ve 25 mm/saat, su seviyesi oranı için 0,75 ve 1,0’dır. Orta veya yüksek sonuçta uygulama içi uyarı kaydı oluşur. Güncel istasyon görünümü son ölçümün yaşını ve bağlantı durumunu ayrıca değerlendirir. EFAS ve AWS vaka çalışmasında geleceğe dönük meteorolojik girdilerle model tahmini üretilir [2], [5]. SelRisk’in eşikleri ise eğitim amaçlı bir sınıflandırma kuralıdır. Gerçek sel tahmin doğruluğu, uyarı ön süresi ve yanlış alarm oranı saha verileriyle gösterilmemiştir. [Risk algoritması](risk-algoritmasi.md)

Projenin eğitim katkısı, bir ölçümün web formundan API’ye, risk algoritmasına ve PostgreSQL veritabanına kadar izlenebilmesini ve üç servisin Docker Compose ile birlikte çalışmasının deneysel olarak ölçülebilmesini sağlamasıdır. Önceki yerel çalıştırmada 16 test geçmiş, örnek veri üzerinde 90 ardışık GET isteği başarılı olmuş ve birleşik p95 gecikme 16,516 ms ölçülmüştür.

28 Kasım 2026 tarihinde AWS EC2 dağıtımı başarıyla gerçekleştirilmiştir. Frontend, backend ve PostgreSQL servisleri Docker Compose ile çalıştırılmıştır. AWS ortamında 100 istek ve 10 eş zamanlı bağlantıyla gerçekleştirilen testlerde frontend ortalama yanıt süresi 4,754 ms, backend dashboard API ortalama yanıt süresi 117,216 ms olarak ölçülmüştür. Her iki testte HTTP hata oranı %0'dır. Normal durumda toplam konteyner RAM tüketimi 98,844 MiB, yük altında alınan anlık ölçümde ise 112,822 MiB olarak gözlemlenmiştir.

Felter ve arkadaşlarının çalışması [6], sanallaştırma performansının ve kaynak tüketiminin değerlendirilmesine dayanak sağlamaktadır. Morsy ve arkadaşlarının çalışması [5] ise sel sistemlerinde AWS altyapısının kullanımına örnektir. Donanımlar, iş yükleri ve değerlendirme ölçütleri farklı olduğundan doğrudan sayısal performans karşılaştırması yapılmamıştır. Yerel p95 gecikme ile AWS ortalama yanıt süreleri de aynı istatistik olmadığından doğrudan karşılaştırılmamıştır.

AWS HTTP testleri sunucu üzerinde yerel adres kullanılarak gerçekleştirilmiş olup internet veya SSH tüneli gecikmesini içermez. Sonuçlar SelRisk'in test edilen koşullarda bulut ortamında çalışabilirliğini göstermektedir; gerçek sel tahmin doğruluğunu kanıtlamamaktadır.

[Yerel performans testleri](yerel-performans-testleri.md) · [AWS performans testleri](aws-performans-testleri.md) · [Sistem mimarisi](sistem-mimarisi.md)

## Kaynakça

[1] L. Alfieri, P. Salamon, F. Pappenberger, F. Wetterhall, and J. Thielen, “Operational early warning systems for water-related hazards in Europe,” *Environ. Sci. Policy*, vol. 21, pp. 35–49, Aug. 2012, doi: [10.1016/j.envsci.2012.01.008](https://doi.org/10.1016/j.envsci.2012.01.008).

[2] J. Thielen, J. Bartholmes, M.-H. Ramos, and A. de Roo, “The European Flood Alert System – Part 1: Concept and development,” *Hydrol. Earth Syst. Sci.*, vol. 13, no. 2, pp. 125–140, 2009, doi: [10.5194/hess-13-125-2009](https://doi.org/10.5194/hess-13-125-2009).

[3] O. Mendoza-Cano *et al.*, “Experiments of an IoT-based wireless sensor network for flood monitoring in Colima, Mexico,” *J. Hydroinformatics*, vol. 23, no. 3, pp. 385–401, 2021, doi: [10.2166/hydro.2021.126](https://doi.org/10.2166/hydro.2021.126).

[4] M. I. Zakaria, W. A. Jabbar, and N. Sulaiman, “Development of a smart sensing unit for LoRaWAN-based IoT flood monitoring and warning system in catchment areas,” *Internet Things Cyber-Phys. Syst.*, vol. 3, pp. 249–261, 2023, doi: [10.1016/j.iotcps.2023.04.005](https://doi.org/10.1016/j.iotcps.2023.04.005).

[5] M. M. Morsy *et al.*, “A cloud-based flood warning system for forecasting impacts to transportation infrastructure systems,” *Environ. Model. Softw.*, vol. 107, pp. 231–244, Sep. 2018, doi: [10.1016/j.envsoft.2018.05.007](https://doi.org/10.1016/j.envsoft.2018.05.007).

[6] W. Felter, A. Ferreira, R. Rajamony, and J. Rubio, “An updated performance comparison of virtual machines and Linux containers,” in *Proc. IEEE Int. Symp. Perform. Anal. Syst. Softw. (ISPASS)*, Philadelphia, PA, USA, 2015, pp. 171–172, doi: [10.1109/ISPASS.2015.7095802](https://doi.org/10.1109/ISPASS.2015.7095802).

[7] P. Mell and T. Grance, *The NIST Definition of Cloud Computing*. Gaithersburg, MD, USA: NIST, Special Publication 800-145, Sep. 2011, doi: [10.6028/NIST.SP.800-145](https://doi.org/10.6028/NIST.SP.800-145).

[8] M. Souppaya, J. Morello, and K. Scarfone, *Application Container Security Guide*. Gaithersburg, MD, USA: NIST, Special Publication 800-190, Sep. 2017, doi: [10.6028/NIST.SP.800-190](https://doi.org/10.6028/NIST.SP.800-190).
