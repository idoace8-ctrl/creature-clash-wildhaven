# CREATURE CLASH: WILDHAVEN — ART DIRECTION V2
## Emerald Meadows: görsel kalite ve dünya varlığı üretim standardı

**Tarih:** 3 Aralık 2026  
**Aşama:** Görsel kalite yükseltme / Art Pass V2  
**Durum:** Üretim tanımı ve CI üreticisi eklendi; Blender render/GLB kalite kontrolü bekleniyor.  
**Referans:** docs/ART_DIRECTION_V1.md, GDD V1.0, Aşama 0 teknik denetimi.

---

## 1. V2'nin amacı

V1, dünya ölçeğini, kaba araziyi, ilk ağaç prototipini, nehir şeridini, gözlemevi işaretini ve ilk Zephyra model/rig denemesini kanıtlayan blokout/art-pass niteliğindeydi. V2'nin amacı aynı sahneyi daha fazla ilkel şekille doldurmak değildir. **Dünya kompozisyonu, siluet çeşitliliği, yüzey katmanları, doğal yönlendirme, landmark okunabilirliği, ışık ve efekt dili** birlikte geliştirilir.

V2, Emerald Meadows için görsel standart adayıdır. Bu tek bölgeyi cilalamadan diğer bölgelerin üretimini ölçeklemeyeceğiz.

### V2'nin görsel hedefi
- Sıcak, davetkâr, keşif hissi veren premium stilize fantastik çayır.
- Uzaktan okunabilen belirgin tepeler, nehir koridoru, kıvrılan patika ve gözlemevi silueti.
- Yakında bakınca ot, çiçek, fern, çalı, yosun, taş, ağaç kabuğu, su kıyısı ve antik mimari ayrıntıları.
- Oyuncu ve companion için net hareket koridorları; dekor, oynanış alanını kapatmaz.
- Renk kontrastı ve ışıklandırma, yaratık modellerini arka plandan ayırır.
- Bütün efektler oyun eylemini ve element kimliğini destekler; görüntü kirliliğine dönüşmez.

## 2. Kompozisyon ve harita yapısı

Üretim sahnesi 96 × 96 metre ölçüsünde tek bir art test alanıdır. Bu, Emerald Meadows'ın tüm bölgesi değildir; final harita daha sonra chunk/alanlara ayrılabilir.

### Ana görsel yönlendirme
1. **Ana patika:** Güney girişinden başlar, orta alanda kıvrılır ve nehri geçen taş köprüden sonra doğu/kuzeydoğu yakasındaki Forgotten Observatory'ye yönelir.
2. **Whispering River:** Haritanın doğu koridorunda kuzey-güney yönünde kıvrılır. Su yalnız düz mavi şerit değildir; alçak kıyı, taş, saz, nilüfer, köpük ve küçük çağlayanla okunur.
3. **Taş geçiş köprüsü:** Nehir boyunca belirgin bir geçiş noktası; yol ve nehir arasında görsel bağ kurar.
4. **Forgotten Observatory:** Kuzeybatıdaki ana landmark. Katmanlı dairesel kaide, kırık sütunlar, eksik astronomi halkası, bronz ayrıntılar ve merkez kristali içerir.
5. **Geniş çayır cepleri:** Oyuncunun savaş, yaratıkla etkileşim ve serbest hareket yapabileceği açık alanlar.
6. **Trailhead Gate ve kamp:** Güney girişinde ahşap taş ayaklı kapı, iki kumaş bayrak ve sıcak fener; başlangıç rotasının batı kenarında küçük bir kamp ateşi, sandık ve oturma kütükleri.
7. **Wayfinding tabelası:** İlk görev ve köprüye yön veren çevresel işaret; arayüz oku olmadan rotayı okumayı kolaylaştırır.
8. **Doğal sınır sırtları:** 96 m test alanının keskin kare kenarını gizleyen uzak kaya siluetleri.
9. **Ağaç çerçevesi:** Ağaç kümeleri sahnenin kenarlarını ve görüş çizgilerini belirler; ana patika, köprü, başlangıç ve landmark çevresini kapatmaz.

### Arazi
- Sert düzlem yerine yumuşak, okunabilir tepeler ve su koridoruna inen alçak kot.
- Patika kenarlarında kontrollü yükseklik geçişi.
- Büyük eğim değişimleri ana oynanış rotasına gelmez.
- Terrain vertex tint renkleri; path, çimen, su kıyısı ve yükseklik hissini ayırır.
- Haritanın sınırı uzak dağ silueti, ağaç grubu veya doğal kaya duvarıyla gizlenir; düz dikdörtgen kenar oyuncunun görüşüne çıkmaz.

## 3. Dekor ve çevre varlığı katmanları

