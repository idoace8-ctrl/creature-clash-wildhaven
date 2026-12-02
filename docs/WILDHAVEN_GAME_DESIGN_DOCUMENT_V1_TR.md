# CREATURE CLASH: WILDHAVEN
# OYUN TASARIM BELGESİ (GDD) — V1.0

**Belge tarihi:** 3 Aralık 2026  
**Aşama:** 1 — Yeni Oyun Tasarım Belgesini Kesinleştirme  
**Belge durumu:** İlk bağlayıcı tasarım tabanı; teknik prototipte doğrulanacak kararlar ayrıca işaretlenmiştir.  
**Proje deposu:** https://github.com/idoace8-ctrl/creature-clash-wildhaven  
**Canlı prototip:** https://idoace8-ctrl.github.io/creature-clash-wildhaven/

---

## 0. Belgenin amacı ve kullanım kuralları

Bu belge, Creature Clash: Wildhaven'ın mevcut prototipinden bağımsız olarak hedeflenen yeni oyunun tasarımını tanımlar. Geliştirme sırasında yeni özellik, model, harita, görev, UI veya teknik sistem eklenmeden önce bu belgeye ve ondan türetilen aşama planına uygunluğu kontrol edilir.

Bu belge mevcut oyunun bütün özellikleri tamamladığını iddia etmez. Buradaki maddeler **tasarım kararı**, **hedef**, **kısıt** veya **henüz prototipte doğrulanması gereken varsayım** niteliğindedir. Üretilmiş varlıklar ve çalışan kod, ayrıca build/test kanıtıyla doğrulanır.

### 0.1 Terimler
- **Companion / yoldaş:** Oyuncuyla bağ kuran, keşifte ve savaşta yardımcı olan yaratık.
- **Aktif companion:** O anda oyuncunun yanında görünen ve savaşta doğrudan görev alan tek yoldaş.
- **Takım:** Oyuncunun seçtiği, gerektiğinde değiştirilebilen en fazla üç companion.
- **Dikey dilim (vertical slice):** Oyunun hedef kalitesini temsil eden, baştan sona oynanabilir küçük bölüm.
- **Art pass:** Görsel varlıkların belirlenmiş sanat standardına göre ilk üretim/iyileştirme turu.
- **Kabul kapısı:** Bir sonraki aşamaya geçmek için sağlanması gereken, test edilebilir şartlar.

### 0.2 Bağlayıcı ilkeler
1. Mevcut Foundation 0.8, arşivlenmiş başlangıç prototipidir; yeni tasarımın görsel veya oynanış kalitesi standardı değildir.
2. Çalışan sistemler gerektiğinde kaynak olarak korunabilir; ancak sırf mevcut oldukları için yeni oyuna taşınmaları zorunlu değildir.
3. Hiçbir aşamada orijinal 0.4/0.8 arşivleri, Release veya çalışan Pages yayını üzerine yazılmaz.
4. Bir özelliğin var olması değil, oyuncu deneyiminde düzgün çalışması önemlidir.
5. Mobil kullanım birincil tasarım kısıtıdır; masaüstü tarayıcı geliştirme/test için desteklenebilir.
6. Kalite kapıları geçilmeden içerik miktarı büyütülmez.
7. Pokémon veya başka bir oyunun yaratıkları, isimleri, sanat tasarımı, arayüzü, sesleri veya birebir sistemleri kopyalanmaz. Yalnızca başarılı tasarım ilkelerinden ilham alınır.

---

# 1. Oyun kimliği

## 1.1 Kısa tanım

**Creature Clash: Wildhaven**, stilize yüksek kaliteli 3D dünyada geçen, keşif, yaratıklarla bağ kurma ve gerçek zamanlı aksiyon savaşlarını birleştiren, tek oyunculu bir macera-RPG'dir. Oyuncu bir Yaban Muhafızı olarak farklı habitatları keşfeder, özgün yaratıklarla karşılaşır, onların güvenini kazanır, takımını geliştirir ve dünyadaki doğal enerji dengesini bozan gizemi araştırır.

## 1.2 Tür ve kamera
- Ana tür: 3D aksiyon-macera / yaratık koleksiyon RPG.
- İkincil öğeler: keşif, hafif bulmaca, karakter gelişimi, görevler, takım kurma.
- Kamera: üçüncü şahıs, omuz arkası/serbest takip; savaş ve etkileşim bağlamına göre otomatik ayarlanır.
- Oyun ritmi: keşif ve hikâye arasında kısa/orta ölçekli gerçek zamanlı karşılaşmalar.
- Dünya yapısı: birbirine bağlanan, el yapımı ve yarı açık bölgeler; sınırsız/prosedürel devasa açık dünya hedeflenmez.

## 1.3 Hedef platform kararı

**Birincil oyuncu cihazı: Android telefon.** İlk oynanabilir dağıtım hedefi, mevcut çalışan web tabanlı teknolojiyi koruyarak Android tarayıcısında yatay ekranda oynanabilen web sürümüdür. Masaüstü tarayıcı geliştirme ve QA için desteklenebilir. İleride PWA veya Android paket (AAB/APK) yolu, motor/performans prototipi ve mağaza gereksinimleri değerlendirildikten sonra kararlaştırılır.

Bu karar, oyunu sonsuza kadar yalnızca tarayıcıda tutma kararı değildir. Google Play yayını bir hedef olabilir; ancak ilk dikey dilim ve kalite doğrulamasından önce native paketleme, mağaza entegrasyonu, çevrimiçi hesap veya çok oyunculu altyapı geliştirme kapsamına alınmaz.

### Cihaz ve ekran yönü
- Öncelikli yön: yatay (landscape), 16:9 merkezli esnek düzen.
- En azından 16:9, 19.5:9 ve benzer uzun telefon oranlarında HUD taşmamalı.
- Çentik, kamera deliği, durum çubuğu ve sistem gezinme alanlarına güvenli boşluk bırakılır.
- Dokunmatik kontroller başparmak erişim bölgelerinde konumlandırılır.
- Gerekirse oyun içi “kontrol yerleşimi” ile sağ/sol el tercihi sunulur.

## 1.4 Hedef oyuncu
- Yaratık tasarımını, koleksiyon ve keşfi seven oyuncular.
- Kısa oturumlarda da ilerleme hissetmek isteyen mobil oyuncular.
- Aksiyon savaşını seven ancak karmaşık konsol kontrolleri istemeyen oyuncular.
- Çevrimdışı oynayabilmeyi önemseyen oyuncular.
- Hikâye, dünya ve karakter bağı arayan oyuncular.

## 1.5 Oyunun beş tasarım direği

| Direk | Oyuncuya verdiği vaat | Tasarım testi |
|---|---|---|
| Keşif | Her bölgede merak uyandıran bir şey bulmak | Oyuncu görev oku olmadan da çevreyi incelemek istiyor mu? |
| Yaratık bağı | Yoldaşlar yalnızca istatistik veya eşya değil, karakterdir | Oyuncu belirli bir yaratığı yanında tutmak istiyor mu? |
| Aksiyon | Savaşta zamanlama, konum ve doğru yetenek önemlidir | Oyuncu yalnızca düğmelere rastgele basarak kazanamıyor mu? |
| Koleksiyon | Yeni tür ve davranış keşfetmek ödüllendiricidir | Yeni yaratığı tanımak ve deftere eklemek heyecan veriyor mu? |
| Macera | Dünya, karakterler ve gizem oyuncuyu ilerlemeye çağırır | Oyuncu sonraki bölgeyi/hikâye bölümünü merak ediyor mu? |

