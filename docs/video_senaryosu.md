# Demo Video Senaryosu (≤ 8 Dakika)

**Proje:** Vole Makinesi Simülatörü (Brookshear Ek C)  
**Hedef Süre:** **7 dakika 30 saniye** *(8 dakikalık üst sınırın altında 30 saniyelik güvenli pay)*  
**Kayıt Formatı:** 1080p ekran kaydı + temiz mikrofon sesi (IDE ve terminal yazı tipi en az 16pt)

---

## Özet Zaman Planı

| Zaman Aralığı | Süre | Bölüm | Anlatıcı |
| :---: | :---: | :--- | :---: |
| **0:00 – 1:00** | 1 dk 00 sn | Giriş, Proje Amacı ve Takım Tanıtımı | A Kişisi |
| **1:00 – 3:00** | 2 dk 00 sn | Mimari Genel Bakış & Kod Turu | A & B Kişisi |
| **3:00 – 5:30** | 2 dk 30 sn | Canlı Terminal Demosu & Otomatik Testler | B Kişisi |
| **5:30 – 6:45** | 1 dk 15 sn | Float8 (Excess-4) & D/E/F Komutları Gösterimi | C Kişisi |
| **6:45 – 7:30** | 0 dk 45 sn | Kapanış, Zorluklar ve Özet | A / C Kişisi |

---

## Dakika Dakika Çekim ve Konuşma Planı

### Bölüm 1: Giriş (0:00 – 1:00)
- **Ekranda Gösterilecekler:**
  - `README.md` dosyası ve proje klasör ağacı (`ls -la`).
  - Desteklenen opcode tablosuna kısa bakış.
- **Terminal Komutu:**
  ```bash
  ls -la
  ```
- **Konuşma Metni İpuçları (A Kişisi):**
  - "Merhaba, biz `[Takım Üyeleri]`. Bu videoda Brookshear Ek C'de tanımlanan Vole makinesi için Python 3 ile geliştirdiğimiz simülatörü tanıtacağız."
  - "Simülatörümüz 256 baytlık ana belleği, 16 adet 8-bit kaydediciyi, Program Sayacı ve Komut Kaydedicisini modelleyerek standart `1`–`C` komutlarını ve ders yönergesindeki `D`, `E`, `F` genişletilmiş komutlarını yürütmektedir."
  - "Her ekip üyesinin görev dağılımını kısaca özetleyelim: A bellek ve CLI, B CPU çekirdeği ve komut döngüsü, C ise Excess-4 float8 aritmetiği ve test/dokümantasyondan sorumlu."

---

### Bölüm 2: Mimari & Kod Turu (1:00 – 3:00)
- **Ekranda Gösterilecekler:**
  - **1:00 – 1:40 (A Kişisi):** `memory.py` ve `vole.py` içinde ana bellek dizisi, 8-bit maskeleme ve `.vole` dosya yükleyicisi.
  - **1:40 – 3:00 (B Kişisi):** `cpu.py` içinde `step()` fonksiyonu:
    1. Fetch: 2 bayt okuma ve `PC = (PC + 2) & 0xFF` (PC wrap-around).
    2. Decode: `opcode`, `R`, `S`, `T`, `XY` alanlarının çıkarılması.
    3. Execute: `5RST` ikiye tümleyen toplama, `BRXY` koşullu dallanma, `INVALID INSTRUCTION` ve 1000 adım sınırı.
- **Konuşma Metni İpuçları:**
  - *A Kişisi:* "`memory.py` 256 baytlık RAM'i soyutlar ve tüm okuma/yazmalarda 8-bit bütünlüğünü korur. `vole.py` ise `.vole` programlarını ayrıştırıp belleğe yükler ve son durumu okunabilir biçimde raporlar."
  - *B Kişisi:* "`cpu.py` çekirdeğimizde her adımda önce 2 baytlık komut getirilir ve `PC` hemen 2 artırılıp 256'ya göre mod alınır; böylece `0xFE` adresinden `0x00`'a wrap-around doğal olarak çalışır. Ayrıca sonsuz döngülere karşı 1000 adım sınırı ve hatalı opcode'lar için `INVALID INSTRUCTION` koruması ekledik."

---

### Bölüm 3: Canlı Terminal Demosu & Testler (3:00 – 5:30)
- **Ekranda Gösterilecekler:**
  - Terminalde önce örnek programın içeriği, ardından simülatör çıktısı, sonra bir döngü veya hata senaryosu ve son olarak tüm `unittest` paketi.
