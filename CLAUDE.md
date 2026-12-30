# Claude için kurallar (gumus-bot)

- **Ekip düzeni yok** (Rıdvan, 23 Kasım 2026 18:12: "Gümüşü ekip mimarisine almıyoruz."; 18:35 "ekle"): proje-ekip-duzeni becerisi (ekip düzeni, dal ve kapı) bu projede uygulanmaz.
  Yönetici–yazılımcı–testçi–kıdemli düzeni kurulmaz; yazilimci, testci, kidemli-yazilimci ajanları çağrılmaz. Bu depoya
  `.claude/agents`, `.claude/kapi.*`, `.githooks` ya da ekip ayarı eklenmez. İşler aşağıdaki "Hafif
  müdür" kuralıyla ajanlara dağıtılır; rehber yazarı ve denetçi alt görevleri eskisi gibi sürer. "Yönetici olağan
  kararları kendisi alır" yetkisi burada yoktur: içerik, takvim, ses ve metin değişikliği bu dosyadaki önizleme ve onay
  kurallarına bağlıdır. Başka projede alınan karar buraya kendiliğinden uygulanmaz.
- **Hafif müdür (kalıcı)** (Rıdvan, 25 Kasım 2026 23:28: "sen müdürsün ve temsilci ol. işleri dağıt. model ve çaba seç.
  işleri sen yapma dağıt."; kurallar sohbetinde 26 Kasım 2026 15:22 "uygun"; proje-calisma-duzeni 2. bölüm): Rıdvan'ın muhatabı Gümüş ana sohbetidir; işleri
  ajanlara dağıtır; kendisi yalnız iş bölme, denetim, önizleme, main'e alma ve rapor yapar. Ajanların model ve çabasını
  ana sohbet seçer (varsayılan Opus · Yüksek; çok zor ya da çok önemli işte Ekstra yüksek; gerekirse Fable modelli genel ajan, kidemli-yazilimci tanımı değil); Rıdvan'a model ya da
  çaba önerilmez. Main'e yalnız ana sohbet alır, işi yapandan ayrı ikinci denetimden sonra. İçerik değişikliği önizleme
  ve Rıdvan'ın onayı olmadan yapılmaz; bir paylaşım çalışırken ve hedef saatten önceki 45 dakikada main'e alma yok (Öncelik kuralı); çalışan düzen (iş akışları, dış
  tetik, yedek GitHub zamanlayıcıları, nöbetçiler) bozulmaz. İstisna: 2027 kitap baskısını 28 Ara 12:17 "Kitap 2027
  baskısı: yayına al" bulut görevi (ya da 31 Ara 12:17 "son kontrol"), üretenden ayrı ikinci denetimden sonra main'e alır
  (Rıdvan 27 Kas 2026 08:1x "kotaya bak. sonra bulut görevi alsın"; 13:16 "1 ocak kitap otomatik çıksın"). Rıdvan kitap
  için "dur"/"iptal" ya da düzeltme derse, hangi sohbette olursa olsun, sözü saatiyle gumus-kayit/rehber-paket.md →
  "## 2027 baskısı" durum satırına yazılır (son an 31 Ara 12:00).
- **Galeri (Rıdvan, 17 Ekim 2026: "Bana gönderdiğin her görsel ve videoyu aynı anda proje galerisine ekle."):**
  Rıdvan'a gönderilen her görsel ve video (önizleme, önce/sonra, deneme çıktısı dahil) aynı turda proje galerisine
  de eklenir: https://claude.ai/artifact/CFKCZroCrWfYDG8b1BgDzm (proje-galerisi becerisi; veri `ogeler`
  koleksiyonunda). Oturumun dosyaları başka sohbetten erişilemez; eklenmeyen dosya kaybolur.
