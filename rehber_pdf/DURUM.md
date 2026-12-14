# PDF Gümüş Rehberi: durum

Kitabın tek takip yeri (Rıdvan, 20 Ekim 2026). Kitaba dokunan her iş (sohbetler, aylık rehber paketi, Aralık baskı
önizlemesi) önce bu dosyayı okur, durum değişince günceller. `python bot/rehber_pdf.py denetle` bu dosyayı gerçek
durumla karşılaştırır; uyuşmazlık hatadır. Yazım kuralları: `YAZIM.md`.

- **Uzun metin:** `yok` · `yazılıyor · <dal>` · `önizlemede · <dal>` (Rıdvan'a gösterildi, onay bekliyor) · `onaylandı`
  (Rıdvan onayladı, main'de). İş başlarken main'de `yazılıyor · <dal>` yapılır; önizleme gidince `önizlemede`,
  onayla main'e alınırken `onaylandı`.
  **Ön paket istisnası** (Rıdvan, 20 Ekim 2026: "benim kontrol etmem gerek yok … sen kontrol edersin"): 2026 Ekim–Kasım
  ön paketinin 6 partisinde (#14 uzun metni ve #15'ten itibaren 24 yeni bölüm) önizleme ve 7 gün beklenmez;
  `onaylandı` = iki kontrol (yazar + bağımsız denetçi) yapıldı, bulgular düzeltildi, main'e alındı. Aralık baskı
  önizlemesinin kuralı değişmez.
- **Kontrol:** `kaynak ✓` = her rakam iki bağımsız kaynaktan doğrulandı, adresler dosyanın sonunda `<!-- KAYNAK: -->`
  yorumlarında. `denetle ✓` = `rehber_pdf.py denetle` hatasız. Dosya o dalda yoksa ikisi de `—`.
- **Instagram / baskı:** `bot/bilgi.py` takviminden; bölüm, Instagram tarihinden sonraki ilk 1 Ocak baskısına girer.
  Takvim değişirse bu sütunlar da değişir (denetim söyler).
- **2027 baskısı:** önizleme 9 Ara 2026 (Günlük Gümüş sohbeti; Rıdvan 9 Ara 08:15 "uygun");
  bulut görevleri "Kitap 2027 baskısı: yayına al" (14 Ara 2026 14:47), "…: son kontrol" (31 Ara 12:17), "…: site
  kontrolü" (1 Oca 00:47). Kaynak origin/main (10e62e9).
  Rıdvan cevap vermezse 1 Ocak'ta kendiliğinden yayımlanır (27 Kas 2026 13:16 "1 ocak kitap otomatik çıksın"); yalnız
  açıkça "dur"/"iptal" derse çıkmaz (son an 31 Ara 12:00). Ortak defter: `gumus-kayit/rehber-paket.md` → "## 2027 baskısı".

## Baskılar

| Baskı | Tarih | Dosya | Bölümler |
|---|---|---|---|
| 2027 | 1 Ocak 2027 | yayin/gumus-rehberi-2027.pdf | #1–#13 |

2027 dosyası: dil düzeltmesi 14 Ara 2026, 12 kesin hata (37 yer; kaynak 8699d36, dal kitap-dil-duzelt) ile yeniden
üretildi: 76 sayfa, 13 bölüm, 2.587.573 bayt, sha256 16cabb6185412f25e6077955efd44bbd5570f0cffb78b3bd73e8d2aab4ae78d8.

## Bölümler

| No | Başlık | Instagram | Uzun metin | Kontrol | Baskı |
|---|---|---|---|---|---|
| 1 | Ons nedir? | 13 Ekim 2026 | onaylandı | kaynak ✓ · denetle ✓ | 2027 |
| 2 | Gram gümüş nasıl hesaplanır? | 13 Ekim 2026 | onaylandı | kaynak ✓ · denetle ✓ | 2027 |
| 3 | Külçede 999 ne demek? | 14 Ekim 2026 | onaylandı | kaynak ✓ · denetle ✓ | 2027 |
| 4 | Altın/gümüş paritesi ne anlatır? | 15 Ekim 2026 | onaylandı | kaynak ✓ · denetle ✓ | 2027 |
| 5 | Gümüş fiyatını ne hareket ettirir? | 16 Ekim 2026 | onaylandı | kaynak ✓ · denetle ✓ | 2027 |
| 6 | Kuyumcudaki fiyat neden farklı? | 19 Ekim 2026 | onaylandı | kaynak ✓ · denetle ✓ | 2027 |
| 7 | Gümüş nerede kullanılır? | 28 Ekim 2026 | onaylandı | kaynak ✓ · denetle ✓ | 2027 |
| 8 | Gümüş nereden gelir? | 4 Kasım 2026 | onaylandı | kaynak ✓ · denetle ✓ | 2027 |
| 9 | Gümüş fiyatı nerede belirlenir? | 2 Aralık 2026 | onaylandı | kaynak ✓ · denetle ✓ | 2027 |
| 10 | Gümüş neden kararır? | 9 Aralık 2026 | onaylandı | kaynak ✓ · denetle ✓ | 2027 |
| 11 | Külçe gümüş hangi boylarda olur? | 16 Aralık 2026 | onaylandı | kaynak ✓ · denetle ✓ | 2027 |
| 12 | Aynı değerde altın ve gümüş | 23 Aralık 2026 | onaylandı | kaynak ✓ · denetle ✓ | 2027 |
| 13 | Akçeden kuruşa: gümüş para | 30 Aralık 2026 | onaylandı | kaynak ✓ · denetle ✓ | 2027 |
| 14 | Gerçek gümüş nasıl anlaşılır? | 6 Ocak 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 15 | Gümüşün simgesi neden Ag? | 13 Ocak 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 16 | Gümüş neden değerli metal sayılır? | 20 Ocak 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 17 | Gümüş neden en parlak metaldir? | 27 Ocak 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 18 | Gümüş hangi birimlerle tartılır? | 3 Şubat 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 19 | Cevherden külçeye: gümüş nasıl üretilir? | 10 Şubat 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 20 | Gümüş nasıl saflaştırılır? | 17 Şubat 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 21 | Külçe sikke nedir? | 24 Şubat 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 22 | Koleksiyon değeri ile metal değeri farkı nedir? | 3 Mart 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 23 | Gümüş tıpta neden kullanılır? | 10 Mart 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 24 | Fotoğraf filmi gümüşle nasıl çalışır? | 17 Mart 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 25 | Güneş paneli ve elektrikli araç neden gümüş ister? | 24 Mart 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 26 | Gümüşhane adını nereden alır? | 31 Mart 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 27 | Türkiye'de gümüş nereden çıkar? | 7 Nisan 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 28 | Tarihin ünlü gümüş madenleri hangileri? | 14 Nisan 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 29 | Para neden artık gümüş değil? | 21 Nisan 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 30 | Merkez bankaları neden gümüş tutmaz? | 28 Nisan 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 31 | Ons fiyatı neden dolarla verilir? | 5 Mayıs 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 32 | Spot fiyat ve vadeli fiyat ne demek? | 12 Mayıs 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 33 | Fiziki ve fiziki olmayan gümüş farkı nedir? | 19 Mayıs 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 34 | Dünyadaki gümüş nerede duruyor? | 26 Mayıs 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 35 | Gümüş verileri nereden gelir? | 2 Haziran 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 36 | 1980'de gümüş piyasasında ne oldu? | 9 Haziran 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 37 | Gümüş haberlerini okurken nelere dikkat etmeli? | 16 Haziran 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |
| 38 | Gümüş sözlüğü: hangi terim ne demek? | 23 Haziran 2027 | onaylandı | kaynak ✓ · denetle ✓ | 2028 |

## Ekler

Ek dosyaları `ek-<harf>.html`; her baskıya girer. Ek eklenince bu satırın yerine `| A | <başlık> | … | … | 2027 |`.

| Ek | Başlık | Uzun metin | Kontrol | Baskı |
|---|---|---|---|---|
| — | henüz ek yok | — | — | — |

## 2028 baskısı öncesi kontrol listesi

28 Ekim 2026 yasal düzeltmelerinden (yasal inceleme 12–15) kalan, Aralık 2027 ön denetiminde yeniden bakılacaklar:

- B14, B20: Tebliğ 2023/1'in yürürlükteki hâli (en son 2026/1 ile değişti, RG 29.07.2026; md. 4, 8, 13, 16 aynı).
- B22: 2863 md. 23 (31.07.2026'da 7590 sayılı Kanun md. 23'e dokunmadı); mevzuat.gov.tr'den bir kez bakılmalı.
- B23: Sağlık Beyanı Denetimi Hakkında Yönetmelik (RG 13.06.2023/32220) ve 32169 sayılı gıda yönetmeliği yürürlükte mi.
- B32: VİOP vade sonu fiyatı kuralı. B33: BYF/sertifika ürünleri, mevduat sigortası tutarı ve kapsamı.
- B34: Ekim 2026 COMEX ve SHFE stok rakamları yalnız veri sitelerine dayanıyor; birincil kaynakla yenilenmeli ya da güncellenmeli.
- B35: Maden Yönetmeliği değişiklikleri. B37: nominal rekor ve TÜFE-U hesabı (bot/ayrintili.py ile birlikte).
