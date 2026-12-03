# CREATURE CLASH: WILDHAVEN
# VISUAL MASTER V2 — OYUNCU KAHRAMANI + ZEPHYRA
## Karakter üretim dosyası / Character Art & Technical Production Bible

**Sürüm:** 2.0  
**Tarih:** 3 Aralık 2026  
**Dal:** `art/visual-master-v2`  
**Kapsam:** Oyuncu karakteri ve Zephyra'nın final üretim yönü, modelleme, materyal, rig, animasyon, GLB ve oyun içi sunumu  
**Ön koşul:** Visual Master V1 sanat yönetimi  
**Motor:** Babylon.js  
**DCC:** Blender 4.x  
**Teslim standardı:** Düzenlenebilir .blend kaynak + self-contained GLB + preview render seti + manifest + otomatik doğrulama + oyun içi doğrulama

---

# 0. V2'NİN GERÇEK HEDEFİ

V2'nin hedefi iki yeni isim veya iki yeni renk paleti yazmak değildir. Oyuncu karakteri ve Zephyra'yı oyunun görsel kalitesini taşıyabilecek iki gerçek 3D varlığa dönüştürmektir.

V2 tamamlandığında:
1. Oyuncu, geçici küre/kapsül parçalarından oluşan placeholder görünümünden çıkmış olmalı.
2. Oyuncu arkadan, önden, yandan ve üç çeyrek açıdan okunabilir bir maceracı siluetine sahip olmalı.
3. Zephyra, basit geometrik parçaların bir araya getirilmiş hâli gibi görünmemeli; tek bir tasarım dili olan, yüzü ve anatomisi karakter taşıyan özgün bir yaratık olmalı.
4. Zephyra'nın üç kuyruğu, kulakları, alın kristali ve omuz rüzgâr yüzgeçleri uzaktan ayırt edilebilmeli.
5. Her iki karakterin de deformasyonlu iskeleti, temiz ağırlık haritaları ve kullanılabilir animasyon klipleri bulunmalı.
6. GLB dosyaları Blender dışındaki bir glTF doğrulayıcısı ve Babylon.js yükleme testiyle kontrol edilmeli.
7. Oyuncu + Zephyra birlikte ekrandayken mobil cihazda okunaklılık ve performans hedefleri korunmalı.
8. Hiçbir varlık yalnızca güzel bir Blender render'ı verdiği için tamamlanmış sayılmamalı; oyun kamerasında, gerçek ölçekte ve hareket hâlinde de başarılı olmalı.

**Önemli durum notu:** Bu belge üretim standardıdır. Bu dosyanın eklenmesi tek başına final model üretildiği veya oyuna entegre edildiği anlamına gelmez. Üretim, test ve entegrasyon kanıtları ayrı ayrı kaydedilecektir.

# 1. MEVCUT DURUM VE BAŞLANGIÇ NOKTASI

## 1.1 Mevcut oyuncu karakteri

Foundation 0.8 içindeki `src/player/PlayerRig.ts` Babylon.js MeshBuilder ile küre, kapsül, torus ve kutulardan bir karakter kuruyor. Gövde, baş, saç, atkı, pelerin, çanta, kollar, bacaklar, kemer ve omuz parçaları ayrı primitive mesh'lerdir. Hareket animasyonu yalnızca kol/bacak rotasyonlarına ve gövdenin küçük salınımına dayanır.

Bu yaklaşım prototipte oyuncunun sahnede bulunmasını sağlar; fakat final karakter standardını karşılamaz:
- Yüz ifadesi ve saç silueti yok denecek kadar azdır.
- Kıyafet katmanları gerçek dikiş, kıvrım, kalınlık ve malzeme farkı taşımaz.
- Omuz, dirsek, bilek, kalça ve diz anatomisi tek bir deformasyonlu gövdeye bağlı değildir.
- Koşu animasyonu ağırlık aktarımı, ayak basışı, kalça hareketi ve gövde karşı rotasyonu içermez.
- Sırt çantası ve pelerin karakterin hikâyesini anlatacak tasarım ayrıntılarına sahip değildir.

V2'de bu sınıfın görevi değişecek: `PlayerRig` primitive üretmek yerine GLB karakterini yükleyen, animasyonları yöneten ve mevcut PlayerController API'siyle uyumlu bir adaptör olacak. Kontrol/oynanış mantığı gereksiz yere yeniden yazılmayacak.

## 1.2 Mevcut Zephyra

Foundation 0.8 paketindeki `zephyra_hd_0.5.glb` önceki üretim hattında 108 mesh instance, 12 PBR materyal ve 5 animasyon klibiyle raporlanmıştır. Bu, ilk blockout'a göre ilerlemedir; ancak model hâlâ procedural rigid-part yaklaşımındadır. Önceki tasarım notlarında ağırlık haritalı deformasyonlu skin, el boyaması texture seti, ayrıntılı yüz rig'i, göz kapakları, ağız içi ve tam final sculpt/retopo bulunmadığı açıkça belirtilmiştir.

Ayrı Art V2 review paketindeki Zephyra önizlemesi de final kalite olarak kabul edilmeyecektir. İnceleme görüntüsünde anatomi ve uzuv ayrımı temiz okunmuyor; poz ve kamera modeli olduğundan daha dağınık gösteriyor. Emerald Meadows overview ise yukarıdan bakışta ağaç/zemin tekrarı, düz su şeridi ve zayıf odak hiyerarşisi taşıyor. Bunlar yeni üretimde tekrarlanmaması gereken kusurlardır.

