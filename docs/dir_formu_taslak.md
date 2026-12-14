# Bireysel Sorumluluk Beyanı (DIR — Declaration of Individual Responsibility) Taslağı ve Sözlü Rehberi

**Ders:** `[DERS KODU - DERS ADI]`  
**Proje:** Vole Makinesi Simülatörü (Brookshear Ek C)  
**Teslim Tarihi:** `[GG.AA.YYYY]`

> **Amaç:** Bu belge, her takım üyesinin projedeki özgün katkısını açıkça beyan etmesi için DIR formu şablonunu ve dersin sözlü yoklamasında (oral defense) sorulabilecek teknik sorulara yönelik hazırlık kılavuzunu içerir.

---

## 1. Bireysel Beyan Formları

### Öğrenci A — Bellek, CLI ve Program Yükleyici
- **Ad Soyad:** `[AD SOYAD]`
- **Öğrenci No:** `[ÖĞRENCİ NO]`
- **E-posta:** `[E-POSTA]`
- **Birincil Sorumlu Olduğu Dosyalar:** `memory.py`, `vole.py`, `programs/*.vole`, `README.md`
- **Bireysel Katkı Beyanı:**
  > Bu projede 256 baytlık ana bellek yapısını (`memory.py`), komut satırı arayüzü ile `.vole` program dosyası ayrıştırıcısını (`vole.py`) ve örnek Vole makine dili programlarını (`programs/`) tasarladım ve uyguladım. Bellek sınır kontrolleri, 8-bit değer doğrulaması ve program çalıştırma çıktısının biçimlendirilmesi doğrudan kendi çalışmamdır.
- **İmza / Onay:** `[İMZA]` — **Tarih:** `[GG.AA.YYYY]`

#### A Kişisinin Kendi Modülünde Anlatması Gereken Kilit Teknik Noktalar
1. 256 baytlık bellek dizisinin başlangıçta `0x00` ile nasıl ilklendirildiği ve `read(addr)` / `write(addr, value)` metotlarında `0x00`–`0xFF` kontrolünün nasıl yapıldığı.
2. `.vole` dosyasındaki satırların, yorumların (`#` veya `;`), boş satırların ve hex komutların nasıl ayrıştırılıp ardışık bellek hücrelerine yerleştirildiği.
3. `vole.py` içinde bellek, CPU ve hata çıktılarının (`INVALID INSTRUCTION`, 1000 adım sınırı) kullanıcıya nasıl aktarıldığı.

---

### Öğrenci B — CPU Çekirdeği ve Komut Yürütme
- **Ad Soyad:** `[AD SOYAD]`
- **Öğrenci No:** `[ÖĞRENCİ NO]`
- **E-posta:** `[E-POSTA]`
- **Birincil Sorumlu Olduğu Dosyalar:** `cpu.py`, `tests/test_cpu.py`, `tests/test_programs.py`
- **Bireysel Katkı Beyanı:**
  > Bu projede Vole işlemci çekirdeğini (`cpu.py`), 16 adet 8-bit kaydedici (`R0`–`RF`), `PC`/`IR` yapısını, Fetch–Decode–Execute döngüsünü, standart `1`–`C` komutlarını ve genişletilmiş `D`, `E`, `F` komutlarını uyguladım. Ayrıca PC wrap-around, 1000 adım sınırı, `INVALID INSTRUCTION` tespiti ve ilgili otomatik birim testlerinin yazımından sorumluydum.
- **İmza / Onay:** `[İMZA]` — **Tarih:** `[GG.AA.YYYY]`

#### B Kişisinin Kendi Modülünde Anlatması Gereken Kilit Teknik Noktalar
1. Fetch aşamasında 2 baytın big-endian sırayla okunması (`(high << 8) | low`) ve `PC`'nin `(PC + 2) & 0xFF` ile güncellenmesi.
2. `opcode`, `R`, `S`, `T`, `XY` alanlarının bit kaydırma (`>>`) ve maskeleme (`& 0xF`, `& 0xFF`) ile ayrıştırılması.
3. `5RST` (ikiye tümleyen mod-256 toplama), `AR0X` (dairesel sağa döndürme), `BRXY` (`R == R0` ise `PC = XY`) ve `D`/`E`/`F` komutlarının işlem mantığı.
4. Geçersiz opcode veya geçersiz sabit sıfır alanlarında `INVALID INSTRUCTION` üretilmesi ve 1000 adım döngü sınırı.

