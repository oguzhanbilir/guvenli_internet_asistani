# Güvenli İnternet Asistanı
### Çok Katmanlı Oltalama Tespiti

**MAGMA Exporecerca Jove 2027 · Teknoloji alanında bilimsel araştırma** · Sürüm 0.9.3

[Güncel yazılım, modeller ve araştırma dosyaları](Safe_Internet_Assistant_0.9.3.zip) · [English](readme.md) · [Bağımsız doğrulama rehberi](INDEPENDENT_VALIDATION.md) · [Önceki uygulama arşivi](https://github.com/oguzhanbilir/guvenli_internet_asistani/tree/legacy-original)

## Araştırma sorusu ve yöntem
Bir internet sitesinin alan adı, içeriği ve görüntüsü birlikte değerlendirildiğinde oltalama saldırıları tekil analiz yöntemlerine göre daha başarılı tespit edilebilir mi?

Alan adı ve HTML yapısı histogram tabanlı Gradient Boosting, görünür metin Logistic Regression, ekran görüntüsü MobileNetV2 ile çıkarılan 1.280 öznitelik ve Logistic Regression kullanılarak incelenmektedir. Phish360 araştırma modelinde yapısal/metinsel skorlar 25:75, alan adı/içerik ve görsel skorları 90:10 oranında birleştirilmiş; karar eşiği 0,475 olarak sabitlenmiştir. Eksik analiz katmanları ve karar dayanakları arayüzde kullanıcıya sunulur. Görsel skor varsayılan koruma modunda destekleyici sinyaldir; üç katmanın birlikte karar verdiği model ayrı araştırma modunda çalışır.

## Deney tasarımı
Phish360 veri setinde 10.748 etiketli kayıt bulunur. Uygunluk ve benzerlik kontrollerinin ardından 3.931 eğitim, 963 geliştirme ve 1.312 test kaydı kullanılmıştır. Veri sızıntısını önlemek amacıyla eğitim, geliştirme ve test ayrımları alan adlarına (domain) göre yapılmıştır. Alan adları arasındaki genelleme için 327 Zenodo (54 oltalama, 273 meşru) ve 3.352 PhreshPhish (1.863 oltalama, 1.489 meşru) kaydı ayrıca değerlendirilmiştir.

## Bulgular

| Model / durum | Doğruluk | Duyarlılık | Özgüllük | F1 |
|---|---:|---:|---:|---:|
| Alan adı + içerik (Phish360, n=1.312) | %93,83 | %90,03 | %98,33 | %94,06 |
| Yalnızca görsel (Phish360, n=1.312) | %88,03 | %92,98 | %82,17 | %89,40 |
| **Üç katmanlı birleşim (Phish360, n=1.312)** | **%94,82** | **%91,85** | **%98,33** | **%95,06** |

Phish360 iç test kümesinde (1.312 kayıt) üç katmanlı birleşim 654/712 oltalama ve 590/600 meşru siteyi doğru tanımış; %94,82 doğruluk, %91,85 duyarlılık, %98,33 özgüllük ve %95,06 F1 skoruna ulaşmıştır. Phish360 iç testinde iki katmana göre birleşim duyarlılığı %90,03'ten %91,85'e çıkmış, kaçırılan oltalama örnekleri 71'den 58'e düşmüş (%18,3 azalma), yanlış alarmlar 10'da sabit kalmıştır. Eşleştirilmiş kesin McNemar testi p = 0,00098 (yalnız üç katman doğru 14, yalnız iki katman doğru 1, net kazanım 13); ölçüm doğruluğunun %95 Wilson güven aralığı %93,48–95,89'dur.

### Dış veri setleri

| Dış veri seti / model | Örnek | Doğruluk | Duyarlılık | Özgüllük | F1 |
|---|---:|---:|---:|---:|---:|
| Zenodo / üç katman | 327 | %90,21 | %85,19 | %91,21 | %74,19 |
| PhreshPhish / alan adı + içerik | 3.352 | %62,23 | %41,60 | %88,05 | %55,04 |

## Yazılımı kullanma
1. ZIP dosyasını ayrı bir klasöre çıkarın ve Python 3.12 (Windows'ta 64 bit) kullanın.
2. Windows'ta `Baslat.bat`, Linux/macOS'ta `sh baslat.sh` çalıştırın. İlk kurulum internet gerektirir.
3. Yerel sunucu `http://127.0.0.1:8000/` adresindedir.
4. Chrome, Brave veya Edge uzantılar sayfasından geliştirici modunu açıp arşivdeki `frontend_extension/` klasörünü paketlenmemiş uzantı olarak yükleyin.
5. Yerel sunucuyu açık tutun. Eski dosya ağacıyla güncel ZIP içeriğini karıştırmayın.

Paketleme denetiminde 49/49 yazılım testi geçti ve manifestteki 22 dosyanın SHA-256 değerleri eşleşti. Bu kontrol canlı tarayıcı/Windows testi ya da yeni veri seti eğitimi değildir. ZIP içinde kaynak kod, eğitilmiş modeller, kurulum, deney protokolleri ve toplu araştırma kayıtları mevcuttur.

## Bilimsel doğruluk ve sınırlar
[Doğrulama aracı](verify_independent.py) gerçek tahmin kayıtlarından metrikleri hesaplar ve sağlanan alan adı gruplarının ayrılığını denetler. Yazılım güvenlik garantisi vermez; farklı veri dağılımlarındaki genelleme ve eksik girişler araştırmanın sınırlarıdır. Ham üçüncü taraf veri setleri dağıtılmaz. Depo sahibi Oğuzhan Bilir; katkı geçmişi arşiv dalında korunmaktadır. Yapay zekâ destekli yazılım, deney ve dokümantasyon çalışmaları beyan edilmiştir.