## 1.6 Özgün farklılaştırıcı

Yaratıklar yalnızca savaş birimi olmayacak; Wildhaven'ın çevresini anlama ve etkileme araçları da olacak. Her companion, elementine/biçimine uygun bazı çevresel etkileşimler açar. Örnekler:
- Rüzgâr: hafif süzülüş, uzak düğmeye/objeye erişme, rüzgâr izlerini takip etme.
- Su: su akışını yönlendirme, kurumuş mekanizmaları çalıştırma, güvenli su geçişi.
- Kaya: çatlamış engelleri kırma, ağır mekanizmaları itme, kısa süreli koruma.
- Doğa: kök/filiz mekanizmalarını büyütme, habitatı canlandırma.
- Işık: karanlık alanları aydınlatma, gizli izleri ortaya çıkarma.
- Gölge: belirlenmiş gölge geçitlerini kullanma, bazı düşmanlardan saklanma.

Bu etkileşimler açık dünya ilerlemesini kilitleyen zorunlu “anahtar” sistemine dönüşmemeli. Bir alanın alternatif çözümü veya isteğe bağlı sırrı da olabilmeli; oyuncu takım seçimi yüzünden ana hikâyede çıkmaza girmemeli.

---

# 2. Ana deneyim ve oynanış döngüsü

## 2.1 Temel döngü
1. Merkez üs/yerleşimden görev, ipucu veya keşif hedefi seç.
2. Bölgeye çık, çevreyi gözlemle, doğal işaretleri takip et.
3. Yaratıklar, NPC'ler, kaynaklar, gizli alanlar ve karşılaşmalar bul.
4. Savaş, yardım veya etkileşim yoluyla durumu çöz.
5. Yeni yaratıkla güven/bağ kur veya mevcut yoldaşını geliştir.
6. Ödülleri, koleksiyon kayıtlarını ve yeni geçişleri aç.
7. Merkeze dön, takımı ve yetenekleri düzenle; bir sonraki keşif için hazırlan.

Her oturumun bu döngünün tüm adımlarını içermesi gerekmez. Oyuncu 5–10 dakikalık kısa bir oturumda da bir sır bulup, yaratık izi keşfedip veya küçük bir görev tamamlayıp anlamlı ilerleme kaydedebilmelidir.

## 2.2 Keşif sistemi
Keşif, sadece haritada işaretli noktaya yürüme değildir. Dünya aşağıdaki merak unsurlarını içerir:
- Uzakta görünen landmark ve sıra dışı ışık/ses.
- Toprak, yaprak, su veya enerji izleri.
- Habitatına göre davranan yaratık sürüleri.
- Kısa çevresel bulmacalar.
- İsteğe bağlı mağara, kalıntı veya manzara noktaları.
- NPC talepleri ve yerel hikâyeler.
- Toplama nesneleri ve nadir kaynaklar.
- Yoldaşın fark edip oyuncuya işaret ettiği gizli noktalar.

Keşif işaretleri oyuncunun görüşünü ve harita ekranını doldurmayacak. Oyuncu gerekli ipucunu çevreyi gözleyerek anlayabilmeli; erişilebilirlik seçeneğiyle görev ipuçları güçlendirilebilmeli.

## 2.3 Oturum uzunluğu ve ritim
- Küçük keşif/yan görev: 3–7 dakika.
- Normal görev: 5–12 dakika.
- Dikey dilim: yaklaşık 10–15 dakika.
- Boss/önemli hikâye görevi: 8–15 dakika; ara kayıt noktası düşünülür.

Süreler hedef tasarım aralığıdır; testlerle ayarlanır. Yapay süre uzatma, uzun boş koşu veya zorunlu bekleme kullanılmaz.

## 2.4 Oyuncu yönlendirmesi
- Başlangıçta kısa, bağlama duyarlı öğretici.
- Her yeni sistem bir anda değil, ihtiyaç duyulduğu anda öğretilir.
- Aktif görev hedefi kısa ve anlaşılır gösterilir.
- Harita ve günlük, oyuncunun keşif kaydını tutar.
- Oyuncu önemli bir mekanizmayı ilk kez gördüğünde kısa etkileşim ipucu alır.
- İpuçları ayarlardan azaltılabilir.

---

# 3. Oyun dünyası ve anlatı

## 3.1 Dünya önermesi

Wildhaven, farklı habitatlarda yaşayan yaratıkların çevresel enerji akışlarıyla dengede bulunduğu bir fantezi bölgesidir. Son zamanlarda doğal akış bozulmuş; bazı kaynaklar kurumuş, eski mekanizmalar uyanmış ve bazı yaratıklar alışılmadık davranışlar göstermeye başlamıştır. Oyuncu, yaratıkların davranışlarını anlayabilen bir Yaban Muhafızı olarak bu değişimin kaynağını araştırır.

## 3.2 Hikâyenin tonu
- Maceracı, sıcak, gizemli ve yer yer duygusal.
- Korku veya aşırı karanlık yerine keşif ve bağ kurma önde.
- Mizah küçük karakter etkileşimleriyle kullanılabilir.
- Oyuncu seçimleri bazı NPC diyaloglarını ve yan görev sonuçlarını etkileyebilir; ilk sürümde çok dallı, pahalı anlatı sistemi zorunlu değildir.
- Büyük hikâye açıklamaları uzun metin duvarlarıyla verilmez; çevre, kısa diyalog ve oynanış üzerinden anlatılır.

## 3.3 Ana yerleşim: Wildhaven Sığınağı

Oyuncunun güvenli merkezidir. İlk sürümde tam şehir simülasyonu değil, küçük ve işlevsel bir kamp/yerleşim olarak tasarlanır.

İşlev alanları:
- Görev panosu / rehber NPC.
- Yaratık dinlenme ve bağ etkileşim alanı.
- Takım ve koleksiyon terminali/defteri.
- Basit üretim ve yükseltme tezgâhı.
- Bölge haritası ve hikâye ilerleme noktası.
- Oyuncu ayarları ve kayıt erişimi.

NPC'ler dekor değildir; en azından bir diyalog, görev veya işlevle ilişkilendirilir. İlk sürümde küçük kadro tercih edilir.

## 3.4 Bölgeler

### A. Emerald Meadows — başlangıç bölgesi
- Duygu: sıcak, güvenli, keşfe açık; sabah ışığı ve rüzgâr.
- Görsel kimlik: yumuşak tepeler, kıvrılan toprak patika, su yolu, farklı ağaç kümeleri, kaya oluşumları, çiçek/ot katmanları, eski gözlemevi kalıntısına uzanan siluet.
- Oynanış: temel hareket, keşif, ilk yoldaş, ilk savaş, ilk çevresel etkileşim, ilk boss.
- İçerik: ana rotanın dışında birkaç küçük keşif cebi, bir gizli alan ve bir mini bulmaca.

### B. Whispering River — su bölgesi
- Duygu: serin, canlı, hafif mistik.
- Görsel kimlik: kıvrılan akarsu, sığ kıyı, küçük şelale, havuz, su bitkileri, taş geçişleri.
- Oynanış: su akışı, su altı/derinlik hissi, Aquoris ve su temalı etkileşimler.
- Bu bölge başlangıç diliminin sonraki hedefi olabilir; ilk dikey dilime tam kapsamlı eklenmesi şart değildir.

