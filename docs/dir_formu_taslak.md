# İSTÜN Yapay Zekâ Kullanım Beyanı (DIR) Taslağı ve Sözlü / Paper Trace Hızlı Çalışma Rehberi

**Ders:** COE101 — Bilgisayar Mühendisliğine Giriş  
**Proje:** Vole Makinesi Simülatörü (Brookshear Ek C)  
**Teslim Tarihi:** `[GG.AA.YYYY]`

> **Dürüstlük ve Şeffaflık Hatırlatması (ÖNEMLİ):**  
> Bu belge bir şablondur. **İSTÜN AI Kullanım Politikası** gereği her öğrenci, hangi iş paketinde (WP) hangi yapay zekâ araçlarını **gerçekte** ne amaçla kullandığını **%100 dürüst ve şeffaf** biçimde beyan etmekle yükümlüdür. Kullanılan bir aracı gizlemek veya kullanılmayan bir katkıyı kendine mal etmek akademik dürüstlük ihlalidir. **Kırmızı (Red)** etiketli değerlendirmelerde yapay zekâ kullanımı kesinlikle yasaktır.

---

## 1. İSTÜN AI Kullanım Matrisi (COE101 PDF Sayfa 7–8)

| İş Paketi / Etkinlik | AI İzin Seviyesi | Kural Özeti | Takımımızın Gerçek Beyanı *(Doldurulacak)* |
| :--- | :---: | :--- | :--- |
| **WP1** (Mimari tasarım, görev planı, bellek/CLI taslağı) | **Turuncu (Orange)** | Sınırlı ve beyana tabi YZ kullanımı (kavram sorma, hata ayıklama fikri, kod inceleme); nihai kod öğrenci tarafından anlaşılıp doğrulanmalı ve açıkça beyan edilmelidir. | `[Kullanılan araç / sürüm, kullanım amacı, elle doğrulanan kısımlar — hiç kullanılmadıysa "Kullanılmadı" yazın]` |
| **WP2** (Çekirdek kodlama: `memory.py`, `cpu.py`, `float8.py`, `vole.py`) | **Turuncu (Orange)** | Sınırlı ve beyana tabi YZ kullanımı; her öğrenci sorumlu olduğu satırları sözlüde tek başına açıklayabilmelidir. | `[Kullanılan araç / sürüm, hangi hata veya kavramsal soru için destek alındığı, nasıl test edildiği]` |
| **WP3a** (Otomatik testler & test programları hazırlama) | **Turuncu (Orange)** | Sınırlı ve beyana tabi YZ kullanımı; beklenen sonuçların elle hesaplanıp doğrulandığı belirtilmelidir. | `[Kullanılan araç / sürüm, elle hesaplama kontrolü yapılan testler]` |
| **WP3b** (Bireysel kırmızı kontrol / doğrulama görevi) | **Kırmızı (Red)** | **YZ KESİNLİKLE YASAK.** Tamamen öğrencinin kendi bireysel çalışması olmalıdır. | `Yapay zekâ kullanılmadı. (Bireysel çalışma)` |
| **WP4** (Rapor düzenleme, dil/biçim kontrolü, dokümantasyon) | **Yeşil (Green)** | YZ araçlarına (dil düzeltme, biçimlendirme, özetleme) izin verilir; kullanılan araçlar yine şeffafça beyan edilir. | `[Kullanılan araç / sürüm ve dokümantasyon düzenleme amacı]` |
| **Lab / Sözlü Kontrol (Oral Check & Paper Trace)** | **Kırmızı (Red)** | **YZ KESİNLİKLE YASAK.** Bilgisayarsız/araçsız 5 dk sözlü kontrol + 15 dk kâğıt üzerinde izleme. | `Yapay zekâ kullanılmadı.` |

---

## 2. Bireysel Sorumluluk ve AI Beyan Formları (Her Üye Ayrı Doldurur)

### Rol A — Bellek, Yükleyici ve CLI (`memory.py`, `vole.py`, `tests/programs/test_a*.txt`)
- **Ad Soyad / Öğrenci No:** `[AD SOYAD - ÖĞRENCİ NO]`
- **Sorumlu Olduğum Dosyalar:** `memory.py`, `vole.py`, `tests/programs/test_a1_indirect_def.txt`, `tests/programs/test_a2_self_modify.txt`, `README.md`
- **Kullanılan AI Araçları ve Amacı:** `[Gerçekte kullanılan araç adı, tarih, kısa amaç — veya "Kullanılmadı"]`
- **Doğrulama Beyanı:** Sorumlu olduğum tüm satırları kendim inceledim, çalıştırdım ve sözlü kontrolde adım adım açıklayabilirim.  
  **İmza:** `[İMZA]` — **Tarih:** `[GG.AA.YYYY]`

