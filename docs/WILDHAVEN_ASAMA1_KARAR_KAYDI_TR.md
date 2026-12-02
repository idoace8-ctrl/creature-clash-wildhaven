# CREATURE CLASH: WILDHAVEN — AŞAMA 1 KARAR KAYDI

**Tarih:** 3 Aralık 2026  
**Durum:** İlk tasarım tabanı / Aşama 2 öncesi gözden geçirme  
**İlgili belge:** `WILDHAVEN_GAME_DESIGN_DOCUMENT_V1_TR.md`

## Kısa karar özeti

Bu aşamada projenin üretim yönü netleştirilmiştir. Canlı oyun veya mevcut kaynak kod değiştirilmemiştir. GDD, `design/phase-1-game-design` dalında tutulacak; `main` ve GitHub Pages yayınına dokunulmayacaktır.

## 1. Blender kararı — KULLANMAYA DEVAM

**Karar:** Blender, Wildhaven'ın 3D model, rig, animasyon, çevre ve VFX mesh kaynağı üretim aracı olarak kalacak. GitHub Actions üzerindeki Blender Cloud Studio, bulut tabanlı üretim/test hattı olarak değerlendirilecek.

**Gerekçe:** Projede Blender betikleri, GLB üretim hattı, `.blend` sahne ve Art V1 çıktıları mevcut. Blender varlık üretimi için uygundur. Fakat mevcut prosedürel betik, final organik yaratık sanatçısı veya otomatik yüksek kaliteli sculpt/texture sistemi değildir.

**Zorunlu sonraki iş:** `blender-cloud-studio.yml` ve ilişkili source publishing workflow'larının Foundation 0.4'e bağlı yapısı incelenip kanonik kaynak kararıyla uyumlu hâle getirilmelidir. Bu yapılmadan Blender hattının ürettiği kaynak paketi güncel 0.8 oyunu olarak yayımlanmayacaktır.

## 2. Oyun motoru kararı — ŞİMDİ DEĞİŞTİRME, AŞAMA 2'DE ÖLÇ

**Karar:** Babylon.js + Vite, Aşama 2 motor karşılaştırmasına kadar aday prototip tabanı olarak korunur. Nihai motor kararı henüz verilmemiştir.

**Gerekçe:** Foundation 0.8 bu teknolojiyle derlenmiş ve GitHub Pages'e dağıtılmıştır. Hareket, companion takip matematiği, test altyapısı ve web yayın hattından yeniden kullanılabilir kaynak bulunur. Tasarım belgesi tamamlanmadan Unity/Godot'a geçmek gereksiz göç riski yaratır.

**Aşama 2 şartı:** Aynı oyuncu/companion/sahne/savaş senaryosu aday motorlarda karşılaştırılacak; Android FPS/frametime, bellek, termal davranış, input, animasyon ve günlük üretim kolaylığı ölçülmeden nihai seçim yapılmayacaktır.

## 3. Platform kararı — ANDROID ÖNCELİKLİ, İLK TESLİM WEB

**Karar:** Tasarım Android telefon için yapılır; ilk dikey dilim mevcut web dağıtım hattıyla Android tarayıcısında oynanabilir olarak teslim edilir. Native Android/PWA/Google Play paketi, Aşama 2 teknik kararı ve dikey dilim sonrası ayrıca değerlendirilir.

**Gerekçe:** Kullanıcının ana cihazı telefondur; mevcut web sürümü ve ücretsiz Pages teslimi çalışmaktadır. Native mağaza yüküne erken girmek temel oyun kalitesini geciktirir.

## 4. Oyun yapısı — TEK OYUNCULU / ÇEVRİMDIŞI ÇEKİRDEK

**Karar:** İlk temel sürümde ana hikâye ve keşif internet olmadan oynanabilir. Hesap, PvP, eşli oyun, ticaret ve MMO ilk sürümün parçası değildir.

**Gerekçe:** İlk önce oyun döngüsü, savaş, yaratık bağı, dünya ve mobil kalite kanıtlanmalıdır. Çevrimiçi servisler ayrı sunucu/güvenlik/bakım maliyeti doğurur.

## 5. Companion takımı — ÜÇ YUVA, BİR AKTİF YOLDAŞ

**Karar:** Oyuncu en fazla üç companion'dan oluşan takım taşır; aynı anda yalnızca bir companion sahnede aktif ve savaşta görevli olur.

**Gerekçe:** Ekran kalabalığını, kontrol çakışmasını, takip AI karmaşasını ve mobil performans maliyetini azaltır; oyuncuya bir yoldaşa odaklanma ve onu tanıma fırsatı verir.

**Not:** Daha sonra özel karşılaşma/ultimate yeteneğinde kısa süreli takım desteği değerlendirilebilir; temel loop için zorunlu değildir.

## 6. Savaş kararı — GERÇEK ZAMANLI, OKUNABİLİR, COMPANION ODAKLI

**Karar:** Oyuncu hareket, kamera, kaçınma, konumlanma ve yetenek komutlarını yönetir; companion temel saldırılarını bağlama uygun şekilde otomatik yapar. İlk sürümde mobil ekranı çok sayıda düğmeyle doldurulmaz.

**Gerekçe:** Üçüncü şahıs mobil aksiyonun erişilebilirliğini korurken yaratıkların savaş kimliğini öne çıkarır.

## 7. Dünya kararı — DEVASA BOŞ AÇIK DÜNYA YOK

**Karar:** Birbirine bağlanan el yapımı yarı açık bölgeler ve küçük bir merkez kullanılır. Her alanın görsel, oynanış, hikâye veya ödül işlevi bulunur.

**Gerekçe:** Sınırlı üretim gücünü boş kilometreler yerine cilalı alanlara yöneltir.

## 8. İlk kalite kapısı — 10–15 DAKİKALIK DİKEY DİLİM

**Karar:** Bir kaliteli Emerald Meadows parçası, oyuncu karakteri, Zephyra, Aquoris ile bağ/etkileşim, iki düşman davranışı, bir mini boss, bir ana görev, kısa yan görev, çevresel etkileşim, koleksiyon ekranı, ses ve mobil kontrolle uçtan uca oynanır.

**Gerekçe:** Daha fazla içerik üretmeden önce oyunun eğlenceli ve görsel olarak ikna edici olduğunu kanıtlamak.

## 9. Ekonomi kararı — İLK SÜRÜMDE PAY-TO-WIN / ZORUNLU GACHA YOK

**Karar:** Enerji bekleme, zorunlu reklam, ücretli rastgele kutu veya para ödemeyen oyuncuyu geride bırakan sistemler tasarıma alınmaz. İlk çekirdek deneyim tek oyunculu ve reklamsız kalır.

## 10. Kaynak ve yayın güvenliği

- GDD bu aşamada ayrı dalda tutulur.
- `main`, `v080` Release ve canlı Pages sitesi değiştirilmez.
- Foundation 0.4 ve 0.8 arşivleri korunur.
- ArtV1_Source.zip otomatik biçimde güncel 0.8 kaynağı sayılmaz.
- Her Blender varlığı `.blend`, GLB, manifest, preview ve runtime kanıtıyla izlenir.
- Build başarısı fiziksel Android testi veya profesyonel kalite kanıtı sayılmaz.

## Aşama 1 çıkış koşulu

GDD yazılmıştır ve tasarım tabanı tanımlıdır. Kullanıcının ana yönü gözden geçirmesi/önemli değişiklik istemesi sonrasında Aşama 2'ye geçilir. Aşama 2'de nihai motor kararı ancak aynı test senaryosunun gerçek ölçümleriyle verilecektir.