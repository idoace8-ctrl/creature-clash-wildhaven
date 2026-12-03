# CREATURE CLASH: WILDHAVEN
# VISUAL MASTER UPGRADE — AŞAMA V1
# ANA SANAT YÖNETİMİ / ART BIBLE

**Belge sürümü:** Visual Master V1.0  
**Tarih:** 3 Aralık 2026  
**Aşama:** V1 — Sanat yönetimi ve görsel kimlik  
**Durum:** Tasarım standardı; varlık üretimi veya oyuna entegrasyon değildir  
**Ana GDD:** `docs/WILDHAVEN_GAME_DESIGN_DOCUMENT_V1_TR.md`  
**Önceki sanat dokümanları:** `docs/ART_DIRECTION_V1.md`, `docs/ART_DIRECTION_V2_TR.md`  
**Hedef platform:** Android öncelikli; ilk görsel kalite doğrulaması web tabanlı Babylon.js çalışma hattında  
**3D üretim aracı:** Blender  
**Koruma ilkesi:** Foundation 0.8, v080 Release, main ve canlı Pages bu aşamada değiştirilmez.

---

# 0. BU BELGENİN AMACI

Bu belge Creature Clash: Wildhaven'ın görsel kimliğini tanımlar. Sonraki aşamalarda üretilecek oyuncu karakteri, yaratıklar, haritalar, bitkiler, kayalar, mimari, su, gökyüzü, ışık, efekt, animasyon ve kullanıcı arayüzü aynı sanat yönetimine uymalıdır.

Bu belge bir görsel üretim vaadi değil, **üretim standardıdır**. Burada tarif edilen şelaleler, uçan adalar, dağlar, yaratık gösterileri veya modeller henüz oyuna eklenmiş değildir. Bir varlık ancak Blender kaynağı, GLB çıktısı, manifest, oyun içi görüntü ve test kanıtıyla tamamlanmış sayılır.

## 0.1 V1'in kapsamı

Bu aşamada yapılacaklar:
- Oyunun görsel kimliğini tek bir net yön altında birleştirmek.
- “Harika, fantastik, derin ve uçsuz bucaksız” hissini görsel olarak tanımlamak.
- Dünya ölçeği, ufuk, uzak manzara ve keşif sahnelemesi kurallarını belirlemek.
- Emerald Meadows'ın ilk bölge olarak nasıl görünmesi gerektiğini tarif etmek.
- Şelale, nehir, dağ, orman, yüzen ada ve antik mimari dilini tanımlamak.
- Oyuncu ve yaratıkların görsel kimlik kurallarını belirlemek.
- Yaratık keşif/bağ kurma sunumunun görsel ve animasyon akışını tanımlamak.
- Renk paleti, materyal, ışık, atmosfer, kamera, VFX, UI ve ses yönünü belirlemek.
- Blender → GLB → Babylon.js üretim standardını ve kalite kapılarını yazmak.
- Mobil performans ile görsel kalite arasında uygulanabilir sınırlar koymak.
- Önceki Art V2 görsellerinin neden final kalite kabul edilmediğini kayda geçirmek.

Bu aşamada yapılmayacaklar:
- Yeni yaratık modellemeye başlamak.
- Emerald Meadows haritasını baştan üretmek.
- Unity/Godot/Babylon motor kararını değiştirmek.
- Runtime HUD veya savaş sistemini değiştirmek.
- Art V2 varlıklarını Foundation 0.8'e entegre etmek.
- Canlı oyunu yayımlamak.
- Henüz test edilmemiş bir görsele “profesyonel/final” demek.

## 0.2 GDD ile uyum

GDD'nin ana kararları korunur:
- Wildhaven özgün bir yaratık macera-RPG'sidir; başka bir oyunun varlıkları, yaratıkları, arayüzü veya logosu kopyalanmaz.
- Dünya el yapımı ve birbirine bağlanan yarı açık bölgelerden oluşur; ilk hedef sınırsız prosedürel açık dünya değildir.
- Android telefon birincil oyuncu cihazıdır.
- Takım en fazla üç yaratık taşır; dünyada aynı anda bir aktif companion görünür.
- Yaratıklar keşif ve çevre etkileşiminin de parçasıdır.
- Kalite kapıları geçilmeden içerik miktarı büyütülmez.

V1'in önemli ek kararı: İlk bölgede gökyüzü adaları ve dev şelaleler **uzaktan görülen dünya vaadi** olarak kullanılabilir. Bu, ilk haritada erişilebilir dev bir açık dünya veya uçan ada gameplay'i üretme taahhüdü değildir. Önce küçük bir bölgede büyük bir dünya hissi yaratılır; erişilebilir yeni bölgeler sonraki içerik aşamalarında açılır.

---

# 1. SANAT YÖNÜNÜN ANA KARARI

## 1.1 Görsel tanım

**Premium stilize fantastik macera — el yapımı hissi taşıyan, zengin yüzeyli, doğal ışıklı, sinematik ölçekli 3D.**

Wildhaven:
- Basit düşük poligonlu bir blok oyun gibi görünmeyecek.
- Fotogerçekçi olmak için gürültülü ve ağır dokulara boğulmayacak.
- Oyuncak/plastik hissi veren aşırı yuvarlak ve tek malzemeli şekillerle sınırlı kalmayacak.
- Aşırı anime, aşırı gerçekçi veya karanlık korku estetiğine kaymayacak.
- Her şeyi neon ve bloom ile parlatmayacak.

Aradığımız denge:
- **Şekiller:** Stilize ve ilk bakışta okunaklı.
- **Yüzeyler:** Yakından incelendiğinde malzeme hissi veren ayrıntılı PBR/elle işlenmiş doku.
- **Işık:** Sıcak, hacimli, yönlü ve kontrollü.
- **Renk:** Zengin ama disiplinli; her biyomun kendine ait renk kimliği var.
- **Dünya:** Doğal, yaşayan ve katmanlı; uzaklarda daha büyük bir dünyanın varlığı hissediliyor.
- **Yaratıklar:** Sevimli veya etkileyici olabilir ama her biri özgün anatomi ve kişiliğe sahip.
- **Animasyon:** Ağırlığı, esnekliği ve duyguyu hissettirir.
- **Efekt:** Büyüleyici ama aksiyonun okunmasını engellemeyen.

## 1.2 Beş görsel kimlik direği

### A. Merak uyandıran büyüklük
Oyuncu küçük bir karakter olarak büyük bir manzaraya bakabilmeli. Dağ siluetleri, derin vadiler, uzak şelaleler, sis denizleri ve gökyüzünde asılı adalar dünyanın sınırlarının ötesini düşündürmeli.

### B. Sıcak ve davetkâr keşif
Oyuncu bu dünyada kaybolmaktan korkmamalı. Renkler, gün ışığı, bitki örtüsü ve dost canlısı yaratık davranışları keşif isteği uyandırmalı.

### C. Canlı dünya
Çevre tamamen hareketsiz bir dekor olmayacak. Rüzgâr, su, yaprak, çimen, bulut, ışık, küçük hayvanlar ve yaratık davranışları dünyaya hayat verecek.

### D. Özgün yaratık kimliği
Yaratıklar uzaktan siluetleriyle tanınmalı; yakında yüz ifadeleri, materyalleri, animasyonları ve küçük davranışlarıyla sevdirilmeli.

### E. Sinematik ama oynanabilir
Güzel bir görüntü oyuncunun yönünü, düşmanı veya etkileşim noktasını gizlememeli. Görsel gösteriş her zaman oynanış okunabilirliğine hizmet eder.

## 1.3 “Harika” görünümün tanımı