## 1.3 Korunacaklar

- Zephyra'nın rüzgâr elementi, üç kuyruk fikri, uzun kulakları, alın kristali ve glider yüzgeçleri.
- Mevcut oyun kodundaki companion takip ve olay tetikleme kavramları.
- PlayerController hareket API'si ve mevcut kamera/oynanış bağlantıları.
- GLB yükleme ve asset doğrulama testleri.
- Foundation 0.8'in oynanış kodu; karakter art pass'i nedeniyle topluca yeniden yazılmayacak.

## 1.4 Yeniden yapılacaklar

- Oyuncu karakterinin bütün görsel gövdesi ve animasyon kaynağı.
- Zephyra'nın anatomi oranları, yüzü, uzuv bağlantıları, kuyruk geometrisi, yüzgeçleri ve rig'i.
- Placeholder materyaller yerine tasarıma özel PBR materyal/texture setleri.
- Basit hareket döngüleri yerine karakter ağırlığı ve kişiliği taşıyan animasyonlar.
- Karakterlerin oyun kamerasında okunabilirliğini doğrulayan turntable, close-up, gameplay framing ve silhouette testleri.

# 2. ORTAK KARAKTER SANAT YÖNÜ

## 2.1 Stil

**El yapımı hissi veren premium stilize 3D macera karakterleri.**

Hedef fotogerçekçilik değildir. Hedef; stilize oranlar, iyi anatomi, kontrollü yüzey ayrıntısı, malzeme ayrımı, güçlü siluet ve akıcı animasyonun birlikte çalışmasıdır.

Şu uçlardan kaçınılacak:
- Düşük poligonlu oyuncak/küp görünümü.
- Her parçanın ayrı bir top veya kapsül gibi algılandığı primitive montaj hissi.
- Plastik, aşırı parlak ve tekdüze yüzeyler.
- Her yüzeyde yoğun noise veya rastgele çizik.
- Aşırı büyük gözler ve bebeksi oranlarla karakter kimliğinin kaybolması.
- Her parçaya emissive vererek neon oyuncak görünümü.
- Sadece ön görünüşte güzel, oyun kamerasında okunmayan modeller.

## 2.2 Form hiyerarşisi

Her karakter üç ölçekte tasarlanır:

**Birinci okuma — 2 saniyelik siluet:** Ekran küçükken karakterin kim olduğu anlaşılmalı. Oyuncu için baş/omuz/çanta/pelerin; Zephyra için kulaklar/üç kuyruk/rüzgâr yüzgeçleri okunmalı.

**İkinci okuma — orta mesafe:** Kıyafet katmanları, yüz maskesi, gözler, göğüs işareti, pençeler, kristal ve karakterin element işaretleri görünmeli.

**Üçüncü okuma — yakın plan:** Dikiş, doku yönü, materyal geçişi, göz yüzeyi, pençe formu, küçük aksesuarlar ve kişilik ayrıntıları fark edilmeli.

## 2.3 Renk ve değer kontrolü

Karakterin çevreden ayrılması yalnızca doygun renk kullanmakla sağlanmaz. Renk/değer kontrastı testleri yapılmalı:
- Tam renkli görünüş.
- Gri ton/siyah-beyaz görünüş.
- Renk körlüğü simülasyonu.
- Sabah, gölge ve bulutlu ışık.
- Koyu arka plan ve parlak çimen arka planı.

Karakterin ana silueti zemine karışıyorsa çözüm rastgele emissive çizgi eklemek değildir; ana değer grupları, rim light, materyal roughness ve kamera uzaklığı düzeltilir.

# 3. OYUNCU KAHRAMANI — TASARIM KİMLİĞİ

## 3.1 Rol ve duygu

Oyuncu, Wildhaven'ın dünyasını keşfeden bir saha kâşifidir. Savaşçı zırhı içinde ağır bir kahraman değil; çevik, meraklı, hazırlıklı ve yaratıklarla bağ kurabilen bir gezgindir.

İlk izlenim:
- Dünyaya ait.
- Güven veren.
- Hareket etmeye hazır.
- Yaratıkları gölgede bırakmayan.
- Yakından bakınca kişilik taşıyan.

Oyuncu tasarımı yaratıkların görsel yıldızı olmasını engellememeli. Oyuncu, dünyaya giriş kapısıdır; Zephyra ve diğer yaratıklar duygusal bağın merkezidir.

## 3.2 Siluet

Hedef oranlar (final ölçü değil, modelleme başlangıç oranı):
- Toplam boy: 1.70–1.78 m.
- Baş: toplam boyun yaklaşık 1/7.2–1/7.5'i; stilize ama aşırı büyük değil.
- Omuz genişliği: baş genişliğinin yaklaşık 2.1–2.3 katı.
- Gövde: atletik, hafif katmanlı; ağır zırh yok.
- Bacak: gövdeye göre yeterince uzun; hareket okunurluğu yüksek.
- Sırt ekipmanı: arkadan görünüşte karakteri tanıtan ama silueti aşırı büyütmeyen.

Modelin 2D siluet testi tamamen siyah yapılır. Baş, çanta, atkı/pelerin ve ekipman tek bir şekil yığınına dönüşmemelidir.

