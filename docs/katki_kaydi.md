# Katkı Kaydı (Contribution Log)

**Kurum:** İstanbul Sağlık ve Teknoloji Üniversitesi (İSTÜN) — Bilgisayar Mühendisliği  
**Ders:** COE101 — Bilgisayar Mühendisliğine Giriş  
**Proje:** Vole Makinesi Simülatörü (Brookshear Ek C)  
**Dönem:** Güz 2026–2027  
**Son Teslim Tarihi:** 16.12.2026  

---

## 1. Takım Üyeleri ve Görev Dağılımı Tablosu

| Rol | Ad Soyad | Öğrenci No | Birincil Sorumluluk Alanı | Sorumlu Olduğu Dosyalar | Tahmini Katkı (%) |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **Rol A & B** | Mustafa Erkam Genç | `230611020` | 256 bayt RAM, katı `ADDRESS: VALUE` yükleyici, CLI (`--trace`, `--start`, `--step-limit`), değişen bellek takibi, CPU çekirdeği, Fetch–Decode–Execute, disassembler, `1`–`F` opcode'lar, `5RST` overflow izi ve 1000 adım sınırı | `memory.py`, `vole.py`, `cpu.py`, `README.md`, `tests/programs/test_a*.txt`, `tests/programs/test_b*.txt` | `%50` |
| **Rol C & Test** | Fatih Yasin Cengiz | `230611025` | Saf bit/tam sayı 8-bit Excess-4 float8 aritmetiği (`decode`, `encode`, `add`, truncation, `FLOAT OVERFLOW`, underflow), otomatik test koşucu (`run_tests.py`), birim/entegrasyon testleri, rapor, video senaryosu ve DIR belgeleri | `float8.py`, `tests/test_float8.py`, `tests/test_vole.py`, `tests/run_tests.py`, `tests/programs/test_c*.txt`, `docs/*` | `%50` |

---

## 2. Tarihli Katkı Günlüğü (Git Commit Referanslı)

> **Not:** Proje, iki üyenin birlikte yürüttüğü ortak çalışma oturumlarında (pair programming) Mustafa Erkam Genç'in MacBook'u üzerinde geliştirildi. Bu nedenle `git log` çıktısında tüm commit'lerin yazarı **Mustafa Erkam Genç** olarak görünür. "Saat" sütununu her üye kendi harcadığı süreyle doldurmalıdır. Aşağıdaki "Katkıda Bulunan" sütunu, her commit'teki işi hangi üyenin/üyelerin yaptığını gösterir.

