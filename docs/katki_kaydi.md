# Katkı Kaydı (Contribution Log)

**Proje:** Vole Makinesi Simülatörü (Brookshear Ek C)  
**Depo (Repo) Bağlantısı:** `[GIT REPO URL EKLENECEK]`  
**Dönem:** `[DÖNEM / YIL]`

> **Kullanım Notu:** Her takım üyesi yaptığı kod, test ve dokümantasyon güncellemelerini ilgili Git commit özeti (kısa SHA) ile bu tabloya işlemelidir. Bu belge hem teslim paketi hem de sözlü değerlendirme (yoklama) için referans niteliğindedir.

---

## 1. Takım Üyeleri ve Görev Dağılımı Tablosu

| Kod | Ad Soyad | Öğrenci No | Git Kullanıcı Adı | Birincil Sorumluluk Alanı | Sorumlu Olduğu Dosyalar | Tahmini Katkı (%) |
| :---: | :--- | :--- | :--- | :--- | :--- | :---: |
| **A Kişisi** | `[AD SOYAD]` | `[ÖĞRENCİ NO]` | `@[git-a]` | Bellek modeli, CLI & `.vole` yükleyici, örnek programlar | `memory.py`, `vole.py`, `programs/*.vole`, `README.md` | `%33.3` |
| **B Kişisi** | `[AD SOYAD]` | `[ÖĞRENCİ NO]` | `@[git-b]` | CPU çekirdeği, Fetch–Decode–Execute, standart & D/E/F opcode'lar, CPU testleri | `cpu.py`, `tests/test_cpu.py`, `tests/test_programs.py` | `%33.3` |
| **C Kişisi** | `[AD SOYAD]` | `[ÖĞRENCİ NO]` | `@[git-c]` | 8-bit Excess-4 float8 aritmetik, float8 testleri, rapor/sunum/DIR belgeleri | `float8.py`, `tests/test_float8.py`, `docs/*.md` | `%33.3` |

---

## 2. Tarihli Katkı Günlüğü (Git Commit Referanslı)

Aşağıdaki satırlar örnek şablon olarak verilmiştir; gerçek çalışma tarihleri ve `git log --oneline` çıktısındaki commit SHA kodlarıyla güncelleyiniz.