## 3.3 Kıyafet dili

**Ana kıyafet:** Koyu petrol/orman teal tonlarında dayanıklı keşif ceketi veya kısa tunik.  
**İç katman:** Açık taş/krem kumaş.  
**Alt katman:** Hareketi kısıtlamayan koyu kahverengi/füme pantolon.  
**Ayakkabı:** Kalın tabanlı ama kaba olmayan arazi botu.  
**Atkı:** Rüzgârda hareket edebilen, tek ana vurgu rengi taşıyan kumaş.  
**Pelerin/omuz örtüsü:** Kısa, asimetrik ve kontrollü; ayaklara/animasyon rig'ine dolanmayacak.  
**Sırt çantası:** Küçük keşif çantası; harita kılıfı, su matarası, ip, küçük tılsım ve yaratık bağı sembolü.  
**Bilek/kemer:** Fonksiyonel küçük metal parçalar; altın rengi yalnızca vurgu.

## 3.4 Oyuncu imza öğesi

Oyuncunun en belirgin aksesuarı **Wildhaven Bağ Pusulası** olacak:
- Kemerin ön/yan bölümünde taşınır.
- İçinde küçük teal kristal bulunur.
- Yaratıkla bağ kurma anında hafifçe ışık verir.
- UI ile aynı sembol dilini kullanır.
- Büyük bir sci-fi cihaz gibi görünmez; antik/doğal işçilik hissi taşır.

İkinci imza öğesi: Çantanın üzerinde küçük, yıpranmış keşif arması. Bu arma oyunun logosunun küçültülmüş kopyası değil, dünyaya ait bir lonca/kaşif işaretidir.

## 3.5 Yüz ve saç

- Yüz oranları stilize insan anatomisine dayanır; oyuncak bebek yüzü yapılmaz.
- Burun, kaş, çene ve kulaklar yandan görünüşte kaybolmaz.
- Saç kütlesi tek bir pürüzsüz kap gibi durmaz; ana kütle + 4–7 okunaklı tutam grubu.
- Göz ve kaş hareketleri temel duyguları taşıyacak şekilde rig'e bağlanır.
- Kamera çoğunlukla arkadan olduğu için saçın ve baş siluetinin arkadan görünüşü ayrıca tasarlanır.
- Cinsiyet/ten rengi özelleştirmesi ileride yapılacaksa temel model buna izin verecek şekilde ayrıştırılır; V2 ilk teslimde tam karakter yaratma sistemi kapsam dışıdır.

## 3.6 Oyuncu materyalleri

| Materyal | Renk yönü | Roughness hedefi | Not |
|---|---|---:|---|
| Ana kumaş | Koyu teal/orman | 0.72–0.88 | Dokuma hissi; plastik highlight yok |
| İç kumaş | Krem/taş | 0.78–0.9 | Daha açık değer grubu |
| Deri | Sıcak koyu kahve | 0.55–0.75 | Kemer/çanta/bot |
| Metal | Eski bronz | 0.32–0.52 | Küçük alanlar |
| Kristal | Teal/cyan | 0.16–0.32 | Sınırlı emissive |
| Saç | Koyu kestane | 0.68–0.82 | Tek parça parlak plastik görünümü yok |
| Ten | Doğal sıcak ton | 0.65–0.82 | SSS yalnız performans uygunsa |

Texture hedefi: Base Color 2K tek set veya 1K atlas; Normal/Roughness yalnız gerekli yüzeylerde. Mobil için gereksiz 4K texture kullanılmayacak. Kumaşın dikişleri geometri veya kontrollü normal detayıyla verilecek; her dikiş ayrı yüksek poligon şerit olmak zorunda değil.

# 4. ZEPHYRA — YARATIK KİMLİĞİ

## 4.1 Kişilik

Zephyra yalnızca oyuncunun arkasından gelen bir pet değildir. Meraklı, çevresini dinleyen, hafif yaramaz, dikkatli ve bağ kurdukça cesurlaşan bir yol arkadaşıdır.

Davranışın görünüşe etkisi:
- Meraklandığında bir kulağı hedefe döner.
- Tehlike algıladığında gövdesini alçaltır ve üç kuyruğunu farklı açılara taşır.
- Mutlu olduğunda kuyrukların uçları yumuşakça birbirini takip eder.
- Oyuncu durduğunda doğrudan robot gibi kilitlenmez; koklar, etrafı inceler veya oyuncuya bakar.
- Oyuncu hızlandığında kısa bir hızlanma animasyonu ile yanına yetişir.
- Bağ animasyonunda önce temkinli yaklaşır, sonra güven gösterir.

## 4.2 Siluet ve anatomi

Zephyra'nın temel gövdesi tilki/vaşak esintili dört ayaklı bir rüzgâr yaratığıdır; gerçek bir hayvanın kopyası değildir.

Ana oran hedefleri:
- Omuz yüksekliği: 0.72–0.82 m.
- Burun-kuyruk merkez uzunluğu: yaklaşık 1.65–1.95 m.
- Kulak tepesiyle toplam yükseklik: yaklaşık 1.25–1.40 m.
- Gövde uzunluğu / omuz yüksekliği: 1.45–1.65.
- Baş, gövdeye göre hafif büyük; ama göz/baş oranı oyuncak görünümüne kaçmayacak.
- Bacaklar çevik, eklem noktaları görünür ve anatomik olarak tutarlı.
- Pati tabanları yere doğru düzgün temas etmeli; animasyonda havada kaymamalı.