---

### Öğrenci C — 8-Bit Float (Excess-4) Aritmetiği ve Doğrulama/Dokümantasyon
- **Ad Soyad:** `[AD SOYAD]`
- **Öğrenci No:** `[ÖĞRENCİ NO]`
- **E-posta:** `[E-POSTA]`
- **Birincil Sorumlu Olduğu Dosyalar:** `float8.py`, `tests/test_float8.py`, `docs/*.md`
- **Bireysel Katkı Beyanı:**
  > Bu projede Brookshear 8-bit Excess-4 kayan noktalı sayı temsilinin çözülmesi, kesirli aritmetikle toplanması ve yeniden kodlanması (`float8.py`) ile ilgili birim testlerini geliştirdim. Ayrıca elle hesaplanmış doğrulama senaryolarının hazırlanması, proje teslim raporu, katkı kaydı ve sunum dokümantasyonundan sorumluydum.
- **İmza / Onay:** `[İMZA]` — **Tarih:** `[GG.AA.YYYY]`

#### C Kişisinin Kendi Modülünde Anlatması Gereken Kilit Teknik Noktalar
1. `S EEE MMMM` bit düzeninde işaret, Excess-4 üs (`EEE - 4`, `-4..+3`) ve gizli olmayan 4-bit mantis (`0.MMMM₂ = MMMM / 16`) anlamı.
2. `fractions.Fraction` kullanılarak ara hesaplamalarda sıfır yuvarlama hatasıyla toplama yapılması.
3. Toplamın yeniden normalize edilmesi (mantisin en anlamlı bitinin `1` olacak şekilde üssün kaydırılması), `0` sonucu (`0x00`), alt taşma ve üst taşma kararları.
4. Elle çözülmüş bir `6RST` örneğinin (ör. `0x5C + 0x58 = 0x6A`) ikili tabanda kanıtı.

---

## 2. Sözlü Yoklama Olası Soruları ve Kısa Cevapları

### Ortak Mimari Soruları (Tüm Üyeler Bilmeli)
- **S1: Neden bellek 256 bayt ve komutlar 2 bayt uzunluğundadır?**  
  *Cevap:* Vole mimarisinde adresler 8-bit (`XY` = 2 hex karakter) olduğundan en fazla $2^8 = 256$ adreslenebilir bellek hücresi bulunur. Her komut 4 hex karakter (16 bit = 2 bayt) uzunluğundadır; bu yüzden ardışık komutlar bellekte 2'şer bayt aralıkla yerleşir.
- **S2: Program Sayacı (`PC`) neden Execute değil de Fetch aşamasında 2 artırılır?**  
  *Cevap:* Gerçek işlemcilerde komut okunduktan hemen sonra `PC` bir sonraki komutu gösterir. Böylece `BRXY` dallanma komutu Execute aşamasında `PC = XY` yaptığında, sonradan gelen bir `+2` artışı hedef adresi bozmaz.
- **S3: 1000 adım sınırı neden vardır ve ne zaman devreye girer?**  
  *Cevap:* Örneğin `2000` ardından `B000` gibi sonsuz döngüye giren programlarda simülatörün kilitlenmesini önlemek için vardır. 1000 yürütülen komuta rağmen `C000` (HALT) gelmezse simülatör çalışmayı durdurup uyarı verir.

### A Kişisine Özel Olası Sorular
- **S4: Bellek dışına (örneğin `0x100` veya `-1`) erişilmek istenirse `memory.py` nasıl davranır?**  
  *Cevap:* Adres ve değer kontrolleri yapılır; geçersiz adres veya 8-bit dışı değerlerde hata fırlatılır (veya PC sarma durumunda adres `addr & 0xFF` ile mod 256 alınarak belleğe güvenli erişilir).
- **S5: `.vole` dosyasında geçersiz hex karakter veya tek bayt eksik komut varsa ne olur?**  
  *Cevap:* Yükleyici (`vole.py`) ayrıştırma aşamasında biçim ve hex doğrulaması yapar; hatalı satırı ve nedenini açıkça raporlayarak simülasyonu başlatmaz.