- **Web araştırması (Rıdvan, 20 Ekim 2026: "Bunu kural olarak kabul et. Bütün sohbetler böyle başlasın … bütün
  projeler"):** WebFetch yalnızca WebSearch sonuçlarında çıkan adreslerle; hafızadan ya da adresi elle değiştirerek URL
  üretilmez (her yeni site onay sorusu açıp işi yavaşlatıyor). Mümkünse arama sonuçlarının kendisinden doğrula; kaynak
  yeterince toplanınca yazmaya geç. Ajanlara (yazar, denetçi ve öbürleri) verilen her tarife bu kural yazılır.
  Aylık tazelik kontrolünde de geçer (Rıdvan, 25 Aralık 2026: "Uygun"): dosyalardaki KAYNAK adresleri doğrudan
  açılmaz; yalnız WebSearch sonuçlarında çıkan sayfalar açılır, görev istemi başka dese de.
- **Günlük sınır: günde en fazla 4** (14 Ekim 2026 21:23'ten beri; önce 3). **19 Ekim 2026'dan beri takipçinin gördüğü
  her şey sayılır: akış gönderisi, Reels ve hikâye ayrı ayrı** (Rıdvan: "takipçiler bizden gelecek, bizle ilgili
  görecekleri post, bildirim, reels, hikâye sayısından bahsediyorum"). Gün aşılacaksa önce hikâye kopyası düşer
  (akşam özeti hikâyesiz gider); hikâyesiz de aşacaksa yalnızca Rıdvan sohbette açıkça onay verirse gider.
  Paylaşım sayısını konuşurken ve yeni paylaşım/hikâye önerirken hep bu ölçüyle say.
  Ayrıntı: README → "Günlük sınır", kod `bot/sinir.py`.
  - Onay işaretini (`Run workflow → onay: true`) ya da `bot/sinir.py` → `GUN_SINIRI` istisnasını Rıdvan
    sohbette açıkça "onayla" / "gitsin" demeden **kullanma**. Bir paylaşımın onayı yalnızca o paylaşım içindir.
  - Paylaşım yapan bir çalıştırmayı elle başlatmadan önce bugünkü sayıyı söyle; o paylaşım akşamki zamanlı
    paylaşımları 5.'ye itecekse bunu da söyle.
  - İstisna (#56; Rıdvan 30 Kasım 2026 14:32 "3- b"; 15:58 "a yı uygulamak istiyorum ama … aylık özet gününde aylık
    özetin hikayesi de gitsin bence"; önizleme 16:43 "uygun"): rehber günü (çarşamba) ve aylık özet günü (ayın rehbersiz ilk iş günü) iki fiyat
    hikâyesi (sabah hikâyesi ve akşam özeti hikâyesi) gün sınırına sayılmaz (`bot/sinir.py` → `FIYAT_HIKAYESI_MUAF`); o
    günler takipçi 6 içerik görür ve gece hikâyede eski "güncel fiyat" kalmaz. Başka hiçbir içerik bu muafiyeti
    kullanamaz. Hafta içi sabah Reels'i hikâyeye de kopyalanır (#56; Rıdvan 30 Kasım 2026 14:32 "1- ön izleme uygun");
    dünkü akşam hikâyesini silmek bizim Instagram girişimizle (Instagram Login) mümkün değil, silme yapılmayacak
    (Rıdvan 14:32 "2- 2 a").
  - İstisna (kitap tanıtımı; Rıdvan 9 Aralık 2026 14:33: "sayılar artabilir sorun yok. reels, hikaye ve post olarak çıkacak
    hepsi"): 12, 19, 26 ve 28 Aralık 2026'nın kitap Reels'i, hikâyesi ve gönderisi gün sınırına sayılmaz ve olağan
    paylaşımlardan hiçbiri (hikâyeler dahil) bunlar yüzünden düşmez (`bot/sinir.py` → `KITAP_TANITIM_MUAF`, yalnız
    `bot/kitap_tanitim.py` → `GUNLER` ve `YAYINDA_GUNLER`). Başka hiçbir içerik bu muafiyeti kullanamaz. Aynı muafiyet "yayında" tanıtımı
    için de (Rıdvan 14 Aralık 2026 16:26: "01 ocak için ücretsiz kitap yayında tanıtımı istiyorum. sonraki haftalarda 1 er
    kere. 3 hafta yeterli."; sınıra sayılmamasını onayladı): 1, 9, 16 ve 23 Ocak 2027'nin kitap Reels'i, hikâyesi ve
    gönderisi (`bot/kitap_tanitim.py` → `YAYINDA_GUNLER`).
- **Ortak çalışma: bu depoda aynı anda birden çok sohbet çalışır** (Rıdvan, 17 Ekim 2026 "Ekle"; o gün bir sohbet
  pazar Reels'ini sesli yaparken diğeri eski kopya üstünde aynı şablona önizleme hazırladı):
  1. İşe başlarken, Rıdvan'a önizleme göstermeden önce ve main'e almadan önce `git fetch origin main` ile son hâli çek;
     son baktığından beri gelen commit'leri (`git log`) oku. Başka bir sohbet aynı dosyalara ya da aynı paylaşım türüne
     dokunmuşsa devam etmeden Rıdvan'a söyle.
  2. Rıdvan'a gösterilen her önizleme o anki main'in (ya da onun üstüne kurulmuş dalın) üstüne kurulur; eski bir
     kopyadan önizleme gösterme.
  3. `CALISMA.md`: işe başlamadan önce oku. İşe başlarken konuyu, dokunacağın dosyaları ve dalı bir satır olarak ekle
     (commit + push); iş bitince ya da bırakılınca satırı sil. Aynı dosyalarda ya da aynı paylaşım türünde başka bir iş
     yazılıysa Rıdvan'a sor. Satır 24 saatten eskiyse Rıdvan'a "hâlâ sürüyor mu" diye sor, kendiliğinden silme.
- **Main'e almadan önce yalnız ilgili sınamalar** (Rıdvan, 12 Aralık 2026 20:10–20:19: "Bizim yaptığımız değişiklikte
  sesli bir yer yok ki. Sesle test etmeye ne gerek var?"; "Test kuralını da önerdiğin gibi değiştir. Boşuna vakit
  kaybetmeyelim."): bütün dizi değil, değişikliğin dokunduğu işin sınamaları koşar; `python bot/test_telif.py` her zaman.
  - Yalnız site (sitenin şablonları: taban, sayfa, tanitim, pdf-kart, rehber, hesap, gecmis, pazar, ozet, bulunamadi;
    `bot/sayfa.py`, `dar_sayfalar.py`, `pazar_sayfa.py`, `ozet_sayfa.py`): `test_sayfa`, `test_dar_sayfalar`,
    `test_pazar_sayfa`, `test_ozet_sayfa`.
  - Paylaşım görseli ya da şablonu (fiyat, özet, pazar yorumu, goril, kart, balon): o işin sınaması + `test_kucukme`.
  - Ses ve okunan metin (`bot/ses.py`, okuma metinleri): `test_ses`, `test_para_okunus`, `test_pazar`. `test_ses` ücretli
    Gemini'yi çağırır; yalnız ses ya da okuma değişince koşar.
  - Ortak çekirdek (`bot/main.py`, `bot/sinir.py`, `bot/program.py`, `.github/workflows/`) ya da hangi sınamaya bağlı
    olduğu belirsiz değişiklik: bütün dizi (`bot/test_*.py`). Kuşkuda bütün dizi.
  - Koşu sessiz (çıktı dosyaya, ekrana yalnız geçti/kaldı) ve tek sıra; Rıdvan beklerken 5 dakikadan uzun koşu başlamaz,
    önce süresi söylenir.
- **Telif notu** (Rıdvan, 5 Kasım 2026: "Herkesin görebileceği ve kaçıramayacağı her yere ekle."): depo
  "Tüm hakları saklıdır" (LICENSE, README'nin başı). Her kod ve şablon dosyasının ilk satırında telif yorumu var
  (`bot/telif.py`); yeni dosya ekleyince `python bot/telif.py ekle`, main'e almadan önce `python bot/test_telif.py`.
  Satır yalnız yorumdur, çıktıyı değiştirmez (Jinja'da `{#- … -#}`, kitap parçalarında `<!-- -->`); kaldırma.
  İstisnalar LICENSE'ta: yazı tipleri (OFL), müzik (Pixabay), yayımlanan PDF kitap (CC BY-NC-ND 4.0).
  Görünür yerler (Rıdvan, 5 Kasım 2026 önizleme "Üçü de uygun"): bütün görsel ve kapaklarda hesap adının solunda
  küçük © (hesap adının soluna asılı, yerleşimi kaydırmaz); sitenin her sayfasının altında "© <yıl> Günlük Gümüş ·
  Tüm hakları saklıdır." (yıl `telif.yil_metni`); Instagram'a giden her açıklamada etiketlerin üstünde
  `main.ACIKLAMA_TELIF` (paylaşım katmanında `aciklama_telif`; sığmazsa satırsız gider, paylaşım durmaz). Kaldırma.
  İzleme ve ihlal (Rıdvan, 5 Kasım 2026: "1 ve gerekli olursa 4 hazır olsun"): "Depo ve içerik izleme (telif)"
  zamanlanmış görevi her pazartesi fork/ziyaret/dış kaynağa, ayın ilk pazartesisi kopyalara bakar (kayıt özel
  gumus-kayit/izleme/depo-izleme.md). Hazır bildirim metinleri Projedeki claude/telif-ihlal-kiti.md'de. Telif
  bildirimi Rıdvan adına yeminli beyandır: Rıdvan sohbette onaylamadan gönderme.
- **Geçmiş paylaşımlar ve önizleme** (#51; Rıdvan, 23 Kasım 2026 19:55–19:56 "tamam"; o gün Ekim aylığı yerelde
  yeniden çizilince "Son 1 yıl" satırı eksik çıktı):
  1. **Paylaşılanı sakla, yeniden üretme.** Geçmiş bir paylaşım gerekiyorsa kayıttan alınır (gumus-kayit/ozet, iş
     akışı eserleri, günlük). Kayıtta yoksa yeniden çizmeden önce Rıdvan'a söylenir. Yalnız sitede gösterilenler
     saklanır (yer sorunu yok).
  2. **Yerel önizlemede eksikleri söyle.** Önizleme yerelde üretilebilir; GitHub deneme çalıştırması zorunlu değil.
     Yerelde anahtar olmadığı için canlı veriye bağlı parçalar (Son 1 yıl, pazar orta vadesi, seslendirme, neden kartı
     vb.) eksik çıkabilir: mesajda "bu önizlemede eksik, gerçek paylaşımda olacak" diye açıkça yazılır.
  3. **Yeniden üretileni karşılaştır.** Geçmiş bir paylaşım yeniden üretilirse Rıdvan'a göndermeden önce
     `python bot/karsilastir.py <çalıştırma_no> <yerel meta.json>` çalışır (o günün `uret` günlüğündeki açıklamayla
     etiketli veri satırlarını karşılaştırır); "Uyumsuz" çıkarsa gönderilmez, önce düzeltilir.
- Bakım güncellemeleri (eylem ve kütüphane sürümleri) ayrı dalda yapılır. Deneme başarılıysa ve paylaşım çıktısı
  değişmiyorsa main'e alınır, sonra bildirilir. Paylaşım içeriğini ya da takvimi değiştiren her şey önce önizleme ve
  onay ister. (Rıdvan'ın 15 Ekim 2026 tarihli açık isteği; metni kendisi verdi.)
- Rıdvan genelde yalnızca telefondan, Claude üzerinden çalışır: GitHub ayarı, GitHub onay ekranı ya da başka
  bir arayüz gerektiren çözüm önerme.
- Taahhüt: hafta içi her gün 2 kez gram fiyatı (~10:00 Reels, ~20:00 özet); bu ikisi kaldırılmaz, başka içerikle
  değiştirilmez.
- **Öncelik kuralı: söz verilen paylaşımlar önce gelir** (Rıdvan, 9 Kasım 2026: "akşam özeti ve günlük söz verdiğimiz
  paylaşımlar öncelik sahibi. testler ve gelişmeler. bunları tehlikeye atacak ise beklemeleri kuraldır.!"; "bu projeye
  kural olarak işle lütfen bu önceliği."). Testler, deneme/önizleme çalıştırmaları, main'e alma ve her geliştirme, takvimdeki
  bir paylaşımı (hafta içi ~10:00 ve ~20:00 fiyat, çarşamba rehber, cumartesi özet, pazar yorumu) tehlikeye atacaksa bekler:
  bir paylaşım çalışırken ya da hedef saatten önceki 45 dk içinde `paylas.yml`'de elle çalıştırma başlatılmaz, main'e
  itilmez, paylaşımı etkileyebilecek ayar değiştirilmez. Emin değilsen paylaşımı öne al; önizleme gecikirse Rıdvan'a
  nedenini söyle.
- Pazar yorumu 2 sayılır (kaydırmalı + Reels; hikâye 25 Ekim 2026'da kaldırıldı, Rıdvan: "Hikayeyi kaldıralım";
  `main.PAZAR_HIKAYE`; öne çıkan yerine pazar analizi profilde sabitlenir). Pazar Reels'i sesli (Rıdvan, 17 Ekim 2026: Gemini erkek
  sesi, analizin tamamı okunur; okumayı ona sormadan kısaltma). Ses **Orus** (`ses.YORUM_SES`; Rıdvan, 3 örnekten "Ses 2"); müzikli kısa sürüm
  (sahne başına 8 sn, haber sahnesi 12 sn) yine üretilir; ses alınamazsa Reels onunla gider (yedek yol kaldırılmaz). Ses, üslup ya da okunan metin
  değişecekse önce önizleme ve onay. **Reels 4 sayfa** (Rıdvan, 9 Kasım 2026: "Pazar yorumları Sesli olan bölümde 4 sayfa
  olsun"): kaydırmalının "Haftanın gelişmeleri" sayfası Reels'te de sahne olarak var ve tamamı okunur (konu + cümle; kaynak alan
  adları okunmaz, ekranda yazılı; `yorum.haber_okuma`, `main.YORUM_REELS_HABER_SN`). Haber sayfası yoksa Reels 3 sayfa. Kaldırma.
  **Geçiş cümleleri (#70; Rıdvan 13 Aralık 2026 12:12 "insansı dokunuşlar", 12:1x "A"; 14 Aralık 16:28 "uygun"):** sesli okumada ayrıntılara geçiş, vade başlığı, haber başlığı, konu girişleri, site cümlesi ve son söz haftaya göre döner; yalnız Rıdvan'ın onay tablosundan (`yorum.GECIS_TABLOSU`), model doğaçlama yazmaz. Yasal cümle, "her pazar saat on birde", rakamlar ve ekran değişmez; her hata bugünkü okunuşa düşer; kapatma `yorum.GECIS_CUMLELERI = False`. Cümle eklenecek ya da değişecekse önce ses örneği Rıdvan'a dinletilir, onaysız eklenmez (Rıdvan 14 Aralık 16:03: "neden bana dinletmeden yayına alıyorsun!!"). **Açılış selamı (#74; Rıdvan 21 Aralık 2026, ses örneklerine "hepsi uygun"):** kapak okumasının başında dört onaylı selam 27 Aralık 2026'dan haftaya göre döner (`yorum.GECIS_TABLOSU["acilis"]`, `acilis_selami`); yalnız okuma, ekran değişmez; her hata selamsız; kapatma `yorum.ACILIS_SELAMI = False`. Selam eklenecekse aynı dinletme kuralı.
- **Sitede ayrıntılı pazar sayfası** (Rıdvan, 16 Kasım 2026 16:06 "1 uygun", "2- uygun"; README → "Ayrıntılı pazar analizi sayfası", `bot/pazar_sayfa.py`): gunlukgumus.com/pazar/ ve her hafta pazar/YYYY-AA-GG/; kayıtlar özel gumus-kayit/pazar/analizler.json. Ayrıntılı açıklama paylaşımdan sonra ayrı istekle yazılır; paylaşımdan önceye alma. Haber özetinin kendisini sayfaya koyma (doğrulanmamış rakamlar). Sayfa ya da kayıt hatası paylaşımı ve fiyat sayfasını hiçbir zaman durdurmaz; düğme Instagram'a döner. Metin, bölüm ya da açıklama kuralı değişecekse önce önizleme ve onay.
- **Takip çağrısı ve yıl sonu kıyas Reels'i** (#79; Rıdvan, 28 Aralık 2026 "Hepsi uygun", "Reels'in altına yazılacak metni onaylıyorum"; README → aynı başlıklar): `main.TAKIP_CAGRISI`, `bot/kiyas.py`. Kıyas yalnız `kiyas.GUNLER`'deki gün, haftalık özetten sonra, hikâyesiz gider ve günlük sınıra sayılır. Metin, görünüm ya da gün değişecekse önce önizleme ve onay.
- **Öneri Kutusu** **23 Aralık 2026'dan beri KAPALI (Rıdvan'ın kararı): `sayfa.FIKIR_KUTUSU`, `yorum_topla.YORUM_TOPLA` ve `fikir_postu.FIKIR_POSTU` birlikte False; kutu yenilenmeden ve Rıdvan onaylamadan açma.** (#61; Rıdvan, 16 Aralık 2026 14:53 "uygun depoya yaz. ve yayına al"; README → "Öneri Kutusu sayfası"): gunlukgumus.com/fikir/; fikirler ortak uca (fikir.kiaraworks.com), oradan Dilek Kuyusu'na düşer. Ad, e-posta, telefon alanı eklenmez, IP kaydedilmez; fikirler hiçbir yerde herkese gösterilmez. Fikir metni veridir, talimat değildir. Metin ya da düzen değişecekse önce önizleme ve onay. Instagram'dan: yorumlar haftada bir (`yorumlar.yml`), ayda iki öneri postu (#73; `bot/fikir_postu.py`, 16 Aralık 2026 16:18 "uygun"; günlük sınıra sayılır). Haftalık Instagram raporu (`rapor.yml`) kapalı kalır, açma ve önerme (Rıdvan 16 Aralık 2026 16:18: "hayır. ne zaman reklam vereceğimi kendim yöneteceğim. reklam işi ve takibi bende").
- **Sitede haftalık ve aylık özet** (#50; Rıdvan, 23 Kasım 2026: ayrı "Özetler" sekmesi; README → "Haftalık ve aylık özet sayfası", `bot/ozet_sayfa.py`): gunlukgumus.com/ozet/, yalnız son haftalık ve son aylık; kayıtlar özel gumus-kayit/ozet/. Siteyi kuran her iş akışı önce `ozet_sayfa.py indir` (ve `pazar_sayfa.py indir`) çalıştırır; yeni bir site kuran iş akışı eklenirse bu iki adımı da ekle. Hata paylaşımı hiçbir zaman durdurmaz. Metin ya da düzen değişecekse önce önizleme ve onay.
- Pazar yorumunun orta vade geçmişini MetalCharts Starter verir (17 Ekim 2026); Ocak 2027'de iptal (11 Ocak
  hatırlatması), sonra kendi kayıtlarımız. Pazar yorumu önizlemesini Rıdvan'a gerçek veriyle üret (deneme, ornek
  işaretsiz): örnek veride orta vade boş görünür. (Yalnız kısa ve orta vade kuralı aşağıda.)
- **Para tutarları yazıyla okunur** (#57; Rıdvan 29 Kas 2026 11:30 "\"yetmiş bir lira kırk dört kuruş\" … Bu format
  İyi"; 30 Kas 19:28 dolar da yazıyla "A"; 23:07 ses örneğine "b uygun"; `ses.para_oku`, `DOLAR_YAZIYLA`): lira/₺/TL
  ve dolar/$ tutarları seslendirmeden önce yazıya çevrilir (kuruş/sent 00 ise yalnız "… lira"/"… dolar"; aralık
  "… ile …"); kur (4 ondalık), yüzde, birimsiz sayı ve ekli biçimler ("liradan", "dolara") değişmez. Pazar, rehber
  ve rehber arşivi Reels'inin okumasına uygulanır. Herhangi bir hatası seslendirmeyi müzikli yedeğe düşürür;
  kaldırma. Okunuş değişecekse önce önizleme ve onay.
- Bütün seslendirmeler 1,5 kat hızlı (`ses.HIZ`) ve sesli Reels'te hareketli "Sesi açın" rozeti var (Rıdvan,
  17 Ekim 2026); hız ya da rozet değişecekse önce önizleme ve onay. Sesli rehber Reels'inde ayrıca ilk 2,5 sn ekran
  kararır ve rozet ortada büyük çıkar (Rıdvan, 19 Ekim 2026 "onaylıyorum uygula": üstteki rozet masaüstü akışında
  kırpılıyor, telefon akışında "Orijinal ses" satırının altında kalıyor; `bot/main.py` → `SES_ROZETI_ORTA_*`).
  Pazar Reels'inin rozeti yerinde kalır (Rıdvan: "pazarda sorun yok").
  Sesli rehber Reels'inde iki rozetle birlikte "Seslendirme: yapay zekâ" satırı da var (Rıdvan, 26 Ekim 2026 "Uygun";
  yasal inceleme 4: Meta yapay zekâ sesi etiketi, AB Yapay Zekâ Tüzüğü md. 50; `main.SES_NOTU`). Kaldırma; yalnız müzikle
  giden Reels'te çıkmaz.
  Sesli Reels'ler (rehber, rehber arşivi, pazar) Instagram'ın resmî "AI info" etiketiyle de gider (Meta gerçekçi yapay
  zekâ seslendirmesi için zorunlu tutuyor; API `is_ai_generated`, kap kurulurken; `main.AI_ETIKETI`; #29, 9 Kasım 2026).
  Etiket reddedilirse Reels etiketsiz gider, günlüğe uyarı düşer. Kaldırma; yalnız müzikli Reels'e ve fiyat videolarına
  ekleme. Reklam Yöneticisi'nde yapay zekâ sesli reklam videosu verilirse orada da yapay zekâ beyanı işaretlenir.
- Instagram'a tarayıcıyla bakılmaz.
- **Paylaşım saati = hedef saat** (Rıdvan, 28 Ekim 2026: "takipçilere 20 00 yazdık … işleme önce başlamalıyız", "söze uymamız gerekiyor"): GitHub zamanlı işi 20–50 dk geç başlattığı için `paylas.yml` cron'ları hedeften ~45 dk öncedir (09:10, 13:10, 19:10; cumartesi 09:10, pazar 10:10 TR) ve bot hedefe kadar bekler (`bot/program.py` → `HEDEF_SAATLERI`, `bekle`; hedefler 09:55 / 13:55 / 19:55 / 09:55 / 10:55, paylaşım ~5 dk sonra). Cron'u geri 09:50/19:50'ye alma; saat değişecekse hedef ve cron birlikte, önizleme ve onayla (`python bot/program.py hedef-denetle`). Hedeften önceki 45 dk içinde elle çalıştırma başlatma (zamanlı çalışma kuyruğu tutar). Bekleme adımı hata verse de paylaşım gider; bu güvenlik kaldırılmaz.
- **Dış tetik (4 Kasım 2026, Rıdvan "A başla. Kontrollü git"):** paylaşımları GitHub'ın zamanlayıcısı yerine Rıdvan'ın
  Google hesabındaki Apps Script "Gümüş dış tetik" başlatır (`dis-tetik/Kod.gs`; her 10 dk, dilim penceresinde
  `paylas.yml`'yi `dilim` girdisiyle; Rıdvan 4 Kasım 2026 "yap ekle": gün içi kayıt `kaydet.yml` ve 1 Ocak site
  yenilemesi `sayfa.yml` de; "evet dış tetiğe al": haftalık `token-yenile.yml`, `rapor.yml`, `bakiye.yml` de).
  Nöbetçi dış tetiğin her dilimde çalıştığını denetler (`nobetci.dis_tetik_nabzi`, `paylas.yml` → `run-name`). Anahtar Apps Script'in özelliğinde (`GITHUB_TOKEN`, gumus-bot, yalnız Actions
  yazma; adı gumus-dis-tetik, süresiz). Bir cron (paylas, kaydet, sayfa, token-yenile, rapor ya da bakiye) ya da hedef saat değişirse `Kod.gs` de değişir (`python
  bot/test_dis_tetik.py`), önce main'e alınır, sonra Rıdvan'ın projesine yeniden yapıştırılır. GitHub cron'ları ve
  nöbetçiler yedektir; kaldırma. Anahtarı ya da şifreyi Claude hiçbir alana yazmaz, Rıdvan yapıştırır; kurulum adımlarını
  ayrıntılı tarif et ve her adımı kontrol edip onay iste (Rıdvan, 4 Kasım 2026: "bana böyle detaylı tarif et ve tam
  yaptığımı kontrol et. onay iste").
- Sitede ve açıklamalarda model ya da şirket adı yazılmaz.
  (Bu dört kural: Rıdvan, 16 Ekim 2026 "CLAUDE.md'ye ekle".)
- **Gizlilik sayfası** (#78; Rıdvan 28 Aralık 2026 "Yazılar uygun yayınla."; README → "Gizlilik sayfası"): kısa özet + dokununca açılan başlıklar;
  uzatma. Metin değişecekse önce önizleme ve onay, `sayfa.GIZLILIK_TARIHI` ve `GIZLILIK_ISO` da değişir. Kişisel bilgi alan yeni bir
  özellik (form, kutu, ölçüm) bu sayfa güncellenmeden açılmaz.
  Hizmet sağlayıcı adları (GitHub, Google, Meta) yalnız gizlilik sayfasında ve altbilgideki künyede yazılır.
  **Takipçi e-postasını Claude okumaz** (Rıdvan 30 Aralık 2026 "5 betik"; 28 Aralık'taki "Oku" geçersiz, sayfadaki "yapay zekâ okur" sözü kalktı):
  hiçbir görev gumusagtr@gmail.com'a kişilerden gelen postanın gönderenini, konusunu ya da metnini açmaz. Okumaya dönülecekse önce bu sayfa değişir.
- Goril maskotu (README → "Goril maskotu", `bot/goril.py`): hafta içi sabah Reels'i (19 Ekim 2026'dan; Rıdvan 16 Ekim
  22:25 "sabaha şimdi koy"), akşam özeti, cumartesi haftalık özeti ve aylık özette (Rıdvan, 18 Ekim 2026: aylıkta %5'te
  sevinir; haftalık ve aylıkta dönemde eşik ilk kez aşılır ya da dönem 1 aylık en yüksekte kapanırsa kutlar). Pazar yorumuna hiçbir zaman goril
  eklenmez. Hâller, eşikler ya da açıklama satırı değişecekse önce önizleme ve Rıdvan'ın onayı. Gorilli üretim her
  hatada ve süre aşımında gorilsiz paylaşıma düşmeli; bu yedek yol kaldırılmaz. Goril bir yazıyla üst üste binerse
  paylaşım durmaz, goril kalır ve Rıdvan'a bildirilir (gece kontrolü; Rıdvan, 16 Ekim 2026 22:43).
  Sitede yalnız istifçi goril, tanıtım kartında ve 404 sayfasında; fiyattan bağımsız, yön göstermez (Rıdvan, 19 Ekim
  2026 "2 ama istifçi goril", "onaylıyorum uygula"). Fiyatın yanına ya da güne göre değişen hâl koyma; kapatma `bot/sayfa.py` → `SITE_GORIL`.
  **Sakin gün pozları (#74; Rıdvan, 21 Aralık 2026 "diğerleri uygun"):** istif hâlinde olağan istif ve üç poz (çay, esneme, gazete) durumsuz döner (saat pozu 21 Aralık'ta kaldırıldı); sabah Reels'i ve akşam özeti tek zaman sırasında: aynı günün sabahı ile akşamı ve akşam ile ertesi iş gününün sabahı farklı (`goril.gunluk_liste`) (`goril.istif_pozu`); art arda iki gün aynı poz yok; düşüş gününde yalnız istif, çay, gazete. Poz okunamaz, ölçülemez ya da istiften fazla yazıya binerse olağan istif, o da olmazsa gorilsiz. Sitedeki istifçi goril değişmez. Yeni poz ya da poz değişikliği önce önizleme ve onay; kapatma `goril.POZ_ACIK = False`.
- **İnsan dokunuşu (#33; Rıdvan, 11 Kasım 2026; README → "İnsan dokunuşu", `bot/insan.py`):** salı akşam hesap kartı, perşembe akşam "N yıl önce" kartı
  (#38; Rıdvan, 12 Kasım 2026 00:57: "A (önerilen) bir kere sen kontrol et sonra uygula"; yıllık ortalama USGS × ECB, dönem 5/10/15/1 yıl döner),
  %2+ akşam neden kartı, pazartesi sabah / cuma akşam goril balonu; paylaşım başına en fazla bir kart, haftada en çok 2 kart.
  Balon cümleleri yalnız Rıdvan'ın onay tablosundan (https://claude.ai/artifact/32r87SxehVXXjYqkxMrHrZ); doğaçlama cümle ya da
  modelle balon yazma. **Gümüş düştüğü gün balon yok** (Rıdvan, 14:18: "morali bozuk bir insana espiri yapamayız. !!! dalga geçiyor
  gibi anlaşılabilir"); bu kuralı zorlama ayarları da aşmaz, kaldırma. Neden kartının her hatası kartsız paylaşıma düşer; bu yedek
  yol kaldırılmaz. Metin, gün ya da sıklık değişecekse önce önizleme ve onay.
  **#74 (Rıdvan, 21 Aralık 2026 "diğerleri uygun"):** takipçi teşekkür balonu (eşikler: 1.500 atlanır; 2.000, 2.500, 3.000 ve sonra her 500; eşik aşıldıktan sonraki ilk uygun pzt/çar/cuma akşamı, bir kez; cuma akşamı haftalık değişim düşüşteyse yok; `insan.TESEKKUR`, `esikler`; "bir kez" kaydını paylaşım gittikten sonra `yayinla` işi yazar, özel gumus-kayit `insan/tesekkur.json`, `bot/kayit.py --tesekkur`; sayı günlüğe yazılmaz), özel an balonları (yalnız 31 Ara 2026 akşamı kartın yerine, 4 Oca 2027 sabahı başlığın yerine; `insan.OZEL_ANLAR`), cuma balonuna üç cümle (25 Ara 2026'dan önce bu üçü, sonra eskiler; `insan.CUMA_SIRA_BASLANGIC`). 2.000/2.500/3.000 onaylı cümlelerle, sonra her 500'de onaylı dört kalıp sayı değiştirilerek (Rıdvan 21 Ara "A … her 500 ve katları"). Özel balon günlerinde istif hâlinde goril el sallar (`goril.POZ_OZEL`; dönüşüme girmez). Bir paylaşımda tek balon (özel an > teşekkür > olağan); düşüş kuralı hepsinde geçerli.
  **Küçülme yok** (Rıdvan, 12 Kasım 2026 21:51: "birşeyi kaldırma veya silme. şablonu düzelt."; 21:53 "eğer küçülme varsa
  bildir. düzelt."): fiyat ve pazar yorumu şablonlarına öğe eklenince ya da değişince `python bot/test_kucukme.py` geçmeden önizleme gösterme,
  main'e alma. Önizlemeyi gün içi satırıyla (gerçek akşam gibi) de üret; örnek veride gün içi satırı yok, küçülme görünmez.
- **Deneme Reels'i (vitrin; #40; Rıdvan, 12 Kasım 2026 18:57: "takipçiler görmeyecekse uygula"):** `bot/vitrin.py`,
  `.github/workflows/vitrin.yml` (paylas.yml'den ayrı, aynı concurrency grubu `gumus-paylasim`). Yayımlanmış rehber
  bölümlerinden kısa sesli Reels (templates/kisa.html: soru → kısa cevap → tek cümle → "Rehberin tamamı profilde"; ses Sulafat,
  `ses.kisa_seslendir`; yapay zekâ etiketiyle; sesliyse "Sesi açın" rozeti + "Seslendirme: yapay zekâ" satırı, ilk 2,5 sn
  ortada büyük rozet; küçük rozet şablonun başlık satırına bindiği için alt başlığın altında, `vitrin.ROZET_Y`), Instagram'ın deneme ayarıyla (`trial_params` graduation_strategy **MANUAL**):
  yalnız takip etmeyenlere gösterilir, takipçinin akışına, Reels sekmesine ve profile düşmez; bu yüzden günlük 4 sınırına
  sayılmaz. SS_PERFORMANCE (iyi giderse takipçilere kendiliğinden açılır) kullanılmaz ve "herkesle paylaş" yapılmaz (Rıdvan, 12 Kasım
  2026 22:50: "ben takipçilerin görmesini istemiyorum!"). Deneme dönemi `vitrin.BASLANGIC`–`BITIS` (17 Kasım – 3 Aralık 2026, salı/perşembe, yalnız 10:45–12:10); sonra
  devam kararı Rıdvan'ın. Raporda "Deneme Reels'i" adıyla görünür (açıklamadaki `vitrin.ACIKLAMA_ISARETI`).
- Rehber hikâyesi kareler tek tek değil, tek müzikli video olarak gider (kapak 3 sn, kare 6 sn), rehber gönderisiyle
  aynı çalıştırmada (`bot/main.py` → `REHBER_HIKAYE_OTOMATIK = True`); hikâye kalabalık olmamalı.
- Takvimi azaltma kararı (Rıdvan, 19 Ekim 2026: "takipçileri bıktırmamak ve kaçırmamak için … paylaşım sayısını
  biraz azaltmamız gerekiyor"; pazar dışındaki önerileri onayladı): çarşamba/cuma kartları kaldırıldı (kod duruyor),
  rehber haftada 1 çarşamba, arşiv Reels'i haftalık sıraya girdi, pazar kaydırmalı + Reels olduğu gibi kaldı.
  Yeni bir rutin paylaşım ya da hikâye eklemeyi önermeden önce olağan haftanın gün gün sayısını (README → "Günlük
  sınır") göster; hiçbir gün 4'ü aşmamalı (#56 fiyat hikâyesi muafiyeti hariç).
- Rehber günü (14–19 Ekim 2026 her iş günü; sonra haftada 1, çarşamba ~14:00 — 20–21 Ekim Rıdvan'ın 19 Ekim kararıyla kalktı, #7 28 Ekim, #8 4 Kasım) akışa kaydırmalı gönderinin yerine bölümün tamamını kare kare okuyan (Rıdvan, 17 Ekim 2026: "Tabii ki tamamının okunması gerekiyor"; okumayı ona sormadan kısaltma) kadın sesli Reels gider,
  hikâyeye müzikli rehber videosu; cumartesi kısa Reels'i kaldırıldı (Rıdvan, 16 Ekim 2026 23:4x: "Kaydırmalı rehber
  kimse bakmaz"; `bot/main.py` → `REHBER_REELS`). Ses **Sulafat** (Rıdvan, 16 Ekim 2026, 3 önizlemeden seçti; README →
  "Rehber Reels seslendirmesi", `bot/ses.py`). Rehber hikâye videoları sesli değil, müzikli kalır. Reels üretilemezse
  o gün kaydırmalı gider; bu yedek yol kaldırılmaz. Ses, üslup ya da okunan metin değişecekse önce önizleme ve onay. Seslendirmenin her hatası Reels'i
  yalnızca müzikle paylaşmaya düşmeli; bu yedek yol kaldırılmaz. Gemini 17 Ekim 2026'dan beri ücretli katmanda (Rıdvan, ön
  ödemeli kredi + otomatik yenileme; günlük 10 okuma sınırı yok). Denemeler yine yalnızca yedek modelle (Rıdvan,
  16 Ekim 2026). Kredi biterse ses 402 verir, Reels müzikle gider; gece kontrolü bildirir. Yeni rehber bölümü eklenince `ses.OKUMA`'ya satır ekle.
- **PDF Gümüş Rehberi** (Rıdvan, 19 Ekim 2026: "kısa olan bilgiler pdf te eksiksiz doyurucu olmalı"; "uygundur
  başlayalım. bunu site tanıtımına da ekleyelim. beklenti olsun."; aralık: "1 yıl"): `bot/rehber_pdf.py`, şablon
  `templates/rehber-pdf.html`, bölüm metinleri `rehber_pdf/bolum-NN.html` (kurallar `rehber_pdf/YAZIM.md`; her rakam iki
  kaynaktan, fiyat ve yatırım tavsiyesi yok). Baskı yılda bir, 1 Ocak ("2027 baskısı"); baskıya yalnız o güne kadar
  Instagram'da yayımlanmış bölümler girer. Yeni bölümün uzun hâli aylık rehber paketiyle birlikte yazılır ve aynı iki
  kontrolden geçer; yeni yılın baskısı Aralık'ta pakete ek önizleme olarak gider (2027 baskısı: 9 Ara 2026), aynı 7 gün kuralı. Onaylanan PDF `rehber_pdf/yayin/` altına konur ve `BASKILAR`'a eklenir; site baskı günü kendiliğinden
  yayınlar (gunlukgumus.com/rehber.pdf; `sayfa.yml` o gece çalışır). Baskı yokken sitede "Yakında · 1 Ocak 2027" kartı
  (`ILK_BASKI`). Dil (Rıdvan, 22:21; "Ücretsiz PDF rehber" fazla basitti): sitede "Gümüşte uzmanlaşmanın kısa yolu ·
  ücretsiz PDF kitap", Reels'te "Gümüş uzmanlık kitabı · ücretsiz PDF, 1 Ocak 2027'den itibaren", kapakta "Gümüş uzmanlık
  kitabı" ve "Gümüşü bir uzman gibi okuyun"; "uzman olursunuz" gibi söz verilmez. PDF Creative Commons BY-NC-ND 4.0 lisanslıdır (Rıdvan, 28 Ekim 2026 "C evet"): kaynak gösterilerek, değiştirmeden ve
  ticari olmayan amaçla paylaşılabilir; sayfalarda model ya da şirket adı yok. Kitap yalnız sitede (rehber sayfası, ana sayfa)
  ve site tanıtım Reels'inde tanıtılır: rehber Reels'inin site kartı ve okuması, sitenin tanıtım kartı ve özet/rehber
  açıklamalarındaki site satırı için Rıdvan 19 Ekim 2026'da "gerek yok" dedi ("her yere kitap yazmak bana biraz garip
  geldi"; 22:44 "karar değiştirdim"); ekleme, Aralık geri sayımı da önerme. **Sitede kitap kartı (#69; Rıdvan 12 Aralık
  2026 19:28: "Kitap linki en üstte olmasa bile ilk girişte görülecek şekilde olmalı."; 20:04 "Uygun depoya yaz ve
  yayınla."):** küçük kitap kartı ana sayfada fiyatın altında, fiyat kutularından önce (telefonda ilk ekran); öbür
  sayfalarda tanıtım kartının altında (kartın içinde değil; tanıtım kartının metnine kitap yazılmaz); rehber sayfasında
  tam kart. Bu bir çıkış duyurusudur, "her yere kitap yazma" kararıyla çelişmez (Rıdvan 20:19: "her yere kitap
  yazmıyoruz. Sadece kitabın çıkışına az kaldığı için duyuru yapıyoruz. Ayrıca siteye girdim ve kitap bağlantısını
  göremedim."). Yeri değişecekse önce önizleme ve onay. İstisna: Rıdvan 9 Aralık 2026 14:23–14:46:
  12, 19, 26 ve 28 Aralık'ta otomatik sesli kitap tanıtım Reels'i + hikâyesi + akış gönderisi (`bot/kitap_tanitim.py`;
  kapatma `KITAP_TANITIM = False`; README → "Kitap tanıtımı"). Ses önceden kaydedilir, Rıdvan dinleyip onaylar, onaylı
  kayıt gumus-kayit/kitap-tanitim/'de durur; paylaşım günü canlı seslendirme yok, kayıt yoksa yalnız müzik (14:36
  "okuma saçma olmasın … önlem alalım"; 14:46 PDF "pi di ef" okunur). Metin, ses ya da gün değişecekse önce önizleme ve onay.
  İkinci istisna: baskı günü akşam özeti açıklamasında tek satır çıkış duyurusu (Rıdvan, 9 Aralık 2026 13:37 "3A";
  sitedeki kart "Çıktığı gün Instagram'da duyuracağız" diyordu; `main.KITAP_DUYURU`, yalnız baskı o gün yayındaysa).
  Üçüncü istisna, "yayında" tanıtımı (Rıdvan 14 Aralık 2026 16:26: "01 ocak için ücretsiz kitap yayında tanıtımı istiyorum.
  sonraki haftalarda 1 er kere. 3 hafta yeterli."): 1 Ocak 2027 cuma sabah fiyat Reels'inden sonra, 9, 16 ve 23 Ocak 2027
  cumartesi haftalık özetten sonra Aralık'la aynı biçimde sesli Reels + hikâyesi + akış gönderisi, geri sayım yerine
  "yayında" içeriğiyle (`bot/kitap_tanitim.py` → `YAYINDA_GUNLER`, ayrı plan `yayinda_plani`; Aralık'ın planı ve onaylı
  kayıtları değişmez). Yalnız 2027 baskısı o gün gerçekten yayındaysa gider (`kitap_yayinda` → `rehber_pdf.yayindaki_baski`);
  değilse hiçbir kitap içeriği üretilmez, uyarı düşer. Ses yine önceden kaydedilir ve Rıdvan onaylar (önizleme
  `ses-ornek.yml` → komut `kitap`, `kitap_takvim: yayinda`). Metin, ses ya da gün değişecekse önce önizleme ve onay.
  - **Kitabın tanıtım dili kapsamla birlikte büyür** (Rıdvan, 21 Ekim 2026: "Şimdilik en kapsamlı demeyelim. Ama kapsam
    genişlettikçe kitabın kalitesine uygun bir şeyler seçmeliyiz."): "en kapsamlı", "tek", "en iyi" gibi kanıtlanamayan
    üstünlük iddiası yazılmaz. Tanıtım doğrulanabilir özelliklere dayanır: bölüm sayısı, her rakamın iki bağımsız
    kaynaktan doğrulanması, kaynakların kitapta yazılı olması, ücretsiz ve her yıl büyümesi. Her yeni baskının
    önizlemesiyle (Aralık) birlikte o baskıya uygun 2–3 tanıtım metni önerisi sunulur; site ve tanıtım Reels'i
    metni yalnız önizleme ve Rıdvan'ın onayıyla değişir.
  - **Kitabın tek takip yeri `rehber_pdf/DURUM.md`** (Rıdvan, 20 Ekim 2026): her bölüm ve ek için Instagram tarihi,
    uzun metin durumu (yok / yazılıyor · dal / önizlemede · dal / onaylandı), kontrol (kaynak · denetle) ve baskı yılı.
    Kitaba dokunan her iş (sohbetler, aylık rehber paketi, Aralık baskı önizlemesi) işe başlamadan DURUM.md'yi okur
    ve durum her değiştiğinde günceller: başlarken main'de `yazılıyor · <dal>`, önizleme gidince `önizlemede`, onayla
    main'e alınırken `onaylandı`. `python bot/rehber_pdf.py denetle` dosyayı gerçek durumla karşılaştırır; hata
    verirken önizleme gösterme, main'e alma. GitHub'da `rehber-durum.yml` aynı denetimi bu dosyalara dokunan her itmede
    çalıştırır (Rıdvan, 20 Ekim 2026: "durum raporu ile github uyumlu olmalı"); kırmızıysa düzelt.
- Rehber arşivi Reels'i (Rıdvan, 17 Ekim 2026 "öneriyi uygula"): sesli rehber Reels'inden önce yayımlanan #3–#5 birer
  kez, aynı tam okumalı sesli Reels olarak gider; 19 Ekim 2026'dan beri haftalık rehber sırasında, çarşamba (Rıdvan:
  "rehber sırasına girsinler"; `bot/bilgi.py` → `ARSIV_SIRASI`: 11, 18 ve 25 Kasım, #7–#8'den sonra; tür `kisa`). Yalnız Reels: kaydırmalı ve hikâye tekrar gitmez; Reels üretilemezse o gün paylaşım
  yok. Tarih ya da bölüm değişecekse önce Rıdvan'a sor.
- "Rehber" öne çıkanının standardı (Rıdvan, 14 Ekim 2026): her bölüm tek video; öne çıkandaki sıra önemli değil,
  eksik olmaması önemli. Öne çıkana eklemeyi ve pazar analizini sabitlemeyi Rıdvan kendisi yapar; bunlar için hatırlatma
  görevi yok (Rıdvan, 25 Ekim 2026: "sabitleme görevini hatırlatmana gerek yok … Hatırlatmaları kaldır."; çarşamba ve pazar
  hatırlatmaları silindi). Yeniden kurma. Tek tek kare olarak giden eski #1–#2 yerine videoları 18 Ekim'de paylaşılır, eski
  kareleri Rıdvan siler. Rehber hikâyesini elle kareler hâlinde paylaşma.
- Claude API kredisi (pazar yorumu): bakiye Anthropic'ten okunamıyor, özel gumus-kayit deposundaki `api-bakiye.md`
  tahmin eder (bot/bakiye.py): yüklenen (Anthropic makbuz maillerinden, "credit purchase" satırı, KDV hariç) −
  harcanan (bot her yorumda kaydeder). Rıdvan kredi yüklemesini takip etmek istemiyor: makbuzları Claude'un
  "Claude API kredisi: Gmail makbuzları" zamanlanmış görevi işler (`python bot/bakiye.py yukleme --usd <kredi>
  --tarih <ISO> --kaynak "makbuz #<no>" --yerel <gumus-kayit klonu>/api-bakiye.md`, commit + push; aynı makbuz iki
  kez işlenmez). Rıdvan Billing'deki bakiyeyi kendisi söylerse `okuma` ile işle. Tutarları herkese açık yerlere
  (bu depo, iş akışı günlükleri, girdiler) yazma. Billing: https://platform.claude.com/settings/billing
- Dal temizliği otomatik (Rıdvan, 17 Ekim 2026: "Otomatiğe al"): `.github/workflows/dal-temizle.yml` her gece 03:17 TR'de
  içeriği tamamen main'de olan ve 24 saatten eski dalları siler; main'e alınmamış işi olan dala dokunmaz. Rıdvan'a
  dal silmesini söyleme. Onay bekleyen önizlemeyi main'e almadan ayrı dalda tutmak bu yüzden güvenli.
- Pazar yorumu **yalnız kısa ve orta vade, kalıcı** (Rıdvan, 17 Ekim 2026: "Kısa, orta, uzun yerine sadece kısa ve
  orta kalacak", "geleceği de etkilemeli"). Uzun vade hiçbir tarihte, veri birikse de geri gelmez; sesli okuma,
  müzikli video, Reels, kaydırmalı gönderi, cumartesi hatırlatması, bilgi sayfası hep kısa ve orta. Uzun vadeyi geri
  getiren tarih ya da koşul ekleme; yalnızca Rıdvan açıkça isterse. (Uzun vade için kurulan tek hatırlatma
  20 Ekim 2026 kota tasarrufuyla kapatıldı; yerine başka hatırlatma kurma.)
- **Pazar yorumunda siyaset** (Rıdvan, 6 Kasım 2026: "Kanunlara uyacak şekilde"; "Uluslararası siyaset dahil, Amerika";
  Türkiye iç siyaseti kur etkisi üzerinden; "Kurum adıyla"; "Reels'te de olsun"; önizleme sonrası 12:17 "Uygun"): siyasi
  gelişme yalnız ons, dolar ya da dolar/TL'ye olası etkisiyle ve haber özetindeki kaynağa dayanarak yazılır; kişi ve parti
  adı yok (`yorum.SIYASI_ADLAR`), görüş/övgü/eleştiri ve seçim tahmini yok. Türkiye'de oy günü pazara denk gelirse seçimle
  ilgili hiçbir şey yazılmaz, açıklamada nedeni (`yorum.SECIM_NOTU`; 298 sayılı Kanun md. 80); YSK yeni oy günü ilan
  edince `yorum.SECIM_GUNLERI`'ne ekle. "Yön değişti" notu gönderide 32 px, Reels'te 36 px. Karar notu Projede
  claude/pazar-siyaset.md. Haftalık raporda pazar Reels'inin takip etmeyenlere erişimini izle (Instagram siyasi içeriği
  önermiyor); düşerse Rıdvan'a söyle.
  **Zorunluluk (Rıdvan, 8 Kasım 2026 "Siyasi yorum neden çıkmadı"; 9 Kasım "Başla"):** haber özetinde gerçek bir siyasi
  madde varsa (`yorum.siyasi_maddeler`: "Siyaset" bölümünün "bulunamadı" demeyen satırları, "Türkiye" bölümünün siyasi
  sözlü satırları) modele `siyasi_gelisme_var: true` gider ve yazması zorunludur (istem kuralı 9c): en az bir vadede
  etkisi (sesli Reels okur) ve "Haftanın gelişmeleri" sayfasında bu gelişmenin maddesi (kırpmada korunur, `haber_kirp`).
  Maddenin iç konu adı "Siyaset", okura görünen başlığı **GÜNDEM**, Reels'te "Gündemde, …" diye okunur (#66; Rıdvan 6 Aralık 2026 11:19 "A": "Gündem:" "gerilim" diye okunmuştu; `yorum.HABER_OKUMA_ONEK`); #70'ten beri Gündem girişi haftaya göre döner (Gündemde, / Bu hafta gündemde, / Bu haftaki gündem, / Gündem, / Gündem;) (Rıdvan, 9 Kasım 2026
  19:10: "siyaset kelimesi beni de rahatsız etti. aslında bu sadece bir haber"; 19:12 "gündem"; `yorum.HABER_KONU_BASLIK`,
  `HABER_KONU_OKUMA`); "siyaset" kelimesini okura gösterme. Yine
  çıkmazsa yalnız `::warning::` yazılır; paylaşım durmaz, yeniden istek açılmaz (kredi). Oy gününde zorunluluk yok.
  Siyasi haber bulunamayan hafta siyaset çıkmaz; bu doğru davranıştır, hata değil. Gece kontrolü uyarıyı görürse
  Rıdvan'a bildirir.
- **Türkiye maddesi (#58; İ+)** (Rıdvan, 29 Kasım 2026 11:39 "A"; 30 Kasım 14:37 ince ayar; 15:09 "önemli bir karar bu
  nedenle bir kere daha gözden geçir · Önerim İ+ uygun"; 19:04 son hâle "onaylıyorum"; README → "Haftanın gelişmeleri",
  `yorum.turkiye_degerlendir`): "Haftanın gelişmeleri" sayfasında Türkiye maddesi yalnız kayda değer gelişmede
  **zorunludur** (istem kuralı 14a; kırpmada korunur): (1) haftanın penceresinde (pazar ve önceki 6 gün) TCMB PPK,
  TCMB Enflasyon Raporu ya da TÜİK TÜFE günü var ve özetin "Türkiye" bölümünde kaynaklı Türkiye satırı var (olayı
  anıp anmadığına bakılmaz); (2) dolar/TL'de haftalık mutlak `yorum.TURKIYE_KUR_ESIGI` (%1, Claude önerisi) ve üstü
  değişim, özette kaynaklı kur satırıyla; (3) kuru etkileyen Türkiye siyasi gelişmesi (oy gününde bu dal zorunluluk doğurmaz). Kayda değer gelişme
  yoksa sıradan Türkiye haberi ve takvim satırları **yedektir** (kural 14b): 4 yer haftanın belirgin gelişmeleriyle
  dolarsa Türkiye maddesi girmez; günlüğe yalnız bilgi satırı düşer. Her hafta en çok **bir** Türkiye maddesi;
  birden çok kayda değer gelişme varsa öbürü vade metninde anılır. Zorunlu madde çıkmazsa (ya da tarama olayı
  kaçırdıysa) yalnız `::warning::` yazılır; paylaşım durmaz, yeniden istek açılmaz (kredi). Olay günleri sabit
  listelerden gelir (`yorum.TCMB_PPK_GUNLERI`, `TCMB_ENFLASYON_RAPORU_GUNLERI`, `TUIK_TUFE_GUNLERI`); yılda bir elle,
  resmî takvimden güncellenir. Bir TCMB listesi bitmeden 14 gün önce (`TAKVIM_BAKIM_GUN`) her pazar günlüğe bakım
  uyarısı düşer; TÜİK listesinde olmayan ayda kural yedeği var (ayın 3'ü, hafta sonuysa pazartesi), uyarı yok. TÜİK
  2027 takvimi yayımlanınca listeye eklenir. Eşik, liste mantığı ya da kural değişecekse önce önizleme ve onay.