### C. Forgotten Observatory — antik kalıntı
- Duygu: sessiz, gizemli, yıldız/enerji temalı.
- Görsel kimlik: dairesel platform, yıkılmış sütunlar, astronomi halkaları, bronz/taş, kontrollü mor/cyan enerji.
- Oynanış: çevresel mekanizma, hikâye gizemi, daha ileri düşman ve boss.
- İlk dikey dilimde yalnızca uzaktan görülen hedef/teaser veya küçük erişilebilir kalıntı parçası kullanılabilir.

### D. Genişleme bölgeleri
Daha sonraki sürümlerde ateş/volkan, gölge ormanı, yüksek dağ veya kıyı adaları değerlendirilebilir. İlk sürümde tüm bu bölgeler için üretim taahhüdü yoktur.

## 3.5 Dünya tasarım standartları
Her bölge aşağıdaki katmanları içermelidir:
1. Okunaklı ana rota.
2. Alternatif keşif yolları.
3. Birkaç landmark.
4. Habitat ve çevresel yaşam.
5. Savaş alanı ve kaçış/konumlanma alanı.
6. NPC veya hikâye noktası.
7. İsteğe bağlı sır/gizli ödül.
8. Bölgeye özel ses ve atmosfer.
9. Yoldaşın kullanabileceği çevresel etkileşim.
10. Performans için LOD/instancing/uzak detay stratejisi.

Harita büyük görünsün diye boş alan eklenmez. Her alanın oyuncuya bir görsel, mekanik, hikâye veya ödül değeri olmalıdır.

---

# 4. Oyuncu karakteri ve kontroller

## 4.1 Oyuncu rolü
Oyuncu, dünyayı doğrudan keşfeden Yaban Muhafızıdır. Yaratıklar onun yerine oyunu oynamaz; oyuncu hareket, kamera, konumlanma, kaçınma, etkileşim ve yoldaş komutlarını yönetir.

İlk tasarımda oyuncu karakteri temel bir keşif aracı/teçhizatı taşır. Silah sistemi karmaşıklaştırılmaz. Ana savaş kimliği companion yetenekleri üzerinden kurulur; oyuncunun rolü hareket ve taktik kararlarıdır.

## 4.2 Mobil kontrol düzeni

**Sol taraf:** hareket joystick'i.  
**Sağ geniş alan:** kamera kontrolü.  
**Sağ alt:** en fazla üç büyük, ana aksiyon düğmesi (kaçınma, aktif yetenek/komut, etkileşim veya bağlama duyarlı beceri).  
**Üst HUD:** oyuncu/aktif companion sağlığı ve görev hedefi; savaş dışı durumlarda sadeleşir.

Kontrol tasarımı prensipleri:
- Ekranda aynı anda çok sayıda küçük buton bulunmaz.
- En az 48 dp dokunma alanı; kritik savaş kontrollerinde mümkünse daha geniş hedef.
- HUD sabit alanı oyun görünümünü gereksiz daraltmaz.
- Butonlar birbirine ve kamera alanına çakışmaz.
- Bir companion'ın yetenek grubu yüklenince diğer companion'ın görünmez durumdaki butonları aktif olamaz.
- Yalnızca seçili companion'ın bağlama uygun becerileri gösterilir.
- Düğme basılı/etkin/beklemede/engelli durumları net görünür.
- Hata durumunda kontrol kilitlenmez; pointer/focus kaybı güvenli biçimde temizlenir.
- Sağ/sol el, joystick boyutu, kamera hassasiyeti ve buton ölçeği ayarlanabilir.

## 4.3 Kamera davranışı
- Üçüncü şahıs takip kamerası.
- Kamera duvar ve büyük nesnelerden geçmez; çarpışmada yaklaşır.
- Oyuncu ve aktif companion'ın önemli animasyonları kadraj dışında kalmaz.
- Savaş sırasında hedefi görünür tutacak yumuşak hizalama/lock-on seçeneği.
- Kamera sallantısı düşük ve ayarlanabilir.
- Hassasiyet ve ters eksen ayarları.
- Otomatik dönüş oyuncunun manuel kamera kontrolünü zorla geri almaz.

## 4.4 Hareket ve etkileşim
- Yürüme/koşma; sprint opsiyonel ve kontrolü kolay.
- Zıplama yalnızca çevre ve seviye tasarımı gerektiriyorsa eklenir.
- Süzülme/binek gibi gelişmiş traversal, ilgili companion ve bölge sistemi tamamlandıktan sonra açılır.
- Etkileşimler tek bir bağlama duyarlı düğmeyle yapılır.
- Çarpışma hacimleri görsel modelden ayrı ve test edilebilir olur.

---

# 5. Companion, takım ve bağ sistemi

## 5.1 Takım kuralı — ilk sürüm

**Takım kapasitesi en fazla üç yaratık; dünyada aynı anda yalnızca bir aktif companion oyuncuya eşlik eder.** Oyuncu takım ekranından aktif yoldaşı değiştirir. Savaş sırasında doğrudan takım değiştirme, ilk sürümde yalnızca özel olarak tasarlanmış güvenli pencerelerde veya bekleme kuralıyla mümkün olabilir. İki/üç companion'ı sürekli sahnede takip ettirmek ilk sürümün varsayılanı değildir.

Gerekçeler:
- Mobil HUD ve kontrol karmaşasını önlemek.
- Companion AI, çarpışma ve animasyon maliyetini yönetmek.
- Yaratıkların savaş rolünü daha anlaşılır yapmak.
- Her companion'a daha fazla görsel ve davranış kalitesi ayırmak.

## 5.2 Companion kişiliği
Her türün:
- Kendine özgü silueti ve yüzü.
- Bekleme, takip, merak, tehlike, sevinç ve dinlenme davranışı.
- Savaş stili.
- Çevre etkileşimi.
- Bağ kurma animasyonu.
- Ses/tepki kimliği.
- Habitat ve keşif kaydı bulunur.

## 5.3 Bulma ve dost edinme

Yaratık edinme tek tuşla rastgele yakalamadan ibaret değildir. Türüne uygun karşılaşma/yardım/güven davranışı kullanılır.

Örnek yöntemler:
- Tehlikeden kurtarma.
- Habitatı onarma.
- Belirli bir kaynak veya yiyeceği bulma.
- Saldırgan davranan yaratığı sakinleştirme.
- Kısa özel mücadele.
- İz ve davranış ipuçlarını takip etme.

Oyuncu ne yapması gerektiğini ipuçlarından anlayabilmelidir. Rastgelelik, oyuncunun saatlerce aynı işlemi tekrarlamasına neden olmaz.

## 5.4 Bağ seviyesi
Bağ seviyesi oyuncu ile companion arasındaki ilişkiyi temsil eder.

Bağ kazanma kaynakları:
- Beraber keşif.
- Yaratığa özgü görev.
- Savaşta destek ve doğru beceri kullanımı.
- Güvenli alanda etkileşim/dinlenme.
- Habitatına yardım.

Bağ ödülleri:
- Yeni animasyon/etkileşim.
- Koleksiyon defterinde kişisel kayıt.
- Bazı yetenek varyantları veya pasifler.
- Çevresel ipuçlarına daha erken tepki.

