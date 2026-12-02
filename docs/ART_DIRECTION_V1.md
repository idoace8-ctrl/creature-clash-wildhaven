# CREATURE CLASH: WILDHAVEN — Görsel Yönetim ve Varlık Tasarım Rehberi v1.0

**Durum:** Üretim standardı / ilk Blender art pass  
**Tarih:** 2 Aralık 2026  
**Kapsam:** Dünya, altı yaratık, materyal dili, animasyon, efektler, mobil bütçeler ve kalite kapıları

Bu belge bir üretim tasarım kararıdır; burada tarif edilen bütün varlıkların tamamlandığı anlamına gelmez. Üretilmiş Blender/GLB dosyaları ayrıca pipeline manifesti ve CI çıktısıyla doğrulanır.

---

## 1. Ana sanat kararı

**Yön:** Premium stylized fantasy; elle boyanmış hissi veren, güçlü siluetli, okunaklı ve dokunsal 3D.

Oyun fotogerçekçi olmaya çalışmayacak. Görsel kaliteyi şu dört unsurla kuracağız:

1. **Büyük ve okunaklı şekiller:** Oyuncu 10–20 metre uzaktan yaratığın kimliğini ve elementini anlamalı.
2. **Katmanlı yüzey:** Ana renk, bölgesel renk kırılımı, küçük aşınma/benek, kontrollü roughness ve gerektiği yerde normal detayı. Her yüzeyi gürültülü texture ile kirletmeyeceğiz.
3. **Işık ve atmosfer:** Sıcak güneş, serin gölge, bölgeye özel sis, su yansımaları ve küçük emissive vurgular.
4. **Animasyonla kişilik:** Kulak, kuyruk, gövde ağırlığı, bakış ve nefes; statik modelden daha fazla karakter hissi vermeli.

**Kalite ilkesi:** Bir yaratık yalnızca güzel bir render değildir. Oyun kamerasında okunmalı, doğru ölçekte olmalı, rig/animasyon taşımalı, GLB'ye aktarılmalı ve Babylon.js içinde kontrol edilebilmelidir.

## 2. Global ölçek ve kamera

- Dünya birimi: 1 Blender unit = 1 metre.
- Yukarı eksen: +Y; yaratıkların ileri yönü: +Z.
- Başlangıç oynanabilir alanı: 80 × 80 metre. Bu, ilk bölgenin tamamı değil; sonraki aşamada bölge parçaları/chunk'lar eklenebilir.
- Oyuncu ve companion aynı ölçü sözleşmesini kullanır.
- Kamera: üçüncü şahıs, omuz arkası; karakter ekranın alt-orta bölgesinde kalır.
- VFX, oyuncu veya yaratığın yüzünü ve saldırı yönünü kapatamaz.

## 3. Renk ve materyal sistemi

| Token | Renk | Kullanım |
|---|---|---|
| Wildhaven Grass | #557D45 | Ana çayır, yosun |
| Meadow Light | #A9B96A | Güneş alan çim, yeni yaprak |
| Deep Forest | #284D3B | Gölge yaprak, uzak ağaç |
| Warm Earth | #9B704B | Toprak patika, ağaç kabuğu |
| Old Stone | #777A70 | Antik taş ve kayalar |
| River Teal | #2D9C9B | Su ve su bitkileri |
| Ice Cyan | #8CE9DF | Kristal, göz, küçük emissive |
| Sun Gold | #F2B85C | Bağ işareti, küçük metal ve çiçek |
| Night Indigo | #20243B | Gölge, göz çevresi, koyu metal |
| Ember Orange | #E9783D | Ateş ve magma |
| Astral Violet | #8D69D6 | Gölge/kozmik enerji |

