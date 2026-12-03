# VISUAL MASTER V2 — İLK ÜRETİM SANAT İNCELEMESİ

**İncelenen üretim:** `wildhaven-visual-master-v2-characters`  
**İncelenen commit:** `bc64c369ffd4c0033ba9d77e22aa36e958dbd6ae`  
**Blender:** 4.0.2  
**Karar:** Teknik prototype üretimi başarılı; görsel kalite kabul edilmedi. Oyuna entegre edilmemeli.

## 1. Teknik olarak doğrulananlar
- Düzenlenebilir Blender sahnesi üretildi.
- Trainer GLB: 1 skin, 21 joint, 58 skinned primitive, 4 isimli animasyon.
- Zephyra GLB: 1 skin, 31 joint, 61 skinned primitive, 6 isimli animasyon.
- GLB dosyaları ve ön/yan/arka/3-4/hero renderları üretildi.
- Manifest hata bildirmedi.
- Bu sonuçlar modelin görsel olarak iyi, deformasyonlarının doğal veya Babylon/Android'de hazır olduğunu kanıtlamaz.

## 2. Render incelemesinde görülen görsel sorunlar

### Oyuncu karakteri
- Gövde, omuz, kol, el, diz ve botlar ayrı yuvarlak hacimlerin birleştirilmiş hissini veriyor.
- Omuz ve göğüs kıyafeti anatomik forma oturmuyor; kumaş yerine düz ve şişkin bir yüzey izlenimi veriyor.
- Baş/göz oranı fazla oyuncak/karikatür yönünde; yüz ifadesi ve saç silueti henüz özgün bir premium keşifçi karakteri taşımıyor.
- Pelerin, çanta, kayış ve keşif ekipmanları siluette yeterince ayrışmıyor.
- Bacak ve ayak pozları doğal ağırlık taşımıyor; hero renderda karakter zemine sağlam basmıyor izlenimi veriyor.
- Kıyafet katmanları, dikiş, kıvrım ve malzeme farkları yetersiz.

### Zephyra
- Üç kuyruk plume yerine uzun silindirik tüpler gibi okunuyor; kök-orta-uç formu ve akış yönü ikna edici değil.
- Rüzgâr yüzgeçleri ince/sert geometrik bıçaklar gibi; organik, katmanlı ve zarif bir membran hissi yok.
- Kulaklar, alın kristali, göz maskesi ve yanak hacimleri birbiriyle dengeli değil.
- Gövde, bacaklar ve baş arasında akıcı anatomik geçiş eksik; bacaklar gövdeye sonradan eklenmiş gibi görünüyor.
- Dört ayaklı duruş ve ağırlık merkezi yeterince doğal değil.
- Kürk yönü, katmanları ve yüzey kırılması yok denecek kadar az; büyük düz yüzeyler modeli plastik/oyuncak gösteriyor.

### Ortak sunum
- Işık ve materyal pozlaması bazı açık yüzeyleri fazla yıkıyor.
- Hero render karakterleri karşılaştırmalı ölçekte iyi sunmuyor; oyuncu gereğinden küçük kalıyor.
- Mevcut renderlar sanat yönü onayı değil, yalnızca prototype incelemesi için kullanılabilir.

## 3. V2'nin sıradaki üretim düzeltmeleri

### A. Modelleme
1. Yuvarlak primitive yığınından uzaklaş; büyük anatomik hacimleri tek akışlı mesh yüzeylerine dönüştür.
2. Trainer için omuz-göğüs-bel-kalça oranını yeniden kur; tunik ve pelerin gövdeyi izleyen ayrı katmanlar olmalı.
3. Trainer yüzünü ve saçını yeniden oranla; gözleri küçült, yüz düzlemlerini ve saç kütlelerini iyileştir.
4. Zephyra gövdesini göğüs, bel ve kalça akışıyla yeniden kur; bacakların omuz/kalça bağlantılarını gizlemeden doğal hale getir.
5. Kuyrukları silindirik tüp olarak üretme. Her kuyruk kökten genişleyen, ortada hacimlenen, uçta kontrollü biçimde incelen ayrı bir plume olmalı.
6. Yüzgeçleri kalınlığı ve iç eğrisi olan organik zar/kanat yapısına dönüştür.
7. Kulak ve yanak tüylerini ana silueti bozmadan katmanlandır.

### B. Malzeme ve yüzey
1. Materyal değerlerini renderda yeniden dengele; beyaz kumaş ve kürkte highlight clipping olmamalı.
2. Roughness farklarını kumaş, deri, kürk, pençe ve kristal için belirginleştir.
3. Vertex color tek başına nihai yüzey detayı değildir; dikiş, kürk yönü, yüzey varyasyonu ve gerekiyorsa bake edilmiş normal/roughness haritaları ekle.
4. Her yerde aynı parlaklığı ve aynı yumuşaklığı kullanma.

### C. Poz ve sunum
1. Nötr A-pose/stand pozu ayrı, karakterli hero pozu ayrı hazırlanmalı.
2. Ayak/pati zemine basmalı; havada süzülme yalnız açıkça tasarlanmış animasyon karesinde olmalı.
3. Turnaround renderlarında karakter kadrajı doldurmalı; ön, yan, arka ve 3/4 açı eşit ölçekte karşılaştırılmalı.
4. Hero renderda iki karakterin boy ve oran farkı anlaşılır olmalı.

### D. Animasyon
1. Mevcut klip adları bulunuyor; bu, hareketin kaliteli olduğu anlamına gelmez.
2. Walk/Sprint'te ayak kayması ve dört ayaklı gait fazları görsel olarak incelenmeli.
3. Bond ve Glide klipleri yalnız kemik rotasyonu değil, ağırlık aktarımı ve karakter ifadesi taşımalı.
4. Pelerin, kulak, kuyruk ve yüzgeçlerde ikincil hareket eklenmeli; çarpışma ve mesh kesişmeleri temizlenmeli.

## 4. Kabul kapısı
Bu V2 varlıkları ancak aşağıdaki koşulların hepsi sağlanınca art-review candidate olabilir:
- [ ] Trainer ve Zephyra'nın büyük silueti uzaktan güçlü ve özgün.
- [ ] Primitive yığını görünümü yok.
- [ ] Anatomik geçişler ve zemin teması doğal.
- [ ] Zephyra'nın üç kuyruğu ayrı, hacimli plume olarak okunuyor.
- [ ] Rüzgâr yüzgeçleri organik ve açılıp kapanabilir.
- [ ] Materyaller birbirinden ayrılıyor ve highlight clipping yok.
- [ ] Ön/yan/arka/3-4 renderlar aynı ölçekte tutarlı.
- [ ] Rig deformasyonları görsel olarak incelendi.
- [ ] Babylon.js yükleme/animasyon testi geçti.
- [ ] Android cihazda görüntü ve performans testi yapıldı.

## 5. Karar
Mevcut build, Blender'da üretim ve GLB dışa aktarma hattının çalıştığını gösteren bir teknik prototypedir. Görsel kalite hedefi olan profesyonel Pokémon-benzeri yaratık oyunu seviyesine henüz ulaşmamıştır. Bu nedenle V2 kapatılmayacak, mevcut GLB'ler canlı oyuna alınmayacak ve sıradaki iş karakterleri daha organik, özgün ve sanat yönetimi tutarlı hale getirmektir.