Ölçüler yeni model için başlangıç aralığıdır. Mevcut GLB ölçüleriyle aynı kabul edilmez; oyun kamerasında oyuncuyla yan yana test edilerek sonlandırılır.

## 4.3 Üç kuyruk — en kritik tasarım öğesi

Üç kuyruk ayrı, bağımsız ve kolay okunur olmalıdır:
- Merkez kuyruk en uzun ve ana plume'dur.
- Sol/sağ kuyruklar daha kısa ve dışa açılan iki ayrı siluet taşır.
- Kuyruk kökleri aynı noktadan çıkan üç boru gibi görünmez; kalça arkasında anatomik olarak ayrılan kas/kürk bağlantıları bulunur.
- Kuyrukların uçları yaprak/kuş tüyü/rüzgâr şeridi arasında özgün bir form taşır.
- Her kuyrukta kum rengi kök, teal ana yüzey ve cyan/altın küçük uç vurgusu bulunabilir.
- Üç kuyruk yan yana paralel çubuklar gibi durmamalı; üst üste binme ve kamera açısı için farklı yükseklik/derinlik ofsetleri verilmeli.
- Kuyruklar idle, walk, sprint, turn ve glide sırasında farklı ikincil hareket taşır.
- Kuyrukların uçları oyuncunun gövdesine sürekli çarpmamalı ve zeminden geçmemeli.

**Siluet kabul testi:** Zephyra 64 px yüksekliğe küçültüldüğünde üç ayrı kuyruk kütlesi hâlâ en azından iki ayrı aralıkla okunmalı. 128 px ve üzeri görünüşte üç kuyruk açıkça seçilmeli.

## 4.4 Kulaklar

- Uzun, yaprak biçimli, tabanda kalın ve uçta incelen kulaklar.
- Dış yüzey sıcak kum/kestane; iç yüzey daha açık sıcak ton.
- İç yüzeyde kontrollü küçük rüzgâr damar deseni.
- Her kulak bağımsız hareket etmeli.
- Tehlike/merak/rahatlık durumları kulak açısıyla okunmalı.
- Kulaklar kafa hareketi sırasında birbirine veya kristale girmemeli.

## 4.5 Glider yüzgeçleri

Bunlar kuş kanadı değildir. Omuzlardan çıkan, rüzgârı yakalayan ince fantastik yüzgeçlerdir.
- Normal idle durumunda gövdeye yakın katlanır.
- Glide animasyonunda iki yana açılır.
- İç yüzeyde yarı saydam teal/cyan membran.
- Dış kenarda ince altın rüzgâr çizgisi.
- Ana gövdeye bağlandığı omuzda anatomik kök hacmi bulunur.
- Yüzgeç açıldığında ön bacakları veya başı kapatmamalı.
- Mobilde alfa/şeffaflık pahalıysa opak, ince yüzey + kenar ışığı tercih edilir.

## 4.6 Yüz kimliği

- Ana kürk: kum/altın.
- Göz çevresi: gece indigosu; gözleri çerçeveler ama tüm yüzü karartmaz.
- Göz: parlak aqua/teal, tek beyaz catchlight.
- Burun: koyu, hafif mat.
- Ağız: çok hafif gülümseme çizgisi; dişler yalnız saldırı/özel pozlarda görünür.
- Yanak işareti: iki küçük rüzgâr çizgisi; düz cyan çizgi değil, yüz formuna oturan işaret.
- Alın kristali: üçgen/oval arası fasetli, küçük ve gömülü; kafaya yapıştırılmış büyük bir anten gibi durmamalı.
- Göz kapağı ve kaş bölgesi rig'lenebilir olmalı. Sadece parlak küre göz kabul edilmez.

## 4.7 Kürk ve yüzey

- Tam gerçek zamanlı kürk sistemi kullanılmayacak; mobil hedef için pahalıdır.
- Kürk kütleleri anatomiyi destekleyen kontrollü sculpt clumps ile oluşturulur.
- Büyük form, orta form ve az sayıda küçük tutam katmanı.
- Tüy tutamları özellikle yanak, boyun, göğüs, dirsek ve kuyruk köklerinde kullanılır.
- Her yüzeye rastgele diken eklenmez.
- Normal haritası yalnızca yakından gerçekten fark yaratan bölgelerde.
- Ana kürk roughness 0.72–0.88; yüz/deri detayları farklı roughness değerleri taşır.
- Teal yüzgeç/kuyruk yüzeyleri kürkten ayrı materyal davranışı gösterir.

# 5. MODELLEME VE TOPOLOJİ STANDARDI

## 5.1 Üretim katmanları

Her karakter şu sırayla üretilecek:

1. Siluet thumbnail seti.
2. Ön/yan/arka/3-çeyrek ortografik konsept.
3. Blockout ve oran onayı.
4. Primary forms sculpt/model.
5. Secondary forms: yüz, kıyafet, kürk kütleleri, ekipman.
6. Retopology ve deformasyon loop'ları.
7. UV unwrap ve texel density.
8. Material/texture pass.
9. Rig ve weight paint.
10. Animasyon blocking.
11. Polish animasyon.
12. GLB export.
13. Blender dışı parse ve asset contract testleri.
14. Babylon sahnesinde yükleme.
15. Gerçek oyun kamerasında kalite ve performans kontrolü.

