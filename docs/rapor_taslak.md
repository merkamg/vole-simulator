# Vole Makinesi Simülatörü — COE101 Proje Teslim Raporu

**Kurum:** İstanbul Sağlık ve Teknoloji Üniversitesi (İSTÜN) — Bilgisayar Mühendisliği Bölümü  
**Ders:** COE101 — Bilgisayar Mühendisliğine Giriş (Güz 2026–2027)  
**Proje Başlığı:** Brookshear Ek C (Vole) Makine Dili Simülatörü Tasarımı ve Uygulaması  
**Tarih:** 14.12.2026 (Son Teslim: 16.12.2026)

**Takım Üyeleri:**
- **Mustafa Erkam Genç (`230611020`)** — **Rol A & Rol B:** `memory.py`, `vole.py`, `cpu.py`, Rol A ve Rol B test programları
- **Fatih Yasin Cengiz (`230611025`)** — **Rol C & Doğrulama:** `float8.py`, `tests/test_float8.py`, `tests/test_vole.py`, `tests/run_tests.py`, Rol C test programları ve proje belgeleri

---

## 1. Giriş ve Proje Amacı

Von Neumann bilgisayar mimarisinin temel çalışma ilkelerini (paylaşımlı bellek, kaydediciler, Program Sayacı, Komut Kaydedicisi ve makine döngüsü) somut biçimde kavramanın en etkili yolu, küçük fakat eksiksiz bir makine dili simülatörü inşa etmektir. Bu projede, J. Glenn Brookshear'ın *Computer Science: An Overview* kitabının **Bölüm 1.7 ve Ek C** bölümlerinde tanımlanan **Vole** mimarisi, COE101 ders yönergesindeki genişletilmiş `D`, `E`, `F` komutları ve hata kurallarıyla birlikte Python 3 kullanılarak gerçekleştirilmiştir.

Simülatör şu gereksinimlerin tamamını karşılar:
1. Tek ve paylaşımlı 256 baytlık ana bellek (`0x00`–`0xFF`) ile kendi kendini değiştiren kod (self-modifying code) desteği.
2. 16 adet 8-bit kaydedici (`R0`–`RF`), 8-bit `PC`, 16-bit `IR` ve standart `1`–`C` + genişletilmiş `D`, `E`, `F` komutlarını yürüten deterministik Fetch–Decode–Execute motoru.
3. Yalnızca **saf bit ve tam sayı işlemleriyle** çalışan Brookshear 8-bit Excess-4 kayan noktalı aritmetik (`6RST`).
4. Katı `ADDRESS: VALUE ; comment` program yükleyici, çoklu satır hata toplama, `--trace` / `--start` / `--step-limit` CLI seçenekleri, disassembler ve değişen bellek raporu.

---

## 2. Mimari ve Modül Tasarımı

Proje dört ana Python modülüne ve kapsamlı bir `tests/` doğrulama paketine ayrılmıştır:

| Modül | Sorumluluk Alanı | Temel Bileşenler |
| :--- | :--- | :--- |
| **`memory.py`** | Bellek ve katı yükleyici | 256 baytlık `Memory` sınıfı (`read`, `write`, `read_word`, `snapshot`), `changed_cells()`, tüm hatalı satırları toplayan `load_program_text()` / `ProgramLoadError` |
| **`cpu.py`** | İşlemci çekirdeği | `CPU` sınıfı (`R0`–`RF`, `PC`, `IR`, `fetch`, `decode`, `step`, `run`), `disassemble()`, `TraceEntry`, `ExecutionResult`, 15 opcode (`1`–`F`), `1000` adım sınırı |
| **`float8.py`** | 8-bit Excess-4 aritmetik | Saf bit/tam sayı `decode_float8()`, `encode_float8()`, `float8_add()`, `FloatOverflowError`; yalnızca çıktı biçimlendirme için `float8_to_float()` / `format_float8_value()` |
| **`vole.py`** | CLI ve raporlama | `argparse` arayüzü (`--trace`, `--start XY`, `--step-limit N`), `run_program_file()`, `format_result()` (`OUTPUT`, `TRACE`, `FINAL STATE`) |