Bir ekran görüntüsü yalnızca çok sayıda nesne içerdiği için harika sayılmaz. Aşağıdaki özellikler birlikte bulunmalı:
1. İlk bakışta güçlü bir odak noktası.
2. Ön, orta ve uzak plan arasında açık derinlik.
3. En az bir merak uyandıran landmark.
4. Tutarlı renk ve ışık ilişkisi.
5. Tekrarlayan kopya nesneler yerine kontrollü çeşitlilik.
6. Karakter ve yaratıkların çevreden ayrılması.
7. Büyük ölçek duygusu veren küçük referans nesneleri.
8. Yakın planda yüzey ve malzeme kalitesi.
9. Hareketli çevresel detaylar.
10. Mobil ekranda netlik ve okunabilirlik.

---

# 2. DÜNYANIN BÜYÜKLÜK VE DERİNLİK DİLİ

## 2.1 Dört derinlik katmanı

Her büyük manzara dört katmanla tasarlanır:

**Katman 1 — Ön plan (0–15 metre civarı):** Oyuncunun yanından geçtiği çimen, taş, çiçek, kök, küçük mantar, yaprak, su damlası ve yakın bitkiler. Bunlar kameraya derinlik verir; ancak ekranda fazla yer kaplamaz.

**Katman 2 — Oynanabilir orta plan (yaklaşık 15–80 metre):** Ana patika, ağaç kümeleri, nehir kıyısı, küçük köprü, antik yapı, yaratık habitatı ve görev alanları. Oyuncunun gerçek etkileşimlerinin çoğu burada bulunur.

**Katman 3 — Bölgesel landmark katmanı (yaklaşık 80–300 metre görsel mesafe):** Büyük şelale, yüksek kayalık, dev ağaç, gözlemevi, uzak köprü, dağ geçidi veya büyük su havuzu. Oyuncu bunları görür, yön duygusu kazanır ve ileride ulaşmayı merak eder.

**Katman 4 — Ufuk/epik arka plan (300 metre ve ötesi için görsel temsil):** Dağ zinciri, bulut denizi, yüzen adalar, çok yüksek şelaleler, devasa ağaç siluetleri ve gökyüzü yapıları. Bu katman ilk sürümde gerçek oynanabilir geometri olmak zorunda değildir. LOD, impostor, billboard, skybox/distant mesh ve atmosferik perspektif kullanılabilir.

Bu mesafeler ölçülmüş oyun haritası sınırları değil, sanat yönetimi için sahneleme rehberidir. Gerçek metre ve LOD uzaklıkları kamera FOV'u, cihaz performansı ve harita ölçeği doğrulandıktan sonra ayarlanır.

## 2.2 Büyük dünya hissi nasıl kurulur?

Uçsuz bucaksızlık, haritayı kilometrelerce boş çimle doldurmak değildir. Şu araçlar birlikte kullanılır:
- Oyuncunun durduğu yerden görülebilen ama henüz erişemediği uzak bir hedef.
- Birbirinin arkasına binen dağ/vadi siluetleri.
- Uzakta küçülen ağaçlar, yapılar ve uçan canlılar.
- Vadinin içine düşen şelale ve su sisi.
- Bulutların kısmen örttüğü adalar.
- Bir yamacın arkasına kaybolan patika.
- Uzakta görülen hareketli bir yaratık sürüsü.
- Sesin geldiği fakat kaynağın henüz görünmediği yer.
- Manzaranın bir bölümünü açan doğal seyir noktaları.

**Kural:** Oyuncu her şeyi aynı anda görmemeli. Dünya, yeni manzaraları sırayla açmalı.

## 2.3 Vista / manzara açılışları

Her önemli bölgenin en az üç güçlü görüş noktası tasarlanmalı:

1. **İlk büyük görünüm:** Oyuncu başlangıç alanından çıktığında ana vadi, uzak dağlar ve gökyüzü adalarının ilk silueti görünür.
2. **Keşif ortası görünümü:** Patika kıvrıldığında nehir, şelale veya antik yapı yeni açıyla açılır.
3. **Ödül manzarası:** Oyuncu gizli bir tepeye veya gözlem noktasına ulaştığında daha önce parçalı gördüğü manzara birleşir.

Görüş noktaları yalnızca kamera animasyonu değildir. Coğrafya, ağaç yerleşimi, patika eğrisi, yükseklik farkı ve landmark konumlarıyla sahnelenir.

## 2.4 Ölçek referansları

Büyük yapıların ölçeği anlaşılabilsin diye yakınında daha küçük öğeler bulunmalı:
- İnsan boyutunda eski taş kapılar.
- Küçük köprü ve fenerler.
- Uçan kuşlar/yaratıklar.
- Ağaç tepeleri.
- Uzakta hareket eden bulut gölgeleri.
- Şelale tabanındaki ağaçlar ve kayalar.

Dev bir şelalenin yanında hiçbir ölçek referansı yoksa oyuncu onu küçük bir su şeridi sanabilir. Büyük öğelerin ölçeği kompozisyon içinde anlatılmalı.

---

# 3. WILDHAVEN'IN İMZA GÖRSEL MOTİFİ: GÖKYÜZÜ ADALARI

## 3.1 Tasarım kararı

Wildhaven'ın dünyasında nadir ve gizemli gökyüzü adaları bulunur. Bunlar ilk bakışta dekoratif rastgele kaya parçaları gibi görünmemeli; doğanın ve eski enerji akışının bir sonucu oldukları hissedilmeli.

**İlk bölge için karar:** Emerald Meadows'ta gökyüzü adaları uzaktan görünür. Bir veya iki büyük ada, çok daha uzakta birkaç küçük siluet ve bulutların içinde kaybolan dikey şelale görülebilir. İlk dikey dilimde bu adalara fiziksel olarak çıkmak zorunlu değildir. Ulaşılabilir sky-island bölgesi sonraki bir bölgenin konusu olabilir.

## 3.2 Ada silueti

Her ada:
- Üstte yaşayan bir yüzeye sahip olmalı: çimen, ağaç, eski taş, kristal veya küçük su havuzu.
- Altta kendine özgü kaya katmanları, kökler veya enerji damarları taşımalı.
- Tek bir ters üçgen kaya şeklinde olmamalı.
- Kenarlarda erozyon, kopmuş taş ve katman çizgileri bulunmalı.
- Birbirinin kopyası olmamalı; büyük, orta ve küçük siluet çeşitleri kullanılmalı.
- Bazen bir köprü, harabe veya eski yapı parçası taşımalı.
- Adanın altından düşen küçük taş parçaları kontrollü biçimde görünebilir.

## 3.3 Şelale bağlantısı

Bazı gökyüzü adalarının kenarından aşağıya düşen su, bulut denizine karışır. Şelale:
1. Adanın üstündeki kaynak/havuzdan başlar.
2. Kenardan ince bir akışla dökülür.
3. Aşağı inerken genişleyen su perdesine dönüşür.
4. Uzakta sis ve bulut içine karışır.
5. Bazen güneş açısına göre hafif ışık kırılması gösterir.

Şelale yalnızca düz mavi bir dikey dikdörtgen olmayacak. Uzakta dahi şekli, beyaz köpük çizgisi ve sis hacmiyle okunmalı.

## 3.4 Uçan adalarla ilgili aşırıya kaçmama kuralı

- Her görüş açısında onlarca ada bulunmayacak.
- Ana ada silueti tek ve güçlü odak olarak seçilebilir.
- Küçük adalar ölçek ve derinlik hissi verir.
- Oyuncunun ana rotası gökyüzünü kapatan ağaçlarla doldurulmaz.
- Adalar dünyanın gizemini artırmalı; bütün haritayı fantastik dekor yığınına çevirmemeli.

---

# 4. EMERALD MEADOWS — İLK BÖLGENİN SANAT PLANI

## 4.1 Duygu

Sıcak, güvenli, canlı, büyük ve merak uyandırıcı. Sabah güneşi, yumuşak rüzgâr, uzak dağlar ve serin nehir birleşir. Oyuncu ilk bakışta rahatlar; sonra uzaktaki şelale ve gökyüzü adalarını fark ederek keşfetmek ister.

