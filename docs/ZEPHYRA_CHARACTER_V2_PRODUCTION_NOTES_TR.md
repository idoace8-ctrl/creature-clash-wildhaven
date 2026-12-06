# ZEPHYRA V2 — ÜRETİM NOTLARI VE TASARIM KARARLARI

**Dal:** `art/visual-master-v2`  
**Üretim aracı:** Blender 4.x  
**Çıktı hedefi:** düzenlenebilir BLEND + rig'li/animasyonlu GLB + dört açılı render + manifest + doğrulama raporu

## Bu adımın kapsamı

Bu üretim adımı yalnızca Zephyra'ya odaklanır. Oyuncu karakteri, harita, HUD, savaş ve Foundation 0.8 çalışma zamanı değiştirilmez. Çıktı, önceki Zephyra modellerinin üzerine yazılmaz; ayrı bir V2 adayı olarak üretilir.

## Tasarım kimliği

Zephyra, rüzgâr elementiyle ilişkili, çevik ve meraklı, tilki/vaşak çağrışımlı ama kendi anatomik kimliğine sahip dört ayaklı bir yoldaştır. Krem ve sıcak fildişi ana kürk; koyu petrol teal rüzgâr parçaları; camımsı camgöbeği kristal; sınırlı yaşlandırılmış altın detay kullanılır.

### Birinci bakışta okunması gereken şekiller
1. İki uzun, hafif dışa açılan kulak.
2. Kompakt ama güçlü gövde; belirgin omuz ve kalça kütlesi.
3. Dört ayrı, yere basan bacak ve pençeli patiler.
4. Birbirinden ayrılan üç kuyruk.
5. Omuz arkasında iki rüzgâr süzülme yüzgeci.
6. Alın kristali ve okunabilir yüz.

### Oran hedefleri
- Kulak uçları karakterin en üst siluet noktasını oluşturur.
- Baş gövdeye göre hafif büyük tutulur; yavru hayvan oranına kaçılmaz.
- Göğüs ve kalça kütleleri birbirinden ayrılır, bel hafif içeri girer.
- Bacaklar gövdenin altında kalır; gövdeye yapışmış dekoratif kapsüller gibi görünmez.
- Kuyruklar üç ayrı kökten çıkar ve yelpaze biçiminde açılır; birbirini örtmez.
- Yüzgeçler kuyrukların yerine geçmez; omuz arkasından çıkan ayrı bir ikinci siluet katmanıdır.

## Bu üretim betiğinin yaptığı işler

`scripts/blender/generate_zephyra_character_v2.py`:
- Adlandırılmış koleksiyonlar ve materyaller oluşturur.
- Gövde, baş, ağız, göz, kulak, alın kristali, dört bacak, patiler ve pençeleri üretir.
- Üç kuyruğu ayrı bileşenler ve ayrı kuyruk kemikleriyle kurar.
- İki rüzgâr yüzgecini ayrı kemiklere bağlar.
- `Zephyra_Rig` iskeletini ve her mesh parçası için kemik ağırlık gruplarını kurar.
- Idle, Walk, Sprint, Glide ve Bond adlı ayrı animasyon aksiyonlarını NLA şeritlerine kaydeder.
- BLEND kaynağını, GLB çıktısını, dört kamera açısının render'ını ve JSON manifest/validation dosyalarını üretir.
- GLB'nin boş veya aşırı küçük çıkması, kuyruk kemiklerinin eksik olması ya da animasyon adlarının bulunmaması durumunda işi hata ile durdurur.

## Kalite ve dürüstlük sınırı

Bu üretici **articulated stylized blockout / üretim adayı** üretir. Kendi manifestinde de final sculpt olmadığını açıkça yazar. Aşağıdaki işler sonraki Zephyra polish adımında tamamlanmalıdır:
- Silüet ve anatomi için gerçek sculpt/retopology turu.
- Kuyrukların ve yüzgeçlerin deformasyon geçişlerinin ağırlık boyamasıyla yumuşatılması.
- Göz kapağı, kaş, ağız ve kulak mikro kontrolleri.
- El boyaması veya bake edilmiş texture setleri.
- Kürk yönü ve yüzey kırılımı için kontrollü detay.
- Her animasyonda ayak kayması, temas ve ağırlık aktarımı düzeltmesi.
- GLB'nin gerçek Babylon.js sahnesinde yüklenmesi ve animasyon gruplarının ölçülmesi.
- Android cihazda bellek, kare süresi ve okunurluk testi.

Bu nedenle yalnızca Blender betiğinin çalışması V2'nin tamamlandığı anlamına gelmez.

## Çalıştırma

GitHub Actions > **Blender Cloud Studio** > **Run workflow**:
1. Branch olarak `art/visual-master-v2` seç.
2. Workflow'u çalıştır.
3. `Generate Zephyra Character V2` job'unun başarılı olmasını bekle.
4. `wildhaven-zephyra-character-v2` artifact'ini aç/indir.

Beklenen dosyalar:
- `Zephyra_Character_V2.blend`
- `zephyra_character_v2.glb`
- `zephyra_three_quarter.png`
- `zephyra_front.png`
- `zephyra_side.png`
- `zephyra_back.png`
- `zephyra_v2_manifest.json`
- `zephyra_v2_validation.json`

## Koruma

- Foundation 0.8 ve GitHub Pages değiştirilmez.
- Önceki Zephyra GLB'leri silinmez veya üzerine yazılmaz.
- V2 adayı kullanıcı görsel onayı ve teknik QA olmadan ana oyuna bağlanmaz.
- Blender render'ı gerçek oyun içi test yerine geçmez.