```text
  [tests/programs/*.txt (ADDRESS: VALUE ; comment)]
                         │
                         ▼
                ┌─────────────────┐
                │     vole.py     │  (CLI: --trace, --start XY, format_result)
                └────────┬────────┘
                         │ load_program_file() -> tüm satırları doğrula
                         ▼
                ┌─────────────────┐  fetch / 1RXY / 3RXY / DR0S / ER0S  ┌─────────────────┐
                │    memory.py    │ ◄─────────────────────────────────► │     cpu.py      │
                │  256 Byte RAM   │    (Paylaşımlı Bellek & Snapshot)   │ R0..RF, PC, IR  │
                └─────────────────┘                                     └────────┬────────┘
                                                                                 │ 6RST / FR03
                                                                                 ▼
                                                                        ┌─────────────────┐
                                                                        │    float8.py    │
                                                                        │ Bit/Int Excess4 │
                                                                        └─────────────────┘
```

---

## 3. Uygulama Detayları

### 3.1 Paylaşımlı Bellek, Kendi Kendini Değiştiren Kod ve Katı Yükleyici (`memory.py`)
- **Tek 256 Baytlık Bellek:** Komutlar ve veriler aynı `bytearray(256)` alanında saklanır. `CPU.fetch()` her adımda doğrudan `memory.read_word(pc)` çağrısıyla canlı bellekten okuma yapar; komut önbelleklemesi yapılmaz. Bu sayede `3RXY` veya `ER0S` ile bellek üzerinde değiştirilen bir komut baytı, `PC` o adrese geldiğinde yeni biçimiyle yürütülür (`test_a2_self_modify.txt`).
- **Değişen Bellek Raporlama:** Yürütme başında `memory.snapshot()` ile ilk bellek görüntüsü alınır. Çalışma bitiminde `changed_cells(initial, final)` yalnızca değeri değişen hücreleri `[(addr, val), ...]` olarak döndürür ve `FINAL STATE` altında `Changed Memory:` başlığıyla raporlar.
- **Katı Çok Satırlı Yükleyici:** `load_program_text()` her satırda `;` sonrası yorumu ayırır, boş satırları atlar ve kalan satırların `ADDRESS: VALUE` biçimine uyup uymadığını düzenli ifadelerle doğrular (`ADDRESS` 1–2 hex hane `00`–`FF`; `VALUE` tek bir 2 veya 4 hex haneli token). İlk hatada durmak yerine **tüm dosyayı tarar**, geçersiz tüm satırları `Line N: ...` biçiminde `ProgramLoadError` içinde toplar ve herhangi bir hata varsa belleğe tek bayt bile yazmaz (`test_err_bad_file.txt`).

### 3.2 Fetch–Decode–Execute, Disassembler ve Hata Kuralları (`cpu.py`)
- **Fetch & PC Wrap-Around:** `hi, lo = self.memory.read_word(self.pc)` ile `(hi << 8) | lo` olarak 16-bit `IR` oluşturulur ve `PC = (PC + 2) & 0xFF` ile güncellenir. Böylece `0xFE` adresindeki bir komuttan sonra `PC` otomatik olarak `0x00` adresine sarar; `BRXY` dallanması çalıştığında `PC = XY` ataması üzerine fazladan `+2` eklenmez.
- **Disassembler:** `disassemble(instruction)` fonksiyonu her 16-bit komutu okunabilir sözdizimine çevirir (ör. `LOAD R2 <- [80]`, `ADD R2 <- R0 + R1`, `LOAD R3 <- [R1]`, `OUT R2 (mode 1)`). Bu çıktı `--trace` modunda her adımda kaydedici/bellek değişimiyle birlikte gösterilir.
- **İkiye Tümleyen Toplama (`5RST`) ve Taşma İzleme:** Sonuç `(a + b) & 0xFF` olarak hesaplanır. İşaretli taşma `((a ^ res) & (b ^ res) & 0x80) != 0` koşuluyla (aynı işaretli iki sayının toplamının ters işaret vermesi) saptanır; COE101 kuralı gereği yürütme **kesilmez**, yalnızca `TraceEntry.changes` alanında `R5=80 (OVERFLOW)` biçiminde bildirilir.
- **HALT (`Cxxx`) ve `INVALID INSTRUCTION`:** `C` opcode'lu her komut (`C000`, `C999`, `C0FF` vb.) işlenen hanelerinden bağımsız olarak `halted = True` yapar. `0xxx` komutları, sabit `0` nibble kuralını bozan biçimler (`4XRS` `X!=0`, `ARX1` `X!=0`, `DRXS`, `ERXS`, `FRXX`) ve geçersiz `F` çıkış modları (`X ∉ {0,1,2,3}`) yürütmeyi `INVALID INSTRUCTION at PC=XY` ile durdurur.
- **1000 Adım Sınırı:** `step_count >= step_limit` (varsayılan `1000`) olduğunda `StepLimitError("STEP LIMIT REACHED")` fırlatılır ve çalışma sonsuz döngüye girmeden `Status: STEP LIMIT REACHED at PC=XY` ile sonlanır.

