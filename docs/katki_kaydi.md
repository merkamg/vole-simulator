# Katkı Kaydı (Contribution Log)

**Ders:** COE101 — Bilgisayar Mühendisliğine Giriş  
**Proje:** Vole Makinesi Simülatörü (Brookshear Ek C)  
**Depo (Repo) Bağlantısı:** `[GIT REPO URL EKLENECEK]`  
**Dönem:** `[DÖNEM / YIL]`

> **Kullanım Notu:** Her takım üyesi yaptığı kod, test ve dokümantasyon güncellemelerini ilgili Git commit özeti (kısa SHA) ile bu tabloya işlemelidir. Bu belge hem teslim paketi hem de sözlü değerlendirme (oral check) için referans niteliğindedir.

---

## 1. Takım Üyeleri ve Görev Dağılımı Tablosu

| Rol | Ad Soyad | Öğrenci No | Git Kullanıcı Adı | Birincil Sorumluluk Alanı | Sorumlu Olduğu Dosyalar | Tahmini Katkı (%) |
| :---: | :--- | :--- | :--- | :--- | :--- | :---: |
| **Rol A** | `[AD SOYAD]` | `[ÖĞRENCİ NO]` | `@[git-a]` | 256 bayt RAM, katı `ADDRESS: VALUE` yükleyici, CLI (`--trace`, `--start`, `--step-limit`), değişen bellek takibi, Rol A testleri | `memory.py`, `vole.py`, `tests/programs/test_a*.txt`, `README.md` | `%33.3` |
| **Rol B** | `[AD SOYAD]` | `[ÖĞRENCİ NO]` | `@[git-b]` | CPU çekirdeği, Fetch–Decode–Execute, disassembler, `1`–`F` opcode'lar, `5RST` overflow izi, 1000 adım sınırı, test çalıştırıcı | `cpu.py`, `tests/test_vole.py`, `tests/run_tests.py`, `tests/programs/test_b*.txt` | `%33.3` |
| **Rol C** | `[AD SOYAD]` | `[ÖĞRENCİ NO]` | `@[git-c]` | Saf bit/tam sayı 8-bit Excess-4 float8 aritmetiği, float8 birim/program testleri, rapor/video/DIR belgeleri | `float8.py`, `tests/test_float8.py`, `tests/programs/test_c*.txt`, `docs/*.md` | `%33.3` |

---

## 2. Tarihli Katkı Günlüğü (Git Commit Referanslı)

Aşağıdaki satırlar örnek şablon olarak verilmiştir; gerçek çalışma tarihleri ve `git log` çıktısındaki commit SHA kodlarıyla güncelleyiniz.

| Tarih | Üye | Commit SHA | Değiştirilen Dosyalar | Yapılan İş / Kısa Açıklama |
| :--- | :---: | :---: | :--- | :--- |
| `[GG.AA.YYYY]` | **Rol A** | `[sha]` | `memory.py`, `README.md` | 256 bayt bellek, `changed_cells()`, katı `ADDRESS: VALUE ; comment` çok satırlı yükleyici (`ProgramLoadError`) yazıldı. |
| `[GG.AA.YYYY]` | **Rol B** | `[sha]` | `cpu.py` | `R0`–`RF`, `PC`, `IR`, `disassemble()`, `1`–`F` opcode'ları (`DR0S`, `ER0S`, `FR0X` dâhil), `Cxxx` HALT ve 1000 adım sınırı uygulandı. |
| `[GG.AA.YYYY]` | **Rol C** | `[sha]` | `float8.py`, `tests/test_float8.py` | Saf bit ve tam sayı işlemlerle Excess-4 float8 (`decode`, `encode`, `add`, truncation, `FLOAT OVERFLOW`, underflow) yazıldı ve test edildi. |
| `[GG.AA.YYYY]` | **Rol A** | `[sha]` | `vole.py`, `tests/programs/test_a*.txt` | `--trace`, `--start XY`, `--step-limit` CLI arayüzü, `OUTPUT`/`TRACE`/`FINAL STATE` formatı ve dolaylı/self-modifying testleri eklendi. |
| `[GG.AA.YYYY]` | **Rol B** | `[sha]` | `tests/test_vole.py`, `tests/run_tests.py`, `tests/programs/test_b*.txt` | 11 program testi + 31 birim testini çalıştıran `run_tests.py`, döngü/taşma/bit/wrap-around ve hata testleri tamamlandı. |
| `[GG.AA.YYYY]` | **Rol C** | `[sha]` | `tests/programs/test_c*.txt`, `docs/*.md` | Float8 program testleri, teslim raporu, ≤8 dk video senaryosu ve İSTÜN DIR + sözlü/paper trace rehberi hazırlandı. |

> **İpucu:** Teslim öncesinde gerçek commit geçmişinizi tabloya aktarmak için:
> ```bash
> git log --date=short --pretty=format:"| %ad | %an | \`%h\` | %s |"
> ```

---

## 3. Bireysel Sorumluluk Özeti (Sözlü Kontrol Hazırlığı)

- **Rol A (`memory.py`, `vole.py`):** 256 baytlık paylaşımlı bellek, atomik çok satırlı `ADDRESS: VALUE` ayrıştırma, `changed_cells()` snapshot farkı, CLI argümanları (`--trace`, `--start`, `--step-limit`), dolaylı bellek (`D`/`E`) ve kendi kendini değiştiren kod testleri.
- **Rol B (`cpu.py`, `tests/test_vole.py`, `tests/run_tests.py`):** Fetch–Decode–Execute ve `(PC + 2) & 0xFF` wrap-around, `disassemble()`, `5RST` işaretli taşmanın durmadan izlenmesi, `Cxxx` HALT, `0xxx` / sabit-`0` `INVALID INSTRUCTION`, `1000` adım sınırı ve otomatik test paketi.
- **Rol C (`float8.py`, `tests/test_float8.py`, `docs/`):** `S EEE MMMM` bit çözme, ortak en küçük üsse `<<` ile hizalama, işaretli tam sayı toplama, `.bit_length()` ile normalizasyon ve kesme (truncation), `exp > 3` `FLOAT OVERFLOW` / `exp < -4` `0x00` ve `FR03` çıktı biçimlendirmesi.

---

## 4. Takım Onayı

Aşağıda imzası bulunan takım üyeleri, yukarıdaki görev dağılımının ve katkı kaydının gerçeği yansıttığını beyan eder:

- **Rol A (`[AD SOYAD]`):** `[İMZA]` — Tarih: `[GG.AA.YYYY]`
- **Rol B (`[AD SOYAD]`):** `[İMZA]` — Tarih: `[GG.AA.YYYY]`
- **Rol C (`[AD SOYAD]`):** `[İMZA]` — Tarih: `[GG.AA.YYYY]`