### Rol B — CPU Çekirdeği ve Entegrasyon Testleri (`cpu.py`, `tests/test_vole.py`, `tests/programs/test_b*.txt`)
- **Ad Soyad / Öğrenci No:** `[AD SOYAD - ÖĞRENCİ NO]`
- **Sorumlu Olduğum Dosyalar:** `cpu.py`, `tests/test_vole.py`, `tests/run_tests.py`, `tests/programs/test_b1_loop_twos_comp.txt`, `tests/programs/test_b2_bitwise_rot_wrap.txt`
- **Kullanılan AI Araçları ve Amacı:** `[Gerçekte kullanılan araç adı, tarih, kısa amaç — veya "Kullanılmadı"]`
- **Doğrulama Beyanı:** Sorumlu olduğum tüm satırları kendim inceledim, çalıştırdım ve sözlü kontrolde adım adım açıklayabilirim.  
  **İmza:** `[İMZA]` — **Tarih:** `[GG.AA.YYYY]`

### Rol C — Saf Bit/Tam Sayı Float8 ve Dokümantasyon (`float8.py`, `tests/test_float8.py`, `tests/programs/test_c*.txt`, `docs/`)
- **Ad Soyad / Öğrenci No:** `[AD SOYAD - ÖĞRENCİ NO]`
- **Sorumlu Olduğum Dosyalar:** `float8.py`, `tests/test_float8.py`, `tests/programs/test_c1_float8_ops.txt`, `tests/programs/test_c2_float_overflow.txt`, `docs/*.md`
- **Kullanılan AI Araçları ve Amacı:** `[Gerçekte kullanılan araç adı, tarih, kısa amaç — veya "Kullanılmadı"]`
- **Doğrulama Beyanı:** Sorumlu olduğum tüm satırları kendim inceledim, çalıştırdım ve sözlü kontrolde adım adım açıklayabilirim.  
  **İmza:** `[İMZA]` — **Tarih:** `[GG.AA.YYYY]`

---

## 3. Hızlı Çalışma Rehberi: 5 Dakikalık Sözlü Kontrol (Oral Check)

Sözlü sınavdan önce her modülün ne yaptığını 1 dakikada hatırlamak için aşağıdaki özetleri kullanın:

### Modül Modül 60 Saniyelik Özet
1. **`memory.py`:**
   - `self._cells = bytearray(256)` → 256 baytlık paylaşımlı bellek (`0x00`–`0xFF`).
   - `read(addr)` / `write(addr, val)` adresleri `addr & 0xFF`, değerleri `val & 0xFF` ile maskeler.
   - `read_word(addr)` → `(read(addr), read((addr + 1) & 0xFF))` (PC=`FF` olsa bile sarar).
   - `load_program_text()` → `;` yorumlarını keser, `ADDRESS: VALUE` (`1-2` hex adres, `2` veya `4` hex değer) kuralını denetler, **tüm hatalı satırları** `ProgramLoadError` içinde toplar; hata varsa belleğe hiç yazmaz.
   - `changed_cells(initial, final)` → başlangıç snapshot'ı ile son bellek arasında değişen `(addr, val)` çiftlerini döndürür.
2. **`cpu.py`:**
   - Durum: `registers = [0]*16` (`R0`–`RF`), `pc = start_pc & 0xFF`, `ir`, `halted`, `step_count`, `step_limit = 1000`.
   - `fetch()`: canlı bellekten 2 bayt okur → `ir = (hi << 8) | lo`, hemen `pc = (pc + 2) & 0xFF`. (Komut önbelleği yok → **self-modifying code** doğal olarak çalışır!)
   - `decode(ir)`: `op = (ir >> 12) & 0xF`, `n1 = (ir >> 8) & 0xF`, `n2 = (ir >> 4) & 0xF`, `n3 = ir & 0xF`, `xy = (n2 << 4) | n3`.
   - Kritik kurallar:
     - `5RST`: `res = (a + b) & 0xFF`; işaretli taşma `((a ^ res) & (b ^ res) & 0x80) != 0` → yürütme **durmaz**, trace'te `(OVERFLOW)` yazar.
     - `AR0X`: `shift = n3 % 8`, `((val >> shift) | (val << (8 - shift))) & 0xFF`.
     - `Cxxx`: operand ne olursa olsun (`C000`, `C999`, `C0FF`) `halted = True`.
     - `0xxx` veya sabit-`0` ihlali (`4XRS`, `ARX1`, `DRXS`, `ERXS`, `FRX1`) veya `F` mod `∉ {0..3}` → `INVALID INSTRUCTION at PC=XY`.
     - `step_count >= 1000` → `STEP LIMIT REACHED`.