Bağ puanı yalnızca tekrar tekrar yiyecek verme veya günlük giriş zorunluluğuyla kasılmaz.

## 5.5 Yaratık kadrosu ve roller

Başlangıç tasarım kataloğunda altı özgün tür bulunur; ilk dikey dilimde hepsinin tamamlanması gerekmez.

| Tür | Element/kimlik | Ana rol | Keşif değeri |
|---|---|---|---|
| Zephyra | Rüzgâr; çevik dört ayaklı | Hızlı saldırı/konumlanma | Rüzgâr izleri, kısa süzülüş |
| Pyroclaw | Ateş/Kaya; ağır zırhlı | Savunma/alan darbesi | Kırılabilir kaya engeller |
| Aquoris | Su; yüzen manta benzeri | Destek/iyileştirme | Su mekanizmaları ve geçiş |
| Mossback | Doğa/Kaya; ağır doğal zırh | Koruma/alan desteği | Filiz/kök mekanizmaları |
| Lumibun | Işık; küçük ve sevimli | Keşif/destek | Gizli işaretleri aydınlatma |
| Umbrafang | Gölge; çevik avcı | Pusu/hızlı hasar | Belirlenmiş gölge geçitleri |

İsimler, tema ve temel rol mevcut proje tasarımından gelen özgün Wildhaven konseptleridir. Tasarımlar ayrıca sanat belgesinde detaylandırılacaktır.

## 5.6 Yetenek tasarımı
Her companion için ilk hedef:
- Bir temel saldırı.
- Bir imza aktif beceri.
- Bir destek/utility becerisi veya pasif.
- İlerleme ile açılan en fazla bir uzmanlık seçimi.

İlk sürümde çok sayıda karmaşık kombinasyon, element tepkisi veya skill tree üretilmez. Her beceri savaşta anlaşılır bir amaca sahip olmalı.

---

# 6. Savaş sistemi

## 6.1 Savaşın temel modeli
Gerçek zamanlı, konumlanma ve zamanlamaya dayalı companion aksiyon savaşı.
- Oyuncu hareket ve kaçınmayı yönetir.
- Aktif companion temel saldırılarını hedefe göre otomatik gerçekleştirir.
- Oyuncu imza beceriyi/komutu doğru zamanda tetikler.
- Hedef seçimi ve lock-on desteklenir; otomatik hedefleme oyuncunun kontrolünü elinden almaz.
- Düşman saldırıları önceden okunabilir telegraph ile gösterilir.
- Oyuncu tehlikeli saldırıdan kaçınabilir veya konum değiştirir.

## 6.2 İlk sürümde savaş kontrolleri
- Hareket joystick'i.
- Kamera/isteğe bağlı hedef kilidi.
- Kaçınma.
- Aktif companion imza becerisi.
- Bağlama duyarlı companion komutu veya etkileşim.

Beceri sayısı ve düğme yerleşimi dikey dilim kullanıcı testleriyle doğrulanır. Ekranda aynı anda dört-beş küçük savaş düğmesi gösterilmez.

## 6.3 Savaş okunabilirliği
- Düşman saldırı hazırlığı gövde animasyonu, zemin işareti veya kısa sesle anlaşılır.
- Tehlike alanı düşman saldırısından önce görünür.
- Hasar, iyileştirme ve durum etkileri görsel olarak ayrılır.
- Companion becerisinin başlangıç, temas ve bitiş anı anlaşılır.
- VFX düşmanı, oyuncuyu veya saldırı yönünü tamamen kapatmaz.
- Renk körlüğü için yalnızca renge bağlı göstergeler kullanılmaz.
- Kamera savaş sırasında darbeyi ve hedefi kadrajda tutar.

## 6.4 Düşman davranış sınıfları
İlk içerik setinde en az üç farklı davranış, daha geniş sürümde beş davranış hedeflenir:
1. Yakın saldırgan: oyuncuya yaklaşır ve telegraph'lı vurur.
2. Atıcı: mesafe korur ve alan/mermi saldırısı yapar.
3. Savunmacı: ön taraftan gelen saldırıyı azaltır; yan/arka konumlanma ister.
4. Avcı: hızlı yaklaşma/pusu yapar.
5. Destekçi: diğer düşmanı iyileştirir veya güçlendirir.

Her düşmanın farklı renk veya HP ile değil, davranışla ayırt edilmesi gerekir.

## 6.5 Boss standardı
Her boss:
- Özgün siluet ve büyük okunabilir model.
- Ayrı arena/karşılaşma düzeni.
- En az iki saldırı tipi.
- En az iki savaş evresi veya davranış değişimi.
- Öğrenilebilir saldırı işaretleri.
- Oyuncunun kullanabileceği bir zayıflık/fırsat penceresi.
- Özel ses/müzik ve zafer/ödül sunumu.

Boss yalnızca yüksek HP'li normal düşman değildir. İlk dikey dilimde tek bir mini boss yeterlidir.

## 6.6 Hasar ve denge ilkeleri
- Sayısal değerler prototipte başlar, gerçek oynanış testleriyle ayarlanır.
- Bir saldırı başarısız olduğunda oyuncu nedenini anlayabilmeli.
- Bekleme süreleri görsel sayaçla gösterilir.
- İyileştirme, kaçınma ve savunma düşman telegraph'larıyla uyumlu olur.
- Oyuncunun ilerlemesi zorluğu ortadan kaldırmamalı; strateji seçeneklerini genişletmeli.
- Grind zorunluluğu yaratılmaz.

---

# 7. Yaratık koleksiyonu ve kayıt defteri

## 7.1 Yaratık defteri
Her tür için:
- Büyük 3D model önizlemesi ve döndürme.
- Ad, element ve rol.
- Habitat/bölge.
- Davranış ipuçları.
- Keşif/edinme durumu.
- Bilinen yetenekler.
- Bağ seviyesi.
- Kişisel keşif notu.
- Varsa varyant/kozmetik görünüm.

## 7.2 Koleksiyon tamamlanması
Koleksiyon ilerlemesi yalnızca sayısal yüzde değildir. Yeni tür, yeni davranış ve özel habitat gözlemi ayrı keşif kayıtları olarak açılabilir. Oyuncu tüm türleri edinmeye zorlanmaz; ana hikâye için gerekli takım seçenekleri erişilebilir olmalıdır.

## 7.3 Varyantlar
İlk sürümde çok sayıda nadir renk varyantı veya stat rastgeleliği hedeflenmez. Sonraki güncellemelerde görsel varyantlar ve bölgeye özel görünümler değerlendirilebilir. Rekabetçi güç farkı yaratan ücretli/rastgele varyant sistemi yapılmaz.

---

# 8. İlerleme, ödül, ekonomi ve üretim

## 8.1 İki gelişim hattı
**Oyuncu gelişimi:** keşif araçları, hareket/etkileşim kolaylıkları, görev ve bölge erişimi.  
**Companion gelişimi:** seviye, bağ, yetenek ve rol uzmanlığı.

Bu iki hat birbirini destekler ama aynı istatistiği tekrar etmez.

## 8.2 Ödül ilkeleri
Ödüller:
- Yeni companion veya koleksiyon kaydı.
- Yetenek/uzmanlık seçeneği.
- Bölge erişimi veya hikâye.
- Üretim malzemesi.
- Kozmetik eşya.
- Oyuncu aracı/giysisi.
- Gizli alan veya keşif başarı kaydı.

