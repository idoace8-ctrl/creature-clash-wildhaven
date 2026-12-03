# VISUAL MASTER V2 — KABUL / QA CHECKLIST

Bu liste V2 Character Art Bible ile birlikte kullanılır. Boş kutular yapılmış iş değildir. Bir test yalnızca çıktısı veya gözlemlenebilir kanıtı varsa işaretlenir.

## 1. Mevcut varlık incelemesi
- [ ] Foundation 0.8 PlayerRig.ts incelendi; primitive placeholder parçaları listelendi.
- [ ] Zephyra blockout ve HD 0.5 GLB karşılaştırıldı.
- [ ] Art V2 review Zephyra preview incelendi; final kalite olmadığı kayda geçirildi.
- [ ] GLB mesh/node/material/skin/animation ölçümleri çıkarıldı.
- [ ] Oyun kamerası ölçeği ve companion offset'i kaydedildi.

## 2. Zephyra tasarım
- [ ] Front/side/back/3-quarter concept sheet
- [ ] 64/128/256 px silhouette test
- [ ] Üç kuyruğun ayrı okunması
- [ ] Kulakların ayrı deformasyonu
- [ ] Glider yüzgeçleri açık/kapalı poz
- [ ] Yüz close-up ve ifade testleri
- [ ] Renk/değer ve farklı ışık testleri

## 3. Zephyra üretimi
- [ ] Primary sculpt
- [ ] Secondary forms / fur clumps
- [ ] Game retopology
- [ ] UV / texture
- [ ] PBR material pass
- [ ] Rig + weight paint
- [ ] Idle_Calm / Idle_Curious
- [ ] Walk / Trot / Sprint
- [ ] Turn / Stop
- [ ] Glide_Start / Glide_Loop / Glide_Land
- [ ] Bond_Approach / Bond_Bow / Bond_Heart
- [ ] Danger_Sense / Hit / Recover

## 4. Oyuncu tasarım ve üretim
- [ ] Front/side/back/3-quarter concept sheet
- [ ] Silhouette test
- [ ] Wildhaven Bağ Pusulası
- [ ] Kıyafet katmanları ve ekipman
- [ ] Face/hair read
- [ ] Model/UV/material
- [ ] Rig + weight paint
- [ ] Idle_Breath
- [ ] Walk / Jog / Sprint
- [ ] Start_Move / Stop_Move / Turn
- [ ] Interact (ve gameplay varsa Jump/Hit)

## 5. Teknik doğrulama
- [ ] GLB 2.0 parse
- [ ] Self-contained, external URI yok
- [ ] Skin/skeleton referansları geçerli
- [ ] Animation target/channel referansları geçerli
- [ ] Bone/material/texture/triangle metrics
- [ ] Babylon SceneLoader load
- [ ] AnimationGroup names/süreleri
- [ ] Source/public SHA-256 eşitliği
- [ ] Dispose/leak kontrolü

## 6. Oyun ve cihaz doğrulama
- [ ] PlayerController API uyumu
- [ ] Collision capsule uyumu
- [ ] Companion follow offset / 180° / 360° testleri
- [ ] HUD ve kamera kadrajı
- [ ] Android gerçek cihaz testi
- [ ] 10 dakika hareket/companion testi
- [ ] FPS/frame-time/memory kaydı
- [ ] Düşük kalite fallback

## 7. V2 tamamlanma kapısı
- [ ] Tüm kritik maddeler tamamlandı.
- [ ] En az bir gerçek gameplay screenshot alındı.
- [ ] Blender source ve GLB teslim edildi.
- [ ] Test raporu eklendi.
- [ ] Kullanıcıya gösterilen görseller gerçek üretilen varlıklardan geldi.
- [ ] Canlı Pages'e yalnız açık onayla yayınlandı.

## Kritik kalite kırmızı çizgileri
- Primitive küre/kapsüller final karakter değildir.
- Blender render'ı tek başına oyun entegrasyonu kanıtı değildir.
- Trimesh/glTF parse, Babylon WebGL runtime testinin yerine geçmez.
- Offline TypeScript stub testi, gerçek Vite build'in yerine geçmez.
- Android testi yapılmadan mobil FPS garantisi verilmez.
- Review asset veya eski GLB, yeni final asset diye etiketlenmez.

## 8. Zephyra V2 üretim adımı — yeni kanıt kapısı
- [ ] `generate_zephyra_character_v2.py` Blender 4.x üzerinde hatasız çalıştı.
- [ ] Düzenlenebilir `.blend` kaynağı üretildi.
- [ ] Self-contained `.glb` üretildi ve dosya boyutu doğrulandı.
- [ ] Zephyra_Rig içinde Root, Spine, Neck, Head, dört bacak/pati, üç kuyruk ve iki yüzgeç kemikleri var.
- [ ] Kuyruklar üç ayrı kökten okunuyor; kuyruk kemikleri animasyonda hareket ediyor.
- [ ] Idle, Walk, Sprint, Glide ve Bond ayrı GLB animasyon klipleri olarak doğrulandı.
- [ ] Ön, üç çeyrek, yan ve arka render'lar üretildi.
- [ ] Manifest fidelity tier'ı dürüst biçimde "articulated_stylized_blockout_not_final_sculpt" olarak raporluyor.
- [ ] GLB Babylon.js SceneLoader ile yüklendi; tüm AnimationGroup adları kontrol edildi.
- [ ] Gerçek oyun kamerasında Zephyra'nın oyuncu ve çevreyle ölçek/kontrast kontrolü yapıldı.
- [ ] Android cihaz testi ve 10 dakikalık companion hareket testi kaydedildi.

**Not:** Betik, üretim adayı oluşturur. Bu listedeki Blender/GLB/preview maddeleri GitHub Actions artifact'i gerçekten üretmeden işaretlenemez. Babylon ve Android maddeleri ayrı runtime kanıtı gerektirir.
