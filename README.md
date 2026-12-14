# Vole Makinesi Simülatörü (Brookshear Ek C)

Bu proje, J. Glenn Brookshear'ın *Computer Science: An Overview* kitabının **Ek C (Appendix C)** bölümünde tanımlanan **Vole** makine dili mimarisini Python 3 ile simüle eden bir komut satırı uygulamasıdır.

Simülatör; 256 bayt ana bellek (`0x00`–`0xFF`), 16 adet 8-bit genel amaçlı kaydedici (`R0`–`RF`), 8-bit Program Sayacı (`PC`) ve 16-bit Komut Kaydedicisi (`IR`) ile klasik **Fetch–Decode–Execute** (Getir–Çöz–Çalıştır) döngüsünü adım adım yürütür.

---

## Klasör Yapısı

```text
vole-simulator/
├── memory.py                 # 256 bayt ana bellek modeli ve okuma/yazma işlemleri
├── cpu.py                    # Vole CPU, kaydediciler, PC/IR ve Fetch-Decode-Execute döngüsü
├── float8.py                 # 8-bit Excess-4 kayan noktalı (floating-point) aritmetik modülü
├── vole.py                   # Komut satırı (CLI) giriş noktası, program yükleyici ve çıktı biçimlendirici
├── programs/                 # Örnek Vole makine dili (.vole) programları (8 adet)
│   ├── 01_int_add_overflow.vole  # İkiye tümleyen toplama ve 8-bit taşma (overflow)
│   ├── 02_float8_add.vole        # Excess-4 float8 toplama ve kesme (truncation)
│   ├── 03_bitwise_rotate.vole    # OR, AND, XOR, kopyalama (40RS) ve sağa döndürme (AR0X)
│   ├── 04_loop_sum.vole          # BRXY ile 1+2+3+4+5=15 döngü toplamı
│   ├── 05_pc_wraparound.vole     # PC'nin FF'den 00'a sarması (wrap-around)
│   ├── 06_step_limit.vole        # Sonsuz döngü -> 1000 adım sınırı (STEP LIMIT)
│   ├── 07_invalid_instruction.vole # Geçersiz komut -> INVALID INSTRUCTION
│   └── 08_load_store_mem.vole    # Bellek okuma/yazma (1RXY, 3RXY) ve veri bölümü
├── tests/                    # Python unittest birim ve entegrasyon testleri
│   └── test_*.py             # Bellek, CPU, float8 ve uçtan uca program doğrulama testleri
├── docs/                     # Teslim belgeleri ve sunum taslakları
│   ├── rapor_taslak.md       # Proje teslim raporu taslağı (2-3 sayfa)
│   ├── katki_kaydi.md        # Takım görev dağılımı ve tarihli katkı günlüğü
│   ├── video_senaryosu.md    # En fazla 8 dakikalık demo video senaryosu
│   └── dir_formu_taslak.md   # Bireysel Sorumluluk Beyanı (DIR) formu taslağı ve sözlü rehberi
└── README.md                 # Proje özeti, kurulum, çalıştırma ve opcode referansı
```

---

## Kurulum ve Çalıştırma

### Gereksinimler
- **Python 3.10+** (Harici üçüncü parti kütüphane gerektirmez; yalnızca Python standart kütüphanesi kullanılır.)

### Simülatörü Çalıştırma

Örnek bir Vole programını çalıştırmak için:

```bash
python3 vole.py programs/01_int_add_overflow.vole
```

> **Not:** Program dosyaları (`.vole`), bellek başlangıç adresi `0x00` olacak şekilde 16'lık tabanda (hexadecimal) 2 baytlık komutlar veya `ADRES: DEĞER` biçiminde bellek tanımları içerir. Ayrıntılı izleme/adım seçenekleri için `python3 vole.py --help` komutunu kullanabilirsiniz.

### Testleri Çalıştırma

Tüm birim ve entegrasyon testlerini ayrıntılı çıktıyla çalıştırmak için:

```bash
python3 -m unittest discover -s tests -v
```

### Güvenlik ve Hata Kontrolleri
- **PC Wrap-Around:** Program Sayacı (`PC`) 8-bit sınırındadır; `0xFE` sonrası `0x00` adresine sarar (`(PC + 2) & 0xFF`).
- **Sonsuz Döngü Koruması:** Simülatör varsayılan olarak en fazla **1000 adım** çalıştırır; bu sınır aşılırsa çalışmayı güvenli biçimde sonlandırır.
- **Geçersiz Komut (`INVALID INSTRUCTION`):** Tanımsız veya hatalı biçimli bir opcode ile karşılaşıldığında simülatör `INVALID INSTRUCTION` hatasını bildirir ve yürütmeyi durdurur.

