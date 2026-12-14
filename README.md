# Vole Makinesi Simülatörü (COE101 — Brookshear Ek C)

Bu proje, **COE101** dersi kapsamında J. Glenn Brookshear'ın *Computer Science: An Overview* kitabının **Bölüm 1.7 ve Ek C (Appendix C)** bölümlerinde tanımlanan **Vole** makine dili mimarisini ve ders yönergesindeki genişletilmiş komutları (`D`, `E`, `F`) Python 3 ile simüle eden bir komut satırı uygulamasıdır.

Simülatör; tek ve paylaşımlı **256 baytlık ana bellek** (`0x00`–`0xFF`, von Neumann mimarisi — kendi kendini değiştiren kod destekli), **16 adet 8-bit genel amaçlı kaydedici** (`R0`–`RF`), **8-bit Program Sayacı** (`PC`) ve **16-bit Komut Kaydedicisi** (`IR`) ile **Fetch–Decode–Execute** döngüsünü deterministik olarak yürütür.

**GitHub:** https://github.com/merkamg/vole-simulator

---

## Klasör Yapısı

```text
vole-simulator/
├── memory.py                         # 256 bayt ana bellek, katı ADDRESS: VALUE yükleyici, değişen hücre takibi
├── cpu.py                            # Vole CPU (R0-RF, PC, IR), disassembler ve 1-F komut yürütme motoru
├── float8.py                         # Saf bit/tam sayı işlemlerle 8-bit Excess-4 kayan noktalı aritmetik
├── vole.py                           # CLI giriş noktası (--trace, --start, --step-limit) ve çıktı biçimlendirici
├── samples/                          # Dersin 3 public örneği (sample1_add, sample2_output, sample3_errors)
├── tests/                            # Otomatik program ve birim test paketi
│   ├── run_tests.py                  # Ana test çalıştırıcı (14 program testi + 31 unittest birim testi)
│   ├── test_float8.py                # float8.py birim testleri (decode, encode, add, truncation, overflow/underflow)
│   ├── test_vole.py                  # memory.py, cpu.py ve vole.py CLI/entegrasyon birim testleri
│   └── programs/                     # Vole makine dili test programları (11 adet .txt)
│       ├── sample_pdf_add.txt        # Ders PDF örneği (5 + 7 = 12, [80]=0C, OUT=12)
│       ├── test_a1_indirect_def.txt  # Rol A: Dolaylı LOAD/STORE (D/E) ve OUTPUT modları (0/1/2)
│       ├── test_a2_self_modify.txt   # Rol A: Kendi kendini değiştiren kod ve Cxxx ile HALT
│       ├── test_b1_loop_twos_comp.txt# Rol B: 1..5 döngü toplamı ve işaretli 8-bit taşma (5RST)
│       ├── test_b2_bitwise_rot_wrap.txt # Rol B: OR/AND/XOR, MOVE, ROTATE ve PC wrap-around (FE->00)
│       ├── test_c1_float8_ops.txt    # Rol C: Float8 toplama, kesme (truncation), iptal, underflow, X=3
│       ├── test_c2_float_overflow.txt# Rol C: Float8 taşma (exp > 3 -> FLOAT OVERFLOW)
│       ├── test_err_bad_file.txt     # Çoklu hatalı satır bildirimi (ProgramLoadError)
│       ├── test_err_invalid_op.txt   # Geçersiz opcode 0xxx -> INVALID INSTRUCTION
│       ├── test_err_step_limit.txt   # Sonsuz döngü -> STEP LIMIT REACHED (1000 adım)
│       └── test_start_offset.txt     # Özel başlangıç adresi (--start 20) ve C999 HALT
├── docs/                             # Teslim belgeleri ve sözlü/sunum hazırlık kılavuzları
│   ├── rapor_taslak.md               # Proje teslim raporu (2-3 sayfa)
│   ├── katki_kaydi.md                # Takım görev dağılımı ve Git commit referanslı katkı günlüğü
│   ├── video_senaryosu.md            # ≤ 8 dakikalık kesintisiz takım demo video senaryosu
│   └── dir_formu_taslak.md           # İSTÜN AI Kullanım Beyanı (DIR) + 5 dk Sözlü / 15 dk Paper Trace rehberi
└── README.md                         # Proje özeti, CLI kullanımı, kurallar ve opcode referansı
```

---

## Kurulum ve Çalıştırma

### Gereksinimler
- **Python 3.10+** (Harici kütüphane gerektirmez; yalnızca Python standart kütüphanesi kullanılır.)

### CLI Kullanımı

```bash
python3 vole.py tests/programs/sample_pdf_add.txt [--trace] [--start XY]
```

**Seçenekler:**
- `--trace`: Her yürütülen adım için `Step | PC | IR | Disassembly | Changes` iz tablosunu `TRACE:` bölümü altında yazdırır.
- `--start XY`: Başlangıç Program Sayacı (`PC`) adresini 16'lık tabanda (`00`–`FF`, varsayılan `00`) belirler.
- `--step-limit N`: Maksimum adım sınırını belirler (varsayılan `1000`).