### Büyük siluetler
- 30 civarı ağaç kümesi, birkaç gövde/tepe varyasyonu.
- Yumuşak tepeler ve uzaktaki doğal kaya yükseltileri.
- Köprü ve gözlemevi gibi güçlü landmark'lar.
- Büyük taş grupları ve devrilmiş ağaç gövdeleri.

### Orta ölçekli formlar
- Çalı kümeleri, eğrelti (fern) kümeleri, sazlar.
- Kıyı kayaları, yosunlu taşlar, patika kenar taşları.
- Gözlemevi sütun parçaları, bronz halka, taş kaide ve işaret taşları.
- Küçük kristal kümeleri ve su bitkileri.

### Yakın plan mikro detay
- Ayrı boy ve açıdaki çim demetleri.
- Üç farklı çiçek paleti, küçük gövdeler ve merkezler.
- Kayalarda düzensiz siluet, küçük yosun yüzeyi ve renk kırılımı.
- Su üzerinde nilüferler, köpük hatları ve küçük parıltı noktaları.
- Patika üzerinde az miktarda taş, ayak izi alanı ve yumuşak renk değişimi.

**Kural:** Mikro detay uzak kamerada gürültüye dönüşmemeli. Görsel öncelik sırası: büyük siluet → yol/nehir/landmark → orta dekor → yakın plan ayrıntı.

## 4. Renk ve materyal standardı

V1 renk token'ları korunur; V2'de değer ve doygunluk ayrımı daha net uygulanır:

| Malzeme | Hedef renk dili | Yüzey |
|---|---|---|
| Çayır zemini | Derin adaçayı yeşili, güneşte daha açık | Mat, hafif ton varyasyonu |
| Patika | Sıcak kum/toprak | Kuru, mat |
| Ağaç kabuğu | Sıcak koyu kahve | Pürüzlü, düşük parlaklık |
| Yaprak | Derin orman + orta çayır + güneş ışığı yeşili | Yumuşak, plastik olmayan highlight |
| Su | Teal / mavi-yeşil | Kontrollü parlaklık, aşırı metalik değil |
| Köpük | Soluk mint/cyan | İnce vurgu |
| Taş | Gri-yeşil, sıcak kumtaşı, güneşlenmiş açık taş | Pürüzlü ve düzensiz |
| Bronz | Eskimiş koyu altın | Düşük alanlı metal vurgusu |
| Kristal | Teal/cyan | Sınırlı emissive |
| Antik rün | Sıcak altın | Yalnız önemli noktalarda emisyon |

- Aşırı doygun yeşil zemin kullanılmaz.
- Bütün ağaç tepeleri aynı renk ve formda tekrarlanmaz.
- Su yüzeyi neon veya plastik görünmez.
- Emissive ayrıntılar sahne genelinde yayılmaz; kristal, rün ve yetenek efektinde odaklı kalır.
- Blender önizlemesinde kullanılan procedural shader detaylarının GLB'ye birebir aktarılacağı varsayılmaz. Runtime malzemesi GLB içinde ayrıca doğrulanır.

## 5. Işık, atmosfer ve kamera

### Işık
- Sıcak yönlü sabah/öğleden önce güneşi.
- Soğuk ama koyu olmayan gölge dolgusu.
- Gölgeler ağacın altını simsiyah yapmaz.
- Su ve kristal highlight'ları kontrollü.
- Fog/volumetric efekt ilk mobil sürümde zorunlu değildir; derinlik kompozisyon ve renk katmanıyla kurulur.

### Kamera önizlemeleri
- **Overview:** Arazi, nehir, köprü ve gözlemevinin yerleşimini gösteren eğik hava kamerası.
- **Gameplay:** Üçüncü şahıs kamera yüksekliğine yakın, yol/bitki/landmark ilişkisini gösteren açı.
- **Observatory detail:** Taş yüzey ve mimari ayrıntıyı inceleyen yakın açı.

Overview tek başına kalite onayı değildir. Gameplay render'da yolun genişliği, ağaçların oyuncuyu kapatmaması, companion silueti için alan ve dekorun kamera ölçeği ayrıca değerlendirilir.

## 6. VFX kitleri

Üç ayrı GLB kaynak kiti üretilir:

### Wind VFX
- 2–3 ince, akış yönü belirgin rüzgâr şeridi.
- Küçük yaprak parçaları.
- Kısa, yarı saydam/ışıltılı vurgu; karakter gövdesini kapatmayan ölçü.
- Glide/kaçınma/yetenek hareketine bağlanabilecek ayrı mesh seti.

### Bond VFX
- Dış/İç rün halkaları.
- Sekiz küçük yön işareti.
- Birkaç yükselen ışık motifi.
- Yaratıkla bağ kurma veya takım çağırma anına ayrılmış okunaklı kompozisyon.

### Water VFX
- İç içe dalga halkaları.
- Damla ve küçük sıçrama parçaları.
- Şifa veya su darbesi için kullanılabilecek kaynak geometri.

