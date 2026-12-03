# VISUAL MASTER V2 — OYUNCU KARAKTERİ VE ZEPHYRA
## Karakter Tasarım Dosyası / Production Character Bible

**Sürüm:** V2.0 — Trainer + Zephyra  
**Tarih:** 3 Aralık 2026  
**Kapsam:** Yalnızca oyuncu karakteri ve Zephyra  
**Ön koşul:** Visual Master V1 sanat kimliği  
**Üretim aracı:** Blender 4.x  
**Teslim:** Düzenlenebilir .blend + ayrı rigged GLB'ler + preview renders + manifest  
**Runtime hedefi:** Babylon.js / glTF 2.0  
**Durum ilkesi:** Concept, blockout, rigged prototype, art-review candidate, approved ve integrated farklı statülerdir.

---

# 0. V2'NİN HEDEFİ VE SINIRI

Bu aşama Wildhaven'ın görsel kimliğini en çok taşıyacak iki karakterin üretilebilir ve test edilebilir tasarım standardını belirler:
1. Yaban Muhafızı — oyuncunun dünyayı keşfettiği ana karakter.
2. Zephyra — ilk ve en önemli rüzgâr companion'ı.

Bu aşamada Aquoris, Pyroclaw, harita, büyük VFX sistemi, HUD, savaş, görev ve diğer yaratıklar yeniden üretilmez. Bu iki karakterin standardı oluşturulduktan sonra diğer varlıklara taşınır.

## 0.1 Statüler
- **Concept:** Görsel fikir ve referans.
- **Blockout:** Oran ve siluet testi.
- **Rigged prototype:** Armature, skin ve ilk animasyonlar var; nihai deformasyon/texture/animasyon cilası eksik olabilir.
- **Art review candidate:** Model, materyal, animasyon ve render seti değerlendirmeye hazır.
- **Approved game asset:** Blender, GLB, Babylon runtime ve Android test kapılarını geçti.
- **Integrated:** Gerçek oyun build'inde kullanılıyor.

Bir GLB dosyasının oluşması tek başına approved veya integrated anlamına gelmez.

## 0.2 V2 kabul hedefi
- Oyuncu karakterinin ön/yan/arka silueti ve ekipmanı tutarlı.
- Zephyra'nın dört ayaklı anatomisi, üç kuyruğu, yüzü ve rüzgâr yüzgeçleri uzaktan tanınabilir.
- Her iki karakterde isimlendirilmiş armature ve gerçek glTF skin verisi.
- En az dört oyuncu ve altı Zephyra animasyon klibi.
- Blender kaynak dosyası yeniden açılabilir ve düzenlenebilir.
- GLB manifestinde skin ve animasyonlar doğrulanır.
- Ön, yan, arka, 3/4 ve oyun kamerası renderları alınır.
- Eksikler ve sonraki manuel polish işleri açıkça raporlanır.
- Hiçbir karakter Foundation 0.8'e otomatik olarak entegre edilmez; önce runtime testi gerekir.

---

# 1. ORTAK KARAKTER SANAT DİLİ

## 1.1 Stil kararı
**Premium stylized fantasy; yarı gerçekçi oran, el yapımı yüzey, sıcak ifadeler ve güçlü okunaklı siluet.**

Karakterler:
- Plastik oyuncak gibi tamamen pürüzsüz olmayacak.
- Foto-gerçekçi olmadan anatomik mantık taşıyacak.
- Yakından bakıldığında yüz, eklem, kumaş, deri, kürk ve metal ayrıntıları gösterecek.
- Uzak oyun kamerasında ana renk blokları ve siluet hemen anlaşılacak.
- Mikro ayrıntıyla kirletilmeyecek; mobil ekranda kaybolan detay öncelik değil.

## 1.2 Beş ortak görsel kural
1. Güçlü büyük form önce; küçük detay sonra.
2. Yüz, yaratığın/oyuncunun duygusunu taşıyan odak noktasıdır.
3. PBR yüzey, malzemenin ne olduğunu anlatmalıdır; her şey aynı parlak plastik gibi görünmemelidir.
4. Animasyon modeli değil, karakteri anlatır.
5. Model yalnız Blender viewport'ta değil, gerçek oyun kamerasında da okunmalıdır.