## 4.2 Kompozisyon

- Başlangıç noktası çok dar bir koridora sıkıştırılmaz; oyuncuya ilk anda çevresini görebileceği açık bir alan verilir.
- Ana patika düz bir çizgi değil, manzarayı sırayla açan geniş ve doğal bir eğri oluşturur.
- Ana rota çevreye gömülü ama net okunur.
- Nehir, bölgenin soğuk renkli büyük görsel çıpasıdır.
- Orman kümeleri doğal sınırlar oluşturur; görüş noktalarında bilinçli boşluklar bırakır.
- Uzakta en az bir yüksek şelale, dağ sırtı ve yüzen ada silueti bulunur.
- Forgotten Observatory silueti oyuncuya bir hedef gösterir.
- Bir yan patika oyuncuyu daha küçük bir şelale veya gizli kaya bahçesine götürür.

## 4.3 Önerilen görsel bölgeler

### A. İlk Çayır
- Açık, yumuşak tepeli, sıcak güneşli alan.
- Orta yükseklikte çiçek kümeleri ve rüzgârda hareket eden çimen.
- İlk yaratık izlerinin görünür olduğu toprak ve yaprak yüzeyleri.
- Uzakta büyük manzara görünür; ön plan aşırı kalabalık olmaz.

### B. Rüzgâr Sırtı
- Çayırdan yüksek bir gözlem noktasına çıkan patika.
- Uzun otlar, rüzgâra eğilen çam/ince ağaçlar.
- Oyuncu burada ilk kez uçan adaları ve uzaktaki dev şelaleyi geniş açıyla görür.
- Bu nokta küçük bir keşif ödülü veya fotoğraf/seyir noktası olabilir.

### C. Whispering River kıyısı
- Kıvrılan nehir, sığ taşlık kıyı, saz ve su bitkileri.
- Kıyıdaki taşlarda ıslak koyu malzeme, su çizgisi ve yosun.
- Küçük çağlayanlar ve büyük bir şelalenin uzak silueti.
- Su çevresinde Aquoris habitatı için davranış alanı.

### D. Eski Gözlemevi yolu
- Patika daha taşlı ve antikleşmiş bir dokuya dönüşür.
- Yıkık taş bloklar, yosunlu merdiven, kırık astronomi halkası.
- Renkler biraz serinler; bronz ve mor enerji işaretleri artar.
- Büyük yapı oyuncunun görüşünü tamamen kapatmadan yavaşça görünür.

### E. Gizli Kristal Bahçesi
- Ana patikadan ayrılan küçük bir keşif cebi.
- Yarı saydam kristaller, ince sis, küçük parlayan bitkiler.
- Parıltı sadece oyuncu yaklaşınca belirginleşir.
- Ödül, nadir kaynak veya yaratık izi olabilir.

## 4.4 Arazi ve zemin

Arazi yüzeyi beş ana malzeme ailesini destekler:
1. Ana çayır.
2. Koyu gölge çayırı/yosun.
3. Toprak patika.
4. Kayalık eğim.
5. Islak nehir kıyısı.

Renk geçişleri sert ve geometrik çizgilerle yapılmaz. Yükseklik, eğim, suya yakınlık ve patika maskesi birlikte kullanılabilir. Çim sadece dekor olarak her yere serilmez; kayalık, sıkıştırılmış patika ve ıslak zeminde azalır.

## 4.5 Bitki örtüsü

En az dört büyük siluet ailesi düşünülür:
- Yuvarlak ve geniş taçlı çayır ağacı.
- Uzun, ince ve sivri tepe ağaçları.
- Eğilen dallı nehir ağacı.
- Yaşlı, kalın gövdeli landmark ağacı.

Alt bitki katmanı:
- Çeşitli boylarda çimen.
- Eğrelti.
- Alçak çalı.
- Çiçek kümeleri.
- Mantar grupları.
- Kök ve sarmaşık.
- Kıyı sazı ve su bitkisi.

Bütün bitkiler aynı modele renk değiştirerek üretilmez. En azından siluet, yaprak şekli ve büyüme yönü farklı olmalı.

---

# 5. DAĞLAR, ŞELALELER VE SU TASARIMI

## 5.1 Dağ silueti

Dağlar birbirinin aynı sivri konilerden oluşmamalı:
- Önde alçak yuvarlak tepeler.
- Orta planda katmanlı kayalık sırtlar.
- Uzak planda daha büyük ve soğuk renkli dağ zinciri.
- Bazı tepelerde sis ve bulut örtüsü.
- Uzak siluetler arasında geçit veya vadi boşluğu.

Dağların renk doygunluğu uzaklaştıkça azalır ve atmosfer rengine yaklaşır. Bu, düz bir skybox yerine derinlik hissi verir.

## 5.2 Şelale tasarım dili

Şelale bir çevre landmark'ıdır. Her şelale için şu parçalar tasarlanır:
- Üst kaynak ve akış kanalı.
- Kenardan ayrılan su kütlesi.
- Ana su perdesi.
- Düşüş sırasında kırılan su şekilleri.
- Alt havuz ve kıyı köpüğü.
- Sis ve su damlası parçacıkları.
- Çevresindeki ıslak kaya ve bitki örtüsü.
- Çevresel ses.

Şelale katmanları:
- Yakın şelale: geometri + animasyonlu UV/mesh + köpük ve damla partikülleri.
- Orta mesafe: daha sade su mesh'i ve sis.
- Uzak mesafe: yüksek kontrastlı açık renk şerit + sis kartı/impostor.

## 5.3 Nehir ve havuz

- Su rengi tek düz mavi değildir; derinlik, gölge ve taban rengine göre değişir.
- Kıyıda köpük çizgisi ve küçük dalga kırılması bulunur.
- Su yüzeyi sürekli çok hızlı hareket etmez; sakin ve akışkan görünür.
- Taşların suyla birleştiği yerde hafif ıslak koyulaşma olur.
- Suyun altındaki zemin bazı sığ alanlarda görünür.
- Yüzeyde yansıma pahalı ise cubemap/environment reflection ve kontrollü specular tercih edilir.
- Oyuncu/yaratık suya girdiğinde küçük dalga halkaları ve sıçrama efektleri görülebilir.

---

# 6. YARATIK SANAT ANAYASASI

## 6.1 Her yaratığın üretimden önce cevaplaması gereken sorular

1. Uzak siluetinden hangi özelliğiyle tanınır?
2. Hangi anatomik özellik onu başka bir türden ayırır?
3. Yüzünde hangi duygu okunur?
4. Yürürken/koşarken ağırlık merkezi nasıldır?
5. Boşta dururken ne yapar?
6. Oyuncuya yaklaşırken nasıl davranır?
7. Tehlike görünce nasıl tepki verir?
8. Elementi çevrede nasıl görünür?
9. İmza animasyonu nedir?
10. Oyuncu onu neden yanında tutmak ister?

Bu sorulara net yanıtı olmayan yaratık modellemeye başlanmaz.

## 6.2 Model kalitesi

- Büyük anatomi formları önce doğru kurulur.
- Baş, gövde, eklem ve uzuv oranları tek bir stil diline uyar.
- Göz ve yüz alanı duyguyu aktarabilecek şekilde tasarlanır.
- Pençe, boynuz, yüzgeç, kuyruk ve kanatlar gövdeden rastgele çıkmış gibi durmaz.
- Modelde sert birleşim çizgileri, üst üste binen parçalar ve açıkça görünen primitive birleşimleri bulunmaz.
- Siluet hem yakın hem orta mesafede tanınır.
- Doku renkleri formu destekler; anatomi hatasını kapatmak için kullanılmaz.

## 6.3 Zephyra kimliği