Her ödül kazanıldığında ne sağladığı oyuncuya açıkça anlatılır.

## 8.3 Ekonomi
İlk sürümde basit, az sayıda kaynak kategorisi:
- Yaygın doğal kaynak.
- Element kristali.
- Companion bağı/özel habitat kaynağı.
- Nadir bölge malzemesi.

Kaynaklar üretim, basit yükseltme ve görevlerde kullanılır. Birden fazla eşdeğer para birimiyle karmaşa yaratılmaz.

## 8.4 Üretim/crafting
İlk dikey dilimde crafting zorunlu değildir. İlk geniş sürümde küçük bir tezgâh üzerinden sınırlı sayıda iyileştirme/keşif eşyası üretimi değerlendirilebilir. Yüzlerce tarif ve karmaşık üretim zinciri kapsam dışıdır.

## 8.5 Para kazanma yaklaşımı
İlk sürüm ücretsiz ve reklamsız prototip/oyun deneyimi olarak tasarlanır. Zorunlu reklam, enerji bekleme, pay-to-win, rastgele ücretli kutu/gacha ve oyuncuyu ödeme yapmadığı için cezalandıran sistemler tasarım kapsamına alınmaz. İleride kozmetik tabanlı etik gelir modeli ayrıca değerlendirilebilir; temel oyun dengesi satın almaya bağlanmaz.

---

# 9. Görevler ve hikâye anlatımı

## 9.1 Görev kategorileri
- Ana hikâye: dünya gizemini ve bölge ilerlemesini taşır.
- Yan görev: NPC, yerel problem, kayıp eşya, küçük keşif.
- Companion görevi: belirli yaratığın geçmişi, güveni veya özel yeteneği.
- Keşif hedefi: landmark, gizli alan, kaynak veya gözlem.
- Meydan okuma: tekrar oynanabilir kısa savaş/parkur/ustalık testi.

## 9.2 Görev tasarım kriteri
Her görev şu sorulara cevap vermelidir:
1. Oyuncu neden bu işi yapıyor?
2. Hedef nasıl anlaşılacak?
3. Oyuncu hangi eylemi gerçekleştirecek?
4. Yol boyunca ne değişecek veya keşfedilecek?
5. Ödül neden anlamlı?

Yalnızca “10 nesne topla” veya “aynı düşmanı 5 kez yen” görevleri ana içerik olarak kullanılmaz; bunlar bile çevre/yaratık davranışıyla anlamlandırılmalıdır.

## 9.3 Diyalog
- Kısa, karakterli ve okunabilir.
- Mobil ekranda dev metin panelleri yok.
- Önemli hikâye bilgisi ses/çevre/animasyonla desteklenir.
- Atlanabilir diyalog ve tekrar okuma günlüğü bulunabilir.
- İlk sürümde tam seslendirme zorunlu değildir; karakter sesleri ve önemli sesli tepkiler yeterli olabilir.

---

# 10. Görsel sanat ve varlık standardı

## 10.1 Ana sanat yönü
**Premium stylized fantasy:** foto-gerçekçilik yerine güçlü siluet, temiz anatomi, katmanlı ama gürültüsüz materyal, tutarlı palet, kaliteli ışık ve kişilik taşıyan animasyon.

Mevcut `docs/ART_DIRECTION_V1.md` belgesi renk paleti, dünya yönü, Zephyra konsepti, VFX ve mobil bütçeler için başlangıç referansı olarak korunur. Bu GDD oyun deneyimi kararlarını verir; ayrıntılı model/texture üretim spesifikasyonu art direction belgesinin görevidir. İlerleyen görsel prototipte iki belge gerektiğinde birlikte güncellenir.

## 10.2 Kalite kontrol listesi
Her ana karakter/yaratık:
- Uzak mesafede ayırt edilebilir siluet.
- Temiz anatomi ve tutarlı oran.
- Yüz ifadesi ve okunaklı gözler.
- Temiz mesh/topoloji ve normal.
- UV ve doku paketi.
- Malzemeye uygun roughness/metallic.
- Deformasyonlu rig/skin (parça/pivot animasyonu tek başına final kalite sayılmaz).
- Idle, hareket, saldırı, hasar, kaçınma/özel yetenek ve bağ animasyonları.
- LOD ve mobil texture bütçesi.
- GLB export/import doğrulaması.
- Babylon.js/nihai motor içinde gerçek oyun kamerasında görüntü testi.

## 10.3 Oyuncu karakteri
Oyuncu karakteri blok/küp placeholder olarak kalmaz. Tam gövde, yüz, saç/başlık, kıyafet katmanları, uygun rig, yürüme/koşma/dönme/kaçınma/etkileşim animasyonları ve kamera uyumu bulunur. Özelleştirme ilk sürümde sınırlı kozmetik seçeneklerle başlayabilir.

## 10.4 Çevre standardı
- Düz yeşil zemin ve tek bir düz yol final harita standardı değildir.
- Arazi yükseklikleri, kıvrımlı patika, kaya/bitki kümeleri, su, ağaç varyasyonu, küçük yapılar ve çevresel hikâye anlatımı kullanılır.
- Aynı prop'un görünür tekrarları azaltılır; kümeler ve varyasyonlar kullanılır.
- Oynanış rotası açık kalır; dekor oyuncu ve düşmanı gizlemez.
- Uzak çevre daha düşük detayda, yakın çevre daha yüksek detayda sunulur.
- Işık/gölge ve post-process, cihaz performansına göre ölçeklenir.

## 10.5 VFX standardı
Her VFX'in başlangıç, ana hareket/temas ve sönüş evresi vardır. VFX yaratık siluetini, hedefi ve saldırı yönünü kapatmaz. Renk tek başına bilgi taşımaz; biçim ve animasyon da farklılık sağlar. Partiküller havuzlanır ve mobilde sayıları ayarlanabilir.

## 10.6 Blender karar ve üretim politikası
Blender, 3D modelleme, rig, animasyon, çevre ve bazı VFX mesh kaynakları için ana içerik üretim aracıdır. GitHub Actions içindeki Blender Cloud Studio, bulut üzerinde Blender çalıştırmak ve üretim çıktısı oluşturmak için kullanılabilir.

Ancak mevcut Blender workflow'u Foundation 0.4 kaynak ZIP'ine bağlıdır; canlı oyun Foundation 0.8'den yayımlanmaktadır. Bu nedenle:
- Workflow yeni sürümün kanonik varlık üretim hattı kabul edilmeden önce 0.8 ile uyumlu hâle getirilmelidir.
- Eski 0.4/Art V1 kaynağı otomatik olarak güncel kaynak gibi kullanılmamalıdır.
- Blender prosedürel üretimi ilk blokout ve tekrarlanabilir üretimde faydalı; final organik yaratık sculpt/texture/rig kalitesi için tek başına yeterli değildir.
- Her varlık için `.blend` kaynak, GLB teslim, manifest, preview ve motor içi test kanıtı saklanır.
- Model üretildi diye oyuna entegre edildiği iddia edilmez; runtime yükleme ve animasyon testi gerekir.

---

# 11. UI/UX ve erişilebilirlik

## 11.1 Genel UI ilkesi
Oyun dünyası ekranın ana odağıdır. Arayüz az, okunaklı, tutarlı ve bağlama duyarlı olur. Gereksiz AI metinleri, geliştirici telemetrisi veya sürekli açık bilgi kartları oyuncu HUD'ında bulunmaz.

