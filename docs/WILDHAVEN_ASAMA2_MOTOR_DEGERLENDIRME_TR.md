# WILDHAVEN — AŞAMA 2 MOTOR DEĞERLENDİRME KARARI

**Tarih:** 3 Aralık 2026  
**Durum:** Ön teknik karar; fiziksel Android ölçümü bekleniyor  
**Temel girdi:** GDD v1.0, Foundation 0.8 kaynak denetimi ve resmi motor belgeleri.

## 1. Karar

**İlk profesyonel kalite dikey dilimi için ana aday Babylon.js + Vite olarak kalacak.** Şu anda Unity veya Godot'a geçiş yapılmayacak. Bu kalıcı motor kilidi değildir; gerçek Android ölçümleri kararı değiştirebilir.

- Godot 4.7.2 stable: native Android hedefi için challenger.
- Unity 6.3 LTS: native Android ve editör ekosistemi açısından reserve candidate; web ve CI maliyeti ayrıca doğrulanmalı.
- Blender: tüm motor seçeneklerinde 3D varlık üretim aracı olarak kalır.

## 2. Neden Babylon?

- Oyuncuların ZIP indirmeden tarayıcıda oynadığı çalışan web dağıtımı var.
- Foundation 0.8, Babylon.js 9.38.1 + Vite 8.4.1 + TypeScript 7.0.2 kullanıyor.
- Mevcut hareket, kamera, companion takip matematiği, sahne, test ve GLB yükleme kodunun bir kısmı yeniden kullanılabilir.
- Blender → GLB → Babylon hattı zaten mevcut.
- HTML/CSS/JavaScript ile mobil HUD ve dokunmatik davranış doğrudan kontrol edilebilir.
- WebGPU desteği bulunması gelecekte ek bir test olanağıdır; ilk ortak test WebGL2 üzerinde yapılacaktır.

**Risk:** Babylon tam bir oyun editörü değildir. Animasyon state machine, navmesh/AI, içerik yönetimi, fizik ve prodüksiyon araçlarının bir bölümü ayrıca kurulmalıdır. Ayrıca gerçek Android cihazda performansı kanıtlanmamıştır.

## 3. Godot ve Unity neden hemen seçilmiyor?

### Godot 4.7.2 stable
Godot native Android için güçlü ve açık kaynak bir alternatiftir. Ancak Godot 4 web export'u WebGL 2.0 / Compatibility renderer ile sınırlıdır; Forward+ ve Mobile renderer web platformunda desteklenmez. Godot belgeleri native Android/iOS export'un web export'a göre belirgin biçimde daha hızlı olacağını not eder. Web-first ilk teslim hedefimiz nedeniyle Godot şu anda karşılaştırma adayıdır, ana motor değildir.

### Unity 6.3 LTS
Unity'nin güncel LTS hattı güçlü bir native Android editör ve araç ekosistemi sunar. Unity'nin destek sayfası 6.3 LTS desteğini Aralık 2027'ye kadar gösterir. Ancak Unity'ye geçişte mevcut oyun kodu, UI, input, kayıt, CI, web yayınlama ve varlık import zincirinin yeniden kurulması gerekir. Unity 6 web uyumluluğu ve Android Chrome davranışı ayrıca test edilmelidir; doküman desteği gerçek cihaz performans kanıtı değildir.

## 4. Ön eleme matrisi

Bu puanlar ölçülmüş FPS değildir; GDD ve mevcut proje şartlarına göre ön uygunluk puanlarıdır. 1=zayıf uyum, 5=güçlü uyum.

| Ölçüt | Ağırlık | Babylon | Godot | Unity |
|---|---:|---:|---:|---:|
| Android tarayıcıya ilk teslim | 25% | 5.0 | 3.0 | 3.5 |
| İleride native Android'e geçiş | 15% | 3.0 | 5.0 | 5.0 |
| Mevcut kaynak ve dağıtım sürekliliği | 15% | 5.0 | 1.0 | 1.0 |
| Blender/GLB akışı | 10% | 5.0 | 4.0 | 3.5 |
| Hazır editör ve oyun araçları | 10% | 3.0 | 4.0 | 5.0 |
| Performans ölçüm/optimizasyon araçları | 10% | 4.0 | 4.0 | 5.0 |
| Telefon/bulut geliştirme iş akışı | 10% | 5.0 | 4.0 | 2.5 |
| Web dağıtım kolaylığı | 5% | 5.0 | 3.0 | 3.0 |
| **Ağırlıklı ön puan** | **100%** | **4.35/5** | **3.40/5** | **3.50/5** |

Puan, Babylon'un daha hızlı olduğu anlamına gelmez. Yüksek puanının başlıca sebebi mevcut web teslimi ve geçiş maliyetinin düşük olmasıdır.

## 5. Ortak benchmark

Aynı 80×80 m sahne ve aynı iş yükü kullanılacak:

- 26 ağaç, 32 kaya, 500 ot kümesi.
- 1 oyuncu proxy'si, 1 Zephyra proxy'si, 6 eğitim hedefi.
- Üçüncü şahıs kamera, joystick, kamera sürükleme, kaçınma, yetenek ve saldırı.
- 1× temel, 2× ve 4× stress profilleri.
- 15 saniye ısınma + 120 saniye ölçüm; üç tekrar.
- 20 dakikalık uzun oturum ve thermal gözlem.

Ölçülecekler: FPS, median/p95/p99 frame-time, 1% low, draw calls, GPU/CPU time, RAM/PSS, ilk yükleme ve model yükleme süresi, pil, sıcaklık, dokunma gecikmesi ve input kaybı.

**Proxy geometri yalnızca motor yükünü karşılaştırır; final sanat kalitesini kanıtlamaz.** Gerçek GLB/rig/animasyon import testi ayrı kabul kapısıdır.

## 6. Şimdiki çıkış kararı

- Babylon, dikey dilimin ana çalışma adayı.
- Godot projesi karşılaştırma için hazırlandı; editörde ve Android cihazda henüz çalıştırılmadı.
- Unity için lisanslı/editor build zinciri ve proje iskeleti bu turda kurulmadı.
- Gerçek Android ölçümü olmadan nihai motor kilidi yapılmayacak.
- Foundation 0.8, v080 Release, main ve canlı Pages değiştirilmedi.

## 7. Resmi kaynaklar

- Unity 6 support: https://unity.com/releases/unity-6/support
- Unity 6 Web browser compatibility: https://docs.unity3d.com/6000.0/Documentation/Manual/webgl-browsercompatibility.html
- Godot 4.7.2 stable archive: https://godotengine.org/download/archive/4.7.2-stable/
- Godot 4.7 system requirements: https://docs.godotengine.org/en/4.7/about/system_requirements.html
- Godot 4.7 web export: https://docs.godotengine.org/en/4.7/tutorials/export/exporting_for_web.html
- Babylon WebGPU: https://doc.babylonjs.com/setup/support/webGPU
- Babylon scene optimization: https://doc.babylonjs.com/features/featuresDeepDive/scene/optimize_your_scene/
- Android performance and thermal guidance: https://developer.android.com/games/optimize