3. **`float8.py`:**
   - Bit yerleşimi: `S (bit 7) | EEE (bit 6..4, Excess-4: exp = EEE - 4 ∈ [-4..+3]) | MMMM (bit 3..0, 0.MMMM₂)`.
   - **Saf bit ve tam sayı işlemleri (Python `float` aritmetikte YOK):**
     1. `decode_float8`: `sign = (b >> 7) & 1`, `exp = ((b >> 4) & 7) - 4`, `mant = b & 0xF`.
     2. `float8_add`: `common_exp = min(exp_a, exp_b)` → sola kaydır (`mant << (exp - common_exp)`) → işaretli tam sayı topla (`total`). `total == 0` ise `0x00`.
     3. `encode_float8`: `bits = mant.bit_length()`. `bits > 4` ise `mant >>= (bits - 4); exp += (bits - 4)` (**kesme / truncation, yuvarlama yok!**). `bits < 4` ise `mant <<= (4 - bits); exp -= (4 - bits)`.
     4. `exp > 3` → `FloatOverflowError("FLOAT OVERFLOW")`; `exp < -4` → `0x00` (underflow).
     5. Paketle: `(sign << 7) | ((exp + 4) << 4) | mant`.
   - Python `float` yalnızca `float8_to_float()` / `format_float8_value()` içinde `F` komutu `X=3` çıktısı için kullanılır.
4. **`vole.py`:**
   - Argümanlar: `program`, `--trace`, `--start XY` (varsayılan `00`), `--step-limit N` (varsayılan `1000`).
   - Çıktı sırası: `OUTPUT:` → (varsa `--trace` ile) `TRACE:` → `FINAL STATE:` (`Status`, `Registers`, `Changed Memory`).

### Sözlüde En Çok Sorulan 6 Soru (Tek Cümlelik Cevaplar)
1. **PC neden Execute değil de Fetch aşamasında +2 artırılır?** → `BRXY` atlama yaptığında `PC = XY` üzerine ek `+2` gelmemesi ve gerçek donanım sırasına uyması için.
2. **Kendi kendini değiştiren kod nasıl çalışır?** → Komutlar ve veriler aynı 256 baytlık bellekte bulunur ve `fetch()` her adımda canlı bellekten okur; `3RXY` veya `ER0S` ile değiştirilen bayt sonraki adımda yeni komut olur.
3. **`5RST`'de `-1 + 1` neden overflow değildir?** → İşaretsiz elde (carry) çıkar ama iki zıt işaretli sayının toplamı asla işaretli taşma üretmez; işaretli taşma yalnızca aynı işaretli iki sayı ters işaretli sonuç verdiğinde (`((a ^ res) & (b ^ res) & 0x80) != 0`) oluşur.
4. **`float8.py` neden sola kaydırarak hizalama yapıyor?** → Küçük üsse sola kaydırmak (`<<`) toplama öncesi alt bitleri kaybetmez; böylece kesme yalnızca normalizasyon aşamasında tek kez ve kesin olarak yapılır.
5. **Brookshear float8 ile IEEE 754 arasındaki fark nedir?** → Brookshear'da gizli `1.` biti yoktur (`0.MMMM`, üs Excess-4 `[-4..+3]`, yuvarlama yerine kesme yapılır).
6. **`D`, `E`, `F` komutları ne yapar?** → `DR0S`: `R <- [R_S]` dolaylı yükleme, `ER0S`: `[R_S] <- R` dolaylı yazma, `FR0X`: `R`'yi hex (`0`), işaretli decimal (`1`), ASCII (`2`) veya float8 (`3`) olarak yazdırır.

---

## 4. Hızlı Çalışma Rehberi: 15 Dakikalık Kâğıt Üzerinde İzleme (Paper Trace)