### B Kişisine Özel Olası Sorular
- **S6: `5RST` komutunda negatif iki sayıyı toplarken neden özel bir işaret kontrolü yazmadan `(s + t) & 0xFF` yeterli oluyor?**  
  *Cevap:* İkiye tümleyen gösterimde toplama işlemi mod $2^8$ üzerinde işaretli ve işaretsiz sayılar için aynı ikili toplama kuralını izler; 8. bitten taşan elde atıldığında sonuç doğrudan 8-bit ikiye tümleyen toplam olur.
- **S7: `AR0X` komutunda `X = 0xA` (10) gelirse ne olur?**  
  *Cevap:* 8-bitlik bir kaydediciyi 8 kez döndürmek başlangıç durumunu verir. Bu nedenle etkin dönüş sayısı `10 % 8 = 2` olarak hesaplanır ve bitler sağa doğru dairesel olarak 2 kez döndürülür.
- **S8: `PC = 0xFE` iken sıradan bir komut (`C000` veya `BRXY` olmayan) çalıştırılırsa sıradaki komut hangi adresten okunur?**  
  *Cevap:* `0xFE` ve `0xFF` baytları okunduktan sonra `PC = (0xFE + 2) & 0xFF = 0x00` olur; yürütme bellek başına sarar (wrap-around).
- **S9: `4123` veya `C001` neden `INVALID INSTRUCTION` verir?**  
  *Cevap:* Brookshear Ek C tanımına göre MOVE komutu `40RS` (2. nibble kesinlikle `0`) ve HALT komutu `C000` (son üç nibble kesinlikle `0`) biçiminde olmalıdır; aksi desenler geçersiz kabul edilir.

### C Kişisine Özel Olası Sorular
- **S10: `0x5C` baytının Excess-4 kayan noktalı değeri nedir?**  
  *Cevap:* `0x5C = 0101 1100₂`. İşaret `0` (+), üs `101₂ = 5` → `5 - 4 = +1`, mantis `1100₂` → `0.1100₂ = 12/16 = 0.75`. Değer: $+0.75 \times 2^1 = +1.5$.
- **S11: Neden Python'un yerleşik `float` tipi yerine `fractions.Fraction` kullandınız?**  
  *Cevap:* `Fraction` rasyonel sayıları pay/payda olarak tam (kayıpsız) saklar. Böylece iki 8-bit kayan noktalı sayının gerçek toplamı kesin olarak bulunur ve yalnızca son 4-bit mantis kodlama adımında kontrollü biçimde 8-bit biçimine dönüştürülür.
- **S12: Brookshear 8-bit float biçimi ile IEEE 754 arasındaki en belirgin fark nedir?**  
  *Cevap:* IEEE 754'te normalize sayılarda gizli (implicit) bir `1.` biti vardır (`1.MMMM`). Brookshear 8-bit biçiminde ise gizli bit yoktur; taban noktası doğrudan 4-bit mantisin solundadır (`0.MMMM`) ve üs 3-bit Excess-4 (bias = 4) olarak tutulur.

---

## 3. Akademik Dürüstlük Beyanı

Biz aşağıda adı geçen takım üyeleri, teslim edilen tüm kaynak kodun, testlerin ve raporların yalnızca kendi takımımız tarafından üretildiğini; kullanılan tüm kaynakların (Brookshear ders kitabı ve ders yönergesi) açıkça belirtildiğini ve her üyenin yukarıda beyan ettiği bölümleri sözlü değerlendirmede açıklayabileceğini taahhüt ederiz.

| Üye | Ad Soyad | Öğrenci No | İmza | Tarih |
| :---: | :--- | :--- | :---: | :---: |
| **A** | `[AD SOYAD]` | `[ÖĞRENCİ NO]` | `[İMZA]` | `[GG.AA.YYYY]` |
| **B** | `[AD SOYAD]` | `[ÖĞRENCİ NO]` | `[İMZA]` | `[GG.AA.YYYY]` |
| **C** | `[AD SOYAD]` | `[ÖĞRENCİ NO]` | `[İMZA]` | `[GG.AA.YYYY]` |