| Tarih | Üye | Commit SHA | Değiştirilen Dosyalar | Yapılan İş / Kısa Açıklama |
| :--- | :---: | :---: | :--- | :--- |
| `[GG.AA.YYYY]` | **A Kişisi** | `[a1b2c3d]` | `memory.py`, `README.md` | 256 baytlık bellek sınıfı, adres/değer doğrulama ve hex döküm fonksiyonu eklendi. |
| `[GG.AA.YYYY]` | **B Kişisi** | `[d4e5f6a]` | `cpu.py` | `R0`–`RF`, `PC`, `IR` yapısı ve Fetch–Decode–Execute döngüsü (`1`–`C` opcode'ları) yazıldı. |
| `[GG.AA.YYYY]` | **C Kişisi** | `[7890abc]` | `float8.py` | Excess-4 8-bit float çözme/kodlama ve `Fraction` tabanlı toplama fonksiyonu uygulandı. |
| `[GG.AA.YYYY]` | **A Kişisi** | `[def1234]` | `vole.py`, `programs/` | `.vole` dosya ayrıştırıcısı, CLI çalıştırıcı ve `01_add.vole` ile temel örnek programlar eklendi. |
| `[GG.AA.YYYY]` | **B Kişisi** | `[5678ef0]` | `cpu.py`, `tests/` | PC wrap-around, 1000 adım sınırı ve `INVALID INSTRUCTION` kontrolleri ile testleri eklendi. |
| `[GG.AA.YYYY]` | **C Kişisi** | `[90ab123]` | `tests/`, `docs/rapor_taslak.md` | Elle hesaplanmış doğrulama testleri ve proje teslim raporu taslağı hazırlandı. |
| `[GG.AA.YYYY]` | **A, B, C** | `[cdef456]` | `cpu.py`, `programs/`, `tests/` | Ders PDF'indeki `D`, `E`, `F` genişletilmiş komutları eklendi ve tüm testler doğrulandı. |
| `[GG.AA.YYYY]` | **A, B, C** | `[1122334]` | `docs/*`, `README.md` | Rapor, katkı kaydı, DIR formları son hâline getirildi ve demo videosu çekildi. |

> **İpucu:** Teslim öncesinde gerçek commit geçmişinizi hızlıca listelemek için terminalde şu komutu çalıştırabilirsiniz:
> ```bash
> git log --date=short --pretty=format:"| %ad | %an | \`%h\` | %s |"
> ```

---

## 3. Bireysel Sorumluluk Özeti (Sözlü Yoklama Hazırlığı)

Sözlü değerlendirmede her üyenin, kendi yazdığı kodun satır satır mantığını açıklayabilmesi ve diğer modüllerle arayüzünü (interface) bilmesi beklenir:

### A Kişisi — Bellek, CLI ve Program Yükleyici
- **Sahip Olduğu Kod:** `memory.py`, `vole.py`, `programs/*.vole`
- **Anlatabileceği Konular:**
  - 256 baytlık bellek dizisinin nasıl temsil edildiği ve 8-bit (`0x00`–`0xFF`) sınır kontrolleri.
  - `.vole` program dosyalarının satır bazında nasıl ayrıştırıldığı (yorum satırları, boşluklar, adres/hex doğrulama).
  - Çalışma sonunda kaydedici ve bellek dökümünün kullanıcıya nasıl sunulduğu.
  - Örnek `.vole` programlarının makine dili akışı.

### B Kişisi — CPU Çekirdeği ve Komut Yürütme
- **Sahip Olduğu Kod:** `cpu.py`, CPU birim ve entegrasyon testleri
- **Anlatabileceği Konular:**
  - Fetch–Decode–Execute döngüsünün sırası ve `PC`'nin neden Fetch aşamasında `(PC + 2) & 0xFF` olarak güncellendiği.
  - 16-bitlik `IR` komutundan `opcode`, `R`, `S`, `T`, `XY` alanlarının bit kaydırma ve maskeleme ile ayrıştırılması.
  - `5RST` ikiye tümleyen toplama, `AR0X` sağa dairesel döndürme, `BRXY` koşullu atlama ve `D`/`E`/`F` komutlarının yürütülmesi.
  - 1000 adım sınırının ve `INVALID INSTRUCTION` hata mekanizmasının nasıl tetiklendiği.

### C Kişisi — 8-Bit Float Aritmetiği ve Doğrulama/Dokümantasyon
- **Sahip Olduğu Kod:** `float8.py`, float8 birim testleri, `docs/` belgeleri
- **Anlatabileceği Konular:**
  - Brookshear 8-bit Excess-4 biçiminin bit yerleşimi (`S EEE MMMM`) ve gerçek sayıya dönüşüm formülü.
  - Ara toplama aşamasında neden `fractions.Fraction` kullanıldığı ve normalize etme/kodlama adımları.
  - Sıfır temsili (`0x00`), negatif sonuçlar, alt taşma (underflow) ve üst taşma (overflow) sınır durumları.
  - Rapor tablosundaki elle hesaplanmış test örneklerinin adım adım sağlaması.

---

## 4. Takım Onayı

Aşağıda imzası/onayı bulunan takım üyeleri, yukarıdaki görev dağılımının ve katkı kaydının gerçeği yansıttığını beyan eder:

- **A Kişisi (`[AD SOYAD]`):** `[ONAY / İMZA]` — Tarih: `[GG.AA.YYYY]`
- **B Kişisi (`[AD SOYAD]`):** `[ONAY / İMZA]` — Tarih: `[GG.AA.YYYY]`
- **C Kişisi (`[AD SOYAD]`):** `[ONAY / İMZA]` — Tarih: `[GG.AA.YYYY]`
