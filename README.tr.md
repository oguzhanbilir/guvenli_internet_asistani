# Güvenli İnternet Asistanı
### Çok Katmanlı Oltalama Tespiti

**MAGMA Exporecerca Jove 2027 · Teknoloji alanında bilimsel araştırma** · Sürüm 0.9.3

[Güncel yazılım, modeller ve araştırma dosyaları](Safe_Internet_Assistant_0.9.3.zip) · [English](readme.md) · [Bağımsız doğrulama rehberi](INDEPENDENT_VALIDATION.md) · [Önceki uygulama arşivi](https://github.com/oguzhanbilir/guvenli_internet_asistani/tree/legacy-original)

## Araştırma sorusu ve yöntem
Bir internet sitesinin alan adı, içeriği ve görüntüsü birlikte değerlendirildiğinde oltalama saldırıları tekil analiz yöntemlerine göre daha başarılı tespit edilebilir mi?

Alan adı ve HTML yapısı histogram tabanlı Gradient Boosting, görünür metin Logistic Regression, ekran görüntüsü MobileNetV2 ile çıkarılan 1.280 öznitelik ve Logistic Regression kullanılarak incelenmektedir. Phish360 araştırma modelinde yapısal/metinsel skorlar 25:75, alan adı/içerik ve görsel skorları 90:10 oranında birleştirilmiş; karar eşiği 0,475 olarak sabitlenmiştir. Varsayılan koruma ile deneysel birleşim modu farklıdır; eksik katmanlar arayüzde açıkça belirtilir.

## Deney tasarımı
Phish360 veri setinde 10.748 etiketli kayıt bulunur. Uygunluk ve benzerlik kontrollerinin ardından 3.931 eğitim, 963 geliştirme ve 1.312 test kaydı kullanılmıştır. Alan adı grupları ve benzer kayıtlar ayrılmış; model katmanları aynı test örnekleri üzerinde karşılaştırılmıştır.

## Bulgular

| Model | Doğruluk | Duyarlılık | Özgüllük | F1 |
|---|---:|---:|---:|---:|
| Alan adı + içerik | %93,83 | %90,03 | %98,33 | %94,06 |
| Yalnızca görsel | %88,03 | %92,98 | %82,17 | %89,40 |
| **Üç katmanlı birleşim** | **%94,82** | **%91,85** | **%98,33** | **%95,06** |

Görsel katmanın eklenmesiyle kaçırılan oltalama örnekleri 71'den 58'e düşmüş (%18,3 azalma), yanlış alarmlar 10'da sabit kalmıştır. Eşleştirilmiş kesin McNemar testi p = 0,00098; doğruluğun %95 Wilson güven aralığı %93,48–95,89'dur.

### Proje ekibinin bildirdiği ek bağımsız test
MAGMA raporunda 1.000 oltalama ve 1.000 meşru site içeren ayrı bir test için şu değerler bildirilmektedir:

| Doğruluk | Duyarlılık | Özgüllük | F1 |
|---:|---:|---:|---:|
| **%98,50** | **%98,00** | **%99,00** | **%98,49** |

Raporlanan sayılar 980 doğru oltalama, 990 doğru meşru site, 20 kaçırılan oltalama ve 10 yanlış alarma karşılık gelmektedir. Bu deneyin tahmin dosyaları, sabit model ve veri bölümü manifesti henüz depoya sunulmadığından mevcut 0.9.3 paketi üzerinden yeniden doğrulanmış değildir. [Doğrulama rehberi](INDEPENDENT_VALIDATION.md).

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
