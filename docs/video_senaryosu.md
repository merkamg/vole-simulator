# Takım Demo Video Senaryosu (COE101 — ≤ 8 Dakika)

**Proje:** Vole Makinesi Simülatörü (COE101 — Brookshear Ek C)  
**Hedef Süre:** **7 dakika 30 saniye** *(8 dakikalık kesin üst sınırın altında 30 saniyelik güvenli pay)*  
**Kayıt Kuralları (COE101 PDF Sayfa 5):**
- **Süre:** En fazla **8 dakika** (8 dakikayı aşan kısım değerlendirilmez).
- **Kesintisiz Ekran Kaydı:** Programlar çalıştırılırken **kesme, atlama veya montaj yapılmaz** — terminal çıktısı tek parça ve gerçek zamanlı görünmelidir.
- **Kamera Zorunluluğu:** Her takım üyesi **kamerada görünür** biçimde (picture-in-picture veya ekran paylaşımı + kamera) kendi modülünü anlatır.
- **Her Üyenin Anlatması Gereken 3 Başlık:**
  1. Kendi modülü **nasıl çalışır?**
  2. Aldığı **1 tasarım kararı**,
  3. Tespit edip çözdüğü **1 hata (bug)**.
- **Zorunlu Canlı Demo Kapsamı:**
  - **3 adet herkese açık örnek program** (ders tarafından verilen 3 public sample program; örnek komutlarda `tests/programs/sample_pdf_add.txt` ve dersin diğer 2 örnek dosyası),
  - **En az 3 adet kendi yazdığımız test programı** (en az biri `--trace` ile çalıştırılacak),
  - `git log` çıktısının ekranda gösterilmesi.

---

> **Not:** Kod yapay zekâ araçlarıyla üretildi (DIR formlarında beyan edildi). Videoda "ben yazdım" yerine modülün nasıl çalıştığını kendi cümlelerinizle anlatın; "düzelttiğim hata" kısmında gerçekten bildiğiniz bir sorunu (ör. çıktı biçiminin ders videosuna uydurulması) söyleyin.

## Özet Zaman Planı

| Zaman Aralığı | Süre | Bölüm | Anlatıcı (Kamerada) |
| :---: | :---: | :--- | :---: |
| **0:00 – 0:40** | 0 dk 40 sn | Giriş, Takım Tanıtımı ve Klasör Yapısı | Mustafa Erkam Genç |
| **0:40 – 2:20** | 1 dk 40 sn | `memory.py`, `vole.py` ve `cpu.py`: Çalışma, Tasarım Kararı, Çözülen Hata | Mustafa Erkam Genç |
| **2:20 – 4:10** | 1 dk 50 sn | `float8.py` ve `tests/run_tests.py`: Çalışma, Tasarım Kararı, Çözülen Hata | Fatih Yasin Cengiz |
| **4:10 – 6:50** | 2 dk 40 sn | **Kesintisiz Canlı Terminal Demosu** (3 Public Sample + ≥3 Kendi Testimiz + `--trace` + `run_tests.py`) | Mustafa Erkam Genç & Fatih Yasin Cengiz |
| **6:50 – 7:30** | 0 dk 40 sn | `git log` Gösterimi ve Kapanış | Fatih Yasin Cengiz |

---

## Dakika Dakika Çekim Planı

### Bölüm 1: Giriş ve Takım Tanıtımı (0:00 – 0:40) — Rol A
- **Ekranda:** Proje klasörü (`ls -la`) ve `README.md` opcode tablosu.
- **Konuşma İpuçları:**
  - "Merhaba, ben Mustafa Erkam Genç (`230611020`), ekip arkadaşım Fatih Yasin Cengiz (`230611025`). COE101 final projemiz olan Brookshear Ek C Vole simülatörünü tanıtacağız."
  - "Simülatörümüz 4 ana Python modülünden (`memory.py`, `cpu.py`, `float8.py`, `vole.py`) ve `tests/` paketinden oluşuyor; standart `1`–`C` ile genişletilmiş `D`, `E`, `F` komutlarının tamamını destekliyor."

---