## 11.2 Temel ekranlar
- Ana menü: Devam et, Yeni Oyun, Ayarlar.
- Oyun HUD: sağlık, aktif companion, görev özeti, bağlama duyarlı aksiyonlar.
- Takım ekranı: en fazla üç takım yuvası, aktif companion seçimi.
- Companion detay: görünüm, rol, yetenek, bağ ve gelişim.
- Koleksiyon defteri: keşif kayıtları ve habitat bilgisi.
- Harita: açık bölgeler, landmark, görev ve oyuncu konumu.
- Görev günlüğü: ana/yan/companion görevleri.
- Envanter/üretim: sade kaynak ve ekipman ekranı.
- Ayarlar: grafik, ses, kontrol, erişilebilirlik ve kayıt.

## 11.3 HUD kuralları
- Savaş dışındayken sağlık/aksiyon bilgisi sadeleşebilir.
- FPS ve debug değerleri yalnızca geliştirici modunda gösterilir.
- HUD öğeleri safe-area içinde kalır.
- Aynı görevi anlatan iki panel aynı anda görünmez.
- Aktif companion'a ait beceriler dışında aksiyon butonu gösterilmez.
- Paneller yarı saydam olsa bile arka plan metinle çakışmaz.
- Yazılar telefonda yakınlaştırma olmadan okunabilir.

## 11.4 Erişilebilirlik
- Kontrol hassasiyeti ve buton ölçeği.
- Sağ/sol el seçimi.
- Kamera sarsıntısı azaltma.
- Ses ve müzik ayrı ayarı.
- Yazı ölçeği.
- Renk dışı ikon/şekil ayrımı.
- Görev ipuçları seviyesi.
- Gerekirse otomatik hedef yardımı.
- Oyun duraklatılabilir; temel tek oyunculu deneyim bağlantı gerektirmez.

---

# 12. Ses ve müzik

## 12.1 Ses hedefleri
- Her bölgeye ayrı atmosfer/müzik kimliği.
- Companion başına ayırt edilebilir ses/tepki.
- Zemine göre ayak sesi.
- Savaşta saldırı, temas, hasar, kaçınma, beceri ve zafer sesleri.
- UI etkileşimlerinde kısa ve rahatsız etmeyen geri bildirim.
- Su, rüzgâr, orman ve antik mekanizma ortam sesleri.

## 12.2 Ses miksajı
- Savaş sesleri müziği ve diyalogu bastırmaz.
- Tekrarlı companion sesleri rahatsız edici sıklıkta çalmaz.
- Kritik telegraph sesleri çevresel ambiyansta kaybolmaz.
- Sessiz mod ve ayrı kanal ayarı bulunur.

---

# 13. Teknik mimari ve veri politikası

## 13.1 Motor kararı
**Bu aşamada nihai motor kilitlenmiyor.** Mevcut kaynakta Babylon.js 9.38.1 + Vite 8.4.1 + modüler JS/TypeScript + GLB/glTF + Blender hattı bulunmaktadır ve 0.8 web build/Pages dağıtımı çalışmaktadır. Bu yapı, Aşama 2'deki motor karşılaştırmasına kadar korunacak aday prototip tabanıdır.

Gerekçe:
- Kullanıcının Android telefon merkezli iş akışıyla web dağıtımı uyumludur.
- Mevcut modüler kod, hareket/companion/test sistemleri ve yayın akışı yeniden kullanılabilir kaynak sağlar.
- Şimdi Unity/Godot'a göç etmek tasarım belgesi tamamlanmadan yüksek maliyet ve risk yaratır.
- Babylon.js'in hedef kaliteyi ve gerçek Android performansını sağlayıp sağlayamadığı küçük karşılaştırmalı prototiple ölçülecektir.

Aşama 2'de aynı sahne ve işlevler kullanılarak aday teknolojiler; model/animasyon, kamera, mobil input, 5 düşmanlı savaş, bellek/FPS/ısı, build ve yayın kolaylığı açısından karşılaştırılır. Sonuç ölçülmeden motor yeterli/yetersiz ilan edilmez.

## 13.2 Modüler sistem sınırları
Önerilen ana modüller:
- Game Core / State: oyun durumları, sahne yaşam döngüsü.
- Player & Camera: hareket, kamera, çarpışma, etkileşim.
- Input: touch, keyboard, pointer sahipliği, kontrol ayarları.
- Companion: tanımlar, AI, takip, yetenek ve bağ.
- Combat: hasar, saldırı, düşman davranışı, boss ve durum etkileri.
- World: bölge, chunk/stream, çevre etkileşimi ve keşif tetikleyicileri.
- Quest & Narrative: görevler, diyalog ve hikâye durumu.
- Progression: seviye, beceri, ödül, koleksiyon ve üretim.
- UI: ekranlar, HUD, menü ve erişilebilirlik.
- Audio: müzik, efekt ve ortam sesleri.
- Save/Platform: yerel kayıt, sürüm migration, opsiyonel bulut servisi.

Sistemler birbirine doğrudan her yerden erişmek yerine tanımlı veri/olay arayüzleri kullanır. Bir sistemin UI görünürlüğü yalnızca CSS sınıfına bırakılmaz; oyun durumu ve aktif companion tek doğruluk kaynağıdır.

## 13.3 Veri odaklı yaratıklar
Companion tanımları kodda dağınık sabitler yerine ayrı veri dosyaları/şemalarla yönetilir. Her tanımda id, display name, element, role, model path, animation map, stats, skill ids, habitat, bond rewards, interaction tags ve version bulunur.

## 13.4 Kayıt
- İlk sürüm tek cihaz/çevrimdışı yerel kayıtla çalışır.
- Foundation 0.8'de localStorage kullanıldığı bilinmektedir; nihai kayıt gereksinimleri için IndexedDB veya platforma uygun dayanıklı depo değerlendirilecektir.
- Kayıt şema sürümü bulunur.
- Güvenli atomik yazma/yedekleme ve bozuk kayıt kurtarma uygulanır.
- Save data oyuncu konumu, hikâye/quest, yaratık takımı, companion gelişimi, koleksiyon ve ayarları içerir.
- Bulut senkronizasyonu ve kullanıcı hesabı ilk dikey dilim kapsamı dışındadır.

## 13.5 Çevrimdışı politika
Ana hikâye ve temel keşif internet bağlantısı olmadan oynanabilir. İlk açılışta gerekli oyun paketleri indirilir; sonrasında zorunlu online check bulunmaz. Online özellikler eklenirse çevrimdışı çekirdek ilerlemeyi engellemez.

## 13.6 Güvenlik ve gizlilik
İlk sürümde hesap/ödeme/çok oyunculu sistem yoktur; gereksiz kişisel veri toplanmaz. İleride bulut veya hesap eklenecekse kimlik doğrulama, veri minimizasyonu, silme/aktarılabilirlik ve gizlilik politikası ayrıca tasarlanır.

---

# 14. Performans, kalite ve test hedefleri

## 14.1 Performans hedefleri (henüz ölçülmüş sonuç değildir)

| Cihaz sınıfı | Hedef | Görsel ölçekleme |
|---|---|---|
| Güçlü Android | 60 FPS hedefi | Yüksek kalite, kontrollü gölge/efekt |
| Orta seviye Android | 45–60 FPS hedef aralığı | Orta/yüksek, dinamik azaltma seçenekli |
| Giriş seviyesi Android | Kararlı 30 FPS alt sınır hedefi | Düşük, daha kısa görüş/az efekt |