Zephyra çevik, meraklı, rüzgârla ilişkili dört ayaklı bir yoldaş olarak kalır. Görsel kimliğinin ana işaretleri:
- Tilki/vaşak esintili ama özgün kafa ve gövde.
- Üç ayrı rüzgâr kuyruğu; tek bir kalın kütle gibi birleşmemeli.
- Uzun ve ifadeli kulaklar.
- Omuzlarda rüzgârı yakalayan glider yüzgeçleri.
- Alın kristali.
- Sıcak kum/kremsi kürk ile kontrollü teal/cyan vurgular.
- Büyük ve ifadeli gözler; yüz maskesi kişiliğini belirler.

Zephyra'nın temel duyguları:
- Merak: kulaklar öne, baş hafif yana.
- Güven: oyuncuya yaklaşır, kuyruğu yavaşça hareket eder.
- Heyecan: küçük sıçrama/yarım dönüş.
- Tehlike: gövde alçalır, kuyruklar gerilir, kulaklar yönelir.
- Sevgi/bağ: oyuncuya başını yaklaştırır ve göz teması kurar.

## 6.4 Aquoris kimliği

Aquoris geniş manta benzeri yüzgeçleri olan, yüzen ve suyla bütünleşen bir yoldaş. Kanat gibi görünen yüzgeçleri sadece dekor olmamalı; hareketin ana motoru olmalı. Gövde hafif ve akışkan, su çekirdeği ve yüzgeç kenarları ışıkla tanınmalı. Yüz ifadesi sakin ve güven verici olmalı.

## 6.5 Pyroclaw kimliği

Pyroclaw alçak ağırlık merkezli, sağlam ve ağır bir Ateş/Kaya yaratığı. Büyük kütle, kısa güçlü uzuvlar, bazalt plakalar ve kor çekirdeği ana kimliktir. Ateş efekti her yerinden taşmamalı; çatlak ve çekirdek bölgelerinde kontrollü görünmeli.

## 6.6 Aynı türün farklı görünmesi

Yaratıklar sadece renkleri değiştirilerek yeni tür kabul edilmez. Her yeni türün:
- Baş/gövde oranı.
- Omurga veya yüzgeç yapısı.
- Hareket biçimi.
- Ana materyal.
- Yüz ifadesi.
- Element efektinin şekli.
- Habitat davranışı farklı olmalı.

---

# 7. YARATIK KEŞİF VE “VAY BE” SUNUMU

## 7.1 Tasarım ilkesi

Yeni bir yaratık kazanmak, sadece envanterde yeni ikon görünmesi değildir. Oyuncu o anın kendisine ait olduğunu hissetmeli. Bu bir rastgele gacha/paket açma taklidi olmayacak; dünyada karşılaşma, yardım, güven kazanma ve bağ kurma eyleminin duygusal ödülü olacak.

## 7.2 Önerilen keşif/bağ kurma sahnesi

Süre hedefi yaklaşık 5–8 saniyedir; oyuncu isterse animasyonu atlayabilir. Süreler örnek sahneleme hedefidir, test edilerek kısaltılabilir.

**1. İpucu (0–1 saniye):** Ortam sesi hafifçe değişir. Yakındaki yapraklar, su veya küçük enerji parçacıkları yaratığın bulunduğu yönü işaret eder.

**2. İlk görünüş (1–2 saniye):** Yaratık uzaktan görünür. Kamera tamamen kilitlenmek yerine yumuşakça ona döner. Oyuncu hâlâ sahneyi kontrol ettiğini hisseder.

**3. Kişilik hareketi (2–4 saniye):** Yaratık elementine uygun bir hareket gösterir:
- Zephyra kısa bir rüzgâr akımıyla oyuncunun çevresinde süzülür, üç kuyruğu ayrı izler bırakır.
- Aquoris küçük bir su halkası üzerinde süzülür, su damlaları etrafında döner.
- Pyroclaw ağır bir adım atar, zemin hafif çatlar ve kor ışıkları belirir.
Bu hareketler her tür için özgün olmalı.

**4. Yakınlık ve güven (4–5.5 saniye):** Yaratık oyuncunun çevresinde kısa bir yay çizip güvenli bir mesafede durur. Oyuncuya bakar; oyuncu hareket ederse göz/baş yönü tepki verir.

**5. Bağ işareti (5.5–7 saniye):** Zeminde küçük bir bağ sembolü belirir; renk ve parçacıklar yaratığın elementiyle uyumlu olur. Yaratık bir kez havalanır/sıçrar/döner ve oyuncunun yanında yerini alır.

**6. Kimlik (son 1 saniye):** Adı, element işareti ve kısa kişilik cümlesi görünür. Büyük panel ekranı kaplamaz. Kamera normal kontrol konumuna yumuşak döner.

## 7.3 Sunum kuralları

- Her yaratığın reveal animasyonu aynı şablonu kopyalamaz; ritim aynı olsa da hareket kimliği farklıdır.
- Kamera oyuncunun kontrolünü gereksiz uzun süre elinden almaz.
- Efekt yaratığın yüzünü veya bedenini tamamen örtmez.
- Parçacıklar yaratık siluetinden daha parlak ve büyük olmamalı.
- Büyük yazı duvarları veya çok sayıda ödül kartı açılmaz.
- Bu sahne yalnızca yeni edinme, özel bağ seviyesi veya hikâye anında kullanılır; her sıradan etkileşimde oynatılmaz.
- İlk kez keşfedilen tür için daha uzun; tekrar karşılaşmada daha kısa bir versiyon olabilir.
- Atlanabilir olmalı ve erişilebilirlik ayarına saygı göstermeli.

## 7.4 Yaratıkların dünyadaki küçük davranışları

Bir yaratık yalnızca takip animasyonundan ibaret olmaz:
- Uzak bir sesi fark edip başını çevirir.
- Oyuncu durduğunda oturur veya çevreyi inceler.
- Su kenarında suya bakar.
- Özel habitat bitkisine yaklaşır.
- Oyuncu hasar aldığında endişeli tepki verir.
- Tehlike anında saldırı pozisyonuna geçer.
- Uzun süre güvenli alanda kalınca dinlenir.
- Bağ seviyesi arttıkça oyuncuya özel bir selamlama animasyonu gösterebilir.

---

# 8. RENK SİSTEMİ VE BİYOM PALETLERİ

Renkler sabit token olarak tanımlanır; her yeni materyal bu tokenlardan türetilir. Hex değerleri görsel tasarım başlangıç değeridir; son renkler PBR ve gerçek ekran testinden sonra ayarlanır.

## 8.1 Global Wildhaven paleti

| Token | Hex | Kullanım |
|---|---|---|
| Meadow Deep | #315B43 | Derin yaprak, gölge orman |
| Meadow Green | #6F9954 | Ana çayır |
| Sunlit Grass | #B7C97B | Güneş alan çim |
| Fern Green | #4E8263 | Eğrelti, nemli bitki |
| Warm Earth | #A9784F | Patika ve toprak |
| Soft Sand | #D2B58B | Açık taş/toprak vurgusu |
| Old Stone | #777E78 | Antik taş |
| Shadow Stone | #424D50 | Kayalık gölge |
| River Teal | #319DA5 | Ana su |
| Shallow Water | #75C8C3 | Sığ su ve yansıma |
| Water Foam | #E5F5EC | Köpük/şelale vurgusu |
| Sky Azure | #83C7E2 | Ana gökyüzü |
| Horizon Blue | #758FAF | Uzak dağ |
| Cloud Light | #E6EEF0 | Bulut ve sis ışığı |
| Bond Gold | #F1C36E | Bağ ve ödül vurgusu |
| Wind Cyan | #75E0DA | Rüzgâr ve kristal |
| Astral Violet | #9577CE | Antik/kozmik enerji |
| Night Indigo | #252B43 | Gece ve derin gölge |
| Ember Orange | #E87945 | Ateş/köz biyomu |

## 8.2 Biyom renk davranışı

### Emerald Meadows
- Ana renk: yeşil ve sıcak toprak.
- İkincil: turquoise nehir, açık mavi gökyüzü.
- Vurgu: altın güneş ve az miktarda cyan kristal.
- Gölge: koyu yeşil ve serin mavi; siyaha düşmez.