### Bölüm 2: Rol A Modülü — `memory.py` ve `vole.py` (0:40 – 2:00) — Rol A (Kamerada)
- **Ekranda:** `memory.py` (`load_program_text`, `changed_cells`) ve `vole.py` (`format_result`).
- **Zorunlu 3 Nokta:**
  1. **Nasıl çalışır:** 256 baytlık `bytearray(256)` belleği, `;` yorumlarını ayıklayan katı `ADDRESS: VALUE` yükleyiciyi ve `OUTPUT` / `TRACE` / `FINAL STATE` biçimlendirmesini kısaca gösterin.
  2. **1 Tasarım Kararı:** Dosyada hatalı satır gördüğümüzde ilk hatada durmak yerine tüm satırları tarayıp `ProgramLoadError` içinde biriktirdik ve geçici `writes` listesi sayesinde herhangi bir hata varsa belleğe tek bayt bile yazmıyoruz (atomik yükleme).
  3. **Çözülen 1 Hata:** Başlangıçta `snapshot()` çağrısını program yüklenmeden önce aldığımız için `Changed Memory` bölümünde programın kendi komutları da değişmiş gibi görünüyordu; ilk görüntüyü CPU ilk adıma geçmeden hemen önce alacak şekilde düzelttik.

---

### Bölüm 3: Rol B Modülü — `cpu.py` (2:00 – 3:20) — Rol B (Kamerada)
- **Ekranda:** `cpu.py` (`fetch`, `step`, `disassemble`, `5RST`, `DR0S`, `ER0S`, `FR0X`).
- **Zorunlu 3 Nokta:**
  1. **Nasıl çalışır:** `fetch()` her adımda canlı bellekten 2 bayt okur (`self-modifying code` desteği) ve `PC = (PC + 2) & 0xFF` ile wrap-around yapar; `step()` 15 opcode'u (`1`–`F`), `Cxxx` durdurmayı, `0xxx` / sabit-0 `INVALID INSTRUCTION` kontrolünü ve `1000` adım sınırını uygular.
  2. **1 Tasarım Kararı:** `PC` artışını Execute yerine Fetch aşamasında yapıp `pc_before` değerini `stop_pc` olarak sakladık; böylece hem `BRXY` dallanması hedef adresi bozmuyor hem de `HALT` / hata mesajlarında durulan gerçek komut adresi (`at PC=XY`) doğru raporlanıyor.
  3. **Çözülen 1 Hata:** `5RST` komutunda ilk sürümde `a + b > 255` kontrolünü işaretli taşma sanmıştık (ör. `-1 + 1 = 0` yanlışlıkla taşma veriyordu); bunu `((a ^ res) & (b ^ res) & 0x80) != 0` formülüyle düzeltip yürütmeyi durdurmadan yalnızca `--trace` içinde `(OVERFLOW)` olarak raporladık.

---

### Bölüm 4: Rol C Modülü — `float8.py` (3:20 – 4:40) — Rol C (Kamerada)
- **Ekranda:** `float8.py` (`decode_float8`, `float8_add`, `encode_float8`).
- **Zorunlu 3 Nokta:**
  1. **Nasıl çalışır:** `S EEE MMMM` alanlarını bit kaydırma/maskeleme ile çözer, iki mantisi ortak en küçük üsse (`min(exp_a, exp_b)`) sola kaydırarak (`<<`) hizalar, işaretli tam sayı toplar ve `.bit_length()` ile normalize edip alt bitleri keser (truncation). `exp > 3` için `FLOAT OVERFLOW`, `exp < -4` için `0x00` üretir. Python `float` yalnızca `F` komutu `X=3` modunda çıktı biçimlendirmek içindir.
  2. **1 Tasarım Kararı:** Hizalamayı büyük üsse sağa kaydırarak değil, küçük üsse **sola kaydırarak (`<<`)** yapmayı seçtik; böylece toplama öncesinde hiçbir alt bit erken kaybolmuyor ve kesme yalnızca tek noktada (`encode_float8`) gerçekleşiyor.
  3. **Çözülen 1 Hata:** İki zıt işaretli sayının toplamı `0` çıktığında veya sonuç `0x00` iken normalizasyon döngüsü `exp`'i sonsuza kadar azaltmaya çalışabiliyordu; `total == 0` ve `mant == 0` için erken `return 0x00` ekleyip `exp < -4` alt taşma korumasını yerleştirdik.