Önceki procedural mesh üretimi konsept/blockout için kullanılabilir. Final üretim standardı olarak otomatik primitive birleştirme kabul edilmez.

## 5.2 Topoloji

- Deformasyon alanlarında quad ağırlıklı akış.
- Omuz, dirsek, bilek, kalça, diz, ayak bileği, boyun, çene ve kuyruk köklerinde kontrollü loop.
- Göz kapaklarında kapanmayı destekleyen yeterli geometri.
- Ağız çevresinde deformasyon için ayrı loop.
- Keskin silhouette edge'lerinde gereksiz triangulation olmayacak.
- Export öncesi non-manifold, loose geometry, flipped normals ve duplicate vertex kontrolü.
- Blender kaynak dosyasında high-poly sculpt ve game mesh ayrı koleksiyonlarda tutulabilir; GLB'ye yalnız runtime mesh gider.

## 5.3 Poligon ve LOD hedefleri

Bunlar başlangıç bütçesidir; gerçek cihaz profili ölçüldükten sonra ayarlanır.

| Varlık | LOD0 üçgen hedefi | LOD1 | LOD2 |
|---|---:|---:|---:|
| Oyuncu | 18k–28k | 9k–14k | 3k–6k |
| Zephyra | 22k–35k | 10k–17k | 3k–7k |

- LOD0 yakın kamera/karakter menüsü.
- LOD1 normal takip kamerası.
- LOD2 uzak kamera/kalabalık.
- Ekran alanı küçükken göz, pençe ve kumaş dikişi gibi ayrıntılar gereksiz yere çizilmemeli.
- Üç kuyruk, kulak ve glider yüzgeçleri LOD2'de de ana siluet olarak korunmalı.
- Normal map, silhouette yerine kullanılmamalı.

## 5.4 UV ve texture

- Texture atlasları materyal sayısını kontrol altında tutar.
- Oyuncu: hedef 2–3 materyal slotu; Zephyra: hedef 3–4 slot.
- Texture boyutu ilk hedef 1K–2K; cihaz testi olmadan 4K yok.
- Base Color, Normal, ORM (Occlusion/Roughness/Metallic) paketlemesi glTF uyumlu hazırlanır.
- Renk haritasında yüz/ göz/ işaret detayları net ve stilize olmalı.
- UV seam yüz, göz ve ana kamera açılarına taşınmamalı.
- Texture padding ve mipmap bleeding kontrol edilmeli.

# 6. RIG STANDARDI

## 6.1 Oyuncu iskeleti

Önerilen kemik isimleri:
- root
- pelvis
- spine_01, spine_02, chest
- neck, head
- clavicle_l/r
- upper_arm_l/r, forearm_l/r, hand_l/r
- thigh_l/r, shin_l/r, foot_l/r, toe_l/r
- scarf_root / scarf_mid / scarf_tip (sınırlı kemik veya baked anim)
- pack_root (gerekirse)
- face_jaw, eyelid_upper_l/r, eyelid_lower_l/r (ilk sürümde opsiyonel)

Kurallar:
- Root hareketi gameplay controller ile karışmamalı.
- Animasyonlar root motion'suz veya kontrollü root motion ile tasarlanmalı; Babylon controller'ın pozisyonunu iki sistem aynı anda yönetmemeli.
- Ayak tabanları yerdeyken kaymamalı.
- Omuz/dirsek ve kalça/diz deformasyonları test edilmeli.
- Pelerin/atkı kemikleri az sayıda tutulmalı; mobilde CPU ve skinning maliyeti ölçülmeli.

## 6.2 Zephyra iskeleti

Önerilen kemik grupları:
- root, pelvis
- spine_01, spine_02, chest
- neck, head, jaw
- ear_l_base, ear_l_tip, ear_r_base, ear_r_tip
- foreleg_upper_l/r, foreleg_lower_l/r, paw_front_l/r
- hindleg_upper_l/r, hindleg_lower_l/r, paw_hind_l/r
- tail_center_01/02/03
- tail_left_01/02/03
- tail_right_01/02/03
- glider_l_root/mid/tip, glider_r_root/mid/tip
- eyelid_l/r (opsiyonel)
- whisker_l/r (yalnız close-up ve düşük kemik maliyeti uygunsa)

Üç kuyrukta her biri için en az 3 deformasyon segmenti hedeflenir; kuyruk hareketi tek root rotation olmamalıdır. Kuyruk uçları gecikmeli ikincil hareket taşır.

## 6.3 Weight paint

- Hiçbir vertex birden fazla uzuvdan beklenmedik biçimde etkilenmemeli.
- Normalize All ve Limit Total (4 influence) uygulanır.
- Omuz ve kalça deformasyonlarında hacim kaybı kontrol edilir.
- Zephyra'nın üç kuyruk kökünde ağırlık karışması olmamalı.
- Glider yüzgeci gövdeye yakın kapalı ve tam açık pozlarda test edilir.
- Göz/kristal/diş gibi rigid parçalar gerektiğinde ayrı bone parent olabilir; deformasyon mesh'ine karıştırılmaz.

# 7. ANİMASYON TASARIMI

