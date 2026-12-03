# WILDHAVEN — V2 RIG, ANİMASYON VE GLB QA PROTOKOLÜ

## 1. Genel sözleşme
Blender 4.x → glTF 2.0 GLB → Babylon.js. Her karakter için ayrı armature ve skin mesh. Tek aktif companion prensibi korunur.

## 2. Koordinat
- Blender unit = metre.
- Blender dünya koordinatı Z-up; sahne zemini XY düzlemindedir.
- Karakter üretim helper'larının local tasarım koordinatı Y-up olabilir; export öncesi root rig +90° X ile Blender Z-up dünyasına hizalanır.
- Blender glTF exporter, Blender Z-up koordinatını glTF Y-up standardına dönüştürür. Bu iki dönüşüm GLB importta doğrulanmalıdır.
- Karakterin ileri yönü local +Z; root origin zemin merkezine göre.
- Scale 1.0; negatif scale yok.
- Rest pose export öncesi saklanır.

## 3. Oyuncu kemik adları
root, pelvis, spine, chest, neck, head, upper_arm.L/R, forearm.L/R, hand.L/R, thigh.L/R, shin.L/R, foot.L/R, toe.L/R, cape ve hood yardımcı kemikleri.

## 4. Zephyra kemik adları
root, pelvis, spine, chest, neck, head, ear.L/R, fin.L/R, front_upper.L/R, front_lower.L/R, front_paw.L/R, hind_upper.L/R, hind_lower.L/R, hind_paw.L/R, tail_left_01/02/03, tail_center_01/02/03, tail_right_01/02/03.

## 5. Weighting
- Her deform vertex en az bir influence alır.
- Toplam vertex weight 1.0 olmalı.
- Eklem çevresinde child/parent etkileri yumuşak karışmalı.
- Bilek/pati/baş/kuyruk ucu daha rijit olabilir.
- Omuz, kalça, boyun ve kuyruk kökü 30/60/90 derece pozlarda kontrol edilir.
- Otomatik tek-bone ağırlık ilk prototype için olabilir; final kabul için yeterli değildir.

## 6. Animasyon clip contract
Oyuncu:
- WH_Trainer_Idle
- WH_Trainer_Walk
- WH_Trainer_Sprint
- WH_Trainer_Bond

Zephyra:
- WH_Zephyra_Idle
- WH_Zephyra_Walk
- WH_Zephyra_Sprint
- WH_Zephyra_Glide
- WH_Zephyra_Bond
- WH_Zephyra_DangerSense

Clipler ayrı NLA strip/GLB animation olarak export edilir. Root motion ile oyun controller hareketi üst üste bindirilmez. Idle loop sorunsuz kapanmalı. Walk/Sprint ayak temas ve root hız eşlemesi gerektirir.

## 7. Blender export doğrulaması
- GLB header ve JSON chunk parse.
- skins.length >= 1.
- Beklenen animation isimleri mevcut.
- Mesh node skin index geçerli.
- JOINTS_0 / WEIGHTS_0 attribute mevcut.
- Joint index skin.joints aralığında.
- Texture/image referansları geçerli.
- PBR material kanalları mevcut.
- Transformler finite; NaN/Infinity yok.
- Mesh/material/skin/animation sayıları manifestte.

## 8. Babylon runtime doğrulaması
- GLB loader ile yükleme.
- Mesh ve Skeleton bulunması.
- AnimationGroup listesi okunması.
- Her klibin ayrı oynatılması.
- Skin deformasyonunun en az iki farklı pozda görüntülenmesi.
- Clipping, ground contact ve kamera framing kontrolü.
- Missing texture ve console error olmaması.

## 9. Görüntü QA
- Nötr arka plan, modeli saklamaz.
- Warm key + cool fill + rim light.
- Ortografik turnaround ve 3/4 game-camera preview.
- Wireframe ve rig overlay ayrı çıktı.
- 3–4 metre oyun görüşünde okunabilirlik.
- Mobil yatay çözünürlükte yüz ve siluet net.

## 10. Statü
Blender script başarıyla çalışması pipeline'ı doğrular. Blender render/GLB, parser ve skin/animation kapıları geçmeden üretim tamamlanmış sayılmaz. Babylon.js ve Android testi olmadan asset approved veya integrated değildir.