## 1.3 Renk imzası
Ana palet: derin teal, krem, koyu çam yeşili, sıcak deri ve kontrollü altın.  
Enerji rengi: buz cyan.  
Materyal imzası: mat kumaş, sıcak deri, yumuşak kürk, küçük parlak kristal ve az miktarda bronz.

---

# 2. OYUNCU KARAKTERİ — YABAN MUHAFIZI

## 2.1 Rol ve kişilik
Oyuncu, Wildhaven'ı keşfeden ve yaratıklarla güven kurabilen bir Yaban Muhafızıdır. Ağır zırhlı şövalye veya sıradan savaşçı değildir. Görsel mesajı: gezgin, meraklı, çevik, hazırlıklı ve yaratıklarla bağ kuran keşifçi.

Önerilen sunum: genç yetişkin, cinsiyet ifadesi nötr/kolay özelleştirilebilir, atletik ama aşırı kaslı olmayan gövde. Saç koyu kestane ve dağınık ama kontrollüdür. Yüz sıcak, meraklı ve cesur görünür.

## 2.2 Ölçek sözleşmesi
Blender unit = metre.

| Bölüm | Yaklaşık hedef |
|---|---:|
| Toplam boy | 1.72–1.78 m |
| Baş yüksekliği | 0.25–0.28 m |
| Omuz genişliği | 0.42–0.46 m |
| Gövde yüksekliği | 0.48–0.55 m |
| Kol uzunluğu | 0.58–0.64 m |
| Kalça-ayak tabanı | 0.82–0.90 m |
| Sırt çantası çıkıntısı | 0.14–0.20 m |

Bunlar blockout hedefidir; final oranlar ortografik turnaround ve oyun kamerasında doğrulanır.

## 2.3 Siluet
Uzak mesafede şu dört özellik okunmalıdır:
1. Baş ve saç şekli.
2. Omuzdan açılan teal kapüşon/pelerin.
3. Sırt çantası ve rulo harita.
4. Belde kemer, ekipman cepleri ve sağlam keşif botları.

Siluet:
- Omuzlarda hafif genişleme.
- Belde toparlanan tunik.
- Hareket için serbest kalça ve diz.
- Kısa pelerin arka silueti; bacakları tamamen kapatmaz.
- Sırt çantası baş ve omuz çizgisini yutmaz.

## 2.4 Kıyafet katmanları

### İç katman — tunik
- Kırık beyaz/krem keten.
- Boyun ve manşetlerde dikiş.
- Göğüs ve dirsek çevresinde kumaş katları.
- Tek düz krem yerine düşük kontrastlı sıcak/soğuk boya geçişleri.

### Dış katman — pelerin/kapüşon
- Derin teal.
- Omuzlara oturan kısa kapüşon.
- Sırt ve yanlarda hareketli kumaş panelleri.
- Kenarlarda ince altın/bronze dikiş.
- Sırtta pusula-yıldız işareti.
- Pelerin gövdeye yapışmaz ama aşırı büyüyüp bacakları kapatmaz.

### Alt katman — pantolon
- Koyu çam/orman yeşili.
- Diz ve iç bacakta esneme payı.
- Dikiş ve panel ayrımları.
- Gereksiz zırh plakası yok.

### Botlar ve eldivenler
- Bileği saran kahverengi keşif botu; belirgin taban, burun, bağcık ve toka.
- Deri eldiven; parmak yapısı oyun kamerasında okunur.
- Ön kol koruyucusu küçük ve işlevsel.

### Keşif ekipmanı
- Orta boy sırt çantası.
- Rulo harita/parşömen tüpü.
- Küçük yan cepler.
- Pusula rozeti veya enerji kristali.
- Küçük ip/karabina ayrıntıları; animasyonda çarpışma üretmeyecek şekilde sabitlenir.

## 2.5 Yüz ve saç
- Gözler orta-büyük; iris ve pupil ayrımı belirgin.
- Kaşlar merak, endişe ve şaşkınlığı taşıyabilir.
- Burun ve ağız sade ama okunaklı.
- Saç birkaç büyük kütle + daha küçük tutamlarla kurulur.
- Ön ve 3/4 açıdan yüz şekli bozulmaz.
- Nihai polish için göz kırpma, gülümseme, endişe ve konuşma ağız şekilleri shape key veya yüz kemikleriyle ele alınır.