### Whispering River
- Ana renk: teal, su yeşili, ıslak taş.
- İkincil: sis beyazı, saz yeşili.
- Vurgu: cyan su ışığı ve az altın güneş yansıması.

### Forgotten Observatory
- Ana renk: yaşlı taş, bronz, soğuk gri.
- İkincil: gece indigo.
- Vurgu: kontrollü mor ve cyan enerji.
- Parlak enerji alanı ekranın tamamına yayılmaz.

### Sky Isles / ilerideki gökyüzü bölgesi
- Ana renk: açık gök mavisi, bulut beyazı, taş grisi.
- İkincil: ada üstünde yemyeşil bitki.
- Vurgu: sıcak altın güneş ve soğuk cyan enerji.
- Sis yoğunluğu uzaklık ve yükseklik hissi için kullanılır.

### Emberfall / ateş bölgesi
- Ana renk: koyu kaya ve bazalt.
- İkincil: sıcak toprak ve kül.
- Vurgu: kontrollü magma turuncusu ve kor altını.
- Her yüzey turuncu parlamaz; sıcak vurgu çatlak/çekirdek bölgelerinde kalır.

## 8.3 Renk kontrastı

- Oynanabilir patika, çevre çiminden yeterince ayrılmalı.
- Etkileşim nesneleri yalnızca renk ile anlatılmaz; şekil, ışık ve ikonla desteklenir.
- Companion rengi yakın habitatın ana rengiyle tamamen aynı olamaz.
- Uzak plan doygunluğu azaltılır; karakter yakın plan odak olarak kalır.
- Renk körlüğü erişilebilirliği için tehlike/iyileştirme/etkileşim ayrımı sadece kırmızı-yeşil farkına bağlı olmaz.

---

# 9. MALZEME VE DOKU ANAYASASI

## 9.1 Genel yaklaşım

Her yüzeyin ne olduğunu ışık ve malzemeden anlamalıyız. “Her şey aynı parlak plastik” hissi yasaktır.

Malzeme grupları:
- Organik: kürk, deri, yaprak, kök.
- Mineral: kaya, toprak, kum, kristal.
- Sıvı: nehir, gölet, şelale.
- Yapay: metal, bronz, kumaş, ahşap yapı.
- Büyülü: enerji çekirdeği, kristal, rune ve VFX.

## 9.2 PBR katmanları

Bir materyal gerektiği yerde şu bileşenleri kullanır:
- Base Color: ana renk ve boyalı detay.
- Roughness: yüzeyin mat/parlak karakteri.
- Normal: küçük kabartı ve yüzey hissi.
- Ambient Occlusion: katman birleşimlerinin derinliği.
- Metallic: yalnız gerçek metal veya metal benzeri yüzeylerde.
- Emissive: kendiliğinden ışık veren enerji/ışık alanları.

Her materyale her harita eklenmez. Mobil bellek ve GPU maliyeti gözetilir. Büyük formları normal map ile kurtarmaya çalışmayız; siluet geometriyle doğru kurulmalı.

## 9.3 Doku stili

- El işçiliği hissi; kontrollü boya geçişleri ve kenar renk varyasyonu.
- Gürültü/lekelenme bütün yüzeye eşit uygulanmaz.
- Tekrarlanan tiling izleri fark edilmemeli.
- Texture atlas kullanımı mümkün olduğunda tercih edilir.
- Çimen, kaya ve toprak arasında doğal geçiş.
- Yakın kamerada doku çözünürlüğü yeterli olmalı; uzakta mipmap/LOD ile titreşim engellenmeli.

## 9.4 Önerilen başlangıç roughness aralıkları

Bu aralıklar sanat yönü başlangıç değeridir; gerçek PBR görünümü ışık ve shader ile kontrol edilir.

| Malzeme | Roughness başlangıç aralığı | Görsel karakter |
|---|---:|---|
| Kürk/organik deri | 0.68–0.88 | Yumuşak, plastik olmayan |
| Yaprak | 0.48–0.78 | Satenimsi ama kontrollü |
| Kaya | 0.78–0.96 | Mat, aşınmış |
| Toprak | 0.82–0.98 | Kuru ve pütürlü |
| Islak kaya | 0.28–0.55 | Nemli, koyu |
| Su | 0.08–0.28 | Yansımalı |
| Kristal | 0.16–0.36 | Keskin highlight, sınırlı glow |
| Bronz/metal | 0.3–0.58 | Metal hissi ama aşırı ayna değil |
| Kumaş | 0.72–0.9 | Mat ve lifli |

---

# 10. IŞIK, GÖKYÜZÜ VE ATMOSFER

## 10.1 Emerald Meadows ana ışığı

Ana referans: sabahın ilerleyen saatleri / altın saate yaklaşan sıcak gün ışığı.
- Sıcak yönlü güneş ana formları aydınlatır.
- Gölgelerde hafif serin gökyüzü ışığı kalır.
- Yaratığın yüzü karanlıkta kaybolmaz.
- Nehirde parlak ama patlamayan highlight olur.
- Uzak dağlar atmosferik maviye yaklaşır.
- Gölge alanlarında detay korunur.

## 10.2 Sis ve atmosferik perspektif

Sis yalnız dekor değildir:
- Uzak dağlar daha açık, daha soğuk ve daha az doygun görünür.
- Orta mesafe landmark'ları hâlâ okunur.
- Yakın oynanış alanı net kalır.
- Şelale tabanında lokal su sisi olabilir.
- Kamera önünde yoğun sis karakteri kapatmaz.

## 10.3 Bulut sistemi

- Ana gökyüzü tek renk düz fon olmaz.
- Uzak bulut katmanları farklı hızda hareket edebilir.
- Gökyüzü adalarının çevresinde ince bulut şeritleri olabilir.
- Büyük bulut kütleleri landmark'ı tamamen kapatıp oynanış yönünü gizlemez.
- Mobilde hacimsel bulut yerine katmanlı mesh/billboard ve kontrollü shader tercih edilebilir.

## 10.4 Post-process

- Bloom: yalnız emissive kaynaklarda, düşük eşikle ve sınırlı yoğunlukta.
- Color grading: ana paleti korur; yeşili neonlaştırmaz.
- Depth of field: keşif/bağ kurma sinematiklerinde sınırlı; normal oynanışta kapalı veya çok hafif.
- Motion blur: mobilde varsayılan olarak kapalı veya minimum.
- Vignette: yalnız çok hafif; ekran kenarlarını karartıp HUD okunurluğunu bozmaz.
- Sharpening/upscaling: render çözünürlüğünü gizlemek için değil, doğru ölçü ve cihaz testinden sonra kullanılır.

**Yasak:** Her ışıkta aşırı bloom, tüm ekranı kaplayan sis, sürekli lens flare, aşırı doygun neon.

---

# 11. KAMERA VE KOMPOZİSYON

## 11.1 Oynanış kamerası

- Üçüncü şahıs takip kamerası.
- Oyuncu ekranın alt-orta bölgesinde kalır.
- Uzak landmark'lar oyuncunun bakış yönünde görünür.
- Companion kamera kadrajından kolayca kaybolmaz.
- Dar alanda kamera yaklaşır; ağaç ve duvarların arkasına takılmaz.
- Kamera sallantısı ve FOV değişimi kontrollü ve ayarlanabilir.
- Normal keşif sırasında geniş görüş; savaş sırasında daha sıkı takip.

## 11.2 Manzara kamerası

Özel manzara anlarında:
- Kamera yavaşça açılır.
- Ön planda küçük bir oyuncu silueti ölçeği gösterir.
- Uzak manzara ana odak olur.
- Kamera 2–4 saniyelik bir açılış yapıp kontrolü geri verir.
- Her manzara için zorunlu sinematik oynatılmaz; oyuncu dilediği an kendi kamerasıyla bakabilir.