### Cep Opcode Tablosu (`1`–`F`)
- `1RXY`: `R <- [XY]` | `2RXY`: `R <- XY` | `3RXY`: `[XY] <- R` | `40RS`: `S <- R` *(Dikkat: 40**RS** → **R'den S'ye**!)*
- `5RST`: `R <- S + T` (2'ye tümleyen) | `6RST`: `R <- S + T` (float8)
- `7RST`: `R <- S | T` | `8RST`: `R <- S & T` | `9RST`: `R <- S ^ T`
- `AR0X`: `R <- R sağa döndür X` | `BRXY`: `R == R0` ise `PC <- XY` | `Cxxx`: `HALT`
- `DR0S`: `R <- [R_S]` | `ER0S`: `[R_S] <- R` | `FR0X`: `OUT R` (`0`=hex, `1`=signed dec, `2`=ASCII, `3`=float8)

### Kâğıt Üzerinde İzleme (Paper Trace) 4 Adım Kuralı
1. Kâğıda şu sütunları çiz: `Adım | PC | IR | Komut | Değişen Kaydedici / Bellek / Çıktı | Yeni PC`.
2. Her adımda `PC` ve `PC+1` adresindeki iki baytı birleştir (`IR`), `Yeni PC = (PC + 2) mod 256` yaz.
3. Komutu yürüt:
   - `40RS`'de yönü karıştırma (**kaynak = R (3. hane), hedef = S (4. hane)**).
   - `5RST`'de işaretli değer gerekirse: bayt `≥ 0x80` (`128`) ise `değer - 256` (ör. `0xFE = 254 - 256 = -2`, `0x80 = -128`, `0x7F = +127`).
   - `BRXY`'de daima `R` ile **`R0`** karşılaştırılır; eşitse `Yeni PC = XY` yap.
4. `Cxxx`, `0xxx` (`INVALID`), `exp > 3` (`FLOAT OVERFLOW`) veya `1000` adıma ulaşınca dur.

### Elle Float8 (`6RST`) Çözüm Şablonu (Örnek: `0x5C + 0x5A`)
1. **Çöz:**
   - `0x5C = 0 101 1100₂` → `s=0 (+)`, `exp = 5 - 4 = +1`, `mant = 1100₂ (12)` → $+0.1100_2 \times 2^1 = +1.5$.
   - `0x5A = 0 101 1010₂` → `s=0 (+)`, `exp = 5 - 4 = +1`, `mant = 1010₂ (10)` → $+0.1010_2 \times 2^1 = +1.25$.
2. **Hizala (`min(1, 1) = 1`) ve Topla:** `12 + 10 = 22 = 10110₂` (5 bit, `common_exp = 1`).
3. **Normalize & Kes:** `5 > 4` → 1 bit sağa kaydır: `10110₂ >> 1 = 1011₂ (11)` *(alttaki `0` kesildi)*, `exp = 1 + 1 = +2`.
4. **Sınır Kontrolü & Paketle:** `-4 ≤ +2 ≤ +3` → `EEE = 2 + 4 = 6 = 110₂` → `0 110 1011₂ = 0x6B` ($+0.1011_2 \times 2^2 = +2.75$).
- **Kesme (Truncation) Örneği (`0x6A + 0x28`):** `2.5` (`exp=2, mant=1010₂`) + `0.125` (`exp=-2, mant=1000₂`). Ortak üs `-2`: `(10 << 4) + 8 = 160 + 8 = 168 = 10101000₂` (8 bit). 4 bit sağa kaydır (kes!): `1010₂`, `exp = -2 + 4 = +2` → `0x6A` (`2.5`, alttaki `1000₂` atılır, yuvarlanmaz!).

### Mini Paper Trace Örneği (`sample_pdf_add.txt`)
| Adım | PC | IR | Komut | Etki | Yeni PC |
| :---: | :---: | :---: | :--- | :--- | :---: |
| 1 | `00` | `2005` | `LOAD R0 <- 05` | `R0 = 05` | `02` |
| 2 | `02` | `2107` | `LOAD R1 <- 07` | `R1 = 07` | `04` |
| 3 | `04` | `5201` | `ADD R2 <- R0 + R1` | `R2 = 05 + 07 = 0C` | `06` |
| 4 | `06` | `3280` | `STORE [80] <- R2` | `MEM[80] = 0C` | `08` |
| 5 | `08` | `F201` | `OUT R2 (mode 1)` | `OUTPUT: 12` (`0x0C = +12`) | `0A` |
| 6 | `0A` | `C000` | `HALT` | `Status: HALT at PC=0A` | `0C` *(durdu)* |
