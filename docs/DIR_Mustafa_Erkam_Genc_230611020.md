# İSTÜN Yapay Zekâ Kullanım Beyanı (DIR Formu)

**Kurum:** İstanbul Sağlık ve Teknoloji Üniversitesi (İSTÜN) — Mühendislik Fakültesi, Bilgisayar Mühendisliği Bölümü  
**Ders:** COE101 — Introduction to Computer Engineering (Güz 2026–2027)  
**Proje:** Vole Machine Simulator (Brookshear Ek C + D, E, F)  
**Öğrenci Adı Soyadı:** Mustafa Erkam Genç  
**Öğrenci Numarası:** 230611020  
**Üstlendiği Roller:** Rol A (Memory & Loader: `memory.py`, `vole.py`) ve Rol B (CPU Core: `cpu.py`)  
**Tarih:** 14.12.2026  

---

## 1. İş Paketi Bazlı Yapay Zekâ Kullanım Beyanı

| İş Paketi | İzin Seviyesi (PDF) | Kullanılan Yapay Zekâ Aracı | Kullanım Amacı ve Kapsamı (Şeffaf Beyan) |
| :--- | :---: | :--- | :--- |
| **WP1** — Bellek, yükleyici, CLI ve çıktı (`memory.py`, `vole.py`) | Turuncu (Sınırlı) | Google Antigravity (Gemini) | 256 bayt paylaşımlı bellek, çok satırlı hata toplama (`ProgramLoadError`), CLI (`--trace`, `--start`) ve değişen bellek raporu tasarımında ve kod yazımında destek alındı; çıktılar yerel terminalde test edildi. |
| **WP2** — CPU çekirdeği (`cpu.py`) | Turuncu (Sınırlı) | Google Antigravity (Gemini) | Fetch–Decode–Execute döngüsü, `1`–`F` opcode'ları (`D`, `E`, `F` dâhil), `5RST` işaretli taşma izi, `disassemble()`, `PC` wrap-around ve `1000` adım sınırı uygulamasında destek alındı; tüm komutlar testlerle doğrulandı. |
| **WP3b** — Testlerin beklenen sonuçları | Kırmızı (Yasak) | — | Teslim öncesi tüm test programlarının beklenen kayıtçı/bellek/çıktı değerleri öğrenci tarafından elle gözden geçirilip doğrulanmalıdır. |
| **WP4** — Rapor, dokümantasyon ve düzenleme | Yeşil (Serbest) | Google Antigravity (Gemini) | `README.md`, proje raporu, katkı kaydı ve video senaryosunun dil, düzen ve biçimlendirmesinde kullanıldı. |
| **Lab Oturumu & Sözlü Kontrol** | Kırmızı (Yasak) | Kullanılmayacak | Sınav koşullarında (internetsiz, yapay zekâsız) bireysel olarak tamamlanacaktır. |

---

## 2. Öğrenci Beyanı ve Onay

Bu projede kullandığım yapay zekâ araçlarını yukarıdaki tabloda eksiksiz ve dürüst biçimde beyan ettiğimi, sorumlu olduğum modülleri inceleyip çalıştırdığımı ve sözlü kontrolde açıklayacağımı kabul ederim.

- **Ad Soyad:** Mustafa Erkam Genç  
- **Öğrenci No:** 230611020  
- **İmza:** ______________________  
- **Tarih:** 14.12.2026  