## 7.1 Oyuncu klipleri

İlk teslim:
- Idle_Breath: 5–7 sn döngü; ağırlık ayakta, omuz/nefes hareketi.
- Walk: 0.9–1.1 sn; net ayak basışı ve pelvis ağırlık aktarımı.
- Jog: 0.65–0.85 sn; kol-bacak karşı hareketi.
- Sprint: 0.5–0.7 sn; öne eğim, kısa adım, çanta/atkı gecikmesi.
- Start_Move: idle'dan harekete geçiş.
- Stop_Move: hız kesme ve denge toparlama.
- Turn_Left / Turn_Right: gövde önce yön alır, ayaklar takip eder.
- Jump_Start / Fall / Land: yalnız gameplay'de zıplama varsa.
- Interact: nesne/yaratık etkileşim pozu.
- Hit / Knockback: gameplay gerektiriyorsa.

Animasyonlar aynı skeleton üzerinde uyumlu olmalı; isimler büyük/küçük harf dahil sözleşmeye uymalı.

## 7.2 Zephyra klipleri

İlk teslim:
- Idle_Calm: nefes, kulak, kuyruk ve baş mikro hareketleri.
- Idle_Curious: baş/ kulak yönelimi, bir adım yaklaşma.
- Walk: dört ayaklı çapraz yürüyüş.
- Trot: daha canlı kısa adımlar.
- Sprint: gövde uzaması, güçlü arka bacak itişi, kuyrukların geriye açılması.
- Turn_Left / Turn_Right: iç/dış bacak adımları ve kuyruk dengelemesi.
- Stop: ön/arka ağırlık toparlama.
- Glide_Start: yüzgeçler açılır, gövde yükselir.
- Glide_Loop: süzülüş, kuyruk kontrolü.
- Glide_Land: yüzgeçler kapanır, pati teması ve esneme.
- Bond_Approach: temkinli yaklaşma.
- Bond_Bow: baş/gövde alçalır, kuyruklar açılır.
- Bond_Heart: oyuncuya kısa bakış ve küçük rüzgâr halkası.
- Danger_Sense: kulaklar dikilir, gövde alçalır, kristal kısa parıldar.
- Hit / Recover: kısa, okunaklı tepki.
- Sleep: isteğe bağlı sonraki paket.

## 7.3 Animasyon kalite kuralları

- Ayak kayması kare kare incelenir.
- Döngü başlangıç/bitiş pozları uyumlu olmalı.
- Kafa ve kuyruk hareketi mekanik sinüs salınımı gibi görünmemeli.
- Hız değişince klip hızı gameplay hızına göre eşlenmeli.
- Her klipte aşırı root drift bulunmamalı.
- GLB'de animasyonlar gerçekten export edilmeli; yalnız Blender timeline'da bulunması yeterli değildir.
- Babylon.js'te AnimationGroup isimleri ve süreleri doğrulanmalı.

# 8. ZEPHYRA'NIN “VAY BE” KEŞİF / BAĞLANMA SUNUMU

Bu sekans ayrı bir gameplay/cinematic olaydır; model kalitesiyle aynı şey değildir. V2 varlıkları bu sekansı oynatabilecek şekilde hazırlanır.

Önerilen 7.5–9 saniyelik akış:
1. **0.0–0.8 sn — Rüzgâr haberi:** çevrede birkaç yaprak ters yönde döner; ses yaklaşır.
2. **0.8–1.8 sn — İlk siluet:** Zephyra çalı/taş arkasından görünür; önce kulaklar ve kuyruklar okunur.
3. **1.8–3.0 sn — Merak:** Zephyra başını eğer, bir kulağını oyuncuya çevirir.
4. **3.0–4.6 sn — Süzülme:** kısa bir yarım yay çizerek oyuncunun çevresinden geçer; yüzgeçleri açılır.
5. **4.6–5.8 sn — Yakınlaşma:** oyuncunun önünde yumuşakça yere iner; üç kuyruk gecikmeli kapanır.
6. **5.8–7.0 sn — Bağ:** oyuncunun Bağ Pusulası ve Zephyra kristali senkronize kısa bir ışık verir.
7. **7.0–9.0 sn — Kontrole dönüş:** Zephyra sol/arka takip noktasına geçer; HUD yalnızca isim/element ve kısa keşif bildirimi gösterir.

Kamera:
- Oynanış kamerasından kısa süreli kontrollü bir kadraja geçebilir.
- Kamera hareketi kullanıcı kontrolünü uzun süre kilitlememeli.
- Mobilde safe-area ve ekran oranı korunmalı.
- Yakın plan yüz gösterirken göz ve ağız deformasyonu çalışmalı.
- Sekans atlanabilir olmalı; tekrar tekrar oynatılmamalı.

VFX:
- İnce rüzgâr şeritleri, 8–20 yaprak, küçük cyan glint ve bir kısa zemin halkası.
- Aşırı bloom, ekranı kaplayan sis ve opak parçacık bulutu yok.
- Düşük cihazda particle sayısı ve shader karmaşıklığı azaltılabilir.
- VFX karakterin gözünü, yüzünü veya üç kuyruğunu kapatmamalı.

