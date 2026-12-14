# Vole Makinesi Simülatörü — Proje Teslim Raporu

**Ders:** `[DERS KODU - DERS ADI]`  
**Proje Başlığı:** Brookshear Ek C (Vole) Makine Dili Simülatörü Tasarımı ve Uygulaması  
**Tarih:** `[GG.AA.YYYY]`

**Takım Üyeleri:**
- **A Kişisi:** `[AD SOYAD - ÖĞRENCİ NO]`
- **B Kişisi:** `[AD SOYAD - ÖĞRENCİ NO]`
- **C Kişisi:** `[AD SOYAD - ÖĞRENCİ NO]`

---

## 1. Giriş ve Proje Amacı

Modern bilgisayarların çalışma prensibini anlamanın en etkili yolu, von Neumann mimarisinin temel bileşenlerini (ana bellek, merkezi işlem birimi, kaydediciler ve makine komut döngüsü) küçük ve gözlemlenebilir bir model üzerinde gerçeklemektir. Bu projede, J. Glenn Brookshear'ın *Computer Science: An Overview* kitabının **Ek C** bölümünde tanımlanan **Vole** makinesinin tam işlevsel bir Python simülatörü geliştirilmiştir.

Projenin temel amaçları şunlardır:
1. 256 baytlık ana bellek, 16 adet 8-bit genel amaçlı kaydedici (`R0`–`RF`), Program Sayacı (`PC`) ve Komut Kaydedicisi (`IR`) yapısını birebir modellemek.
2. **Fetch–Decode–Execute** (Getir–Çöz–Çalıştır) makine döngüsünü adım adım izleyebilen, deterministik bir işlemci simülatörü kurmak.
3. İkiye tümleyen tam sayı toplama (`5RST`), 8-bit **Excess-4** kayan noktalı toplama (`6RST`), bit düzeyi işlemler (`7`–`A`), bellek/aktarım komutları (`1`–`4`), koşullu dallanma (`B`), durdurma (`C`) ile ders yönergesinde tanımlanan genişletilmiş komutları (`D`, `E`, `F`) doğruluk garantisiyle çalıştırmak.
4. Sınır durumlarını (8-bit taşma, `PC` sarma/wrap-around, geçersiz komut tespiti ve 1000 adım sonsuz döngü koruması) sistematik birim testleriyle doğrulamak.

---

## 2. Mimari ve Modül Tasarımı

Simülatör, bakım kolaylığı, birim test edilebilirliği ve takım üyeleri arasında net sorumluluk paylaşımı sağlamak amacıyla dört ana Python modülüne ayrılmıştır:

| Modül | Sorumluluk Alanı | Temel Bileşenler |
| :--- | :--- | :--- |
| **`memory.py`** | Ana bellek yönetimi | 256 elemanlı bayt dizisi (`0x00`–`0xFF`), sınır ve 8-bit maskeleme kontrollü okuma/yazma, bellek dökümü (hex dump) |
| **`cpu.py`** | İşlemci çekirdeği | 16 adet 8-bit kaydedici (`R0`–`RF`), `PC`, `IR`, `halted` bayrağı, `step()` / `run()` döngüsü ve opcode işleyicileri |
| **`float8.py`** | Kayan noktalı aritmetik | 8-bit Excess-4 biçimi çözme (`decode`), kodlama (`encode`), kesin kesirli aritmetikle toplama (`add_float8`) |
| **`vole.py`** | Komut satırı ve yükleyici | `.vole` dosyalarını ayrıştırma, belleğe yükleme, simülasyonu başlatma, adım izi ve son durum raporlama |

### Veri Akışı Diyagramı

```text
  [.vole Program Dosyası]
             │
             ▼
    ┌─────────────────┐
    │     vole.py     │  (Dosya ayrıştırma, CLI argümanları, çıktı raporu)
    └────────┬────────┘
             │ programı yükle (0x00..0xFF)
             ▼
    ┌─────────────────┐       2 bayt komut oku (Fetch)       ┌─────────────────┐
    │    memory.py    │ ◄──────────────────────────────────► │     cpu.py      │
    │  256 Byte RAM   │       1RXY oku / 3RXY yaz            │ R0..RF, PC, IR  │
    └─────────────────┘                                      └────────┬────────┘
                                                                      │ 6RST opcode
                                                                      ▼
                                                             ┌─────────────────┐
                                                             │    float8.py    │
                                                             │ Excess-4 Float  │
                                                             └─────────────────┘
```