**Örnek Komutlar:**
```bash
# Temel çalıştırma (PDF örneği: 5 + 7 = 12)
python3 vole.py tests/programs/sample_pdf_add.txt

# Adım adım izleme (--trace) ile çalıştırma
python3 vole.py tests/programs/sample_pdf_add.txt --trace

# Özel başlangıç adresi (--start 20) ile çalıştırma
python3 vole.py tests/programs/test_start_offset.txt --start 20 --trace
```

Çıktı üç standart bölümden oluşur: `OUTPUT:`, (isteğe bağlı) `TRACE:` ve `FINAL STATE:` (`Status`, `Registers` `R0`–`RF`, `Changed Memory`).

### Otomatik Test Paketi

Tüm program testlerini (**14 program testi**: 3 ders örneği + 11 kendi testimiz) ve birim testlerini (**31 `unittest` testi**) tek komutla çalıştırmak için:

```bash
python3 tests/run_tests.py
```

---

## Desteklenen Opcode Tablosu (`1`–`F`)

| Opcode | Biçim | Disassembly | İşlem Açıklaması |
| :---: | :---: | :--- | :--- |
| `1` | `1RXY` | `LOAD R <- [XY]` | `XY` bellek adresindeki baytı `R` kaydedicisine yükler. |
| `2` | `2RXY` | `LOAD R <- XY` | `XY` anlık (immediate) bayt değerini doğrudan `R` kaydedicisine yükler. |
| `3` | `3RXY` | `STORE [XY] <- R` | `R` kaydedicisindeki baytı `XY` bellek adresine yazar. |
| `4` | `40RS` | `MOVE S <- R` | `R` kaydedicisindeki bit desenini `S` kaydedicisine kopyalar (`2. nibble == 0` zorunludur). |
| `5` | `5RST` | `ADD R <- S + T` | `S` ve `T` kaydedicilerini 8-bit ikiye tümleyen tam sayı olarak toplar, sonucu `R`'ye yazar. |
| `6` | `6RST` | `FADD R <- S + T` | `S` ve `T` kaydedicilerini 8-bit Excess-4 kayan noktalı sayı olarak toplar, sonucu `R`'ye yazar. |
| `7` | `7RST` | `OR R <- S \| T` | `S` ve `T` kaydedicilerine bit düzeyinde `OR` uygular, sonucu `R`'ye yazar. |
| `8` | `8RST` | `AND R <- S & T` | `S` ve `T` kaydedicilerine bit düzeyinde `AND` uygular, sonucu `R`'ye yazar. |
| `9` | `9RST` | `XOR R <- S ^ T` | `S` ve `T` kaydedicilerine bit düzeyinde `XOR` uygular, sonucu `R`'ye yazar. |
| `A` | `AR0X` | `ROT R >> X` | `R` kaydedicisindeki bitleri sağa doğru dairesel olarak `X % 8` kez döndürür (`3. nibble == 0` zorunludur). |
| `B` | `BRXY` | `JUMP XY if R == R0` | `R` kaydedicisinin içeriği `R0` kaydedicisine eşitse `PC = XY` yapar. |
| `C` | `Cxxx` | `HALT` | İşlenen hanelerine bakmaksızın (`C000`, `C999`, `C0FF` vb.) yürütmeyi durdurur. |
| `D` | `DR0S` | `LOAD R <- [R_S]` | **Dolaylı Bellek Yükleme:** Adresi `S` kaydedicisinde tutulan bellek hücresindeki baytı `R`'ye yükler (`3. nibble == 0` zorunludur). |
| `E` | `ER0S` | `STORE [R_S] <- R` | **Dolaylı Bellek Yazma:** `R` kaydedicisindeki baytı, adresi `S` kaydedicisinde tutulan bellek hücresine yazar (`3. nibble == 0` zorunludur). |
| `F` | `FR0X` | `OUT R (mode X)` | **Çıktı (OUTPUT):** `R` kaydedicisini `X` moduna göre çıktı listesine yazar (`3. nibble == 0`, `X ∈ {0,1,2,3}`):<br>• `X=0`: 2 haneli büyük harf hex (ör. `41`)<br>• `X=1`: İşaretli ondalık tam sayı (`-128..127`, ör. `-2`)<br>• `X=2`: ASCII karakteri (`chr(R)`, ör. `A`)<br>• `X=3`: 8-bit Excess-4 float değeri (ör. `2.75`) |

---

## COE101 Spesifikasyon Kuralları