Materyal kuralları:
- Kürk: ana roughness yaklaşık 0.72–0.88; geniş yumuşak highlight, plastik parlaklık yok.
- Yaprak: roughness 0.55–0.78; kenar ve alt yüzey renkleri ayrılmalı.
- Kaya: roughness 0.78–0.95; büyük bevel ve renk varyasyonu, keskin noise yok.
- Su: roughness 0.12–0.28; kontrollü teal/cyan, mobilde gerçek zamanlı pahalı refraction zorunlu değil.
- Kristal: metallic düşük/orta, roughness 0.18–0.35; emissive yalnız vurgu.
- Metal/antik alaşım: roughness 0.32–0.55; altın yalnız küçük alanlarda.

Final karakterlerde base-color haritası el boyaması hissi taşımalı. Normal ve roughness haritaları yalnız silueti veya malzeme algısını gerçekten iyileştirdiğinde kullanılmalı. İlk Blender art pass'te materyal renkleri ve geometrik detaylar üretilebilir; bu pass el boyaması texture tamamlandı demek değildir.

## 4. Dünya: Wildhaven

### 4.1 Emerald Meadows — başlangıç bölgesi

**Duygu:** Güvenli ama keşfe açık, sıcak sabah ışığı, rüzgârla hareket eden yüksek otlar.

- Yuvarlak tepeli, yumuşak inişli arazi; dümdüz bir düzlem olmayacak.
- Oyuncunun başlangıç noktasından görülebilen, kıvrılan açık toprak patika.
- Sağ/Doğu tarafta Whispering River'a bağlanacak akarsu koridoru.
- Ağaçlar kümeler halinde; oynanış koridorlarını kapatmayacak. Her ağaç tek tip kopya görünmeyecek.
- Çim, çiçek, eğrelti ve çalılar yükseklik/ışık/zemin durumuna göre kümelenecek.
- Su kenarında yuvarlak taş, saz, nilüfer ve küçük kristal birikimleri.
- Uzak kuzeybatıda Forgotten Observatory yönünü haber veren kırık taş gözlemevi kalıntısı.
- Gizli keşif noktaları: yıkık taşın arkasında kaynak, küçük ışık kristali ve yaratık izleri.
- İlk karşılaşma: Zephyra'nın uzaktan görünen üç kuyruğu/iz bırakan rüzgâr yaprakları.

İlk 80 × 80 m art pass için yerleşim:
- Başlangıç: (0, -28)
- Ana patika: güneyden başlar, merkezden hafif batıya kıvrılır, kuzeybatı kalıntısına yönelir.
- Nehir: doğu kenarı boyunca kıvrılarak akar; geçiş noktası sonraki oynanış adımıdır.
- Gözlemevi kalıntısı: yaklaşık (-21, 22)
- Geniş keşif çayırı: merkez ve güneybatı; ağaç kümeleri çerçeve görevi görür.

### 4.2 Whispering River

**Duygu:** Serin, sakin, hafif mistik; suyun sesi ve canlı ışığı.

- Ana akarsu, sığ kıyı düzlükleri, küçük çağlayan ve daha derin havuz.
- Taşlar suya doğru katmanlı iner; su düz mavi bir şerit gibi görünmez.
- Su bitkileri, sazlar ve nilüfer kümeleri.
- Aquoris için geniş ve sakin su yüzeyleri; su yaratıklarının davranışını destekleyen alanlar.
- Su altı hissi gerçek zamanlı ağır shader yerine seçilmiş transparan mesh, ışıklı partikül ve renk katmanlarıyla kurulabilir.

### 4.3 Forgotten Observatory

**Duygu:** Antik, sessiz ve kozmik; taş mimarinin içinde kaybolmuş yıldız bilgisi.

- Kırık dairesel platform, devrilmiş sütunlar, yarım astronomi halkaları.
- Koyu taş, yaşlanmış bronz ve kontrollü mor/cyan enerji.
- Havada yüzen küçük taş parçaları; yalnız odak noktalarında.
- Gece gökyüzü hissi veren ışık/partikül motifleri.
- Hikâye ve özel görev alanı; başlangıç bölgesinin dekoru değil, ilerleme hedefi.