## 11.3 Kompozisyon kuralları

- Ana odak merkezde veya üçte bir çizgilerinde yer alır.
- Patika gözü landmark'a taşır.
- Ağaç dalları kadrajı çerçeveleyebilir ama karakterin başını kapatmaz.
- Önemli düşman silueti arka planla karışmaz.
- Ufuk çizgisi sürekli karakterin başından geçmez.
- Uzak yüzen ada gökyüzünde kolayca okunur.
- Görsel yoğunluk, savaş alanlarında azaltılır.

---

# 12. EFEKT VE HAREKET SANAT YÖNÜ

## 12.1 Element şekil dili

| Element | Ana şekil dili | Renk | Hareket |
|---|---|---|---|
| Rüzgâr | Yay, spiral, uzun şerit, yaprak | Teal/cyan | Hızlı ve akışkan |
| Su | Halka, dalga, damla, yay | Turquoise/ice | Akışkan ve yumuşak |
| Ateş | Kıvılcım, kırık çizgi, kor | Ember/gold | Yükselen ve patlayıcı |
| Kaya | Çatlak, parçalanma, toz | Taş/amber | Ağır ve tok |
| Doğa | Filiz, kök, polen, yaprak | Yeşil/lime | Büyüyen ve kıvrılan |
| Işık | Yıldız, halka, yumuşak ışık noktası | Altın/cream | Temiz ve sakin |
| Gölge | Yırtık çizgi, gölge dalgası | Indigo/violet | Ani ve kaybolan |

## 12.2 Her efektin beş bölümü

1. Başlangıç işareti: oyuncu ne olacağını anlar.
2. Hazırlık: yaratık veya kaynak enerjiyi toplar.
3. Ana hareket: efektin kendisi görünür.
4. Etki anı: hasar, iyileştirme veya etkileşim netleşir.
5. Sönüş: parçacıklar ve ışık kontrollü kaybolur.

## 12.3 Mobil efekt kuralları

- Partiküller havuzlanır.
- Aynı anda yaşayan partikül sayısı sınırlanır.
- Transparan efekt katmanları üst üste yığılmaz.
- VFX yaratığın yüzünü ve düşman telegraph'ını kapatmaz.
- Düşük grafik ayarında daha az partikül ve daha kısa ömür kullanılır.
- Hasar/iyileştirme görsel olarak ayrılır.
- Parlaklık bütün sahneyi beyaza çeviremez.

---

# 13. UI / HUD GÖRSEL KİMLİĞİ

Arayüz, oyun dünyasıyla uyumlu ama okunaklı olmalı. Fantastik görünmek için her paneli süslü çerçeveyle doldurmayız.

## 13.1 Görsel dil
- Ana yüzey: koyu orman yeşili/indigo yarı opak panel.
- Vurgu: sıcak altın ve cyan.
- Köşeler: hafif yumuşak ve tutarlı; aşırı yuvarlak değil.
- Çerçeve: ince, düşük kontrastlı dekoratif çizgi.
- İkonlar: tek çizgi kalınlığı ve aynı perspektif dili.
- Tipografi: okunaklı, kısa başlıklar; küçük ekranlarda ince serif gövde yazısı kullanılmaz.

## 13.2 HUD düzeni
- Sol alt: tek hareket joystick'i.
- Sağ alt: ana saldırı ve en fazla iki aktif beceri/kaçınma alanı; beceri yerleşimi seçili companion'a göre değişir.
- Üst sol: küçük aktif companion ve sağlık durumu.
- Üst sağ: pause ve kısa hedef.
- Alt kenar: bölge adı veya bağlamsal etkileşim.
- Geliştirici FPS/telemetri oyuncu HUD'ında görünmez.

## 13.3 Panel yoğunluğu

- Keşif sırasında HUD azalır.
- Savaşta yalnız gerekli bilgiler görünür.
- Harita/çanta/koleksiyon açıldığında oyun sahnesi arka planda sakinleşir.
- Hiçbir panel karakterin veya companion'ın yüzünü kapatmaz.
- 16:9 ve 19.5:9 ekranlarda ayrı test edilir.
- Kritik dokunma alanı en az 48 dp hedeflenir; daha büyük buton gerektiğinde tercih edilir.
- Sağ/sol el, ölçek ve güvenli alan ayarları korunur.

---

# 14. SES VE GÖRSELİN BİRLİKTE ÇALIŞMASI

Ses sanat yönetiminin bir parçasıdır:
- Uzak şelale sesi, oyuncu yaklaşınca güçlenir.
- Rüzgâr sırtında ağaç ve çimen sesi artar.
- Uçan ada/antik yapı özel bir düşük frekanslı atmosfer sesi taşıyabilir.
- Yaratıkların adım, nefes, seslenme ve oyuncuya tepki sesleri kişilik kazandırır.
- Yeni companion kazanımında kısa, özgün ses motifi bulunur.
- Her beceri için başlangıç, temas ve sönüş sesleri ayrılır.
- Müzik ana manzarada genişler ama sürekli epik orkestra çalmaz; sakin keşif alanlarına nefes bırakılır.

---

# 15. BLENDER ÜRETİM STANDARDI

## 15.1 Kaynak sahne yapısı

Her Blender dosyası koleksiyonlara ayrılır:
- `00_REFERENCE`
- `01_BLOCKOUT`
- `02_HIGH_DETAIL`
- `03_RET0PO`
- `04_UV_TEXTURE`
- `05_RIG`
- `06_ANIMATION`
- `07_EXPORT`
- `08_LIGHTING_PREVIEW`

Karakter/yaratık ile çevre sahneleri ayrı dosyalarda tutulur. Her kaynak dosya yeniden açılıp düzenlenebilir olmalıdır.

## 15.2 Varlık üretim sırası

1. Siluet ve ölçü blockout.
2. Onaylı ortografik ön/yan/arka görünüş.
3. High-poly veya detay model.
4. Retopology ve deformasyon kontrolü.
5. UV unwrap ve texture atlas.
6. PBR texture üretimi.
7. Rig ve weight paint.
8. Animasyon klipleri.
9. GLB export.
10. GLB metadata ve görsel test.
11. Babylon.js runtime görüntü testi.
12. Android performans profili.

## 15.3 Blender kaynak ve GLB sözleşmesi

- 1 Blender unit = 1 metre tasarım hedefi.
- Up axis +Y; forward axis +Z; engine import yönü açıkça test edilir.
- Modelin ayak tabanı/ground contact noktası tanımlı olur.
- Root/pivot adları sabit olur.
- Mesh/material/node adları anlamlı olur.
- Doku ve materyaller GLB'ye paketlenir.
- Rig'li yaratıkta glTF skin ve animasyonların gerçekten export edildiği doğrulanır.
- Animasyon adları manifest ile eşleşir.
- GLB dosyası Blender dışında Babylon.js içinde açılır.
- Export sonrası modelin ölçeği, normali, yüz yönü ve animasyonları kontrol edilir.

## 15.4 İsimlendirme

Örnek:
- `WH_ENV_EMERALD_TERRAIN_LOD0`
- `WH_ENV_EMERALD_WATERFALL_MAIN_LOD0`
- `WH_ENV_TREE_OAK_A_LOD0`
- `WH_CREATURE_ZEPHYRA_BODY_LOD0`
- `WH_CREATURE_ZEPHYRA_RIG`
- `WH_VFX_WIND_GLIDE_RIBBON_A`
- `WH_MAT_FUR_SAND`
- `WH_TEX_ZEPHYRA_BASECOLOR_2K`

Varlık adları sürüm ve biome bilgisini taşıyabilir; rastgele `Cube.001` gibi isimlerle teslim edilmez.

---

# 16. MOBİL GÖRSEL PERFORMANS BÜTÇESİ

Bu bölüm ölçülmüş mevcut performans değil, üretim hedefidir. Nihai bütçe aynı sahne gerçek Android cihazında test edildikten sonra belirlenir.