- **Paylaşımlı Bellek ve Kendi Kendini Değiştiren Kod:** Komutlar ve veriler aynı 256 baytlık bellekte yaşar. `fetch()` her adımda canlı bellekten `mem[PC]` ve `mem[(PC + 1) & 0xFF]` baytlarını okur; `3RXY` veya `ER0S` ile değiştirilen komut baytları bir sonraki yürütmede hemen etkili olur.
- **PC Wrap-Around:** `PC` her Fetch aşamasında `(PC + 2) & 0xFF` olarak güncellenir; `0xFE` adresinden sonra `0x00` adresine sarar.
- **HALT (`Cxxx`):** Opcode `C` olan herhangi bir komut, alt üç hanesindeki değer ne olursa olsun yürütmeyi `HALT` durumuyla sonlandırır.
- **Geçersiz Komut (`INVALID INSTRUCTION at PC=XY`):** `0xxx` opcode'ları ile sabit sıfır nibble kuralını (`40RS`, `AR0X`, `DR0S`, `ER0S`, `FR0X`) veya geçerli `F` mod aralığını (`X ∈ {0,1,2,3}`) ihlal eden komutlar yürütmeyi `INVALID INSTRUCTION` durumuyla durdurur.
- **İkiye Tümleyen Toplama ve Taşma (`5RST`):** Sonuç `(a + b) & 0xFF` olarak saklanır. İşaretli taşma (`((a ^ res) & (b ^ res) & 0x80) != 0`) oluştuğunda yürütme **durmaz**, ancak `--trace` çıktısında `(OVERFLOW)` etiketiyle bildirilir.
- **Saf Bit/Tam Sayı Float8 Aritmetiği (`6RST`):** `float8.py` içinde çözme, hizalama (`<<`), işaretli tam sayı toplama, normalize etme (`.bit_length()`, `>>`/`<<`) ve kesme (truncation — yuvarlama yok) işlemleri **yalnızca saf bit ve tam sayı işlemleriyle** yapılır. Normalize üs `exp > 3` olursa yürütme `FLOAT OVERFLOW` ile durur; `exp < -4` olursa sonuç `0x00` (underflow) olur. Python `float` yalnızca `F` komutu `X=3` modunda değeri ekrana biçimlendirmek için kullanılır.
- **Sonsuz Döngü Koruması (`1000` Adım):** Varsayılan `1000` adıma ulaşıldığında yürütme durdurulur ve `STEP LIMIT REACHED at PC=XY` bildirilir.
- **Katı Program Yükleyici (`ADDRESS: VALUE ; comment`):**
  - Her anlamlı satır `ADRES: DEĞER` biçiminde olmalıdır; `;` sonrası yorum, boş satırlar yok sayılır.
  - `ADRES` 1–2 hex hane (`00`–`FF`), `DEĞER` tek bir 2 haneli (1 bayt) veya 4 haneli (2 bayt, big-endian) hex token olmalıdır.
  - Yükleyici dosyanın tamamını tarar, **tüm hatalı satırları** satır numarasıyla `ProgramLoadError` altında listeler ve hata varsa bellekte hiçbir değişiklik yapmaz.

---

## Takım Rolleri

| Rol | Atanan Üye | Modüller |
| :---: | :--- | :--- |
| **A & B** | Mustafa Erkam Genç (`230611020`) | `memory.py`, `vole.py`, `cpu.py` |
| **C** | Fatih Yasin Cengiz (`230611025`) | `float8.py`, `tests/` |

Kod, testler ve belgeler Mustafa Erkam Genç tarafından yapay zekâ araçlarıyla üretilmiştir; ayrıntılar `docs/` altındaki DIR formlarında ve katkı kaydındadır.

---: | :--- | :--- | :--- |
| **Rol A & B** | Mustafa Erkam Genç (`230611020`) | `memory.py`, `vole.py`, `cpu.py`, `tests/programs/test_a*.txt`, `tests/programs/test_b*.txt` | 256 bayt RAM, katı çok satırlı program yükleyici, CLI (`--trace`, `--start`, `--step-limit`), Fetch–Decode–Execute motoru, `disassemble()`, `1`–`F` opcode'ları, `5RST` taşma izi, `PC` wrap-around ve 1000 adım sınırı |
| **Rol C & Doğrulama** | Fatih Yasin Cengiz (`230611025`) | `float8.py`, `tests/test_float8.py`, `tests/test_vole.py`, `tests/run_tests.py`, `tests/programs/test_c*.txt`, `docs/` | Saf bit/tam sayı Excess-4 float8 aritmetiği, otomatik test koşucu (`run_tests.py`), birim/entegrasyon testleri, rapor, katkı kaydı, video senaryosu ve DIR belgeleri |

---

## Teslim Belgeleri

- [Proje Raporu Taslağı](docs/rapor_taslak.md)
- [Katkı Kaydı (Contribution Log)](docs/katki_kaydi.md)
- [Takım Demo Video Senaryosu (≤ 8 dk)](docs/video_senaryosu.md)
- [İSTÜN AI Kullanım Beyanı (DIR) & Sözlü / Paper Trace Rehberi](docs/dir_formu_taslak.md)