Hedefler gerçek cihaz testleriyle güncellenecektir. Tek bir anlık FPS sayısı performans onayı değildir.

## 14.2 Ölçümler
- Ortalama FPS ve 1% low/frametime.
- CPU/GPU zamanı.
- RAM ve GPU bellek kullanımı.
- Açılış, sahne yükleme ve model yükleme süresi.
- 15–30 dakikalık oturumda termal davranış.
- Pil tüketimi.
- Dokunma gecikmesi ve joystick doğruluğu.
- Farklı DPR/ekran çözünürlüğünde render keskinliği.
- Çökme/yeniden başlama ve kayıt kurtarma.

## 14.3 Test seviyeleri
- Unit: hareket, hasar, beceri, görev geçişleri, save schema.
- Integration: companion load, asset path, input, combat state, UI state.
- Asset validation: GLB parse, texture referansları, skin/animation, LOD.
- Runtime smoke: tarayıcıda gerçek sahne yükleme, console/network hataları.
- Device QA: gerçek Android telefonlarda touch, FPS, ısınma, ses, ekran oranı.
- Playtest: eğlence, anlaşılabilirlik, ilk görev tamamlama ve tekrar oynama isteği.

54/54 Foundation 0.8 testinin geçmesi yalnızca mevcut test kapsamını doğrular. Bu yeni GDD'deki sistemlerin veya görsel kalite hedefinin karşılandığı anlamına gelmez.

---

# 15. İlk dikey dilim: “Rüzgârın İzinde”

## 15.1 Amaç
10–15 dakikada oyunun ana vaadini kanıtlayan, hedef kaliteye yakın küçük oynanabilir bölüm.

## 15.2 İçerik kapsamı
- Bir küçük, cilalı Emerald Meadows alanı.
- Bir tam oyuncu karakteri.
- Bir tam rig/animasyonlu starter companion: Zephyra.
- İkinci edinilebilir/etkileşimli companion: Aquoris (dikey dilimin kapsamına göre tam savaş seti veya sınırlı destek seti).
- En az iki normal düşman davranışı.
- Bir özgün mini boss/alan muhafızı.
- Bir ana görev ve bir küçük yan görev.
- Bir çevresel/companion etkileşimi.
- Bir gizli keşif ödülü.
- Takım/companion detay ve koleksiyon defteri ekranının ilk sürümü.
- Yerel kayıt ve devam etme.
- Mobil HUD, joystick, kamera, kaçınma ve companion becerisi.
- Müzik, ambiyans ve temel savaş sesleri.

Bu kapsam hedefidir; ilk testte oyuncu deneyimini kanıtlamak için gereksiz bulunan içerik azaltılabilir. Kalite standardı düşürülmez.

## 15.3 Görev akışı — yaklaşık 12 dakika
1. **0:00–1:30 — Varış:** Oyuncu Emerald Meadows'a gelir; hareket ve kamera kontrolünü doğal biçimde öğrenir.
2. **1:30–3:00 — İlk işaret:** Zephyra rüzgâr izini fark eder; oyuncu takip edip çevreyi inceler.
3. **3:00–5:00 — İlk karşılaşma:** Küçük düşman karşılaşması; hedef seçimi, telegraph ve kaçınma öğretilir.
4. **5:00–7:00 — Keşif:** Zephyra'nın rüzgâr etkileşimiyle kısa alternatif rota veya gizli nokta açılır.
5. **7:00–9:00 — Aquoris:** Su kaynağında sorun görülür; Aquoris'a yardım edilir ve su becerisinin çevresel değeri gösterilir.
6. **9:00–11:00 — Mini boss:** Alan muhafızının en az iki okunabilir saldırısı ve bir zayıflık penceresi bulunur.
7. **11:00–12:30 — Bağ ve ödül:** Aquoris ile bağ kurulur/ekibe katılır; defter kaydı ve görev ödülü gösterilir.
8. **12:30–15:00 — Merkeze dönüş/teaser:** Oyuncu yeni açılan yol/uzaktaki Forgotten Observatory'yi görür; sonraki maceraya dair merak oluşur.

## 15.4 Dikey dilim kabul kriterleri
- Oyuncu kontrolü 30 saniye içinde anlaşılır.
- Ana görev yönlendirmesiz veya tek kısa ipucuyla takip edilebilir.
- Hiçbir HUD öğesi üst üste binmez veya ekran dışına çıkmaz.
- Yaratık oyuncuyu takip ederken duvar/zemin içine girmez.
- Savaş telegraph'ları en az bir denemede anlaşılır.
- Yetenek düğmeleri aktif companion değişince doğru güncellenir.
- Boss savaşı yalnızca HP süngerine dönüşmez.
- Yaratıkla bağ kurma anı oyuncuda duygusal/ödüllendirici tepki oluşturur.
- Oyuncu görev sonunda sonraki bölgeyi merak eder.
- Gerçek Android cihazda hedef FPS/frametime profili sağlanır.
- Kayıt kapat/aç sonrası görev ve takım durumu korunur.
- Test oyuncularının çoğu ilk görevi kritik yardım olmadan tamamlayabilir; kesin eşik ilk test örnekleminden sonra belirlenir.

---

# 16. İlk büyük sürüm için hedef kapsam

Dikey dilim başarılı olduktan sonra ilk kapsamlı sürüm için başlangıç hedefi:
- 1 merkez yerleşim.
- 3 oynanabilir bölge (Emerald Meadows, Whispering River, Forgotten Observatory).
- 12–15 özgün yaratık türü (üretim kapasitesi/kalite testiyle ayarlanır).
- 3 büyük boss veya ana karşılaşma.
- En az 5 düşman davranış ailesi.
- Yaklaşık 20 yan görev.
- Her companion için en az bir kişisel bağ/keşif görevi hedefi.
- Koleksiyon defteri, temel gelişim, yerel kayıt ve çevrimdışı ana deneyim.

Bu rakamlar kesin yayın sözü değil, planlama hedefidir. Üç bölgeyi kalitesiz yapmak yerine daha az ama cilalı alanla çıkmak tercih edilir.

---

# 17. İlk sürüm kapsamı dışında tutulacaklar

Aşağıdaki sistemler ilk dikey dilim ve ilk büyük tek oyunculu temel sürüm için zorunlu değildir:
- MMO veya devasa sürekli açık dünya.
- Gerçek zamanlı PvP.
- Eşli çevrimiçi savaş.
- Oyuncular arası ticaret/pazar.
- Yüzlerce yaratık.
- Rastgele ödeme/gacha.
- Zorunlu reklam veya enerji bekleme.
- Karmaşık ev/çiftlik simülasyonu.
- Derin crafting/ekonomi simülasyonu.
- Tam seslendirilmiş yüzlerce diyalog.
- Sürekli live-service sezon sistemi.
- Birden çok companion'ın aynı anda savaşta aktif olması.

Bunlar ileride yeniden değerlendirilebilir; ancak temel oyun döngüsü kanıtlanmadan başlanmaz.

---

# 18. Geliştirme aşamalarına bağlama