### 3.3 Genişletilmiş Komutlar (`D`, `E`, `F`)
- **`D` (`DR0S`) — Dolaylı Yükleme (`LOAD R <- [R_S]`):** Üçüncü nibble `0` olmalıdır. `addr = R[S] & 0xFF` adresindeki bellek baytı okunur ve `R` kaydedicisine yazılır. Dizi ve işaretçi (pointer) benzeri erişimlere imkân tanır.
- **`E` (`ER0S`) — Dolaylı Yazma (`STORE [R_S] <- R`):** Üçüncü nibble `0` olmalıdır. `R` kaydedicisindeki bayt, adresi `R[S] & 0xFF` olan bellek hücresine yazılır.
- **`F` (`FR0X`) — Çıktı (`OUT R (mode X)`):** Üçüncü nibble `0` ve `X ∈ {0, 1, 2, 3}` olmalıdır. `R` kaydedicisinin değeri dört biçimden biriyle `outputs` listesine eklenir:
  - `X = 0`: İki haneli büyük harf hex (ör. `0x41` → `"41"`).
  - `X = 1`: İşaretli ondalık tam sayı (`val - 256 if val >= 128 else val`, ör. `0xFE` → `"-2"`).
  - `X = 2`: ASCII karakteri (`chr(val)`, ör. `0x41` → `"A"`).
  - `X = 3`: Excess-4 8-bit float sayısal değeri (`format_float8_value(val)`, ör. `0x6B` → `"2.75"`).

### 3.4 Saf Bit ve Tam Sayı İşlemlerle Excess-4 Float8 Aritmetiği (`float8.py`)
Brookshear 8-bit kayan noktalı sayı biçimi `S EEE MMMM` (1 bit işaret, 3 bit Excess-4 üs `exp = EEE - 4 ∈ [-4, +3]`, 4 bit gizli bitsiz mantis `0.MMMM₂ = MMMM / 16`) şeklindedir. Sayısal değer $(-1)^S \times \frac{\text{MMMM}}{16} \times 2^{\text{EEE} - 4}$ olarak tanımlanır ve `mant == 0` olan her bayt sıfırı (`0x00`) temsil eder.

