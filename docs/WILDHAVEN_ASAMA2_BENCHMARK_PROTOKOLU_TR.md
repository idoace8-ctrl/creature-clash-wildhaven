# WILDHAVEN — ORTAK MOTOR BENCHMARK PROTOKOLÜ

## Ortak sahne
80×80 m alan; 26 ağaç kümesi; 32 kaya; 500 ot kümesi; 1 oyuncu; 1 yoldaş; 6 hedef; üçüncü şahıs kamera; joystick + kamera sürükleme + kaçınma/yetenek/saldırı kontrolü.

## Test koşulları
- Aynı fiziksel Android cihaz, Android sürümü, browser, çözünürlük ve orientation.
- Aynı render scale, model/texture, ışık, gölge ve materyal yoğunluğu.
- Test öncesi pil >=%50; şarja bağlı değil; cihaz normal sıcaklığa dönmüş.
- Arka plan uygulamaları ve ekran kaydı kapalı.
- 15 saniye ısınma + 120 saniye ölçüm, üç tekrar.
- 20 dakikalık uzun oturum, ilk ve son iki dakika karşılaştırması.
- 1× temel workload esas; 2×/4× stress ek ölçüm.

## Metrikler
Average/median FPS; median/p95/p99 frame time; 1% low; draw calls; CPU/GPU time; RAM/PSS/JS heap; ilk açılış ve GLB yükleme zamanı; pil; thermal status; touch-to-display gecikmesi; pointer kaybı; crash/context lost.

## Proje kabul hedefleri (ölçüm sonucu değil)
- Orta sınıf cihazda 60 FPS hedefi, 1% low tercihen >=45 FPS.
- Giriş seviyesi cihazda sabit 30 FPS profili.
- 20 dakika sonra belirgin thermal throttling ve bellek büyümesi olmamalı.
- Joystick + kamera + aksiyon eş zamanlı kullanımında pointer kilitlenmemeli.
- HUD 16:9 ve uzun telefon oranlarında taşmamalı.

## Rapor alanları
Cihaz/SoC/GPU/RAM; Android ve browser sürümü; çözünürlük/Hz; render scale; pil ve thermal; tekrar numarası; FPS/frame-time; CPU/GPU; RAM/PSS; açılış/asset süresi; uzun oturum; kontrol sorunları; açıklama.

## Mevcut prototip durumu
Babylon.js benchmark JavaScript sözdizimi kontrolünü geçti. Godot 4.7.2 iskeleti oluşturuldu, fakat Godot Editor'de çalıştırma ve gerçek Android export henüz doğrulanmadı. Bu turda Unity projesi kurulmadı. Fiziksel Android ölçümü henüz yok.