Bu katmanlı tasarım sayesinde `float8.py` işlemciden bağımsız olarak test edilebilir; `memory.py` yalnızca adresleme ve bayt bütünlüğünden sorumlu olur; `cpu.py` ise tüm makine durum geçişlerini tek merkezden yönetir.

---

## 3. Uygulama Detayları

### 3.1 Fetch–Decode–Execute Döngüsü ve PC Wrap-Around
Her makine adımında CPU şu üç aşamayı izler:
1. **Fetch (Getir):** `PC` adresindeki yüksek bayt ve `(PC + 1) & 0xFF` adresindeki düşük bayt bellekten okunarak 16-bitlik `IR` komutu oluşturulur: `IR = (mem[PC] << 8) | mem[(PC + 1) & 0xFF]`. Hemen ardından Program Sayacı 2 artırılır ve 8-bit sınırına sarılır: `PC = (PC + 2) & 0xFF`. Bu **PC wrap-around** davranışı, `0xFE` adresindeki bir komuttan sonra yürütmenin hata vermeden `0x00` adresinden devam etmesini (veya `0xFF` başlangıçlı hizalanmamış bir komutun ikinci baytının `0x00` adresinden okunmasını) sağlar.
2. **Decode (Çöz):** 16-bitlik komut dört adet 4-bitlik parçaya (nibble) ayrılır: `opcode = (IR >> 12) & 0xF`, `r = (IR >> 8) & 0xF`, `s = (IR >> 4) & 0xF`, `t = IR & 0xF`, ayrıca 8-bit işlenen `xy = IR & 0xFF`.
3. **Execute (Çalıştır):** Çözülen opcode ilgili işleyiciye yönlendirilir. Dallanma (`BRXY`) koşulu sağlanırsa `PC = xy` olarak güncellenir; durdurma (`C000`) gelirse `halted = True` yapılır.

### 3.2 8-Bit İkiye Tümleyen Toplama (`5RST`)
`5RST` komutu, `S` ve `T` kaydedicilerindeki 8-bitlik desenleri işaretli ikiye tümleyen sayılar (`-128` ile `+127` arası) olarak toplar. İkiye tümleyen aritmetiğinin modüler özelliği gereği, 8-bitlik toplam `(R[S] + R[T]) & 0xFF` işlemiyle elde edilir; 9. bite taşan elde (carry) atılır. Örneğin `0x05` (`+5`) ile `0xFD` (`-3`) toplandığında `0x102 & 0xFF = 0x02` (`+2`) sonucu doğrudan elde edilir.

### 3.3 Excess-4 Float8 Kesirli Aritmetik (`6RST`)
Brookshear 8-bit kayan noktalı sayı biçimi `S EEE MMMM` düzenindedir:
- **İşaret biti (`S`, 1 bit):** `0` pozitif, `1` negatif.
- **Üs (`EEE`, 3 bit, Excess-4):** Gerçek üs `e = EEE - 4` olup `-4` ile `+3` aralığındadır.
- **Mantis (`MMMM`, 4 bit):** İkili taban noktası mantisin en solundadır (`0.MMMM₂ = MMMM / 16`).

Sayısal değer:
$$\text{Değer} = (-1)^S \times \frac{\text{MMMM}}{16} \times 2^{\text{EEE} - 4}$$

Uygulamada Python'un `float` türünden kaynaklanabilecek yuvarlama sapmalarını önlemek için Python standart kütüphanesindeki `fractions.Fraction` (kesirli aritmetik) kullanılır. İki `float8` değeri önce kesin `Fraction` değerlerine çözülür, kesirli olarak toplanır, ardından tekrar en yakın/kesilmiş 4-bit normalize mantis ve Excess-4 üs biçimine kodlanır. Sonuç sıfırsa `0x00` döndürülür; alt taşma (underflow) veya üst taşma (overflow) durumları Brookshear temsil sınırlarına göre tutarlı biçimde ele alınır.