## 2.6 Materyal reçetesi

| Materyal | Renk yönü | Roughness başlangıcı |
|---|---|---:|
| Teal pelerin | #164E4A / #236A65 | 0.78–0.88 |
| Krem tunik | #D8C6A3 | 0.82–0.92 |
| Koyu pantolon | #1D332F | 0.82–0.92 |
| Deri ekipman | #70452B | 0.68–0.82 |
| Bot | #33261F | 0.74–0.88 |
| Bronz | #A66D2D | 0.32–0.48 |
| Enerji taşı | #55D9E3 | 0.16–0.30 |
| Ten | doğal sıcak ton | 0.70–0.84 |
| Saç | koyu kestane | 0.78–0.90 |

Roughness değerleri başlangıç değeridir; final PBR görünümü turntable render ile ölçülür.

## 2.7 Oyuncu rig standardı
Önerilen kemikler:
- root, pelvis, spine, chest, neck, head
- upper_arm.L/R, forearm.L/R, hand.L/R
- thigh.L/R, shin.L/R, foot.L/R, toe.L/R
- cape_root / cape_mid veya ayrı cloth bone zinciri
- hood yardımcı kontrolü (gerekirse head'e bağlı)

Kurallar:
- Root yerde ve dünya hareketiyle uyumlu.
- Pelvis ağırlık merkezini taşır.
- Spine/chest nefes ve gövde dönüşünü yönetir.
- Omuz/dirsek/bilek bükülmeleri hacmi korur.
- Kalça/diz/ayak zinciri yürüyüşte ayak kaymasını azaltır.
- Pelerin kemikleri hafif secondary motion verir; pahalı kumaş simülasyonu ilk sürüm için şart değildir.

## 2.8 Oyuncu animasyonları
Zorunlu klipler:
1. WH_Trainer_Idle — nefes, küçük baş/omuz ve pelerin hareketi.
2. WH_Trainer_Walk — doğal kol-bacak karşı hareketi, ayak basışı.
3. WH_Trainer_Sprint — daha geniş adım, gövde hafif öne, pelerin arkaya.
4. WH_Trainer_Bond — elini uzatır, başı yaratığa döner, güvenli ve sıcak bir poz alır.

Sonraki polish: TurnLeft/Right, StartRun/StopRun, Interact, Hit/Recover, Jump (yalnız seviye tasarımı gerektirirse) ve idle varyasyonları.

## 2.9 Oyuncu kabul şartları
- Ön/yan/arka siluet tutarlı.
- Saç, yüz, pelerin, çanta birbirini yutmuyor.
- Walk/Sprint sırasında omuz ve kalça bozulmuyor.
- Ayak tabanı zeminden kaymıyor.
- Pelerin bedenin içinden geçmiyor.
- Kamera mesafesinde renk blokları ayrılıyor.
- GLB'de scale=1 ve root yönü tutarlı.
- Texture bağlantıları GLB içine alınmış veya manifestte listelenmiş.

---

# 3. ZEPHYRA — RÜZGÂR YOLDAŞI

## 3.1 Rol ve kişilik
Zephyra oyuncunun yanında dolaşan bir maskot değil; hızlı, dikkatli, zarif, rüzgârı algılayan ve zamanla güven kuran canlı bir companion'dır.

Kişilik:
- Meraklı ve hafif yaramaz.
- Dikkatli ve tehlike sezgisi kuvvetli.
- Sadık ama robot gibi oyuncunun arkasına yapışmaz.
- Bağ seviyesi arttıkça oyuncuya özel tepkiler gösterir.

## 3.2 Özgün anatomi
Tilki/vaşak ve gökyüzü canlısı arasında özgün dört ayaklı hibrit. Bilinen bir franchise yaratığının kopyası değildir.

Ayırt edici parçalar:
1. Hafif kaslı, çevik dört ayaklı gövde.
2. Büyük ve ifadeli baş.
3. İki uzun, yaprak formunda kulak.
4. Göz çevresinde gece indigo maskesi.
5. Üç ayrı rüzgâr kuyruğu: iki yan plume ve bir merkez plume.
6. Omuzlardan açılan iki rüzgâr yüzgeci/glider fin.
7. Alında küçük rüzgâr kristali.
8. Göğüs ve yanaklarda açık krem kürk katmanları.

Üç kuyruk kopya değildir:
- Merkez kuyruk en uzun ve yüksek.
- Yan kuyruklar daha geniş açıyla dışarı açılır.
- Her kuyruk kendi üç kemikli zinciriyle ayrı hareket eder.

## 3.3 Ölçek sözleşmesi

| Bölüm | Yaklaşık hedef |
|---|---:|
| Burun-kalça gövde uzunluğu | 1.8–2.0 m |
| Sırt/omuz yüksekliği | 0.95–1.05 m |
| Kulak ucu yüksekliği | 1.65–1.85 m |
| Baş uzunluğu | 0.55–0.65 m |
| Ön pati genişliği | 0.65–0.80 m |
| Kuyrukların toplam görsel genişliği | 1.6–2.0 m |
| Fin açıldığında genişlik | 1.8–2.2 m |

Oyuncu 1.75 m kabul edildiğinde Zephyra'nın sırtı oyuncunun diz/kalça üstü civarında, kulak ve kuyrukları daha yüksek görünür. Bu oran companion'ı oyuncunun önüne geçirmeden etkileyici kılar.

## 3.4 Siluet ve gövde
- Hafif uzun gövde, güçlü göğüs.
- Kalça arka ayaklara güç verir ama aşırı büyük değildir.
- Omuzlar baş ve ön bacakları taşır.
- Boyun hafif yukarı açılır; baş sürekli yere bakmaz.
- Dört ayrı eklemli bacak.
- Pati tabanları geniş; koşu ve dönüşte yere oturur.
- Kürk ayrıntısı ana anatomiyi kaplamaz.

## 3.5 Baş ve yüz
- Geniş ama yumuşak alın.
- Büyük, bademimsi aqua gözler.
- Koyu indigo göz maskesi.
- Küçük koyu burun.
- Yumuşak ağız çizgisi.
- Dışa açılan krem yanak plumes.
- İki uzun hareketli kulak.
- Küçük rüzgâr kristali.
- Büyük boynuz veya ağır zırh yok.

Gözler yalnız parlayan noktalar değildir; iris, pupil ve highlight ayrı katmanlardır.

## 3.6 Üç kuyruk sistemi
Kemikler:
- tail_left_01 / 02 / 03
- tail_center_01 / 02 / 03
- tail_right_01 / 02 / 03

Görsel yapı:
- Kök: kısa ve kürklü.
- Orta: ince ama hacimli.
- Uç: genişleyen plume/feather.
- Teal/cyan uç, ivory/sand kök.
- Kuyruklar arası boşluk korunur; yandan bakınca tek kütleye birleşmez.

Animasyon:
- Idle: küçük bağımsız salınım.
- Walk: gecikmeli yaylanma.
- Sprint: arkaya akış.
- Glide: geniş fan biçiminde açılma.
- Bond: ayrı fazlarda döner ve gevşer.
- DangerSense: kısa süre gerginleşip hedef yönüne döner.

## 3.7 Rüzgâr yüzgeçleri
- Büyük kuş kanadı değil; yan gövdede yarı organik rüzgâr yüzgeci.
- Katlanmış hâlde gövdeye yakın.
- Glide klibinde dışa açılır.
- İçinde ince cyan damar çizgileri.
- Dış kontur yaprak/kanat arası.
- Ön bacak hareketini kapatmaz.
- Saldırıda görüşü kapatan dev kanat gibi kullanılmaz.

## 3.8 Zephyra materyal reçetesi

| Bölge | Renk yönü | Roughness başlangıcı |
|---|---|---:|
| Ana kürk | #D4C09A | 0.82–0.92 |
| Göğüs/yüz kremi | #F1E5C9 | 0.80–0.90 |
| Sıcak gölge | #A86B3F | 0.84–0.94 |
| Göz maskesi | #20283B | 0.64–0.78 |
| Teal yüzgeç/kuyruk | #147E80 | 0.35–0.50 |
| Buz cyan kenar | #75DFD9 | 0.18–0.32 |
| Göz | #37D8E5 | 0.16–0.24 |
| Pençe | #C8CFC2 | 0.32–0.50 |
| Altın işaret | #BE8738 | 0.30–0.45 |

Kürk plastik gibi parlamaz. Teal parçalar metal zırh değil, yarı organik saten yüzeydir. Kristal küçük odak alanıdır; emissive bütün gövdeyi yıkamaz.

## 3.9 Zephyra rig standardı
Önerilen kemik ağacı:
- root
- pelvis
  - spine
    - chest
      - neck
        - head
          - ear.L / ear.R
      - fin.L / fin.R
      - front_upper.L → front_lower.L → front_paw.L
      - front_upper.R → front_lower.R → front_paw.R
  - hind_upper.L → hind_lower.L → hind_paw.L
  - hind_upper.R → hind_lower.R → hind_paw.R
  - tail_left_01 → tail_left_02 → tail_left_03
  - tail_center_01 → tail_center_02 → tail_center_03
  - tail_right_01 → tail_right_02 → tail_right_03

Kurallar:
- Her pati ayrı temas eder.
- Ön/arka bacak çapraz faz kullanabilir.
- Omuz/kalça hacmi korunur.
- Gövde dalgalanması küçük tutulur.
- Kuyruklar bağımsızdır.
- Kulak ve finler hafif secondary motion alır.
- Root motion oyun controller'ıyla çift hareket üretmez.

## 3.10 Zephyra animasyon seti
Zorunlu altı klip:
1. WH_Zephyra_Idle — göğüs nefesi, baş mikro hareketi, kulak ve kuyruklarda gecikmeli hareket.
2. WH_Zephyra_Walk — doğal dört ayak yürüyüşü ve pati teması.
3. WH_Zephyra_Sprint — hızlı adım, gövde öne, kulaklar geriye, kuyruklar akış yönüne.
4. WH_Zephyra_Glide — finler açılır, gövde hafif yükselir, kuyruklar dengeye geçer.
5. WH_Zephyra_Bond — oyuncuya döner, yaklaşır, küçük sıçrama/yarım dönüş ve başını yaklaştırma.
6. WH_Zephyra_DangerSense — kulaklar hedefe döner, gövde alçalır, kuyruklar gerginleşir.

Sonraki polish: TurnLeft/Right, StartRun/StopRun, Attack/WindBurst, Hit/Recover, Sleep/Rest, Pet/Greeting, LookAtPoint, GlideLand.

---

# 4. YARATIK KEŞFİ VE “VAY BE” ANININ ANİMASYONU

Bu, yaratığı ilk kez kazanmanın görsel tasarımıdır. Normal ilk karşılaşma 5–8 saniye hedeflenir ve atlanabilir.

1. **İpucu:** Rüzgâr, yaprak ve ince cyan partikül yaratığın yönünü gösterir.
2. **Siluet:** Zephyra uzakta görünür; önce üç kuyruğu ayrı ayrı seçilir.
3. **Yaklaşma:** Kısa, zarif koşuyla gelir; kamera aşırı sarsılmaz.
4. **Süzülüş:** Finler açılır; oyuncunun çevresinde tam tur yerine kontrollü yarım yay çizer.
5. **İmza hareket:** Üç kuyruk farklı ritimle açılır; zeminde küçük rüzgâr halkası belirir.
6. **Güven:** Oyuncuya yaklaşır, başını eğer ve göz teması kurar.
7. **Bağ:** Küçük rün halkası ve altın/cyan ışık görünür.
8. **Yoldaş:** Yanına geçer; kamera kontrolü oyuncuya geri verilir.
9. **Kimlik:** Sade isim/element bildirimi; dev panel yok.

İlk karşılaşma özel olabilir; tekrar karşılaşmalar daha kısa oynar.

---

# 5. BLENDER ÜRETİM PIPELINE'I

## 5.1 Koleksiyon organizasyonu
- 00_REFERENCE
- 01_BLOCKOUT
- 02_SCULPT_HIGH
- 03_RETOPO_LOW
- 04_UV
- 05_TEXTURE
- 06_RIG
- 07_ANIMATION
- 08_EXPORT
- 09_PREVIEW_LIGHTING

## 5.2 Gerçek üretim sırası
1. Ön/yan/arka concept sheet.
2. Oran blockout.
3. Siluet kontrolü.
4. High detail sculpt/model.
5. Retopology.
6. Eklem bölgelerinde edge loop.
7. UV unwrap.
8. Base Color/roughness/normal/AO.
9. Rig.
10. Weight paint ve deformasyon testi.
11. Animasyon.
12. GLB export.
13. glTF parser doğrulaması.
14. Babylon preview ve runtime testi.
15. Android ölçümü.

Voxel remesh sculpt hacmi için kullanılabilir; nihai animasyon topolojisi değildir. Deformasyon topolojisi manuel retopology gerektirir.

## 5.3 Retopology kritik bölgeleri
Oyuncu: göz, ağız, omuz/koltuk altı, dirsek, kalça/kasık, diz.  
Zephyra: ağız/burun, göz/yanak, boyun-göğüs, omuz/kalça, ön/arka diz, kuyruk kökü, kulak ve fin kökü.

Otomatik quad remesh doğrudan final kabul edilmez.

## 5.4 UV ve texture
- Texel-density dengeli UV adaları.
- Yüz/göz/baş daha yüksek texel yoğunluğu alabilir.
- Atlas ve ortak materyal kullanımı.
- Base Color formu vurgular; gürültü bütün yüzeye yayılmaz.
- Roughness haritası kumaş/deri/kürk/kristal ayrımını taşır.
- Normal map yalnız yüzeyi belirgin iyileştiriyorsa kullanılır.
- Texture'lar GLB'ye gömülür veya manifestte listelenir.

## 5.5 Rig ve weight paint testi
- Rest pose ve A-pose/T-pose kontrol.
- Omuz/dirsek/kalça/diz 30°, 60°, 90° bükme.
- Zephyra boyun ve kuyruk dönüş testleri.
- Pati tabanı/ground contact.
- Mesh'in armature dışına kaçmaması.
- Weight normalization.
- Sıfır ağırlıklı vertex taraması.
- Otomatik tek-bone ağırlık ilk prototype için olabilir; final kalite için yeterli değildir.

## 5.6 GLB sözleşmesi
- glTF 2.0 / GLB.
- Up +Y; forward +Z (importta doğrulanır).
- 1 unit = 1 m.
- Root origin zemin merkezine göre.
- Skin/joint hiyerarşisi export edilir.
- Animasyonlar isimli klipler olarak bulunur.
- Texture'lar binary içinde paketlenir.
- Blender procedural node'ları glTF'e aynen geçmeyebilir; bake edilmiş Image Texture veya glTF uyumlu Principled BSDF kullanılmalıdır.

## 5.7 Babylon.js kontrolü
- GLB loader ile yüklenir.
- Mesh/Skeleton/Bone/AnimationGroup sayıları loglanır.
- En az bir omuz/kuşak ve kuyruk deformasyon pozu görülür.
- Her klip ayrı başlatılır ve durdurulur.
- Root yön/ölçek ve ground contact kontrol edilir.
- Missing texture veya console error olmamalı.

---

# 6. MOBİL PERFORMANS BÜTÇESİ

Bunlar üretim hedefidir, ölçülmüş sonuç değildir.

| Varlık | LOD0 hedef | LOD1 | LOD2 |
|---|---:|---:|---:|
| Oyuncu | 25–40 bin tris | 12–18 bin | 4–7 bin |
| Zephyra | 30–45 bin tris | 14–20 bin | 5–8 bin |

Texture:
- Ana karakter/Zephyra: 1K–2K atlas hedefi.
- Mipmap ve uygun sıkıştırma test edilir.
- Büyük materyal slot sayısı sınırlandırılır.
- Uzak LOD'da kuyruk ve yüz silueti korunur.

Animasyon:
- Yalnız aktif companion tam animasyon kalitesinde güncellenir.
- Gizli takım üyeleri sahnede değilse rig update yapılmaz.
- Kuyruk/cloth secondary motion optimize edilir.

---

# 7. KALİTE KABUL VE TEST MATRİSİ

Her varlık 0–5 arasında puanlanır: 0 yok/bozuk, 1 placeholder, 2 blockout, 3 kullanılabilir art pass, 4 cilalı oyun kalitesi, 5 final hedef.

## 7.1 Oyuncu kabul listesi
- [ ] Ön/yan/arka tasarım tutarlı.
- [ ] Saç, yüz, pelerin ve çanta birbirini yutmuyor.
- [ ] Ekipman anatomik olarak oturuyor.
- [ ] Yüz yakın planda duygu taşıyor.
- [ ] Materyal plastik gibi görünmüyor.
- [ ] Walk/Sprint omuz ve kalçayı bozmuyor.
- [ ] Ayaklar zeminde kaymıyor.
- [ ] Pelerin bedenin içinden geçmiyor.
- [ ] GLB skin/animations doğrulandı.
- [ ] Babylon'da ölçek/yön doğru.
- [ ] Mobil kamera mesafesinde okunaklı.

## 7.2 Zephyra kabul listesi
- [ ] Dört ayaklı anatomi doğal.
- [ ] Baş ve yüz kolay tanınıyor.
- [ ] Üç kuyruk ayrı okunuyor ve bağımsız hareket ediyor.
- [ ] Kulaklar kişilik gösteriyor.
- [ ] Finler katlanmış/açık pozda temiz.
- [ ] Dört pati zemine doğru basıyor.
- [ ] Sprintte gövde ağırlığı hissediliyor.
- [ ] Glide'da fin/kuyruk çakışmıyor.
- [ ] Bond klibi sıcak ve duygusal.
- [ ] GLB'de skin ve altı animasyon.
- [ ] Babylon'da klipler gerçekten oynatılıyor.
- [ ] 3–4 m oyun görüşünde yüz/siluet okunuyor.

## 7.3 Teknik test
| Test | Beklenen |
|---|---|
| .blend yeniden açılışı | Hatasız |
| GLB binary | Geçerli glTF 2.0 |
| Skin sayısı | Her karakter için >=1 |
| Animasyon adları | Beklenen set |
| Missing texture | 0 |
| Invalid joint reference | 0 |
| NaN/Infinity transform | 0 |
| Babylon loader error | 0 |
| Ölçek/orientation | Sözleşmeye uygun |
| Android preview | Net materyal ve model |
| 20 dakika oturum | Anormal bellek/ısı artışı yok |

## 7.4 Render seti
Her karakter için: ön, yan, arka, 3/4 hero, yüz yakın planı, materyal yakın planı, wireframe/topology, rig/weight paint, idle pozu, walk/sprint key pose, oyun kamerası ölçeği. Zephyra için ayrıca Glide ve Bond key pose.

Bir güzel render tek başına kabul değildir.

---

# 8. V2 PROTOTİP SINIRI

İlk otomatik Blender üretimi düzenlenebilir .blend, ayrı GLB'ler, skin/animasyon doğrulaması, önizleme ve manifest üretebilir. Ancak bu:
- Nihai el sculpt'u değildir.
- Manuel retopology'nin yerini tutmaz.
- Final weight paint garantisi vermez.
- Yüz morph/konuşma rig'ini tamamlamaz.
- Final texture painting değildir.
- Oyunda ve Android'de doğrulanmadan final asset sayılamaz.

Bu statüyü saklamadan yazmak kalite disiplininin parçasıdır.

---

# 9. KAYNAKLAR
- Blender 4.5 LTS Manual: https://docs.blender.org/manual/en/4.5/index.html
- Blender Retopology: https://docs.blender.org/manual/en/4.5/modeling/meshes/retopology.html
- Khronos glTF Registry: https://registry.khronos.org/glTF/
- glTF 2.0 Skin/Animation: https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html
- Babylon glTF Exporter documentation: https://doc.babylonjs.com/features/featuresDeepDive/Exporters/glTFExporter
- Character turnaround reference: https://www.zbrushcentral.com/t/stylized-explorer-character/482220

Bu kaynaklar üretim ilkeleri içindir; dış karakterlerin modeli/texture'ı kopyalanmaz.

---

# 10. V2 ÇIKIŞ KARARI
V2 tamamlandığında:
- Oyuncu ve Zephyra için rigged art-review candidate varlıklar.
- Blender kaynağı ve iki GLB hazır.
- Animasyonlar ve skin sayısı parser ile doğrulanmış.
- Preview seti ve manifest hazır.
- Görsel ve teknik eksikler raporlanmış.

V2 sonunda otomatik olarak “AAA final”, “Android'de optimize”, “oyuna entegre” denmez. Doğru kapanış: **Oyuncu ve Zephyra için üretilebilir, rigged ve test edilebilir ilk karakter varlık tabanı.**

**Belge sonu — Visual Master V2.0**