Ses:
- Yaklaşan rüzgâr, yumuşak pati inişi, kristal tınısı ve kısa bağ sesi.
- Ses seviyesi UI/oyun miksini bastırmamalı.
- Ses dosyaları henüz mevcut değilse sessiz fallback gerekir; ses dosyası varmış gibi referans verilemez.

# 9. KAMERA VE OYUN İÇİ OKUNABİLİRLİK

Test açıları:
- Arkadan normal takip kamerası.
- Yakın arkadan kamera.
- Karakter seçme/bağ ekranı 3/4 kamera.
- Ön yüz close-up.
- Yan profil.
- 64/96/128/256 px thumbnail.

Zephyra, oyuncunun gövdesini tamamen örtmemeli; oyuncu ve companion aynı siluette birleşmemeli. Companion takip offset'i yalnızca kodda sayısal olarak iyi görünmekle değil, farklı kamera açıları ve dönüşlerde kontrol edilmeli.

HUD:
- Karakterin yüzü/ana silueti üzerinde HUD paneli bulunmamalı.
- Sağ/sol alt köşedeki kontroller karakterin ayaklarını kapatmamalı.
- Companion durumu kısa ve temiz gösterilmeli; büyük debug paneli oyuncu HUD'ında bulunmamalı.

# 10. GLB VE BABYLON.JS TESLİM SÖZLEŞMESİ

Her karakter ayrı self-contained GLB olarak teslim edilir.

Beklenen yollar:
- `public/assets/characters/player/player_explorer_v2.glb`
- `public/assets/creatures/zephyra/zephyra_v2.glb`
- Kaynak Blender: `art-source/player/player_explorer_v2.blend`
- Kaynak Blender: `art-source/zephyra/zephyra_v2.blend`
- Preview: `art-previews/player/` ve `art-previews/zephyra/`
- Manifest: `art-previews/character-v2-manifest.json`

GLB şartları:
- glTF 2.0.
- Harici texture/buffer bağımlılığı yok; dosyalar self-contained.
- Y ekseni yukarı.
- 1 birim = 1 metre.
- Root scale uygulanmış.
- Ayak/pati zemine temas edecek şekilde root origin tanımlı.
- Karakter ileri yönü +Z.
- Skeleton ve animation group isimleri sözleşmeye uygun.
- Material slot ve texture sayısı manifestte raporlanır.
- Kaynak .blend düzenlenebilir olmalı; yalnız GLB yeterli değildir.

Babylon entegrasyonu:
- AssetContainer veya SceneLoader ile async yükleme.
- Yükleme başarısızsa placeholder fallback.
- AnimationGroup'lar adlarına göre map edilir.
- Oyun controller hareketi root node'u yönetir; locomotion klibi yalnız mesh/skeleton pozunu yönetir.
- Companion follow kodu korunur; modelin root yön/ölçek düzeltmesi ayrı adapter'da tutulur.
- Dispose sırasında container, animation ve event listener'lar temizlenir.
- Kaynak ve public kopya SHA-256 ile aynı olmalı.

# 11. MOBİL PERFORMANS BÜTÇESİ

Hedef cihaz sınıfı kesinleşmeden FPS garantisi verilmez. İlk hedef orta seviye Android cihazda karakter ve companion birlikteyken kararlı 30 FPS, uygun cihazlarda 60 FPS'e ölçeklenebilir olmaktır.

İlk bütçe:
- Oyuncu + Zephyra birlikte: 40k–60k LOD0 triangle toplamı üst sınır.
- Aktif karakter materyalleri: toplam 6–8 slot hedefi.
- Texture memory: iki karakter için toplam 16–24 MB hedef; gerçek GPU formatına göre değişebilir.
- Skinned mesh: oyuncu ve Zephyra başına tek ana deformasyon mesh'i veya ölçülmüş az sayıda alt mesh.
- Kemik sayısı: oyuncu 55–75; Zephyra 60–85 başlangıç hedefi.
- Animasyon: yalnız gereken klipler bellekte aktif; gereksiz klipler unload/disable edilebilir.
- Shadow caster: iki karakter; gölge çözünürlüğü cihaz profiline göre.
- VFX: karakter başına aynı anda en fazla 1–2 hafif efekt.
- Transparent overdraw: minimum.

Bu değerler performans sonucu değildir; ölçüm öncesi bütçe hedefidir. Gerçek cihaz testi yapılmadan “mobilde optimize edildi” denmeyecek.

# 12. QA / KABUL KAPILARI

## Gate A — Tasarım

- Ön/yan/arka/3-çeyrek konseptler hazır.
- Siluet thumbnail testi geçer.
- Oyuncu ve Zephyra birbirinden görsel olarak ayrılır.
- Üç kuyruk testinde net okunur.
- Renk/değer testleri geçer.

## Gate B — Model

- Anatomik oranlar onaylı.
- Deformasyon bölgelerinde temiz topology.
- Non-manifold/loose geometry yok.
- UV ve texel density kontrolü tamam.
- Materyal ayrımı yakın ve uzak kamerada çalışır.

## Gate C — Rig

- Kemik isimleri ve hiyerarşi doğru.
- Weight normalize ve 4 influence limit.
- Extreme pose testleri geçer.
- Ayak/pati tabanları bükülme ve kayma yapmaz.
- Zephyra kuyrukları bağımsız ve doğal hareket eder.
- Glider yüzgeçleri kapalı/açık pozlarda clipping yapmaz.

## Gate D — Animation