VFX GLB'leri **statik mesh kaynaklarıdır**. Zamanlama, ömür, alpha, renk geçişi, parçacık havuzu, aktivasyon ve hasar/şifa ile senkronizasyon runtime tarafında yapılmalıdır. Statik GLB'yi oyunda sürekli görünür bırakmak doğru değildir.

## 7. Blender üretim ve teslim standardı

Her Art Pass V2 üretimi şu dosyaları üretir:
- Düzenlenebilir .blend kaynak sahnesi ve packed seamless PBR albedo texture PNG'leri.
- emerald_meadows_environment_v2.glb.
- wind_vfx_kit_v2.glb.
- bond_vfx_kit_v2.glb.
- water_vfx_kit_v2.glb.
- Overview, gameplay ve observatory detail PNG render'ları.
- GLB node/mesh/material/texture/vertex-color sayımlarını içeren manifest.

V2, kategorilere göre statik objeleri birleştirerek GLB node ve draw-call maliyetini kontrol etmeyi hedefler. Farklı malzeme katmanları gerekliyse ayrı mesh/material slotları korunur.

## 8. Mobil performans ilkeleri

- Uzakta görünmeyen mikro detay oyuncunun yakınında olmadığı sürece çizilmez veya daha düşük LOD'a geçer.
- Ağaç, çalı, kaya, çiçek ve ot dağılımı runtime'da tek tek binlerce mesh node'u olarak bırakılmaz; kategori bazlı merge, GPU instancing veya bölgesel chunk kullanılır.
- Waterfall/foam, çok sayıda transparan katmanla maliyeti yükseltmez.
- VFX mesh kitleri yalnız gereken anda yüklenir/gösterilir; mümkünse bir kere yüklenip yeniden kullanılır.
- Uzak ışık moteleri sürekli gerçek ışık kaynağı değildir; küçük emissive mesh/texture olarak tutulur.
- Mobil kalite, Blender render süresine bakılarak değil gerçek Android'de FPS, frame-time, bellek, ısınma ve pil ölçümüyle onaylanır.
- Aşama 2'deki benchmark ve Android kalite kapısı geçilmeden ayrıntı yoğunluğu artırılmaz.

Babylon.js tarafında statik geometri için instance/merge, dondurulabilir materyal ve matrisler, frustum clipping ve LOD gibi seçenekler değerlendirilir. Bunlar uygulanmadan önce hangi nesnelerin dinamik/pickable/çarpışmalı olduğu belirlenir.

## 9. Kabul kriterleri

### Sanat kabulü
- [ ] Overview render'da kompozisyon ve renk hiyerarşisi okunuyor.
- [ ] Gameplay render'da oyuncunun ve companion'ın hareket alanı açık.
- [ ] Ağaç ve kaya siluetleri birbirinin kopyası gibi görünmüyor.
- [ ] Nehir, bank, köprü ve çağlayan aynı su koridorunun parçası gibi duruyor.
- [ ] Gözlemevi uzaktan güçlü landmark olarak tanınıyor.
- [ ] Yakın plan çim/çiçek/fern/taş ayrıntıları sahneyi zenginleştiriyor ama gürültü oluşturmuyor.
- [ ] Renk/ışık, Zephyra'nın kum-teal paletini arka plandan ayırabiliyor.
- [ ] VFX kitleri element kimliği taşıyor ve ana aksiyonu kapatmıyor.

### Teknik kabul
- [ ] .blend dosyası Blender 4.x'te yeniden açılıyor.
- [ ] GLB başlık ve JSON chunk kontrolü başarılı.
- [ ] GLB'de beklenen mesh ve material grupları var.
- [ ] Runtime Babylon GLB yüklemesi başarılı.
- [ ] Gerçek Android tarayıcıda ölçek/yön/materyal doğrulanıyor.
- [ ] FPS/frame-time, bellek ve ısınma ölçülüyor.
- [ ] Efektler aktif değilken sahneye ek render yükü bindirmiyor.

## 10. Şu anki durum ve açık işler

Bu belge ve V2 Blender üreticisi oluşturulmuştur. CI çalışması ve render/GLB doğrulaması tamamlandıktan sonra görsel kabul yapılır. V2 asset üretildi diye canlı oyuna entegre edilmiş sayılmaz. Entegrasyon ayrı PR ve test kanıtıyla yapılacaktır.

**V2'nin amacı:** Emerald Meadows'ı önce sanat standardı bakımından ikna edici hâle getirmek; sonra aynı standartla Whispering River, Forgotten Observatory ve yaratık habitatlarına yaymak. Ana patika artık güney giriş kapısından batı kıyısına, taş köprüden doğu kıyısına ve oradan gözlemevine kesintisiz bağlanır; ilk oyuncu spawn noktası batı yaklaşımına yerleştirilir.