| Tarih | Commit SHA | Commit'i Atan | Katkıda Bulunan | Değiştirilen Dosyalar | Yapılan İş / Kısa Açıklama | Saat | Commit Linki |
| :--- | :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| `14.12.2026` | `4f1cc6c` | Mustafa Erkam Genç | Mustafa Erkam Genç | `memory.py`, `.gitignore` | 256 bayt ana bellek ve hex program yükleyici altyapısı kuruldu. | ____ | [4f1cc6c](https://github.com/merkamg/vole-simulator/commit/4f1cc6c) |
| `14.12.2026` | `5ec08a4` | Mustafa Erkam Genç | Fatih Yasin Cengiz (Mustafa ile birlikte) | `float8.py`, `tests/test_float8.py` | 8-bit Excess-4 float8 modülü ve ilk birim testleri oluşturuldu. | ____ | [5ec08a4](https://github.com/merkamg/vole-simulator/commit/5ec08a4) |
| `14.12.2026` | `1baf088` | Mustafa Erkam Genç | Mustafa Erkam Genç | `cpu.py` | Vole CPU kayıtçıları (`R0`–`RF`), `PC`/`IR`, Fetch–Decode–Execute döngüsü ve `1`–`C` opcode'ları eklendi. | ____ | [1baf088](https://github.com/merkamg/vole-simulator/commit/1baf088) |
| `14.12.2026` | `707a1da` | Mustafa Erkam Genç | Mustafa Erkam Genç & Fatih Yasin Cengiz | `vole.py`, `tests/test_vole.py` | CLI çalıştırıcı, çıktı biçimlendirici ve ilk entegrasyon testleri eklendi. | ____ | [707a1da](https://github.com/merkamg/vole-simulator/commit/707a1da) |
| `14.12.2026` | `03dc9c3` | Mustafa Erkam Genç | Fatih Yasin Cengiz & Mustafa Erkam Genç | `README.md`, `docs/*.md` | README, 2–3 sayfalık rapor taslağı, katkı kaydı, video senaryosu ve DIR rehberi yazıldı. | ____ | [03dc9c3](https://github.com/merkamg/vole-simulator/commit/03dc9c3) |
| `14.12.2026` | `a5c95c8` | Mustafa Erkam Genç | Mustafa Erkam Genç & Fatih Yasin Cengiz | `memory.py`, `cpu.py`, `float8.py`, `vole.py`, `tests/`, `docs/` | COE101 PDF tam uyumu: saf bit/tam sayı `float8.py`, `D`/`E`/`F` opcode'ları, `Cxxx` HALT, `FLOAT OVERFLOW`, `STEP LIMIT REACHED`, `--trace`/`--start`, çok satırlı `ProgramLoadError`, `tests/run_tests.py` (11 program + 31 birim testi). | ____ | [a5c95c8](https://github.com/merkamg/vole-simulator/commit/a5c95c8) |
| `14.12.2026` | `a976980` | Mustafa Erkam Genç | Fatih Yasin Cengiz & Mustafa Erkam Genç | `docs/*.docx` | Teslim belgelerinin Word (`.docx`) sürümleri üretildi ve doğrulandı. | ____ | [a976980](https://github.com/merkamg/vole-simulator/commit/a976980) |
| `14.12.2026` | `b45185b` | Mustafa Erkam Genç | Mustafa Erkam Genç & Fatih Yasin Cengiz | `docs/DIR_*.md`, `docs/DIR_*.docx` | Takım üyesi bilgileri dolduruldu, bireysel DIR formları üretildi. | ____ | [b45185b](https://github.com/merkamg/vole-simulator/commit/b45185b) |
| `14.12.2026` | `80a8d43` | Mustafa Erkam Genç | Mustafa Erkam Genç & Fatih Yasin Cengiz | `docs/`, `README.md` | Katkı kaydı git geçmişiyle eşleştirildi, video senaryosu ve README teslim için son haline getirildi. | ____ | [80a8d43](https://github.com/merkamg/vole-simulator/commit/80a8d43) |
| `14.12.2026` | *(bu commit)* | Mustafa Erkam Genç | Mustafa Erkam Genç & Fatih Yasin Cengiz | `vole.py`, `cpu.py`, `memory.py`, `samples/`, `tests/`, `docs/` | Çıktı biçimi ders videosuyla (Vole_Expected_Output.mp4) birebir eşleştirildi; 3 public örnek `samples/` klasörüne ve test koşucuya eklendi (14/14). | ____ | *(GitHub'da görünür)* |

---

## 3. Bireysel Sorumluluk Özeti (Sözlü Kontrol Hazırlığı)

- **Mustafa Erkam Genç (`230611020`) — `memory.py`, `vole.py`, `cpu.py`:**
  - Paylaşımlı 256 baytlık bellek, atomik çok satırlı `ADDRESS: VALUE ; yorum` yükleyici, `changed_cells()` fark takibi.
  - CLI (`--trace`, `--start XY`, `--step-limit`), `OUTPUT` / `TRACE` / `FINAL STATE` çıktısı.
  - Fetch–Decode–Execute ve `(PC + 2) & 0xFF` wrap-around, `disassemble()`, `1`–`F` tüm opcode'lar (`DR0S`, `ER0S`, `FR0X`), `5RST` işaretli taşma izi, `Cxxx` HALT, `INVALID INSTRUCTION` ve 1000 adım sınırı.
- **Fatih Yasin Cengiz (`230611025`) — `float8.py`, `tests/`, `docs/`:**
  - Saf bit ve tam sayı işlemleriyle `S EEE MMMM` çözme, en küçük üsse `<<` hizalama, işaretli toplama, `.bit_length()` normalizasyon ve kesme (truncation), `exp > 3` `FLOAT OVERFLOW` / `exp < -4` `0x00`, `FR03` formatlama.
  - 14 program testi + 31 birim testini koşan otomatik test çalıştırıcı (`tests/run_tests.py`), test programları ve teslim rapor/belgeleri.

---

## 4. Takım Onayı

Aşağıda adı geçen takım üyeleri, yukarıdaki görev dağılımının ve katkı kaydının doğru olduğunu beyan eder:

- **Mustafa Erkam Genç (`230611020`):** ______________________ — Tarih: 14.12.2026
- **Fatih Yasin Cengiz (`230611025`):** ______________________ — Tarih: 14.12.2026