---

## Desteklenen Opcode Tablosu

Aşağıdaki tablo Brookshear Ek C standart komut kümesini (`1`–`C`) ve ders yönergesine göre eklenecek genişletilmiş komutları (`D`, `E`, `F`) göstermektedir.

| Opcode | Biçim | İşlem Adı | Açıklama |
| :---: | :---: | :--- | :--- |
| `1` | `1RXY` | **LOAD (Bellekten)** | `XY` bellek adresindeki baytı `R` kaydedicisine yükler. |
| `2` | `2RXY` | **LOAD (Doğrudan)** | `XY` bit desenini doğrudan `R` kaydedicisine yükler. |
| `3` | `3RXY` | **STORE** | `R` kaydedicisindeki bit desenini `XY` bellek adresine yazar. |
| `4` | `40RS` | **MOVE** | `R` kaydedicisindeki bit desenini `S` kaydedicisine kopyalar. |
| `5` | `5RST` | **ADD (İkiye Tümleyen)** | `S` ve `T` kaydedicilerini 8-bit ikiye tümleyen tam sayı olarak toplar, sonucu `R`'ye yazar. |
| `6` | `6RST` | **ADD (Kayan Noktalı)** | `S` ve `T` kaydedicilerini 8-bit Excess-4 kayan noktalı sayı olarak toplar, sonucu `R`'ye yazar. |
| `7` | `7RST` | **OR** | `S` ve `T` kaydedicilerine bit düzeyinde `OR` uygular, sonucu `R`'ye yazar. |
| `8` | `8RST` | **AND** | `S` ve `T` kaydedicilerine bit düzeyinde `AND` uygular, sonucu `R`'ye yazar. |
| `9` | `9RST` | **XOR** | `S` ve `T` kaydedicilerine bit düzeyinde `XOR` uygular, sonucu `R`'ye yazar. |
| `A` | `AR0X` | **ROTATE** | `R` kaydedicisindeki bitleri sağa doğru dairesel olarak `X` kez döndürür. |
| `B` | `BRXY` | **JUMP (Koşullu)** | `R` kaydedicisinin içeriği `R0` kaydedicisine eşitse `PC` değerini `XY` yapar. |
| `C` | `C000` | **HALT** | Programın yürütülmesini durdurur. |
| `D` | `[PDF'TEN EKLENECEK]` | `[PDF'TEN EKLENECEK]` | `[PDF'TEN EKLENECEK]` |
| `E` | `[PDF'TEN EKLENECEK]` | `[PDF'TEN EKLENECEK]` | `[PDF'TEN EKLENECEK]` |
| `F` | `[PDF'TEN EKLENECEK]` | `[PDF'TEN EKLENECEK]` | `[PDF'TEN EKLENECEK]` |

> **Hatırlatma:** `0` ile başlayan komutlar ve geçersiz biçimli kodlar `INVALID INSTRUCTION` olarak ele alınır. `D`, `E` ve `F` komutları ders PDF'indeki resmi tanıma göre doldurulacaktır.

---

## Takım Rolleri

| Üye | Ad Soyad & Öğrenci No | Sorumlu Olduğu Modüller | Temel Görevler |
| :---: | :--- | :--- | :--- |
| **A Kişisi** | `[AD SOYAD - ÖĞRENCİ NO]` | `memory.py`, `vole.py`, `programs/` | Bellek modeli, `.vole` dosya ayrıştırıcısı, CLI arayüzü, çıktı/izleme formatı ve örnek programlar |
| **B Kişisi** | `[AD SOYAD - ÖĞRENCİ NO]` | `cpu.py`, `tests/` | Fetch–Decode–Execute döngüsü, `1`–`C` ve `D`/`E`/`F` komutları, PC wrap-around, 1000 adım sınırı ve CPU testleri |
| **C Kişisi** | `[AD SOYAD - ÖĞRENCİ NO]` | `float8.py`, `tests/`, `docs/` | 8-bit Excess-4 kayan nokta kodlama/çözme ve kesirli toplama, elle hesaplı doğrulama testleri, rapor ve sunum belgeleri |

---

## Teslim Belgeleri

- [Proje Raporu Taslağı](docs/rapor_taslak.md)
- [Katkı Kaydı (Contribution Log)](docs/katki_kaydi.md)
- [Demo Video Senaryosu (≤ 8 dk)](docs/video_senaryosu.md)
- [Bireysel Sorumluluk Beyanı (DIR) Taslağı](docs/dir_formu_taslak.md)