`float8.py` tüm aritmetik aşamalarını **yalnızca saf tam sayı ve bit kaydırma operatörleriyle** yürütür (aritmetikte Python `float` kullanılmaz):
1. **Çözme (`decode_float8`):** `sign = (b >> 7) & 1`, `exp = ((b >> 4) & 0x07) - 4`, `mant = b & 0x0F`.
2. **Üs Hizalama (`float8_add`):** İki işlenenden biri sıfırsa diğeri normalize edilerek döndürülür. Aksi hâlde `common_exp = min(exp_a, exp_b)` seçilir ve her iki mantis sola kaydırılarak aynı ölçeğe getirilir: `aligned_a = mant_a << (exp_a - common_exp)`, `aligned_b = mant_b << (exp_b - common_exp)`.
3. **İşaretli Tam Sayı Toplama:** `total = (-aligned_a if sign_a else aligned_a) + (-aligned_b if sign_b else aligned_b)`. Eğer `total == 0` ise `0x00` döndürülür; aksi durumda sonuç işareti `res_sign` ve mutlak değer `res_mag = abs(total)` elde edilir.
4. **Normalizasyon ve Kesme (`encode_float8`):** `bits = res_mag.bit_length()` incelenir:
   - `bits > 4` ise `shift = bits - 4` hesaplanır; `mant >>= shift` ile alt bitler **kesilir (truncation — yuvarlama yapılmaz)** ve `exp += shift` artırılır.
   - `bits < 4` ise `shift = 4 - bits` hesaplanır; `mant <<= shift` ve `exp -= shift` uygulanır.
5. **Taşma / Alt Taşma ve Paketleme:** Normalize üs `exp > 3` ise `FloatOverflowError("FLOAT OVERFLOW")` fırlatılır ve CPU `Status: FLOAT OVERFLOW` ile durur; `exp < -4` ise alt taşma oluşur ve `0x00` döndürülür. Geçerli aralıkta `((sign & 1) << 7) | (((exp + 4) & 0x07) << 4) | (mant & 0x0F)` paketlenir.

> **Not:** Python `float` tipi yalnızca `F` komutu `X=3` modunda son 8-bit baytı kullanıcıya okunabilir biçimde yazdırmak için `float8_to_float()` / `format_float8_value()` içinde kullanılır; `6RST` hesaplamasında hiçbir rolü yoktur.

---

## 4. Test Stratejisi ve Doğrulama Tablosu

Doğrulama `python3 tests/run_tests.py` ile tek komut altında çalıştırılan iki katmandan oluşur:
- **11 Program Testi (`tests/programs/*.txt`):** Ders PDF örneği, Rol A/B/C senaryoları ve kenar/hata durumları.
- **31 Birim Testi (`tests/test_float8.py`, `tests/test_vole.py`):** Tüm opcode'lar, sınır değerleri, saf bit float8 aritmetiği, yükleyici hata toplama ve CLI çıkış biçimleri.

| # | Rol | Program Dosyası | Elle Hesaplanan Beklenen Sonuç | Doğrulanan Özellik | Durum |
| :---: | :---: | :--- | :--- | :--- | :---: |
| **1** | Sample | `sample_pdf_add.txt` | `R0=05`, `R1=07`, `R2=0C`, `[80]=0C`, `OUT=12`, `HALT at 0A` | `2RXY`, `5RST`, `3RXY`, `FR01`, `C000` | **GEÇTİ** |
| **2** | Rol A | `test_a1_indirect_def.txt` | `[90]=41 → R3=41 → [91]=41`, `R4=FE`; `OUT: 41, 65, A, -2` | `DR0S`, `ER0S`, `FR0X` (`X=0,1,2`) | **GEÇTİ** |
| **3** | Rol A | `test_a2_self_modify.txt` | `[06]` baytı `C0` ile ezilir (`21FF → C0FF`), `HALT at 06` (`R1=01`) | Kendi kendini değiştiren kod, `Cxxx` HALT | **GEÇTİ** |
| **4** | Rol B | `test_b1_loop_twos_comp.txt` | `1+2+3+4+5=15` (`R2=0F`, `[F0]=0F`); `7F+01=80` (`-128`, trace `OVERFLOW`) | `BRXY` döngü, `5RST` işaretli taşma izi | **GEÇTİ** |
| **5** | Rol B | `test_b2_bitwise_rot_wrap.txt` | `FE→00` wrap; `A5\|3C=BD`, `A5&3C=24`, `A5^3C=99`, `ROT 3→B4`, `OUT=B4` | `40RS`, `7/8/9RST`, `AR0X`, `PC` wrap-around | **GEÇTİ** |
| **6** | Rol C | `test_c1_float8_ops.txt` | `1.5+1.25=2.75 (6B)`, `2.5+0.125→2.5 (6A)`, `2.5+(-2.5)=0`, underflow `0` | `6RST` toplama, kesme, iptal, underflow, `FR03` | **GEÇTİ** |
| **7** | Rol C | `test_c2_float_overflow.txt` | `78 (4.0) + 78 (4.0) = 8.0 (exp=4 > 3)` → `FLOAT OVERFLOW at 04` | `6RST` üst taşma tespiti (`FloatOverflowError`) | **GEÇTİ** |
| **8** | Edge | `test_err_step_limit.txt` | `00: B000` sonsuz döngüsü → `1000` adımda `STEP LIMIT REACHED at 00` | Adım sınırı koruması | **GEÇTİ** |
| **9** | Edge | `test_err_invalid_op.txt` | `02: 0000` → `INVALID INSTRUCTION at 02`, `R1=05` korunur | Geçersiz `0xxx` opcode tespiti | **GEÇTİ** |
| **10** | Edge | `test_start_offset.txt` | `--start 20`: `R1=2A`, `OUT=42`, `C999` → `HALT at 24` | `--start XY` ve `Cxxx` HALT | **GEÇTİ** |
| **11** | Edge | `test_err_bad_file.txt` | Satır `3, 4, 5, 6, 7` hatalarının tümü tek seferde raporlanır; bellek değişmez | Çok satırlı yükleyici doğrulaması | **GEÇTİ** |