- **Terminal Komutları:**
  ```bash
  # 1. İkiye tümleyen toplama ve taşma programını incele ve çalıştır
  cat programs/01_int_add_overflow.vole
  python3 vole.py programs/01_int_add_overflow.vole

  # 2. Döngü / dallanma (1+2+3+4+5 = 15 = 0x0F)
  python3 vole.py programs/04_loop_sum.vole

  # 3. Tüm birim ve entegrasyon testlerini çalıştır
  python3 -m unittest discover -s tests -v
  ```
- **Konuşma Metni İpuçları (B Kişisi):**
  - "`01_int_add_overflow.vole` programında iki sayıyı kaydedicilere yüklüyor, `5RST` ile 8-bit taşma kuralıyla toplayıp belleğe yazıyor ve `C000` ile duruyoruz. Çıktıda beklediğimiz kaydedici ve bellek değerlerini (`0x80` ve `0x04`) birebir görüyoruz."
  - "Şimdi döngü içeren bir programla `BRXY` koşullu atlamasının nasıl çalıştığını görelim." *(Çıktıda sayaç ve son sonucu işaret edin.)*
  - "Son olarak tüm birim ve entegrasyon test paketimizi çalıştırıyoruz. Gördüğünüz gibi bellek, CPU, PC wrap-around, 1000 adım sınırı ve geçersiz komut testlerinin tamamı hatasız geçti."

---

### Bölüm 4: Float8 & D/E/F Komutları Gösterimi (5:30 – 6:45)
- **Ekranda Gösterilecekler:**
  - **5:30 – 6:05:** `float8.py` içinde `S EEE MMMM` çözme/kodlama ve `Fraction` ile kesirli toplama bölümü + float8 örnek programının canlı çalıştırılması.
  - **6:05 – 6:45:** `D`, `E`, `F` genişletilmiş komutlarının `cpu.py`'deki kısa görünümü ve bu komutları test eden programın terminalde çalıştırılması.
- **Terminal Komutları:**
  ```bash
  # Excess-4 float8 toplama örneği (0x5C [1.5] + 0x5A [1.25] = 0x6B [2.75])
  python3 vole.py programs/02_float8_add.vole

  # Genişletilmiş D, E, F komutları demosu [PDF'TEN EKLENECEK]
  python3 vole.py programs/<def_programi>.vole
  ```
- **Konuşma Metni İpuçları (C Kişisi):**
  - "`6RST` komutu için geliştirdiğimiz `float8.py` modülünde 1 işaret, 3 Excess-4 üs ve 4 mantis bitini Python `Fraction` sınıfıyla kesin kesirli değerlere çevirip topluyoruz; böylece ara yuvarlama hatalarını önlüyoruz."
  - "Örneğimizde `0x5C` (`1.5`) ile `0x5A` (`1.25`) toplandığında elle hesapladığımız `0x6B` (`2.75`) sonucunu, `2.5 + 0.125 = 2.625` işleminde ise 4-bit kesme sonucu `0x6A` (`2.5`) değerini elde ediyoruz."
  - "Ders yönergesinde istenen `D`, `E` ve `F` komutlarını da işlemci çekirdeğine entegre ettik. Şimdi bu komutların canlı çıktısını ve doğrulama sonuçlarını görüyorsunuz." *(PDF'teki D/E/F tanımına göre 1-2 cümle ekleyin.)*

---

### Bölüm 5: Kapanış (6:45 – 7:30)
- **Ekranda Gösterilecekler:**
  - `docs/rapor_taslak.md` içindeki doğrulama tablosu veya son terminal test özeti (`OK`).
- **Konuşma Metni İpuçları (A veya C Kişisi):**
  - "Özetle, Brookshear Ek C Vole makinesini modüler mimari, kesin float8 aritmetiği, güvenlik kontrolleri ve kapsamlı otomatik testlerle tamamladık."
  - "En önemli teknik kazanımlarımız, Fetch aşamasında `PC` sarma mantığını donanımla birebir kurmak ve `Fraction` ile deterministik 8-bit kayan nokta aritmetiği elde etmek oldu."
  - "İzlediğiniz için teşekkür ederiz."

---

## Çekim Öncesi Kontrol Listesi
- [ ] Terminal geçmişi temizlendi (`clear`) ve yazı boyutu uzaktan okunabilir (≥ 16pt).
- [ ] Tüm testler çekim öncesinde `python3 -m unittest discover -s tests -v` ile `OK` veriyor.
- [ ] `D`, `E`, `F` demo programlarının dosya adları yukarıdaki yer tutucularla değiştirildi.
- [ ] Mikrofon ses seviyeleri 3 takım üyesi arasında dengeli.
- [ ] Toplam video süresi **8:00** sınırını aşmıyor (hedef: `7:15 – 7:45`).