## 5. Altı ana yaratık — üretim tasarımı

Her yaratık aynı kalite kapılarından geçer: güçlü siluet, ayrı yüz kimliği, tutarlı PBR, deformasyonlu rig, temel hareket klipleri, yetenek VFX'i, GLB doğrulama ve oyun içi test.

### 5.1 ZEPHYRA — Rüzgâr / hızlı keşif companion'ı

- **Siluet:** İnce ama kaslı dört ayaklı tilki-vaşak gövdesi; uzun yaprak kulaklar; omuzlarda kuş kanadı olmayan rüzgâr yüzgeçleri.
- **İmza:** Bir uzun merkez plume ve iki yan plume'dan oluşan üç ayrı kuyruk. Üçü uzaktan birbirine karışmamalı.
- **Yüz:** Derin indigo göz maskesi, parlak aqua gözler, iki yumuşak yanak işareti, alın rüzgâr kristali.
- **Renk:** Kum/altın ana kürk (#C7AB7D), sıcak tarçın gölgeler (#A16130), teal kuyruk ve yüzgeç (#1AA09E), buz cyan göğüs/kristal (#7AE6DE), indigo göz çevresi (#1A2133).
- **Kişilik:** Meraklı, dikkatli, oyuncuya bağlandıkça cesur.
- **Rol:** Takip, flank, tehlike sezgisi, kısa süzülüş; ileri sürümde hafif binek.
- **Animasyon:** Idle, Walk, Sprint, Turn, Glide, Attack, Hit, Bond, DangerSense.
- **VFX:** İnce teal rüzgâr şeritleri, yaprak parçacıkları, kristalden kısa cyan darbe. Büyük opak kasırga yok.
- **İlk Blender art pass:** Baş, gövde, dört ayak, üç kuyruk, iki kulak, iki glider fin, yüz ve kristal ayrıntıları; rig ve animasyon testleri. İlk pass final sculpt/texture değildir.

### 5.2 PYROCLAW — Ateş/Kaya / tank

- **Siluet:** Alçak ağırlık merkezi, geniş omuzlar, güçlü ön ayaklar, bazalt plakalı sırt; sıradan bir ejderha veya taş golem gibi görünmemeli.
- **İmza:** Omuzlardan enseye uzanan kırık bazalt kalkanı ve göğüste kor çekirdeği.
- **Yüz:** Kısa geniş çene, derin göz yuvaları, ağır kaş plakası.
- **Renk:** Bazalt #343943, sıcak kaya #78665A, magma #E9783D, çekirdek altın #F2B85C.
- **Rol:** Ön safta hasar emme, takım koruması, kırılabilir kaya/engel açma.
- **Animasyon:** HeavyIdle, HeavyWalk, Charge, Guard, Slam, BreakRock, FireBurst, Hit, Victory.
- **VFX:** Çatlaklardan düşük yoğunluklu emissive kor, darbede kaya tozu ve kısa magma kıvılcımı.

### 5.3 AQUORIS — Su / destek ve iyileştirme

- **Siluet:** Manta/ışın balığı benzeri yüzen gövde; geniş kanat benzeri yan yüzgeçler, ince kuyruk.
- **İmza:** Yarı saydam su membranı ve merkezde inci benzeri su çekirdeği.
- **Yüz:** Küçük, sakin gözler; yüzgeç uçlarında cyan ışık çizgileri.
- **Renk:** Derin su #246C82, turkuaz #43B8B5, köpük #B7F0E8, inci #E4E9D9.
- **Rol:** Takım iyileştirme, su darbesi, su geçişi.
- **Animasyon:** FloatIdle, GlideSwim, Heal, WaterPulse, Dive, Hit.
- **VFX:** Halka halka su rünleri, küçük damlalar, yumuşak şifa ışığı; aşırı bloom yok.

### 5.4 MOSSBACK — Doğa/Kaya / savunma ve ağır mount

- **Siluet:** Kaplumbağa ve geyik izlenimi; geniş kabuk, dört kalın bacak, başta dallanmış küçük boynuzlar.
- **İmza:** Kabuk üzerinde kaya plakaları, yosun ve minik bitki adacıkları.
- **Yüz:** Yaşlı ve sakin; küçük sıcak gözler.
- **Renk:** Yosun #557D45, yaşlı taş #777A70, kabuk kahvesi #795B43, filiz #A9B96A.
- **Rol:** Savunma, ağır binek, çevreyi canlandırma/bitki büyütme.
- **Animasyon:** HeavyIdle, HeavyWalk, Guard, RootBloom, Stomp, MountWalk, Hit.
- **VFX:** Toprak halkası, filiz/çiçek büyümesi, yaprak ve spor parçacıkları.

### 5.5 LUMIBUN — Işık / keşif companion'ı

- **Siluet:** Büyük kulaklı, tüylü tavşan; küçük gövde ama büyük okunaklı yüz ve ayaklar.
- **İmza:** Kulak uçlarında ışık kristalleri ve göğüste yumuşak parlayan desen.
- **Yüz:** Büyük parlak göz, kısa burun, okunaklı sevimli ifade.
- **Renk:** Krem #E9DFC7, açık altın #F2D28C, mint #8CE9DF, gece indigo göz.
- **Rol:** Kaynak/gizli nesne sezme, omuz yoldaşı, ışık etkileşimi.
- **Animasyon:** Idle, Hop, EarListen, FindResource, GlowPulse, ShoulderRide, Bond.
- **VFX:** Küçük ışık tozları, yön gösteren kısa ışık izi, kristal parlaması.

### 5.6 UMBRAFANG — Gölge / gizlilik ve pusu

- **Siluet:** Uzun ve alçak panter; ince bacaklar, geniş omuz, esnek omurga, uzun kuyruk.
- **İmza:** Gövde üzerinde kesintili mor gölge çizgileri ve kuyruk ucunda gölge kristali.
- **Yüz:** Dar göz, güçlü çene çizgisi; karanlık ama okunaklı.
- **Renk:** Night Indigo #20243B, mor #5B477F, Astral Violet #8D69D6, soğuk cyan küçük göz vurgusu.
- **Rol:** Gizlilik, flank, pusu ve gölge geçidi.
- **Animasyon:** SilentWalk, Sprint, Pounce, ShadowFade, RiftStep, Hit, Victory.
- **VFX:** Kenarlarda mor bozulma, kısa gölge izi ve düşük yoğunluklu sis; karakter silueti kaybolmamalı.

## 6. Element VFX sistemi

| Element | Ana şekil dili | Renk/ışık | Oyun içi davranış |
|---|---|---|---|
| Rüzgâr | Spiral şerit, yaprak, ince yay | Teal/cyan | Yön ve hız hissi |
| Ateş/Kaya | Kırık çizgi, kıvılcım, toz | Ember/gold | Darbe ve ağırlık |
| Su | Halka, damla, dalga | Teal/ice | İyileştirme ve akış |
| Doğa | Filiz, kök, spor, yaprak | Green/lime | Büyüme ve koruma |
| Işık | Yumuşak halka, yıldız, mote | Warm gold/ice | Keşif ve işaretleme |
| Gölge | Keskin iz, yırtık halka, mor sis | Indigo/violet | Pusu ve kısa yer değiştirme |

### Efekt üretim kuralları

- Her yeteneğin bir **başlangıç işareti**, bir **ana hareketi**, bir **çarpma/iyileştirme anı** ve bir **sönüşü** olmalı.
- VFX animasyonu oynanış zamanlamasıyla koddan tetiklenmeli; Blender yalnızca mesh/flipbook/animasyon kaynağı sağlar.
- Partikül sistemleri havuzlanmalı; her frame yeni nesne yaratılmamalı.
- Mobilde pahalı volumetric, uzun transparan katman yığınları ve sürekli gerçek zamanlı refraction varsayılan olmayacak.
- Ekran kalabalıklaştığında VFX sayısı ve yarıçapı azaltılabilecek.

## 7. Animasyon ve rig standardı

Her yaratık:
- Tek, anlaşılır root/pivot; ayak tabanı Y≈0.
- Deformasyonlu armature; gövde, omurga, baş, dört uzuv, kuyruk(lar), kulak/kanat/özel parçalar için adlandırılmış kemikler.
- Ağırlık haritası kontrolü; omuz, kalça, boyun ve kuyruk tabanlarında kırılma olmamalı.
- Döngü klipleri: Idle/Walk/Sprint; tek seferlik: Attack/Ability/Hit/Bond/Victory.
- Root motion kullanılacaksa oyun fiziğiyle açık bir sözleşme kurulmalı; aksi halde hareket Babylon.js kontrolünden gelir.
- Animasyon adları sabit ve manifestte listelenmiş olmalı.

## 8. Mobil varlık bütçeleri — hedef, mevcut ölçüm değil

| Varlık | LOD0 hedef | LOD1 hedef | LOD2 hedef |
|---|---:|---:|---:|
| Ana companion | 25–45 bin üçgen | 10–18 bin | 3–6 bin |
| Sıradan yaratık | 15–30 bin | 7–12 bin | 2–4 bin |
| Büyük dünya prop'u | 2–8 bin | 1–3 bin | 300–900 |
| Ağaç/bitki varyantı | 1–4 bin | 500–1.5 bin | billboard/cluster |

Ek hedefler:
- Ana karakter texture: 1K–2K atlas; küçük yaratık/prop: 512–1K.
- Mümkün olduğunda material atlası ve ortak shader; görünür draw call sayısı kontrol altında.
- Uzak çevre için LOD, frustum/occlusion culling ve instance kullanımı.
- Mobilde hedef cihaz profili belirlenmeden tek bir FPS garantisi verilmez.

## 9. Blender → GLB → Babylon kabul kapıları

1. Kaynak .blend kaydedilir ve yeniden açılabilir.
2. Mesh ölçeği, normaller, pivot ve ileri yön kontrol edilir.
3. Materyal ve texture bağlantıları GLB içinde paketlenir; harici dosya yolu kalmaz.
4. Rig varsa glTF skins ve animations alanları doğrulanır.
5. Animasyon adları ve kemik hedefleri manifestte bulunur.
6. GLB bağımsız açılabilir, binary buffer sınırları geçerlidir.
7. Babylon.js loader GLB'yi gerçekten yükler; model doğru yönde ve ölçekte görünür.
8. Animasyonlar tarayıcıda denenir.
9. Gerçek Android cihazda bellek, yükleme ve FPS ölçülür.

## 10. Üretim sırası ve kararlar

1. **Art Direction v1:** Bu belge ve renk/ölçek/kalite sözleşmesi.
2. **Emerald Meadows environment art pass:** arazi, patika, su, bitki, kaya, gözlemevi ve ışık.
3. **Zephyra art pass:** siluet ve anatomi, rig, temel klipler, ilk texture yaklaşımı.
4. **VFX kit v1:** wind glide, bond, hit ve element işaretleri.
5. **Babylon entegrasyonu:** yeni GLB varlıklarını oyunda eski blokoutların yerine kontrollü geçirmek.
6. **Whispering River ve Forgotten Observatory:** ilk bölge standardı oturduktan sonra.
7. **Kalan beş yaratık:** aynı sanat/rig/LOD sözleşmesine göre.

**Korunacak:** çalışan Babylon.js/Vite oyun temeli, oyuncu hareketi, kamera, input ve CI.  
**Yeniden üretilecek:** final karakter meshleri, materyaller/textures, çevre seti, VFX mesh kaynakları ve animasyonlar.  
**Bir kerede çöpe atılmayacak:** Foundation projesi ve mevcut çalışan kod.  