| Aşama | Çıktı | Geçiş şartı |
|---|---|---|
| 0 — Envanter | Koruma arşivi ve teknik denetim | Tamamlandı: kanıtlı envanter ve koruma paketi |
| 1 — GDD | Bu tasarım belgesi ve karar kaydı | Temel tasarım çelişkileri kapatılmış, dikey dilim tanımlı |
| 2 — Motor prototipi | Aynı test sahnesiyle aday motor karşılaştırması | Gerçek cihazda ölçüm ve üretim/dağıtım kararı |
| 3 — Görsel prototip | Oyuncu, bir yaratık, küçük ortam ve kamera | Sanat standardı kabulü ve mobil görüntü testi |
| 4 — Hareket/kamera/input | Çalışan mobil hareket sistemi | Cihaz testlerinde rahat ve hatasız kontrol |
| 5 — Savaş prototipi | Companion + düşman + mini boss | Savaş okunabilir ve eğlenceli |
| 6 — Companion sistemi | Edinme, takım, bağ, gelişim, defter | Kalıcı kayıt ve aktif companion state testi |
| 7 — İlk bölge | Cilalı Emerald Meadows slice | Dikey dilim tamamlanır |
| 8 — UI/ses/ilerleme | Ekranlar, audio ve ödül | Kullanılabilirlik ve bütünlük testleri |
| 9 — Optimizasyon | Gerçek cihaz profiler raporu | FPS, bellek, ısı ve pil hedefi |
| 10 — Playtest | Oyuncu gözlemi ve iterasyon | Kritik UX/eğlence sorunları giderilmiş |
| 11 — İçerik genişletme | Yeni bölge ve türler | Her ek içerik aynı kalite kapısını geçer |
| 12 — Yayın hazırlığı | Test kanalı, mağaza, gizlilik ve paket | Yayın öncesi kontrol listesi tamam |
| 13 — Sonrası | Hata düzeltme ve içerik güncellemesi | Ölçülen kullanıcı geri bildirimi |

---

# 19. Riskler ve karşı önlemler

| Risk | Karşı önlem |
|---|---|
| Erken motor değişimi | Önce aynı sahneyle karşılaştırmalı prototip |
| Blender pipeline sürüm karmaşası | 0.4/0.8 ayrımını çözmeden otomatik varlık hattına bağlama |
| Güzel render ama kötü oyun içi model | GLB'yi gerçek oyun kamerasında ve Android'de test et |
| Aşırı HUD | Tek aktif companion, az sayıda büyük kontrol |
| Büyük ama boş harita | Her alan için oynanış/hikâye/ödül işlevi |
| İçerik sayısına erken odaklanma | Önce bir dikey dilim ve kalite kapısı |
| Aşırı karmaşık savaş | Önce temel saldırı, telegraph, kaçınma ve bir beceri |
| Performans/ısı | Gerçek cihaz profilini erken aşamada başlat |
| Kayıt kaybı | Sürümlü şema, atomik yazma ve geri alma |
| Eski prototipin yeni oyuna sızması | Placeholder ve prototip sistemleri açıkça etiketle; final varlık kabulü şartı koy |

---

# 20. Tasarım belgesi değişiklik yönetimi

- Tasarım değişikliği önce bu belgeye veya ayrı karar kaydına yazılır.
- Büyük kapsam değişikliğinde neden, maliyet, risk ve etkilenen aşamalar belirtilir.
- Bir özellik ancak oyun testiyle faydası kanıtlandığında ana kapsama alınır.
- Kullanıcıya “tamamlandı” denmeden önce kaynak, build ve test kanıtı bulunmalıdır.
- Her release ile tasarım belgesinin hangi sürümüne göre üretildiği belirtilir.
- Mevcut prototipin eski kararları bu belgeyle çelişirse yeni GDD esas alınır; ancak çalışan kod, kullanıcıya gösterilmeden silinmez.

## 20.1 Belgenin tamamlanma durumu

Aşama 1'in tasarım çıktısı olarak şu kararlar belirlenmiştir:
- Oyunun türü, kamera ve ana deneyim.
- Android öncelikli dağıtım yolu.
- Tek oyunculu/çevrimdışı çekirdek.
- Tek aktif companion + üç kişilik takım kuralı.
- Keşif ve companion bağı odaklı oyun döngüsü.
- Gerçek zamanlı okunabilir aksiyon savaşı.
- Bölge, yaratık, görev ve ilk dikey dilim kapsamı.
- Sanat, mobil UI, ses ve performans kabul ilkeleri.
- Blender'ın varlık üretim aracı rolü ve mevcut pipeline sürüm riski.
- Nihai motor kararının Aşama 2 prototipine bırakılması.

**Aşama 1 çıkış kararı:** GDD v1.0 tasarım tabanı olarak kaydedilmiştir. Bu kararlar kullanıcının daha sonra vereceği geri bildirimle güncellenebilir; ancak mevcut yön Aşama 2 teknik prototipini başlatmak için yeterince nettir. Sıradaki aşama Aşama 2'dir: motor karşılaştırması ve gerçek Android performans prototipi.

---

# EK A — Kaynak/prototipten korunan konseptler ve yeniden tasarım kararları

| Kaynakta görülen/önceden belgelenen öğe | Yeni tasarımdaki yaklaşım |
|---|---|
| Zephyra, Pyroclaw, Aquoris | Özgün tür konseptleri korunur; final model/rig/animasyon yeniden üretilir |
| Mossback, Lumibun, Umbrafang | İleri içerik kadrosu olarak tasarım kataloğunda tutulur |
| Emerald Meadows | Başlangıç bölgesi olarak yeniden tasarlanır; 80x80 test alanı final harita sayılmaz |
| Whispering River | Su odaklı sonraki bölge |
| Forgotten Observatory | Hikâye ve antik mekanizma bölgesi |
| Aquoris şifa/su darbesi | Savaş ve çevre etkileşimi için prototip referansı; denge ve UI yeniden tasarlanır |
| Zephyra takip | Companion davranışı için kaynak; final AI ve animasyon standardı yeniden kurulur |
| Training Sentinel | Boss/alan muhafızı fikri; final düşman modeli ve fazlı AI gerektirir |
| Babylon.js/Vite | Aşama 2'ye kadar aday teknik temel; nihai karar değil |
| Blender Cloud Studio | Kullanılacak üretim aracı; 0.4 workflow'u 0.8/kanonik kaynakla uyumlu hâle getirilmeli |

# EK B — Aşama 2 motor prototipi için sabit test senaryosu

Aday motorların hepsi aynı senaryoyla test edilir:
- Bir stilize oyuncu karakteri, deformasyonlu rig ve 4 temel animasyon.
- Bir companion, deformasyonlu rig ve 5 animasyon.
- 80x80 m küçük arazi parçası, 20–30 çevre prop'u, su/bitki/taş.
- Üç düşman + aynı anda beş düşman yük testi.
- Üçüncü şahıs kamera, çarpışma ve iki parmaklı joystick/kamera kontrolü.
- Kaçınma, bir companion becerisi, HP ve bir saldırı telegraph'ı.
- UI overlay ve basit yerel kayıt.
- Android düşük/orta/yüksek cihaz veya mümkün olan eşdeğer profiller.

Ölçütler: görsel kalite, model/animasyon yükleme, dokunma tepkisi, ortalama FPS/1% low, bellek, termal eğilim, build boyutu, asset pipeline, hata ayıklama, web/Android dağıtımı ve günlük üretim kolaylığı.

---

**Belge sonu — WILDHAVEN GDD V1.0**