## 16.1 Öncelik

1. Karakter ve yaratık silueti.
2. Yakın çevrede netlik ve materyal.
3. Ana landmark ve su.
4. Gölge ve aydınlatma.
5. Uzak çevre ayrıntısı.
6. Küçük parçacık ve dekor yoğunluğu.

Performans düşerse önce uzak küçük dekor, partikül yoğunluğu ve gölge çözünürlüğü azaltılır; ana yaratık kalitesi ve HUD okunurluğu ilk kurban olmaz.

## 16.2 Geometri hedefleri

Başlangıç hedef aralıkları:
- Ana companion LOD0: yaklaşık 25–45 bin üçgen.
- Sıradan companion LOD0: yaklaşık 15–30 bin üçgen.
- Companion LOD1: LOD0'ın yaklaşık %35–50'si.
- Companion LOD2: LOD0'ın yaklaşık %10–20'si.
- Büyük çevre prop'u LOD0: yaklaşık 2–8 bin üçgen.
- Uzak ağaçlar: impostor/billboard veya birleştirilmiş cluster.
- Küçük dekorlar: ortak mesh/material ve instancing.

Bu sayılar nihai limit değildir; sahne yoğunluğu, animasyon, materyal ve cihaz testiyle ayarlanır.

## 16.3 Texture hedefleri

- Ana oyuncu/baş companion: 1K–2K atlas.
- Orta önemdeki yaratık: 1K.
- Küçük prop: 256–512 veya atlas.
- Büyük çevre tiling texture: tekrar kullanılabilir 512–1K harita.
- Normal/roughness yalnız görsel fark oluşturduğunda eklenir.
- Texture compression ve mipmap test edilir.

## 16.4 Sahne optimizasyonu

- Tekrarlanan ağaç, kaya, çiçek ve çimen için instancing.
- Uzak varlıklar için LOD/impostor.
- Frustum ve mümkün olduğunda occlusion culling.
- Büyük transparan katmanlardan kaçınma.
- Tekrarlanan materyalleri birleştirme.
- Gereksiz dynamic shadow caster kullanmama.
- Uzak su ve şelale için düşük maliyetli temsil.
- Adaptive render scale yalnız gerçek cihaz profili ile doğrulanır.

## 16.5 FPS hedefleri

- Güçlü Android: 60 FPS hedef.
- Orta seviye Android: 45–60 FPS hedef aralığı.
- Giriş seviyesi Android: kararlı 30 FPS kalite profili.

Bunlar henüz elde edilmiş sonuç değildir. Test olmadan performans garantisi olarak sunulmaz.

---

# 17. ÖNCEKİ GÖRSELLERİN DEĞERLENDİRMESİ VE KALİTE ÇITASI

Önceki Art V2 Blender üretiminden gelen iki önizleme incelendi:
- `emerald_meadows_overview_v2.png`
- `zephyra_art_v2_preview.png`

Bu görseller üretimin çalıştığını ve Blender/GLB hattının temel çıktılar üretebildiğini gösterir. Fakat hedeflenen profesyonel görsel kaliteyi kanıtlamaz.

Görülen sınırlamalar:
- Dünya önizlemesi çok yüksek/tepeden açıdadır; oyuncu göz hizasında keşif hissi göstermez.
- Düz, açık ve boş arka plan çevrenin gerçek dünya hissini zayıflatır.
- Ağaç ve küçük prop siluetleri hâlâ belirgin biçimde prosedürel/primitive görünür.
- Uzak dağ, şelale, bulut, gökyüzü adası ve derin vadi katmanları görünmez.
- Zephyra önizlemesi düz arka planda izole model gösterir; yüzey, anatomi ve materyal kalitesi henüz premium final seviyede değildir.
- Modelin bir hero render'ı olması, oyunda doğru ölçek ve animasyonla iyi görüneceğini kanıtlamaz.

Bu nedenle Art V2 çıktısı **ara üretim kanıtıdır; final görsel kalite kabulü değildir.**

## 17.1 Art V1 için zorunlu preview seti

Yeni bir art pass değerlendirilirken en az şu görseller üretilmelidir:
1. Göz hizasında oynanış kamerası görünümü.
2. Geniş manzara/vista karesi.
3. Yerden hafif yükseltilmiş çevre genel planı.
4. Şelale yakın planı.
5. Uçan ada ufuk görünümü.
6. Zephyra yüz/baş yakın planı.
7. Zephyra tam gövde 3/4 görünümü.
8. Zephyra oyun kamerası ölçeğinde.
9. Rüzgâr ve bağ VFX ayrı close-up.
10. Android en-boy oranında HUD mockup.

Tek başına tepeden harita render'ı veya gri fondaki karakter render'ı kabul için yeterli değildir.

---

# 18. GÖRSEL KALİTE KABUL KAPILARI

Her asset ve sahne için 0–5 arası değerlendirme yapılır:
- 0: Yok/bozuk.
- 1: Placeholder.
- 2: İlk blockout.
- 3: Kullanılabilir art pass.
- 4: Cilalı oyun kalitesi.
- 5: Final hedef kalite.

Bu puanlar öznel sanat değerlendirmesini yapılandırır; test kanıtının yerine geçmez.

## 18.1 Dünya kabul listesi

- [ ] Ön, orta ve uzak plan ayrılır.
- [ ] Oyuncunun ilk görüşünde bir güçlü landmark bulunur.
- [ ] En az bir uzak büyük manzara merak uyandırır.
- [ ] Şelale kaynağı, düşüşü, tabanı ve sisi okunur.
- [ ] Nehir düz bir mavi şerit gibi görünmez.
- [ ] En az dört farklı bitki/ağaç siluet ailesi vardır.
- [ ] Arazi düz bir plane gibi görünmez.
- [ ] Patika doğal kıvrılır ve oyuncuyu yönlendirir.
- [ ] Uzak kenarlar sert, kare harita sınırı gibi görünmez.
- [ ] Dekorlar savaş ve yürüyüş alanını kapatmaz.
- [ ] Görüş noktaları ve gizli alanlar kompozisyonla anlatılır.
- [ ] Mobilde uzak ayrıntılar titreşim/aliasing oluşturmaz.

## 18.2 Yaratık kabul listesi

- [ ] Siluet uzaktan tanınır.
- [ ] Yüz ifadesi okunur.
- [ ] Anatomik birleşimler temizdir.
- [ ] Materyaller kürk/deri/metal/su gibi doğru his verir.
- [ ] Rig deformasyonu omuz, kalça, boyun ve kuyrukta kırılmaz.
- [ ] Idle animasyonu canlılık verir.
- [ ] Yürüme/koşma sırasında ayak kayması kontrol edilir.
- [ ] İmza hareketi yaratığın kişiliğini gösterir.
- [ ] VFX gövdeyi tamamen kapatmaz.
- [ ] GLB Babylon.js'e doğru aktarılır.
- [ ] Mobilde texture ve geometri bütçesi uygundur.

## 18.3 Yaratık keşif sunumu kabul listesi

- [ ] İlk ipucu oyuncunun dikkatini çeker ama yön duygusunu bozmaz.
- [ ] Kamera yaratığı doğru anda gösterir.
- [ ] Yaratığın özgün karakteristik hareketi görünür.
- [ ] Oyuncu/yaratık ölçeği korunur.
- [ ] Bağ animasyonu duygusal ama kısa ve atlanabilir.
- [ ] İsim/element bilgisi sade gösterilir.
- [ ] Kontrol oyuncuya sorunsuz geri döner.
- [ ] Tekrarlanan karşılaşma gereksiz uzun sinematik oynatmaz.

## 18.4 Teknik görsel kabul listesi