- Tüm zorunlu klipler mevcut.
- Loop seam yok.
- Root drift yok.
- Ayak kayması kabul sınırında.
- Klip hızları gameplay hareketiyle uyumlu.
- Babylon AnimationGroup isimleri ve süreleri doğrulanır.

## Gate E — GLB

- glTF 2.0 parse başarılı.
- Mesh, node, skin, inverse bind matrix, material ve texture referansları geçerli.
- Animasyon channel/target referansları geçerli.
- External URI yok.
- Manifest SHA-256 ile eşleşir.
- Public ve source GLB kopyaları byte-byte aynı.

## Gate F — Oyun entegrasyonu

- PlayerController API'si bozulmaz.
- Kamera, collision capsule ve gameplay root uyumlu.
- Companion takipte yön ve offset doğru.
- Idle/walk/sprint/turn geçişleri gerçek oyunda çalışır.
- Pause/resume ve dispose sonrası animasyonlar sızıntı yapmaz.
- HUD karakteri kapatmaz.

## Gate G — Cihaz

- En az bir gerçek Android cihazda yatay ve farklı aspect ratio testleri.
- 10 dakikalık hareket + companion takip testi.
- Bellek/texture yükü gözlemi.
- FPS ve frame-time kaydı.
- Isınma/termal düşüş kontrolü.
- Düşük kalite ayarında LOD ve VFX azaltma testi.

# 13. TEST SENARYOLARI

1. Player GLB ilk yüklemede hata vermeden açılır.
2. Zephyra GLB ilk yüklemede hata vermeden açılır.
3. Her iki model doğru ölçekte ve doğru ileri yönde görünür.
4. Oyuncu idle'da nefes alır; ayaklar zemine temas eder.
5. Walk → jog → sprint geçişleri kesintisizdir.
6. Zephyra idle'da kulak ve kuyruk mikro hareketi yapar.
7. Zephyra walk/trot/sprint'te pati kaydırmaz.
8. Zephyra dönüşte üç kuyruğu doğal denge hareketi yapar.
9. Glide_Start → Glide_Loop → Glide_Land sırası doğru oynar.
10. Bond sekansı sonunda Zephyra takip moduna döner.
11. Oyuncu 180° ve 360° dönerken companion oyuncunun içine girmez.
12. Kamera yakın/uzak geçişlerinde mesh clipping veya ani LOD pop yok.
13. GLB dosyaları tek başına açılır; dış dosya isteği yapmaz.
14. Animasyon klipleri Babylon'da bulunur ve oynatılır.
15. Source/public dosyaları SHA-256 ile eşleşir.
16. Mobil kalite ayarında materyal ve VFX sadeleşir ama siluet korunur.

# 14. TESLİM PAKETİ

V2'nin tamamlanmış sayılması için:
- [ ] Player Explorer .blend
- [ ] Player Explorer GLB
- [ ] Zephyra .blend
- [ ] Zephyra GLB
- [ ] Player preview: front, side, back, 3/4, close-up, silhouette
- [ ] Zephyra preview: front, side, back, 3/4, face close-up, three-tail silhouette
- [ ] Player animation sheet / clip list
- [ ] Zephyra animation sheet / clip list
- [ ] Texture/material manifest
- [ ] Triangle/bone/material/texture metrics
- [ ] GLB parser test output
- [ ] Babylon runtime test output
- [ ] Gameplay camera screenshot
- [ ] Android device test record
- [ ] SHA-256 manifest
- [ ] Rollback-safe integration commit

# 15. V2 DIŞINDA TUTULANLAR

- Emerald Meadows haritasının yeniden yapılması (ayrı aşama).
- Yeni uçan ada/şelale/dağ üretimi (V1 dünya aşamasına geri dönülecek).
- Pyroclaw ve Aquoris'in final karakter pass'i.
- Yeni savaş yetenekleri ve denge.
- Tam karakter özelleştirme sistemi.
- Binek sistemi.
- Yeni görev ve hikâye sistemi.
- Canlı Pages deploy.

# 16. ÜRETİM SIRASI VE DURUM TAKİBİ

V2 iki alt teslimata ayrılır; ikisi de aynı aşama içindedir.

**V2-A — Zephyra**
1. Mevcut model ve review GLB'lerin karşılaştırmalı incelemesi.
2. Siluet/konsept sayfası.
3. Yeni sculpt/game mesh.
4. Rig/weight paint.
5. Animasyon seti.
6. GLB/manifest/test.
7. Babylon oyun sahnesi entegrasyonu.

**V2-B — Oyuncu**
1. Placeholder PlayerRig'in ölçü/kamera analizi.
2. Karakter konsepti ve ekipman tasarımı.
3. Model/UV/material.
4. Rig/weight paint.
5. Locomotion animasyonları.
6. GLB/manifest/test.
7. PlayerRig adapter entegrasyonu.

Önce Zephyra üretimi yapılır; çünkü oyuncunun companion ile ölçek, kamera ve duygusal bağ ilişkisini belirler. Ardından oyuncu modeli Zephyra ile birlikte kadrajda değerlendirilir.

**Tamamlandı tanımı:** Yalnızca dosyanın var olması değil; modelin oyun kamerasında iyi görünmesi, animasyonların doğru çalışması, Babylon'da yüklenmesi ve testlerin kanıtlanmasıdır.