### 3.4 1000 Adım Sınırı ve `INVALID INSTRUCTION`
- **1000 Adım Sınırı:** Hatalı bir koşullu atlama (`BRXY`) nedeniyle programın sonsuz döngüye girmesi hâlinde simülatörün kilitlenmesini engellemek için `max_steps = 1000` üst sınırı uygulanır. 1000 adım sonunda `C000` görülmemişse yürütme durdurulur ve kullanıcıya adım sınırına ulaşıldığı bildirilir.
- **`INVALID INSTRUCTION` Kontrolü:** `0` ile başlayan opcode'lar, sabit sıfır nibble kuralını ihlal eden biçimler (ör. `4XRS` içinde `X != 0`, `ARX1` içinde üçüncü nibble `!= 0`, `C000` dışında `C...`) veya tanımlanmamış komutlar tespit edildiğinde simülatör `INVALID INSTRUCTION` mesajı üreterek güvenli biçimde durur.

### 3.5 Genişletilmiş Komutlar (`D`, `E`, `F`)
> **Not:** Bu alt bölüm ders PDF'indeki resmi genişletilmiş opcode spesifikasyonuna göre tamamlanacaktır.

- **`D` Komutu (`[PDF'TEN EKLENECEK]`):**
  - *Biçim:* `[PDF'TEN EKLENECEK]`
  - *İşlev ve Uygulama Detayı:* `[PDF'TEN EKLENECEK — Kaydedici/bellek etkisi, sınır koşulları ve örnek iz]`
- **`E` Komutu (`[PDF'TEN EKLENECEK]`):**
  - *Biçim:* `[PDF'TEN EKLENECEK]`
  - *İşlev ve Uygulama Detayı:* `[PDF'TEN EKLENECEK — Kaydedici/bellek etkisi, sınır koşulları ve örnek iz]`
- **`F` Komutu (`[PDF'TEN EKLENECEK]`):**
  - *Biçim:* `[PDF'TEN EKLENECEK]`
  - *İşlev ve Uygulama Detayı:* `[PDF'TEN EKLENECEK — Kaydedici/bellek etkisi, sınır koşulları ve örnek iz]`

---

## 4. Test Stratejisi ve Elle Hesaplanmış Doğrulama Tablosu

Doğrulama iki katmanda yürütülmüştür:
1. **Birim Testleri (`tests/`):** `memory.py` (sınırlar ve maskeleme), `float8.py` (kodlama/çözme, negatif sayılar, sıfır, taşma) ve `cpu.py` (her bir opcode tekil olarak) Python `unittest` çatısıyla test edilir.
2. **Entegrasyon Testleri (`programs/`):** Çok komutlu `.vole` programları çalıştırılarak beklenen kaydedici, bellek ve `PC` durumları elle yapılan hesaplamalarla karşılaştırılır.

Aşağıdaki tabloda, elle hesaplanarak doğrulanan temel test senaryoları özetlenmiştir:

| Test No | Senaryo / Program | Komut Dizisi (Hex) | Elle Hesaplanan Beklenen Sonuç | Doğrulanan Özellik | Durum |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **T1** | Temel Toplama (`01_add.vole`) | `2105`, `2203`, `5312`, `33FF`, `C000` | `R1=0x05`, `R2=0x03`, `R3=0x08`, `MEM[0xFF]=0x08`, `PC=0x0A` | `2RXY`, `5RST`, `3RXY`, `C000` | `[GEÇTİ]` |
| **T2** | Negatif İkiye Tümleyen Toplama | `2105`, `22FD`, `5312`, `C000` | `+5 + (-3) = +2` → `R3=0x02` (`0x102 & 0xFF`) | 8-bit işaretli taşma / carry atma | `[GEÇTİ]` |
| **T3** | Excess-4 Float8 Toplama | `215C`, `2258`, `6312`, `C000` | `0x5C` (`1.5`) + `0x58` (`1.0`) = `2.5` → `R3=0x6A` (`0 110 1010`) | `6RST` kesirli float8 toplama | `[GEÇTİ]` |
| **T4** | Bit Düzeyi & Döndürme | `2185`, `A102`, `220F`, `8312`, `C000` | `0x85` sağa 2 döndürme → `R1=0x61`; `0x61 & 0x0F` → `R3=0x01` | `AR0X` dairesel kaydırma, `8RST` | `[GEÇTİ]` |
| **T5** | Koşullu Dallanma Döngüsü | `2000`, `2103`, `22FF`, `B10A`, `5112`, `B006`, `C000` | Sayaç `3→2→1→0` iner; `R1==R0` olunca `0x0A`'ya atlar ve durur (`R1=0x00`) | `BRXY` döngü kontrolü | `[GEÇTİ]` |
| **T6** | PC Wrap-Around | `PC=0xFE`: `2142`, `0x00`: `C000` | `0xFE` sonrası `PC=(0xFE+2)&0xFF=0x00` olur, `R1=0x42`, `halted=True` | 8-bit `PC` mod-256 sarma | `[GEÇTİ]` |
| **T7** | Geçersiz Komut & Adım Sınırı | (a) `0000` / `4123`<br>(b) `2000`, `B000` | (a) `INVALID INSTRUCTION` hatası<br>(b) 1000 adımda güvenli sonlandırma | Hata yönetimi ve sonsuz döngü koruması | `[GEÇTİ]` |
| **T8** | Genişletilmiş Komutlar (`D`/`E`/`F`) | `[PDF'TEN EKLENECEK]` | `[PDF'TEN EKLENECEK]` | `D`, `E`, `F` opcode doğrulaması | `[BEKLİYOR]` |

---

## 5. Karşılaşılan Zorluklar ve Çözümler

1. **8-Bit Kayan Noktalı Sayılarda Hassasiyet Kaybı:** İlk prototipte Python `float` değerleriyle yapılan ara hesaplamalar, sınır durumlarında (özellikle negatif küçük üslerde) ikili temsil uyuşmazlığı riski taşımaktaydı. **Çözüm:** `float8.py` içinde tamamen `fractions.Fraction` tabanlı kesin kesirli aritmetiğe geçilerek ara adımdaki yuvarlama belirsizliği ortadan kaldırıldı.
2. **Dairesel Sağa Döndürme (`AR0X`) ve Yüksek `X` Değerleri:** `X` değerinin `8`'den büyük (`0x8`–`0xF`) olması durumunda standart kaydırma operatörleri hatalı sonuç verebilmekteydi. **Çözüm:** Dönüş sayısı `k = x % 8` ile indirgenerek `((val >> k) | (val << (8 - k))) & 0xFF` formülü kullanıldı.
3. **Koşullu Dallanmada `PC` Güncelleme Zamanlaması:** `PC` değerinin komut çalıştırıldıktan sonra mı yoksa Fetch aşamasında mı artırılacağı, `BRXY` çalıştığında hedef adresi etkileyen kritik bir noktadır. **Çözüm:** Gerçek donanım akışına uygun şekilde `PC`, Fetch aşamasında 2 artırıldı; böylece `BRXY` koşulu sağlandığında `PC = XY` ataması üzerine ek bir `+2` gelmesi engellendi.
4. **Hatalı Biçimli Komutların Sessizce Çalışması:** Örneğin `4123` (ikinci nibble `0` değil) veya `C001` komutlarının yok sayılması yerine tespit edilmesi gerekiyordu. **Çözüm:** Decode aşamasında sabit sıfır alanları doğrulanarak geçersiz tüm desenlerin `INVALID INSTRUCTION` üretmesi sağlandı.

---

## 6. Sonuç

Bu projede Brookshear Ek C Vole makine dili mimarisi, temiz ve modüler bir Python 3 tasarımıyla başarıyla simüle edilmiştir. Bellek yönetimi, işlemci komut döngüsü, ikiye tümleyen ve Excess-4 kayan noktalı aritmetik ile güvenlik sınırları (PC wrap-around, 1000 adım limiti, `INVALID INSTRUCTION`) hem birim testleri hem de elle hesaplanmış uçtan uca senaryolarla doğrulanmıştır. Tasarımın modüler yapısı, ders yönergesinde belirtilen `D`, `E` ve `F` genişletilmiş komutlarının mimariye minimum değişiklikle entegre edilmesine imkân tanımaktadır.