- [ ] Kaynak .blend açılır ve düzenlenebilir.
- [ ] GLB binary ve referansları geçerli.
- [ ] Texture dosyaları pakete dahil.
- [ ] Skin ve animasyon sayıları manifestle eşleşir.
- [ ] Babylon.js GLB'yi hatasız yükler.
- [ ] Kamera kadrajı doğru.
- [ ] Ground contact ve collider doğru.
- [ ] LOD geçişleri gözle rahatsız edici değildir.
- [ ] 20 dakikalık Android oturumunda aşırı ısınma/bellek artışı yok.
- [ ] HUD 16:9 ve uzun telefon ekranında taşmıyor.
- [ ] Performans en az hedeflenen cihaz profiline uyuyor.

## 18.5 V1'in tamamlanma koşulu

V1 tamamlanmış sayılabilmesi için:
- Sanat yönü tek bir ana estetik olarak tanımlanmalı.
- Palet, materyal, ışık, kamera ve ölçek kuralları yazılmış olmalı.
- Emerald Meadows'ın vista/landmark tasarımı net olmalı.
- Yüzen adalar ve büyük şelaleler dünyaya nasıl bağlanacağı bakımından tarif edilmiş olmalı.
- Yaratık görsel kimliği ve reveal animasyonu standartlaştırılmış olmalı.
- Blender/GLB/runtime üretim ve test kapıları yazılmış olmalı.
- Önceki düşük kaliteli V2 render'larının neden kabul edilmediği kaydedilmiş olmalı.
- Sonraki V2 (oyuncu karakteri/yaratık model üretimi) ve V3 (environment art) için uygulanabilir brief hazır olmalı.

---

# 19. SONRAKİ GÖRSEL AŞAMALARIN SINIRI

Bu belge V1'i tamamlar; aşağıdaki işleri başlatmaz:

## Visual Master V2 — Oyuncu karakteri ve Zephyra
- Konsept silueti ve ön/yan/arka görünüş.
- Organik modelleme, retopology, UV ve PBR.
- Deformasyonlu rig ve yüz/baş kontrolü.
- Idle, walk, sprint, turn, bond ve imza hareketleri.
- Oyun kamerasında model doğrulaması.
- GLB manifest ve Babylon import.

## Visual Master V3 — Emerald Meadows Environment
- Terrain, patika, nehir, şelale, orman, çiçek, taş, harabe.
- Uzak dağ ve gökyüzü adaları vista seti.
- Landmarks ve keşif cepleri.
- LOD/instancing.
- Göz hizası preview ve oyun içi kamera testi.

## Visual Master V4 — Işık ve materyal
- HDR environment, güneş/gölge, renk grading.
- PBR materyaller, su, kaya, kürk, yaprak.
- Atmospheric perspective, sis ve bulut.
- Mobil render profilleri.

## Visual Master V5 — Efekt ve animasyon
- Wind, water, healing, fire, earth, bond VFX.
- Runtime particle pooling ve telegraph.
- Çevre hareketleri ve creature personality.

## Visual Master V6 — UI / HUD
- Ana menü, takım, koleksiyon, creature detail.
- Oyun içi HUD ve kontrol görünümü.
- Mobil safe-area, sağ/sol el, erişilebilirlik.

## Visual Master V7 — Entegrasyon
- GLB'leri Babylon.js'e yerleştirme.
- Kamera, collider, animasyon ve VFX runtime bağlantısı.
- Test sahnesi ve asset validation.

## Visual Master V8 — Android QA
- DPR ve render buffer keskinliği.
- FPS, 1% low, frame-time.
- Bellek, ısı, pil, dokunma gecikmesi.
- Farklı ekran boyutları ve kalite profilleri.

Bir sonraki aşamaya geçmeden önce V1 belgesi ve referans panosu incelenir. V1 kapsamında model, harita veya runtime dosyası değiştirilmez.

---

# 20. REFERANS PANOSU — NEYİ ÖĞRENİYORUZ?

Aşağıdaki bağlantılar doğrudan kopyalanacak varlıklar değil; farklı görsel problemleri incelemek için referanslardır:

1. **Floating Isles Adventure — geniş vista ve yüzen ada/şelale ölçeği**  
   https://cdn.cubix.co/c_sharp_game_development_adventure_games_33259c65bd.webp  
   Öğrenilecek: oyuncu siluetini büyük manzaraya karşı ölçek referansı yapmak; ada, şelale ve dağ katmanlarını tek kadrajda okutmak.

2. **Dreamscape Stylized Fantasy Environment — nehir, köprü, şelale ve bitki katmanları**  
   https://media.fab.com/image_previews/gallery_images/5d392bef-8ebe-4b9c-8a72-8be869cc28c4/ada68275-90af-4f68-bb69-8bafd913f95f.jpg  
   Öğrenilecek: nehir kıyısı, mimari ve bitki örtüsünün doğal birleşimi.

3. **Stylized Meadows Open-World Environment — üretim/optimizasyon yaklaşımı**  
   https://ioanasm.artstation.com/projects/nY6gq6  
   Öğrenilecek: tiling texture, otomatik eğim materyali, foliage impostor ve sınırlı materyal aileleriyle büyük dünya üretme. Bu projede bildirilen performans başka bir motor/cihaz testidir; Wildhaven için performans garantisi olarak alınmaz.

4. **Mori Adventures — renkli ve düşsel yüzen ada dünyası**  
   https://mediencampus.h-da.de/fileadmin/user_upload/fachbereich-media/Animation-and-Game/Bachelor/projects/Semester_Catalogues/Final_20_zwo_Catalogue-1.pdf#page=54  
   Öğrenilecek: renk, ada silueti, küçük oyuncu ile büyük dünya oranı.

5. **Creature reveal mood reference — büyülü yaratık sunumu**  
   https://www.aniimoverse.com/blog/is-aniimo-a-gacha  
   Öğrenilecek: yaratığı sahne odak noktası yapma, havada kısa bir gösteri ve ışık halkası kullanımı. Wildhaven bu örneğin gacha/ödül kutusu ekonomisini kopyalamaz; yaratık keşfi oyun içi güven ve bağ sürecine dayanır.

---

# 21. SON SANAT YÖNETİMİ KARARI

Wildhaven'ın hedef görünümü:

**Sıcak, davetkâr ama gizemli; stilize ama ucuz görünmeyen; renkli ama neon olmayan; fantastik ama rastgele parlayan efekt yığınına dönüşmeyen; küçük bir mobil ekranda okunabilir ama arka planda devasa bir dünya hissi veren 3D macera.**

Oyuncu Emerald Meadows'a girdiğinde:
- Yakında rüzgârla hareket eden çimen ve çiçekleri görür.
- Orta planda kıvrılan patika ve akan nehir bulunur.
- Daha uzakta büyük bir şelale ve antik gözlemevi silueti vardır.
- Ufukta katmanlı dağlar yükselir.
- Bulutların üzerinde yüzen adalar görülür.
- Yanındaki companion küçük hareketlerle canlılık gösterir.
- Oyuncu bir tepeye çıktığında daha önce gördüğü manzaranın yeni bölümü açılır.

Yeni bir yaratık kazanıldığında:
- Önce onun varlığını çevreden hisseder.
- Sonra yaratığın kendine özgü hareketini görür.
- Kısa bir bağ ritüeli yaşar.
- Yaratık oyuncunun yanında yerini alır.
- Oyuncu onu koleksiyon ekranında değil, dünyada gerçekten tanımaya başlar.

Bu görünümün ilk sürümde tamamı oynanabilir olmak zorunda değildir. Fakat görsel dil aynı dünyaya ait olmalıdır. Uzak manzara sonraki keşiflerin vaadini verir; ilk harita ise kendi başına dolu, güzel ve oynanabilir kalır.

**V1 kabul ilkesi:** Bir render güzel görünüyor diye kabul edilmez. Oyuncu kamerasında, mobil çözünürlükte, doğru materyal/animasyonla ve performans bütçesinde aynı kaliteyi koruyorsa kabul edilir.

**Belge sonu — Visual Master V1.0**
