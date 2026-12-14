# Vole Makinesi Simülatörü — COE101 Final Proje Raporu

**Ders:** COE101 — Introduction to Computer Engineering (Güz 2026–2027), İSTÜN Bilgisayar Mühendisliği  
**Takım:** Mustafa Erkam Genç (230611020) · Fatih Yasin Cengiz (230611025)  
**GitHub:** https://github.com/merkamg/vole-simulator · **Teslim:** 16.12.2026

## 1. Simülatör Nasıl Çalışır?

`vole.py`, Brookshear *Computer Science: An Overview* Ek C'deki Vole makine dilini ve projeye özel `D`, `E`, `F` komutlarını çalıştıran bir Python 3 programıdır. Makinenin 16 adet 8-bit kaydedicisi (R0–RF), 256 baytlık tek bir belleği (00–FF), 1 baytlık `PC` ve 2 baytlık `IR` kaydedicisi vardır.

**Yükleme (`memory.py`):** Program dosyasının her satırı `ADRES: DEĞER` biçimindedir; `;` sonrası yorumdur. 4 haneli değer iki hücreye (komut), 2 haneli değer bir hücreye (veri) yazılır. Yükleyici ilk hatada durmaz: bütün dosyayı tarar, her hatalı satırı satır numarasıyla listeler ve hata varsa programı hiç çalıştırmaz (`LOAD ERRORS ... 2 error(s) found. Program not run.`). Program çökmez.

**Makine döngüsü (`cpu.py`):** Her adımda (a) `PC` ve `PC+1` adresindeki 2 bayt `IR`'ye kopyalanır, (b) `PC` 2 artırılır (`(PC + 2) & 0xFF`, FE'den sonra 00'a sarar), (c) `IR` çözülüp yürütülür. Komutlar her seferinde canlı bellekten okunduğu için `3RXY` veya `ER0S` ile değiştirilen bir komut, `PC` oraya geldiğinde yeni hâliyle çalışır (kendi kendini değiştiren kod). `C` her zaman durdurur, `0` opcode'u `INVALID INSTRUCTION`, 1000 adım `STEP LIMIT REACHED` verir. `5RST` sonucun yalnızca alt 8 bitini saklar; işaretli taşma `((a ^ r) & (b ^ r) & 0x80)` ile bulunur ve durmadan trace'e `(OVERFLOW)` olarak yazılır.

**Yeni komutlar:** `DR0S` adresi `RS`'de olan hücreyi `R`'ye yükler, `ER0S` `R`'yi o hücreye yazar. `FR0X` `R`'yi çıktıya ekler: X=0 iki hane hex, X=1 işaretli ondalık, X=2 ASCII karakter, X=3 float değeri.

**Kayan nokta (`float8.py`):** Bayt `S EEE MMMM` biçimindedir (1 işaret biti, excess-4 üs, sol tarafında nokta olan 4 bit mantis). `6RST` tamamen tam sayı ve bit işlemleriyle çalışır: alanlar maskelenerek çözülür, iki mantis küçük üsse sola kaydırılarak hizalanır, işaretli tam sayı olarak toplanır, `.bit_length()` ile 4 bite normalize edilir ve fazla bitler kesilir (yuvarlama yok; ders kitabındaki 2½ + ⅛ = 2½ örneği tutar). Üs 3'ü aşarsa `FLOAT OVERFLOW`, −4'ün altına düşerse sonuç 0 olur. Python `float` yalnızca X=3 çıktısını yazdırmak için kullanılır.

**Çıktı (`vole.py`):** Sırasıyla `OUTPUT`, `--trace` verilirse adım/PC/IR/komut/etki sütunlu `TRACE` ve `FINAL STATE` (duruş nedeni ve yeri, 16 kaydedici, değişen bellek hücreleri) yazdırılır; biçim `Vole_Expected_Output.mp4` videosuyla birebir aynıdır. Komut satırı: `python vole.py program.txt [--trace] [--start XY]`.

## 2. Kim Ne Yaptı?

| Rol | Üye | Dosyalar | Sorumluluk |
| :--- | :--- | :--- | :--- |
| A · Bellek ve yükleyici | Mustafa Erkam Genç | `memory.py`, `vole.py` | Bellek, dosya okuma ve hata mesajları, `--start`, final durum çıktısı, opcode 1, 2, 3, D, E, F |
| B · CPU çekirdeği | Mustafa Erkam Genç | `cpu.py` | Kaydediciler, döngü, disassembler, trace, opcode 4, 5, 7, 8, 9, A, B, C, geçersiz opcode, adım sınırı |
| C · Kayan nokta ve test | Fatih Yasin Cengiz | `float8.py`, `tests/` | Float8 kodlama/çözme, opcode 6, taşma, otomatik test koşucu, test raporu |

Takım iki kişi olduğu için A ve B rolleri aynı üyede toplanmıştır. Ayrıntılı tarih/saat/commit tablosu *Katkı Kaydı* belgesindedir.

## 3. Testler

`python3 tests/run_tests.py` tek komutla 14 program testini ve 31 birim testini çalıştırır; hepsi geçmektedir.

| Grup | Dosyalar | Doğrulanan |
| :--- | :--- | :--- |
| Dersin örnekleri | `samples/sample1_add`, `sample2_output`, `sample3_errors` | Videodaki çıktı, 4 çıktı modu, hatalı dosya |
| Rol A | `test_a1_indirect_def`, `test_a2_self_modify` | D/E/F, kendi kendini değiştiren kod |
| Rol B | `test_b1_loop_twos_comp`, `test_b2_bitwise_rot_wrap` | Döngü (1..5 = 15), 7F+01 taşması, OR/AND/XOR, ROTATE, PC sarması |
| Rol C | `test_c1_float8_ops`, `test_c2_float_overflow` | 1.5+1.25 = 2.75, kesme, sıfıra iptal, alt taşma, FLOAT OVERFLOW |
| Kenar durumlar | `test_err_*`, `test_start_offset` | Sonsuz döngü, opcode 0, `--start 20`, çok satırlı hata |

## 4. Çözülen Sorunlar

1. **Float hizalamasında bit kaybı:** Mantisi büyük üsse sağa kaydırmak, toplamadan önce bit kaybettiriyordu. Küçük üsse sola kaydırıp tam sonucu topladık; kesmeyi yalnızca normalize adımında tek yerde yaptık.
2. **Taşma ile elde karıştırması:** `-1 + 1` elde üretir ama taşma değildir. İşaret bitlerine bakan XOR formülüne geçtik.
3. **Değişen bellek raporu:** Bellek görüntüsü program yüklenmeden alınınca bütün program "değişmiş" görünüyordu. Görüntüyü yüklemeden sonra, ilk adımdan önce aldık.
4. **Tüm hataların bildirilmesi:** İlk hatada durmak diğer hataları gizliyordu. Hatalar listede toplanıp tek seferde raporlanıyor; hata varsa belleğe yazılmıyor.
5. **Çıktı biçimi:** Değerler doğru olduğu hâlde trace ve final durum düzeni ders videosundan farklıydı. Çıktı videodaki sütun düzenine getirildi ve 3 ders örneği test koşucuya eklendi.