---

### Bölüm 5: Kesintisiz Canlı Terminal Demosu (4:40 – 6:50)
> **KRİTİK KURAL:** Bu bölüm boyunca kaydı **kesmeyin / durdurmayın**. Tüm komutlar arka arkaya tek terminal oturumunda çalışsın.

```bash
# --- A) 3 Public Sample Program ---
# 1. Toplama örneği (5 + 7 = 12) --trace ile canlı izleme
python3 vole.py samples/sample1_add.txt --trace

# 2. ve 3. Ders tarafından paylaşılan diğer 2 public sample program
python3 vole.py samples/sample2_output.txt
python3 vole.py samples/sample3_errors.txt

# --- B) Kendi Yazdığımız Testlerden En Az 3 Tanesi ---
# 1. Rol A: Dolaylı LOAD/STORE (D/E) ve OUTPUT modları (0/1/2)
python3 vole.py tests/programs/test_a1_indirect_def.txt --trace

# 2. Rol B: Döngü toplamı (1..5 = 15) ve işaretli 8-bit taşma (5RST)
python3 vole.py tests/programs/test_b1_loop_twos_comp.txt

# 3. Rol C: Float8 toplama, kesme, iptal, underflow ve mode 3 çıktısı
python3 vole.py tests/programs/test_c1_float8_ops.txt

# (Opsiyonel hızlı ek: Float8 taşma veya kendi kendini değiştiren kod)
python3 vole.py tests/programs/test_c2_float_overflow.txt

# --- C) Tüm Otomatik Test Paketi (14 program + 31 unittest) ---
python3 tests/run_tests.py
```

- **Anlatım İpuçları:**
  - `sample1_add.txt --trace` çalışırken her adımın `PC`, `IR`, disassembly, `output: 12` ve `Changed memory: [80]=0C` çıktısını işaret edin.
  - `test_a1_indirect_def.txt --trace` çıktısında `D301`, `E302` ve `41 / 65 / A / -2` çıktısını vurgulayın.
  - `test_c1_float8_ops.txt` çıktısında `2.75`, `2.5` (kesme), `0` (iptal) ve `0` (underflow) değerlerini gösterin.
  - `python3 tests/run_tests.py` sonunda `Program suite: 14/14 passed, 0 failed` ve `Ran 31 tests ... OK` satırlarını gösterin.

---

### Bölüm 6: `git log` Gösterimi ve Kapanış (6:50 – 7:30) — Rol A / C
- **Terminal Komutu:**
  ```bash
  git log --date=short --pretty=format:"%h | %ad | %an | %s" -n 15
  ```
- **Konuşma İpuçları:**
  - "Burada `git log` çıktımızda her ekip üyesinin kendi modüllerine ve testlerine yaptığı düzenli commit'leri görebilirsiniz."
  - "Tüm COE101 gereksinimlerini karşılayan, 14 program ve 31 birim testinin tamamından geçen Vole simülatörümüzü dinlediğiniz için teşekkür ederiz."

---

## Çekim Öncesi Kontrol Listesi
- [ ] Ekran paylaşımı + kamera kaydı açık; iki takım üyesi (Mustafa Erkam Genç ve Fatih Yasin Cengiz) kendi bölümlerinde kamerada görünüyor.
- [ ] Terminal yazı boyutu en az 16pt ve ekran kaydı program çalıştırma sırasında **kesintisiz**.
- [ ] 3 public sample program + en az 3 kendi testimiz (`--trace` dâhil) çekimden önce denendi.
- [ ] `python3 tests/run_tests.py` çıktısı `14/14 passed` ve `Ran 31 tests ... OK` veriyor.
- [ ] `git log` çıktısı tüm takım üyelerinin gerçek commit'lerini gösteriyor.
- [ ] Toplam süre **8:00** altında (hedef: `7:15 – 7:45`).