---

## 5. Karşılaşılan Zorluklar ve Çözümler

1. **Float8 Aritmetiğinde Saf Bit/Tam Sayı Normalizasyonu:** Python `float` kullanmadan farklı üslere sahip iki 4-bit mantisi toplamak, özellikle sağa kaydırarak hizalama yapıldığında küçük sayının alt bitlerinin erken kaybolmasına yol açabiliyordu. **Çözüm:** Her iki mantisi büyük üsse sağa kaydırmak yerine, ortak en küçük üsse (`min(exp_a, exp_b)`) **sola kaydırarak (`<<`)** tam kesinlikte topladık; kesme işlemini yalnızca son `encode_float8` adımında `.bit_length()` ile tek noktada uyguladık.
2. **İkiye Tümleyen İşaretli Taşmanın Yürütmeyi Durdurmadan Raporlanması:** `5RST` sonucunda `carry` oluşması tek başına işaretli taşma anlamına gelmez (ör. `-1 + 1 = 0` carry üretir ama taşma değildir). **Çözüm:** İşaretli taşmayı `((a ^ res) & (b ^ res) & 0x80) != 0` bit formülüyle tespit ederek yalnızca `--trace` çıktısına `(OVERFLOW)` olarak ekledik.
3. **Kendi Kendini Değiştiren Kod ve `Changed Memory` Takibi:** Başlangıç bellek görüntüsü yanlış zamanda alınırsa yüklenen programın tamamı "değişen bellek" gibi görünüyordu. **Çözüm:** İlk `snapshot()` program belleğe yüklendikten sonra, CPU ilk adımı yürütmeden hemen önce alındı; böylece yalnızca yürütme sırasında `3RXY` veya `ER0S` ile değiştirilen hücreler raporlandı.
4. **Hatalı Program Dosyasında Tüm Hataların Bildirilmesi:** İlk satır hatasında istisna fırlatmak kullanıcıya dosyadaki diğer biçim hatalarını gizliyordu. **Çözüm:** `load_program_text()` tüm satırları tarayıp hataları bir listede topladıktan sonra tek bir `ProgramLoadError` üretir ve hata varsa belleğe hiç yazmaz.

---

## 6. Sonuç

Bu projede COE101 Vole makine dili simülatörü; paylaşımlı 256 baytlık bellek, 15 opcode'luk (`1`–`F`) CPU çekirdeği, saf bit/tam sayı tabanlı Excess-4 float8 aritmetiği, katı çok satırlı program yükleyici ve detaylı izleme/raporlama araçlarıyla eksiksiz olarak gerçekleştirilmiştir. `python3 tests/run_tests.py` altında çalışan 11 program testi ve 31 birim testinin tamamı başarıyla geçmektedir.
