# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Pazar yapay zekâ yorumu: gram gümüş için kısa ve orta vadeli görünüm (kaydırmalı: kapak, kısa vade, orta vade ve
haber taraması yapılabildiyse "Haftanın gelişmeleri"; 30 Ekim 2026'dan beri 4 görsel, tarama yoksa 3).
Uzun vade 17 Ekim 2026'da kalıcı olarak kaldırıldı (Rıdvan: "Kısa orta uzun yazan her yer artık kısa ve orta olmalı";
11:47: "geleceği de etkilemeli. Kısa, orta, uzun yerine sadece kısa ve orta kalacak").

Yorum pazar sabahı, o anki bütün verilerle şekillenir. İki adımda üretilir:
  1. Haftanın gelişmeleri: Claude, web aramasıyla haftanın gümüş, dolar, faiz, sanayi talebi,
     Türkiye (dolar/TL, TCMB) ve siyaset (ABD, uluslararası, Türkiye) haberlerini ve daha uzun dönem bağlamını
     kaynaklı olarak özetler.
     Bu adım yorum yazmaz; yalnızca kaynaklarda yazanları derler. Başarısız olursa yorum yalnızca
     fiyat ve kur verileriyle yazılır, açıklamada da öyle belirtilir.
  2. Yorum: botun günlük kayıtları, pazar günü alınan haftalık kapanış fiyatı, 13 aylık dolar/TL
     ve 1. adımdaki özet birlikte verilir; Claude kısa ve orta vade yorumunu yazar.

Yasal çerçeve — SPK III-37.1 Tebliğ'in medya ve elektronik ortamdaki yorumlara uygulanan
78-80. maddeleri esas alınarak:
  - Yönlendirici değildir: al/sat/tut, hedef fiyat, seviye yok; kişiye ya da gruba özel değildir.
  - Tahminler koşullu yazılır, iki yön de anılır; varsayımları açıklamada yazılıdır.
  - Kullanılan verilerin tarihi, kaynakları (haber kaynakları dahil) ve güncelleme sıklığı belirtilir.
  - Yapay zekâyla üretildiği görselde ve açıklamada açıkça yazılır.
  - Açıklamada "yatırım danışmanlığı kapsamında değildir" standart uyarısı yer alır.
Rakamları görsel kod tarafından yazılır, yorum metninde rakam bulunmasına izin verilmez (uydurma
seviye/hedef çıkmasın). Kurum ve olay adları (Fed, TCMB, seçim, gümrük vergisi…) yalnızca haftanın
gelişmeleri özetinde geçiyorsa kullanılabilir; özet yoksa hiç kullanılamaz.

Siyasi gelişmeler (Rıdvan, 6 Kasım 2026: "pazar yorumlarında siyasi gelişmelerin de göz önünde bulundurulmasını
istiyorum. Kanunlara uyacak şekilde."; "Uluslararası siyaset dahil, Amerika"; Türkiye iç siyaseti kur etkisi üzerinden,
"Onaylıyorum"; isimler "Kurum adıyla"; "Reels'te de olsun"; karar notu Projede claude/pazar-siyaset.md):
  - Yalnız gümüşe, dolara ya da dolar/TL'ye olası etkisiyle, temkinli dille ve haber özetindeki kaynağa dayanarak
    (TCK 217/A: kaynaksız olay yok).
  - Kişi ve parti adı yok, kurum adı var (SIYASI_ADLAR denetimi); hükümet, parti ya da kişi hakkında görüş yok.
  - Türkiye'de oy verme günü pazara denk gelirse (298 sayılı Kanun md. 80: o gün 18:00'e kadar seçimle ilgili haber,
    tahmin ve yorum yasak) seçimle ilgili hiçbir şey yazılmaz, açıklamada nedeni yazılır (Rıdvan: "1 ama nedeni
    yazmalı"; SECIM_NOTU). Oy günü haber taramasının bayrağından ya da SECIM_GUNLERI listesinden anlaşılır.
  - Zorunluluk (Rıdvan, 8 Kasım 2026: 8 Kasım yorumunda özette iki siyasi madde vardı, model kullanmadı, "Siyasi yorum
    neden çıkmadı"; 9 Kasım "Başla"): özette gerçek bir siyasi madde varsa (siyasi_maddeler) model girdisine
    "siyasi_gelisme_var": true yazılır; en az bir vadede etkisi anılmalı ve "Haftanın gelişmeleri" sayfasında bir
    "Siyaset" konulu (okura GÜNDEM başlığıyla görünür; Türkiye'deki gelişme için siyasi sözlü TÜRKİYE) maddesi olmalı. Sesli Reels vade metnini okuduğu için
    siyaset Reels'te de duyulur. Yine çıkmazsa yalnız uyarı yazılır, paylaşım durmaz (yeniden istek yok: kredi).
    Oy gününde zorunluluk uygulanmaz. Siyasi haber bulunamayan hafta siyaset çıkmaz; bu doğru davranış.

Türkiye maddesi (Rıdvan, 29 Kasım 2026 11:39, seçenek "A"; 29 Kasım yorumunda hiç Türkiye maddesi çıkmamıştı): 4 madde
sınırı kalır, "Haftanın gelişmeleri" sayfasında her hafta bir "Türkiye" konulu madde zorunludur. O hafta Türkiye'de
haber yoksa madde yaklaşan Türkiye takvimini anlatır (enflasyon açıklaması, TCMB toplantısı gibi; rakam ve tarih yok).
Haber taraması "Türkiye" bölümünde önümüzdeki ~2 haftanın takvimini "Takvim:" satırlarıyla verir (turkiye_maddeleri).
İnce ayar İ+ (Rıdvan, 30 Kasım 2026 14:35: "talep ve arz konusu çok önemli olursa ne olacak. buradaki kaybımız ne?";
15:09: "önemli bir karar bu nedenle bir kere daha gözden geçir · Önerim İ+ uygun"; Claude önerisi; bağımsız denetimden
sonra TCMB/TÜİK tespiti metinden değil sabit tarih listesinden): Türkiye maddesi yalnız KAYDA DEĞER bir Türkiye gelişmesi
varsa zorunludur (turkiye_degerlendir, kodla):
  - haftanın penceresinde (bugün ve önceki 6 gün) TCMB_PPK_GUNLERI, TCMB_ENFLASYON_RAPORU_GUNLERI ya da TÜİK TÜFE günü
    (TUIK_TUFE_GUNLERI; listede olmayan ayda kural: ayın 3'ü, hafta sonuysa pazartesi) varsa VE özetin "Türkiye"
    bölümünde kaynaklı, takvim olmayan bir Türkiye satırı varsa (olayı anıp anmadığına bakılmaz; olay var ama böyle
    satır yoksa yedek + uyarı: tarama olayı kaçırdı);
  - dolar/TL'de haftalık mutlak TURKIYE_KUR_ESIGI (%1) ve üstü değişim (botun ECB kurundan; kur bayatsa ölçüt uygulanmaz;
    özette kaynaklı kur satırı da olmalı);
  - kuru etkileyen Türkiye siyasi gelişmesi (siyasi_maddeler "turkiye"; oy gününde bu dal zorunluluk doğurmaz).
O zaman modele "turkiye_maddesi_zorunlu": true ve "turkiye_kayda_deger" gider (kural 14a), madde kırpmada (zorunlu siyasi
maddeyle birlikte) korunur, çıkmazsa yalnız uyarı (turkiye_eksikleri; paylaşım durmaz, yeniden istek yok). Her zaman tek
Türkiye maddesi: birden fazla kayda değer gelişme varsa (ör. TCMB kararı ve Türkiye siyasi gelişmesi) model gram fiyat
için daha önemli olanı maddeye yazar, öbürünü bir vadenin "durum" ya da "seyir" alanında anar. Değilse
sıradan Türkiye haberi ve "Takvim:" satırları yedektir ("turkiye_maddesi_yedek", kural 14b): model 4 yeri bu haftanın
belirgin gelişmeleriyle doldurursa Türkiye maddesi girmez, bir madde zayıfsa ya da 3 maddede kaldıysa girer. Yedekte
kırpmada korunmaz, uyarı yok; iş akışı günlüğüne yalnız bir bilgi satırı düşer ("Türkiye maddesi bu hafta yer buldu / yer
bulmadı (yedek; …)"). Sayım yapılmaz; günlükteki satır okunarak görülebilir. TCMB listeleri yılda bir güncellenir; bir
TCMB listesinin kapsamı TAKVIM_BAKIM_GUN gün içinde bitiyorsa her pazar ::warning:: düşer (takvim_bakim_uyarisi). TÜİK için
kural yedeği olduğundan uyarı yok.

Yapay zekâ: Anthropic Claude API (ANTHROPIC_API_KEY), Claude Opus 5.6, "ekstra yüksek" (xhigh) çaba
(14 Ekim 2026, Rıdvan'ın isteği; 25 Aralık 2026'da 5.5'ten 5.6'ya; 5.6 yanıt veremezse 5.5 yedek). Haftada 2 çağrı + birkaç web araması. Yanıtlar akışla (streaming)
alınır: yüksek çabada düşünme uzun sürebilir, akış bağlantının boşta kalıp kopmasını önler.
"""
import json
import os
import re
import sys
from datetime import date, timedelta
from urllib.parse import urlparse

ONS_GRAM = 31.1034768
API_URL = "https://api.anthropic.com/v1/messages"
# Pazar yorumu Claude Opus 5.6 ile, "ekstra yüksek" (xhigh) çabayla yazılır (çaba: 14 Ekim 2026, Rıdvan). Kural:
# Fable'ın altındaki en üst model; yeni Opus aynı fiyattaysa geçilir (Rıdvan, 22 ve 25 Aralık 2026).
# Değiştirmek için GitHub → Variables: YZ_MODEL (model), YZ_CABA (low/medium/high/xhigh/max).
MODEL = os.environ.get("YZ_MODEL", "").strip() or "claude-opus-5-6"
# Asıl model hata verirse ya da yanıtı tamamlamazsa aynı istek bir kez bununla yapılır: pazar paylaşımı yeni model
# yüzünden durmaz. Yorum kurallara uymazsa yine en çok 3 kez istenir (yz_yorum); üçüncüsü de bu modelle.
YEDEK_MODEL = "claude-opus-5-5"
CABA = os.environ.get("YZ_CABA", "").strip() or "xhigh"
# Opus 5.5 ve 5.6'da düşünme (thinking) her zaman açık ve düşünme tokenları max_tokens'a dahil. Sınır düşük
# kalırsa model yanıtı yazmadan kesilir (stop_reason: max_tokens; 14 Ekim 2026 Sonnet denemesi).
# Belgeler yüksek çabada 64k ile başlamayı öneriyor. Gerçek maliyet kullanılan tokena göredir.
YANIT_SINIRI = 64000
# Bir çağrı için en uzun bekleme (sn). Akışta sunucu ara ara "ping" gönderir; bu süre iki parça
# arasındaki en uzun sessizliktir, çağrının toplam süresi değil.
ZAMAN_ASIMI = 600

HASHTAG = "#gümüş #gümüşrehberi #gümüşfiyatları #değerlimetaller #emtia"

# pencere: gün; esnek: kayıt kısaysa eldeki en uzun süreyle (en az 3 gün; ilk hafta salı→cuma) hesaplanır
VADELER = [
    {"anahtar": "kisa", "ad": "Kısa vade", "ufuk": "1–4 hafta", "pencere": 28, "etiket": "Son 4 hafta", "esnek": True},
    {"anahtar": "orta", "ad": "Orta vade", "ufuk": "1–6 ay", "pencere": 91, "etiket": "Son 3 ay", "esnek": False},
]

# Orta vadenin 3 aylık geçmişini ~Ocak 2027'ye kadar MetalCharts Starter planı karşılar (17 Ekim 2026'da alındı;
# 11 Ocak 2027 hatırlatmasıyla iptal edilir, sonra kendi kayıtlarımız — 13 Ekim 2026'dan beri — yeter).


def vade_metni(vadeler):
    """"kısa ve orta vade"."""
    adlar = [v["ad"].split()[0].lower() for v in vadeler]
    return (", ".join(adlar[:-1]) + " ve " + adlar[-1] if len(adlar) > 1 else adlar[0]) + " vade"


def vade_basligi(vadeler):
    m = vade_metni(vadeler)
    return m[0].upper() + m[1:]


# Ağır basan yön (14 Ekim 2026, Rıdvan: "fazla nötr; ağır basan bir taraf olmalı, sonuç yine yasalara uygun").
# Her vade için model yükseliş ya da düşüş seçer (yatay/belirsiz seçeneği yok) ve gücünü dürüstçe belirtir.
YONLER = ("yükseliş", "düşüş")
GUCLER = ("zayıf", "orta", "belirgin")
# Güç etiketi (25 Ekim 2026 yasal inceleme 18: "belirgin eğilim" kesinlik tonu taşıyordu; tanımlayıcı dil, önizleme
# 28 Ekim 2026). Eski etiketler main.onceki_yorum'da hâlâ okunur (yön değişikliği satırı için).
GUC_ADI = {"zayıf": "zayıf işaret", "orta": "orta güçte işaret", "belirgin": "güçlü işaret"}

# Kelime sınırları (görselde büyük yazı sığsın diye). Model açıklamada bunları görür; kod biraz pay bırakır.
SINIR = {"ozet": 5, "durum": 18, "seyir": 26, "izlenecek": 8}
PAY = {"ozet": 1, "durum": 4, "seyir": 5, "izlenecek": 3}

# Yön değişikliği (25 Ekim 2026 yasal denetimi; SPK III-37.1 md. 78/2-c): bir vadede ağır basan yön önceki pazar
# yorumundakinden farklıysa değişiklik, gerekçesi ve önceki yorumun tarihi açıkça yazılır (görselde AĞIR BASAN altında,
# açıklamada, sesli okumada). Önceki yön Instagram'daki son pazar yorumunun açıklamasından okunur (main.onceki_yorum);
# model gerekçeyi "degisim" alanına yazar, yön aynıysa boş bırakır.
DEGISIM_SINIRI = 14
DEGISIM_PAY = 3

# Yönlendirici, kesinlik bildiren ya da abartılı ifadeler; rakamlar.
YASAK = [
    (r"\b(al|alın|alınız|almalı|almak|sat|satın|satınız|satmalı|satmak|tut|tutun|tutmalı|tutmak)\b", "al/sat/tut"),
    (r"\b(ekleyin|azaltın|biriktirin|değerlendirin|bekleyin|kaçırmayın|girin|çıkın)\b", "okura emir"),
    (r"fırsat", "fırsat"), (r"hedef", "hedef"), (r"direnç", "direnç"), (r"destek seviye", "destek seviyesi"),
    (r"\bstop", "stop"), (r"kesin", "kesinlik"), (r"garanti", "garanti"), (r"mutlaka", "kesinlik"),
    (r"kaçırma", "kaçırma"), (r"tavsiye", "tavsiye"), (r"öneri|öner", "öneri"), (r"portföy", "portföy"),
    (r"pozisyon", "pozisyon"), (r"kazandır|kazanç", "kazanç vaadi"), (r"yatırım yap", "yatırım çağrısı"),
    (r"patla|uçuş|roket|çakıl|çöküş|çöker", "abartı"),
    (r"\d", "rakam"), (r"%", "yüzde işareti"), (r"\byüzde", "yüzde"), (r"baz puan", "baz puan"),
]

# Güncel olay ve kurum adları: yorumda ancak haftanın gelişmeleri özetinde (aynı gruptan bir ifade)
# geçiyorsa kullanılabilir. Özet yoksa hiçbiri kullanılamaz (model bunları bilemez, uydurmasın).
# (Faiz beklentisi, enflasyon, istihdam, sanayi talebi gibi genel etkenler serbest; bunlar olay değil.)
OLAY_GRUPLARI = {
    "merkez bankası": [r"\bfed\b", r"federal rezerv", r"merkez bankas", r"\btcmb\b", r"\becb\b"],
    "seçim": [r"seçim"],
    "savaş / çatışma": [r"savaş", r"ateşkes", r"çatışma", r"saldırı"],
    "ticaret / yaptırım": [r"gümrük", r"tarife", r"yaptırım"],
    "siyaset": [r"abd yönetim", r"beyaz saray", r"kongre", r"hükümet", r"meclis", r"\btbmm\b", r"cumhurbaşkan",
                r"başkanlık", r"siyasi", r"jeopolitik", r"referandum"],
}

# Kişi ve parti adları hiçbir alanda yazılmaz, haber özetinde geçse de (Rıdvan, 6 Kasım 2026: "Kurum adıyla").
# Yazılırsa yorum yeniden istenir; haber maddesi atılır. Liste bir güvence; asıl kural modelin talimatında.
SIYASI_ADLAR = [
    r"trump", r"biden", r"harris", r"\bvance", r"powell", r"warsh", r"hassett", r"bessent", r"lagarde",
    r"erdoğan", r"şimşek", r"karahan", r"bahçeli", r"imamoğlu", r"kılıçdaroğlu", r"putin", r"zelensk", r"netanyahu",
    r"xi jinping", r"\bxi\b", r"cumhuriyetçi", r"demokratlar", r"demokrat parti", r"\bakp\b", r"ak parti",
    r"\bchp\b", r"\bmhp\b", r"iyi parti", r"dem parti", r"yeniden refah",
]

# Türkiye'de oy verme günleri (seçim ve halk oylaması). Haber taraması da bayrak verir (TURKIYE_OY_GUNU satırı);
# biri yeterli. Yeni seçim tarihi YSK'ca ilan edilince buraya eklenir.
SECIM_GUNLERI = set()   # ör. {date(2028, 5, 14)}
SECIM_NOTU = ("Bugün Türkiye'de oy verme günü olduğu için seçim yasakları gereği (298 sayılı Kanun md. 80) "
              "seçimle ilgili gelişmelere bu yorumda yer verilmemiştir.")

# Siyasi gelişme zorunluluğu (Rıdvan, 8–9 Kasım 2026; modül açıklaması). Özetin "Siyaset" bölümündeki her gerçek satır ve
# "Türkiye" bölümünde siyasi söz geçen satırlar siyasi madde sayılır; "bulunamadı" satırları sayılmaz.
# Başlık metni (# ve * işaretleri atıldıktan sonra): "5. Siyaset", "5) Siyaset", "Siyaset" (denetim K17: "5)" biçimi)
SIYASET_BOLUMU = r"^(\d+\s*[.)]?\s*)?siyaset"
TURKIYE_BOLUMU = r"^(\d+\s*[.)]?\s*)?türkiye"
NUMARALI_BASLIK = r"^\d+\s*[.)]"            # "6. Daha uzun dönem", "6) Daha uzun dönem": her zaman yeni ana bölüm
BULUNAMADI = r"bulunamadı|bulunamadi|gelişme yok|haber yok|bilgi yok|yer almadı|rastlanmadı"
# Türkiye bölümündeki yaklaşan takvim satırları "Takvim:" ile başlar (Rıdvan, 29 Kasım 2026 "A"; turkiye_maddeleri).
# Takvim satırı siyasi madde sayılmaz: siyaset zorunluluğu (9c) yalnız olmuş gelişmeler içindir.
TAKVIM_SATIRI = r"^(yaklaşan\s+)?(türkiye\s+)?takvim[\s*]*:"
# Oy gününde Türkiye maddesi seçimle ilgili olamaz (9b); bu sözler geçen satır o gün Türkiye maddesine dayanak sayılmaz.
OY_GUNU_SOZLERI = r"seçim|sandık|\boy\b|aday|referandum|halk oylama"
# İ+ (Rıdvan, 30 Kasım 2026 15:09 "Önerim İ+ uygun"): kayda değer Türkiye gelişmesi kodla tespit edilir (turkiye_degerlendir).
# Haftalık dolar/TL değişimi (botun ECB kuru, cuma–cuma) mutlak bu eşik ya da üstüyse kurda belirgin hareket sayılır.
# Claude önerisi: %1 (ECB'ye göre 16 Ağustos–29 Kasım 2026 pazarlarında haftalık değişim %0,30–0,72 arasındaydı; eşik
# sıradan haftalarda tetiklenmez, ani kur oynaklığında tetiklenir; bkz. önizleme 58p). Tek yerde değiştirilir.
TURKIYE_KUR_ESIGI = 1.0
# TCMB ve TÜİK olay günleri (SECIM_GUNLERI deseni; bağımsız denetim 30 Kasım 2026: metinden tespit yanlış negatif ve yanlış
# pozitif veriyordu). Yalnız resmî takvimden doğrulanan günler. Kaynaklar: PPK ve Enflasyon Raporu — 2026 için
# tcmb.gov.tr "Para Politikası Kurulu Toplantıları ve Rapor Takvimi" sayfası (30 Kasım 2026'da okundu); 2027'nin tamamı
# için TCMB 2027 Para Politikası metni (18 Aralık 2026), Ek 2; ayrıca foreks.com ve endeks24.com haberleri (21 Aralık
# 2026'da okundu); TÜFE — TÜİK 2026 Ulusal Veri Yayımlama Takvimi
# (foreks.com haberi, 1 Ocak 2026; Eylül, Ekim ve Kasım açıklamaları haberlerle de doğrulandı). TÜİK 2027 takvimi yıl
# başında yayımlanır; yayımlanınca eklenecek.
TCMB_PPK_GUNLERI = {date(2026, 1, 22), date(2026, 3, 12), date(2026, 4, 22), date(2026, 6, 11), date(2026, 7, 23),
                    date(2026, 9, 10), date(2026, 10, 22), date(2026, 12, 10),
                    date(2027, 1, 21), date(2027, 3, 18), date(2027, 4, 22), date(2027, 6, 10),
                    date(2027, 7, 22), date(2027, 9, 16), date(2027, 10, 21), date(2027, 12, 16)}
TCMB_ENFLASYON_RAPORU_GUNLERI = {date(2026, 2, 12), date(2026, 5, 14), date(2026, 8, 13), date(2026, 11, 12),
                                 date(2027, 2, 11), date(2027, 5, 13), date(2027, 8, 12),
                                 date(2027, 11, 18)}
TUIK_TUFE_GUNLERI = {date(2026, 1, 5), date(2026, 2, 3), date(2026, 3, 3), date(2026, 4, 3), date(2026, 5, 4),
                     date(2026, 6, 5), date(2026, 7, 3), date(2026, 8, 3), date(2026, 9, 3), date(2026, 10, 5),
                     date(2026, 11, 3), date(2026, 12, 3)}
TURKIYE_OLAY_LISTELERI = (("TCMB faiz kararı", TCMB_PPK_GUNLERI), ("TCMB Enflasyon Raporu", TCMB_ENFLASYON_RAPORU_GUNLERI),
                          ("TÜİK enflasyon verisi", TUIK_TUFE_GUNLERI))
# TÜFE günü listede olmayan aylarda kural yedeği (denetim Ö4): ayın 3'ü; cumartesi/pazarsa pazartesi (tufe_gunu).
# Bir TCMB listesinin (PPK, Enflasyon Raporu) kapsamı bu kadar gün içinde bitiyorsa her pazar ::warning:: (yıllık bakım)
TAKVIM_BAKIM_GUN = 14
# Olay haftası tarih listesinden kesin bilinir: özetin Türkiye bölümünde en az bir kaynaklı, takvim olmayan satır varsa
# zorunluluk doğar; satırın olayı anıp anmadığına bakılmaz (#58 sadeleştirme, 30 Kasım 2026: metin eşleşmesi her
# daraltmada yaygın TÜFE cümlelerini kaçırıp bayrağı düşürüyordu). Hangi satırın yazılacağını model seçer (kural 14a).
# Kur ölçütünün kayda değer gelişme adı (turkiye_degerlendir ve yz_yorum; istemin 14a listesinde de aynı söz geçer)
KUR_KAYDA_DEGER = "dolar/TL'de belirgin haftalık hareket"
# Haftalık kur ölçütü için kaynaklı kur satırı: dolar/TL ya da kur hareketi sözü ("kurul", "rezerv" yakalanmaz)
KUR_SOZU = r"dolar\s*/\s*tl|dolar/türk lirası|\bkur(u|un|una|a|da|daki|lar|ları)?\b|türk lirası|\blira\b|\btl\b"
TURKIYE_SIYASI = [r"siyas", r"hükümet", r"seçim", r"cumhurbaşkan", r"meclis", r"\btbmm\b", r"parti", r"kabine",
                  r"referandum", r"muhalefet", r"anayasa", r"koalisyon"]
# Yorumun vade alanlarında siyasi gelişmenin izi: bunlardan biri geçmeli (kurum adları ve olay sözleri)
SIYASET_IZLERI = (OLAY_GRUPLARI["siyaset"] + OLAY_GRUPLARI["seçim"] + OLAY_GRUPLARI["savaş / çatışma"]
                  + OLAY_GRUPLARI["ticaret / yaptırım"]
                  + [r"siyas", r"abd yönetimi", r"bütçe", r"jeopolit", r"ticaret anlaşmazl", r"ticaret gerilim",
                     r"bağımsızlı", r"ara seçim", r"\bkongre"])

SISTEM = """Sen bir Instagram hesabı için her pazar gram gümüşün kısa ve orta vadeli görünümünü yazan bir yapay zekâsın. Yazdıkların görselde büyük puntoyla gösterilecek ve "yapay zekâ yorumudur, yatırım tavsiyesi değildir" uyarısıyla yayımlanacak.

Dayanakların iki tanedir ve ikisini birlikte kullan:
- Fiyat ve kur verileri (JSON): botun günlük kayıtları, pazar günü alınan haftalık kapanış, haftalık kapanışlar, aylık dolar/TL.
- "haftanin_gelismeleri": bu sabah web aramasıyla derlenmiş, kaynaklı haber özeti (haftanın gelişmeleri, önümüzdeki haftanın takvimi, uzun dönem bağlam).

Kurallar (hepsine uy):
1. Yalnızca bu iki dayanakta yazanlara dayan. Özette geçmeyen olay, kurum, kişi, karar ya da veriden söz etme. Özet yoksa güncel olaylardan, kurum adlarından hiç söz etme.
2. Fiyat verileri ile haber özeti çelişirse fiyat verilerini esas al (görselde onlar gösteriliyor).
3. Haberleri kendi cümlelerinle, çok kısa an; alıntı yapma, kaynak adı yazma. Bir gelişmenin fiyata etkisini kesin bir neden gibi değil, "etkili olmuş olabilir" gibi temkinli yaz.
4. Yönlendirme yapma: al, sat, tut, ekle, azalt, bekle, fırsat, hedef fiyat, destek/direnç seviyesi, stop, portföy, pozisyon gibi ifadeler kullanma. Okura ne yapması gerektiğini söyleme, emir kipi kullanma, okura hitap etme.
5. Kesinlik bildirme: "kesin, garanti, mutlaka, kesinlikle" yok. Olası seyri koşullu yaz ("... sürerse", "... durumunda").
6. Hiç rakam, yüzde, baz puan, tarih yazma; sayıları yazıyla da yazma. Sayılar görselde ayrıca gösteriliyor. "Üç ay", "bir yıl", "önümüzdeki hafta" gibi süreleri yazıyla yazabilirsin.
7. Abartılı, heyecanlı dil yok (patlama, uçuş, çöküş, roket gibi). Sakin, sade, günlük Türkçe; Türkçe karakterleri doğru kullan.
8. Gram gümüşün TL fiyatı ons gümüş (dolar) ile dolar/TL'nin çarpımından gelir; hareketin onstan mı kurdan mı geldiğini ayırt etmeye çalış.
9. Vadelere göre ağırlık: kısa vadede bu haftanın fiyat hareketi, haftanın gelişmeleri ve önümüzdeki haftanın takvimi; orta vadede son aylardaki eğilim, faiz beklentileri, kur ve arz-talep gibi yapısal etkenler.
9a. Siyasi gelişmeler (ABD ve uluslararası siyaset, Türkiye'deki siyasi gelişmeler) özette geçiyorsa yorumda dikkate al: yalnız ons gümüşe, dolara ya da dolar/TL'ye olası etkisiyle, temkinli an. Türkiye'deki siyasi gelişmeleri yalnızca dolar/TL üzerinden gram fiyata olası etkisiyle yaz. Kişi ve parti adı yazma; kurum adı kullan ("ABD yönetimi", "hükümet", "Fed", "TCMB"). Hükümet, parti, siyasetçi ya da ülke hakkında görüş, övgü ya da eleştiri yazma; seçim sonucu tahmin etme; taraf tutma, olgusal ve tarafsız kal.
9c. Girdide "siyasi_gelisme_var": true ise özette gerçek bir siyasi gelişme var demektir ve bunu yazmak ZORUNLUDUR: en az bir vadenin "durum" ya da "seyir" alanında o gelişmenin ons gümüşe, dolara ya da dolar/TL'ye olası etkisini kurum adıyla ve temkinli dille an (ağır basan yönü değiştirmek zorunda değilsin; etkisi küçükse küçük olduğunu söyle), ve "haberler" listesine o gelişmeyi anlatan bir madde koy ("Siyaset" konusuyla; Türkiye'deki siyasi gelişme "Türkiye" konusuyla; bu madde kural 14a'daki Türkiye maddesi sayılır, aynı hafta TCMB ya da TÜİK gelişmesi de varsa 14a'ya bak: tek "Türkiye" maddesi yazılır). Gerekirse daha az önemli bir haber maddesini çıkar. Diğer bütün kurallar (9a, 3, 4, 5, 6) burada da geçerlidir.
9b. Girdide "turkiye_oy_gunu": true ise bugün Türkiye'de oy verme günüdür: seçim, aday, parti, oy ya da sandıkla ilgili hiçbir şey yazma (yasal yayın yasağı); haberlerde de seçim maddesi seçme.
10. Bir vade için fiyat kaydı yetersizse (veri_yeterli: false) bu, görselde ayrıca not olarak yazılır; "durum" alanında kayıtların kısa olduğunu tekrarlama. O vadeyi özetteki uzun dönem bağlam ve kur verisiyle, daha temkinli yaz.
11. Her vade için ağır basan yönü seç: "yükseliş" ya da "düşüş". Yatay, nötr ya da belirsiz seçeneği yok; okur net bir değerlendirme görmeli. Yönü dayanaklardaki ağırlığa göre seç, keyfi seçme. Etkenler karışıksa biraz daha ağır basan tarafı seç ve gücünü "zayıf" yaz; gücü dürüstçe belirle ("zayıf", "orta", "belirgin"). Ağır basan yön bir değerlendirmedir: kesinlik, hedef ya da al-sat önerisi değildir.
12. "ozet" ve "seyir" ağır basan yönle uyumlu olsun, ikisini dengeleyip nötr bir sonuca bağlama. "seyir"de önce ağır basan yönü ve nedenini koşullu yaz, sonra karşı yönü kısa bir risk olarak an.
13. Girdide "onceki_yorum" varsa her vadenin önceki pazar yorumundaki ağır basan yönü oradadır. Yönü yine dayanaklara göre seç; önceki yorum seni bağlamaz. Bir vadede yön değiştiyse o vadenin "degisim" alanına değişikliğin nedenini yaz: o yorumdan bu yana verilerde ya da haberlerde ne değişti, tek cümle, en fazla 14 kelime; önceki değerlendirmeyi savunma, "geçen hafta" diye başlama. Yön aynıysa ya da "onceki_yorum" yoksa "degisim" boş metin olsun.

Her vade için alanlar:
- yon: ağır basan yön, "yükseliş" ya da "düşüş".
- guc: ağır basan yönün gücü, "zayıf", "orta" ya da "belirgin".
- ozet: kapakta görünen çok kısa başlık, en fazla 5 kelime; ağır basan yönü yansıtsın.
- durum: verilerde ve haberlerde ne görülüyor, en fazla 18 kelime, tek cümle.
- seyir: koşullu olası seyir; önce ağır basan yön, sonra karşı yön kısa risk olarak; en fazla 26 kelime.
- izlenecek: izlenecek etkenler, en fazla 8 kelime, cümle değil.
- degisim: yalnız yön önceki yorumdakinden farklıysa değişikliğin nedeni, en fazla 14 kelime; değilse boş metin.

Ayrıca "haberler" listesi (kaydırmalı gönderinin son sayfası "Haftanın gelişmeleri"):
14. "haftanin_gelismeleri" özetinden bu haftanın gümüş için en önemli 3 ya da 4 gelişmesini seç; "turkiye_maddesi_zorunlu": true ise biri mutlaka "Türkiye" konulu maddedir (kural 14a), "turkiye_maddesi_yedek": true ise kural 14b'ye bak; "siyasi_gelisme_var": true ise biri mutlaka siyasi gelişmedir (kural 9c). Her madde yalnızca olanı anlatır: yorum, tahmin, fiyata etki ya da değerlendirme yazma (onlar vade sayfalarında). Özette geçmeyen hiçbir şeyi yazma. Kurallar 3–7 burada da geçerli: kendi cümlelerin, alıntı yok, rakam ve tarih yok (gerekirse "beklentinin üzerinde", "geriledi" gibi yön bildir), emir ve abartı yok. Aynı konuyu iki kez yazma.
14a. Girdide "turkiye_maddesi_zorunlu": true ise bu hafta Türkiye'de kayda değer bir gelişme var; hangisi olduğu "turkiye_kayda_deger" listesinde (TCMB faiz kararı, TCMB Enflasyon Raporu, TÜİK enflasyon verisi, dolar/TL'de belirgin haftalık hareket, kuru etkileyen Türkiye siyasi gelişmesi). "haberler" listesinde bir "Türkiye" konulu madde ZORUNLUDUR: "turkiye_kayda_deger" listesindeki gelişmeyi anlatan satır özetin "Türkiye" bölümünde varsa maddeyi o satırdan yaz; yoksa "Türkiye" bölümündeki en önemli kaynaklı, takvim olmayan satırdan yaz. Özette olmayan hiçbir şeyi yazma, gelişmeyi uydurma. Madde bu haftanın gelişmesini anlatır, yaklaşan takvimi değil. Her zaman yalnız bir "Türkiye" maddesi olur: listede birden fazla gelişme varsa gram fiyat için daha önemli olanı maddeye yaz, öbürünü (ya da öbürlerini) bir vadenin "durum" ya da "seyir" alanında temkinli dille an. Siyasi gelişme maddeye girmezse 9c'nin vade yükümlülüğü yine geçerlidir; TCMB ya da TÜİK gelişmesi özette geçiyor ama maddeye girmezse aynı biçimde vade metninde anılır; özette geçmiyorsa vade metninde de anma. Toplam yine 3 ya da 4 madde: gerekirse daha az önemli bir haber maddesini çıkar.
14b. Girdide "turkiye_maddesi_yedek": true ise bu hafta Türkiye'de kayda değer gelişme yok; özetin "Türkiye" bölümündeki sıradan satırlar (ör. kurda hafif hareket, beklenti anketi) ve "Takvim:" satırları yedektir. Önce haftanın gümüş için en önemli gelişmelerini seç (zorunlu siyasi madde dahil):
- Seçtiğin 4 maddenin hepsi belirginse Türkiye maddesi yazma. Belirgin: bu hafta ons gümüşü, doları ya da gümüş talebini açıkça hareket ettiren gelişme; ör. gümüşün haftalık sert düşüşü ya da yükselişi ve nedeni, faiz beklentisini değiştiren Fed kararı ya da ABD verisi, hafta boyunca süren güçlü fon girişi ya da çıkışı, büyük bir arz kesintisi, zorunlu siyasi madde.
- Seçtiklerinden biri zayıfsa ya da özetten yalnız 3 madde çıkarabildiysen bir "Türkiye" maddesi yaz (zayıf maddenin yerine ya da 4. madde olarak): o bölümdeki sıradan Türkiye haberi ya da yaklaşan takvim, okur için hangisi daha bilgilendiriciyse. Zayıf: etkisi küçük, tek günlük ya da yan konu; ör. yalnız bir işlem gününe ait hareket, başka bir maddeyi tekrar eden bilgi, beklentiye yakın gelip fiyatı oynatmayan veri, gümüşle bağı dolaylı açıklama, genel takvim hatırlatması.
- Takvim maddesi neyin açıklanacağını ya da toplanacağını söyler, zamanını rakam ve tarih yazmadan ("önümüzdeki hafta", "ay ortasında" gibi), ör. "Aylık enflasyon verisi önümüzdeki hafta açıklanacak." ya da "TCMB faiz kararını ay ortasında açıklayacak."; beklenti, tahmin ya da olası etki yazmaz. Konusu "Önümüzdeki hafta" değil "Türkiye"dir.
14c. Türkiye maddesinde (14a ve 14b) kurallar 1, 3–7, 9a ve 15 de geçerlidir. "turkiye_oy_gunu": true ise Türkiye maddesi seçimle ilgili olamaz (kural 9b); kur, TCMB ya da enflasyon olabilir.
15. Her madde: konu ("Gümüş", "Dolar ve faiz", "Talep ve arz", "Türkiye", "Siyaset", "Önümüzdeki hafta"; "Siyaset" ABD ve uluslararası siyasi gelişmeler içindir, Türkiye'deki gelişmeler ve yaklaşan Türkiye takvimi "Türkiye" konusuna), metin (tek cümle, en fazla 14 kelime) ve kaynak (özette o bilginin yanında "(kaynak: …)" içinde yazan alan adlarından biri, ör. "kitco.com"; yalnızca alan adı).
16. Özet yoksa ("YOK — …") "haberler" boş liste olsun."""

# "Haftanın gelişmeleri" sayfası (Rıdvan, 30 Ekim 2026: pazar yorumunu uzatmak yerine kaydırmalıya 4. sayfa, "1").
# Haber taramasının özetinden 3–4 kısa madde; yorum katılmaz, her maddede kaynak alan adı görünür. Model aynı çağrıda
# yazar (ek istek yok). Maddeler denetimden geçmezse sayfa düşer, yorum yine yayımlanır (haberler_ayikla).
HABER_KONULARI = ("Gümüş", "Dolar ve faiz", "Talep ve arz", "Türkiye", "Siyaset", "Önümüzdeki hafta")
HABER_KONU_BASLIK = {"Gümüş": "GÜMÜŞ", "Dolar ve faiz": "DOLAR VE FAİZ", "Talep ve arz": "TALEP VE ARZ",
                     "Türkiye": "TÜRKİYE", "Siyaset": "GÜNDEM", "Önümüzdeki hafta": "ÖNÜMÜZDEKİ HAFTA"}
# İç konu adı "Siyaset" (model kuralları ve denetimler bununla çalışır); okura görünen ve okunan ad "Gündem"
# (Rıdvan, 9 Kasım 2026 19:10: "siyaset kelimesi beni de rahatsız etti. aslında bu sadece bir haber"; 19:12 "gündem").
HABER_KONU_OKUMA = {"Siyaset": "Gündem"}
# Sesli okumada konu adı cümleye katılır (#66; Rıdvan, 6 Aralık 2026 11:11: pazar Reels'i "Gündem:" başlığını
# "gerilim" diye okudu; 11:19 "A"): tek kelime + iki nokta, ardından gelen "gerginlik" ile karışmasın diye
# "Gündemde, Hürmüz Boğazı'ndaki …". Yalnız ses; ekrandaki GÜNDEM başlığı ve öbür konuların okunuşu ("Gümüş: …")
# değişmez. Kapatmak için kaydı silin: o konu yine "Gündem: …" diye okunur.
HABER_OKUMA_ONEK = {"Siyaset": "Gündemde, "}
HABER_SINIRI = 14
HABER_PAY = 3
HABER_EN_AZ, HABER_EN_COK = 3, 4


def sistem(vadeler=None):
    """Sistem talimatı (vadeler yalnızca kısa ve orta; parametre geriye uyum için)."""
    return SISTEM


def _vade_sema():
    alan = lambda a: {"type": "string", "description": f"en fazla {SINIR[a]} kelime"}
    ozellik = {"yon": {"type": "string", "enum": list(YONLER), "description": "ağır basan yön"},
               "guc": {"type": "string", "enum": list(GUCLER), "description": "ağır basan yönün gücü"},
               **{k: alan(k) for k in SINIR},
               "degisim": {"type": "string", "description": f"yalnız ağır basan yön geçen yorumdakinden farklıysa "
                           f"değişikliğin nedeni, en fazla {DEGISIM_SINIRI} kelime; değilse boş metin"}}
    return {"type": "object", "additionalProperties": False, "properties": ozellik, "required": list(ozellik)}


def _haber_sema():
    madde = {"type": "object", "additionalProperties": False,
             "properties": {"konu": {"type": "string", "enum": list(HABER_KONULARI)},
                            "metin": {"type": "string", "description": f"tek cümle, en fazla {HABER_SINIRI} kelime"},
                            "kaynak": {"type": "string", "description": "özette geçen kaynak alan adı"}},
             "required": ["konu", "metin", "kaynak"]}
    return {"type": "array", "items": madde,
            "description": f"{HABER_EN_AZ}–{HABER_EN_COK} madde; haber özeti yoksa boş liste"}


def sema(vadeler=None):
    vadeler = vadeler or VADELER
    return {"type": "object", "additionalProperties": False,
            "properties": {**{v["anahtar"]: _vade_sema() for v in vadeler}, "haberler": _haber_sema()},
            "required": [v["anahtar"] for v in vadeler] + ["haberler"]}


SEMA = sema()


# ---------------------------------------------------------------- haftanın gelişmeleri (web araması)

ARAMA_SINIRI = 8   # haftada en fazla 8 arama (~8 sent; 6 Kasım 2026 siyaset başlığıyla 6'dan)
# Forum ve sosyal medya sonuçları dışarıda kalsın; kalan sonuçlarda model haber ajanslarını ve
# resmi kurumları tercih eder.
ENGELLI_SITELER = ["reddit.com", "x.com", "twitter.com", "facebook.com", "instagram.com", "tiktok.com",
                   "youtube.com", "eksisozluk.com", "quora.com", "pinterest.com", "telegram.org", "t.me"]

# Web araması yalnızca bu sitelerde yapılır (haber ajansları, resmi kurumlar, tanınmış ekonomi basını).
# 14 Ekim denemesinde serbest aramada forex bonus ve hisse sinyal siteleri kaynak olarak çıktı; SPK III-37.1
# md. 78 yorumların güvenilir kaynaklara dayanmasını istiyor. Alt alan adları da dahildir (bigpara.hurriyet.com.tr).
# Liste boşaltılırsa yalnızca ENGELLI_SITELER uygulanır.
GUVENILIR_SITELER = [
    # dünya
    # reuters.com, apnews.com, ft.com, wsj.com, marketwatch.com Claude'un tarayıcısına kapalı: listede
    # olursa API isteği 400 ile reddeder (14 Ekim 2026). Kapanan bir site çıkarsa hata mesajı adını söyler.
    "bloomberg.com", "cnbc.com", "kitco.com", "fxstreet.com", "investing.com", "tradingeconomics.com", "mining.com", "cmegroup.com",
    # kurumlar
    "silverinstitute.org", "lbma.org.uk", "federalreserve.gov", "bls.gov", "bea.gov", "ecb.europa.eu",
    "tcmb.gov.tr", "tuik.gov.tr",
    # Türkiye
    "aa.com.tr", "bloomberght.com", "dunya.com", "ekonomim.com", "hurriyet.com.tr", "haberturk.com",
    "ntv.com.tr", "trthaber.com", "paraanaliz.com", "ekonomist.com.tr",
]

ARASTIRMA_SISTEM = """Sen bir piyasa haberleri araştırmacısısın. Bugün pazar; bir Instagram hesabında yayımlanacak gram gümüş yorumuna dayanak olacak haftanın gelişmelerini web aramasıyla derliyorsun.

Kurallar:
- Yorum yazma, tahmin yapma, tavsiye verme. Yalnızca kaynaklarda yazanları kendi cümlelerinle, kısaca özetle; alıntı yapma.
- Haber ajanslarını, resmi kurumların sitelerini ve tanınmış ekonomi basınını tercih et. Forum, sosyal medya, reklam ve "al-sat sinyali" sitelerini kullanma.
- Her madde tek cümle olsun ve olayın tarihini gün.ay olarak içersin. Rakamları kaynakta yazdığı gibi verebilirsin.
- Emin olamadığın ya da kaynağını bulamadığın hiçbir şeyi yazma; bir başlıkta bir şey bulamazsan "bulunamadı" yaz.
- Siyasi gelişmelerde tarafsız ol: kişi ve parti adı yerine kurum adı yaz ("ABD yönetimi", "hükümet", "Fed", "TCMB"); hükümet, parti ya da kişi hakkında değerlendirme yapma; yalnız olanı ve haberlerde anılan piyasa etkisini yaz. Söylenti ve doğrulanmamış iddia yazma.
- Toplam en fazla 380 kelime. Türkçe yaz."""


def _arastirma_istegi(bugun):
    pazartesi = bugun - timedelta(days=bugun.weekday())
    if bugun.weekday() >= 5:
        hafta = f"{pazartesi:%d.%m.%Y}–{pazartesi + timedelta(days=4):%d.%m.%Y}"
    else:                                   # hafta içi elle çalıştırılırsa son 7 gün
        hafta = f"{bugun - timedelta(days=7):%d.%m.%Y}–{bugun:%d.%m.%Y}"
    return f"""Bugün {bugun:%d.%m.%Y}. Değerlendirilecek hafta: {hafta}.

En fazla {ARAMA_SINIRI} aramayla şu başlıklarda bilgi derle ve aynı başlıklarla yaz:

## 1. Gümüş bu hafta
Ons gümüşün (XAG/USD) bu haftaki seyri ve haberlerde gösterilen nedenler; altın ve altın/gümüş paritesi.
## 2. Dolar ve faiz
ABD doları, Fed ve faiz beklentileri, bu hafta açıklanan önemli ABD verileri (enflasyon, istihdam).
## 3. Talep ve arz
Sanayi talebi (güneş paneli, elektronik, elektrikli araç), madencilik arzı, ETF ve stok hareketleri, Çin.
## 4. Türkiye
Dolar/TL'nin bu haftaki seyri; TCMB kararı ya da açıklaması, enflasyon verisi ve kuru etkileyebilecek siyasi gelişmeler (haberlerde kurla ilişkilendirilenler). Bu hafta Türkiye'de bunlardan bir şey bulamazsan tek satırda "Bu hafta: bulunamadı" yaz.
Ayrıca önümüzdeki iki haftanın Türkiye takvimi: TÜİK enflasyon açıklaması, TCMB faiz toplantısı (PPK), TCMB enflasyon raporu ya da piyasa katılımcıları anketi gibi, kurla ilişkili ve günü resmî olarak duyurulmuş takvim maddeleri. Her takvim maddesini ayrı satırda, satırın başına "Takvim:" yazarak ver (ör. "Takvim: TÜİK kasım ayı enflasyon verisini gün.ay'da açıklayacak."); başlık ya da kalın yazı kullanma. Kaynağını bulamadığın takvim maddesini yazma; hiç bulamazsan tek satırda "Takvim: bulunamadı" yaz.
## 5. Siyaset
ABD yönetiminin ve Kongre'nin piyasayı etkileyen kararları (gümrük vergisi, ticaret anlaşmazlıkları, bütçe, merkez bankası bağımsızlığı) ve uluslararası siyasi gelişmeler (savaş, ateşkes, yaptırım, seçim sonuçları); yalnız haberlerde gümüş, altın, dolar ya da emtia piyasalarıyla ilişkilendirilenler.
## 6. Daha uzun dönem
Gümüşün son üç ay ve son bir yıldaki genel eğilimi; kurumların (ör. The Silver Institute) arz-talep görünümü.
## 7. Önümüzdeki hafta
Gümüşü ve doları etkileyebilecek, takvimde olan veri açıklamaları, toplantılar ve siyasi takvim.

1–5. başlıklarda yalnızca bu haftaya ait, 6. başlıkta son üç ay içinde yayımlanmış kaynakları kullan. 4. başlığın "Takvim:" satırlarında kurumların resmî takvim sayfaları (tcmb.gov.tr, tuik.gov.tr) ya da yakın tarihli haberler de kullanılabilir.

En sona, ayrı bir satıra, başka hiçbir şey eklemeden şunu yaz: bugün ({bugun:%d.%m.%Y}) Türkiye'de bir seçim ya da halk oylaması için oy veriliyorsa "TURKIYE_OY_GUNU: evet", verilmiyorsa "TURKIYE_OY_GUNU: hayır"."""


def _alan_adi(url):
    alan = (urlparse(url).hostname or "").lower()
    return alan[4:] if alan.startswith("www.") else alan


def haftanin_gelismeleri(bugun, anahtar=None, model=None):
    """Web aramasıyla haftanın gelişmeleri özeti: {"metin", "kaynaklar", "arama", "model"} ya da None.

    Metinde her kaynaklı cümlenin sonuna "(kaynak: alan.com)" eklenir; kaynaklar yorum açıklamasında
    listelenir (Claude API web araması şartı: kullanıcıya gösterilen çıktıda kaynak gösterilmeli).
    Hiç kaynak yoksa özet kullanılmaz. Hata olursa uyarı yazılır, None döner; yorum yine yazılır.
    Asıl model yanıt veremezse (API hatası, yarım yanıt) tarama bir kez yedek modelle yapılır. Kaynaksız özet bu yolla
    yinelenmez: onu main.yorum_hazirla zaten bir kez yeniden ister (her tarama kredi harcar).
    """
    anahtar = anahtar or os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not anahtar:
        return None
    modeller = _modeller()
    model = model or modeller[0]
    yanit_tamam = False
    govde = {
        "model": model,
        "max_tokens": YANIT_SINIRI,
        "output_config": {"effort": CABA},
        "system": ARASTIRMA_SISTEM,
        "tools": [{"type": "web_search_20250305", "name": "web_search", "max_uses": ARAMA_SINIRI,
                   **({"allowed_domains": GUVENILIR_SITELER} if GUVENILIR_SITELER
                      else {"blocked_domains": ENGELLI_SITELER}),
                   "user_location": {"type": "approximate", "country": "TR", "timezone": "Europe/Istanbul"}}],
        "messages": [{"role": "user", "content": _arastirma_istegi(bugun)}],
    }
    try:
        bloklar, arama, cikti_token = [], 0, 0
        for _ in range(4):
            cevap = _api(anahtar, govde)
            bloklar += cevap.get("content", [])
            arama += (cevap.get("usage", {}).get("server_tool_use") or {}).get("web_search_requests") or 0
            cikti_token += cevap.get("usage", {}).get("output_tokens") or 0
            if cevap.get("stop_reason") != "pause_turn":
                break
            # Uzun süren arama turu duraklatıldı: yanıtı olduğu gibi geri gönderip devam ettir.
            govde["messages"] = govde["messages"] + [{"role": "assistant", "content": cevap["content"]}]
        else:
            raise RuntimeError("arama turu tamamlanmadı (pause_turn)")
        if cevap.get("stop_reason") not in ("end_turn", "stop_sequence"):
            raise RuntimeError(f"yanıt tamamlanmadı (stop_reason: {cevap.get('stop_reason')})")
        yanit_tamam = True

        parcalar, kaynaklar = [], {}
        for b in bloklar:
            if b.get("type") != "text":
                continue
            metin = b.get("text", "")
            alanlar = []
            for c in b.get("citations") or []:
                url = c.get("url")
                if not url:
                    continue
                alan = _alan_adi(url)
                kaynaklar.setdefault(url, {"url": url, "baslik": c.get("title") or alan, "alan": alan})
                if alan not in alanlar:
                    alanlar.append(alan)
            if alanlar and metin.strip():
                metin = metin.rstrip() + f" (kaynak: {', '.join(alanlar)})" + metin[len(metin.rstrip()):]
            parcalar.append(metin)
        ozet = "".join(parcalar).strip()
        bayrak = re.search(r"TURKIYE_OY_GUNU:\s*(evet|hayır|hayir)", ozet, re.IGNORECASE)
        oy_gunu = bool(bayrak) and bayrak.group(1).lower() == "evet"
        ozet = re.sub(r"\s*TURKIYE_OY_GUNU:[^\n]*", "", ozet).strip()
        if not kaynaklar:
            # Nedeni görünsün: kaç arama yapıldı, kaç sonuç geldi, arama hata kodu döndü mü.
            aramalar = [b.get("content") for b in bloklar if b.get("type") == "web_search_tool_result"]
            hatalar = sorted({c.get("error_code", "?") for c in aramalar if isinstance(c, dict)})
            sonuc = sum(len(c) for c in aramalar if isinstance(c, list))
            raise RuntimeError(f"özette kaynak gösterilen bilgi yok ({arama} arama, {sonuc} sonuç, {len(ozet)} karakter"
                               + (f", arama hataları: {', '.join(hatalar)}" if hatalar else "") + ")")
        print(f"Haftanın gelişmeleri derlendi ({arama} arama, {len(kaynaklar)} kaynak, {len(ozet)} karakter, "
              f"{cikti_token} çıktı token)")
        return {"metin": ozet, "kaynaklar": list(kaynaklar.values()), "arama": arama, "model": model,
                "oy_gunu": oy_gunu}
    except Exception as e:
        if model != modeller[-1] and not yanit_tamam:
            print(f"::warning::Haber taraması {model} ile olmadı ({e}); {modeller[-1]} ile deneniyor")
            return haftanin_gelismeleri(bugun, anahtar, model=modeller[-1])
        print(f"::warning::Haftanın gelişmeleri alınamadı ({e}); yorum yalnızca fiyat ve kur verileriyle yazılacak")
        return None


def oy_gunu_mu(bugun, gelismeler=None):
    """Bugün Türkiye'de oy verme günü mü: SECIM_GUNLERI listesi ya da haber taramasının bayrağı."""
    return bugun in SECIM_GUNLERI or bool((gelismeler or {}).get("oy_gunu"))


def kaynak_alanlari(gelismeler, en_fazla=None):
    """Açıklamada listelenecek haber kaynaklarının alan adları, en çok kullanılandan başlayarak."""
    if not gelismeler:
        return []
    sayac = {}
    for k in gelismeler["kaynaklar"]:
        sayac[k["alan"]] = sayac.get(k["alan"], 0) + 1
    alanlar = sorted(sayac, key=lambda a: (-sayac[a], a))
    return alanlar[:en_fazla] if en_fazla else alanlar


# ---------------------------------------------------------------- seriler ve istatistik

def seri_kur(kayitlar, ecb, metal_gecmis=None):
    """Günlük seri: tarih -> {gumus, altin, dolar, gram}.

    kayitlar: botun günlük kayıtları (veri/gecmis.json; pazar günü alınan kapanış dahil), ecb: tarih -> USD/TRY,
    metal_gecmis: (varsa) MetalCharts geçmişi {"XAG": {tarih: kapanış}, "XAU": {...}}.
    Kendi kayıtlarımız aynı gün için geçmişin önüne geçer (paylaşılan değerlerle tutarlı olsun).
    """
    seri = {}
    if metal_gecmis and metal_gecmis.get("XAG"):
        ecb_gunler = sorted(ecb)
        for g, gumus in metal_gecmis["XAG"].items():
            onceki = [d for d in ecb_gunler if d <= g]
            if not onceki:
                continue
            dolar = ecb[onceki[-1]]
            altin = metal_gecmis.get("XAU", {}).get(g)
            seri[g] = {"gumus": gumus, "altin": altin, "dolar": dolar, "gram": gumus * dolar / ONS_GRAM}
    for g, k in kayitlar.items():
        seri[g] = {"gumus": k["gumus"], "altin": k.get("altin"), "dolar": k["dolar"], "gram": k["gram"],
                   "saat": k.get("saat")}
    return dict(sorted(seri.items()))


def _deger_once(seri, hedef, tolerans=7):
    """hedef tarihte ya da en fazla `tolerans` gün öncesinde kayıtlı son değer."""
    adaylar = [d for d in seri if hedef - timedelta(days=tolerans) <= d <= hedef]
    return (adaylar[-1], seri[adaylar[-1]]) if adaylar else (None, None)


def _yuzde(simdi, once):
    if simdi is None or once in (None, 0):
        return None
    return (simdi / once - 1) * 100


def haftalik_kur_degisimi(seri, ecb):
    """Haftalık dolar/TL değişimi (%), yorumun kullandığı ECB kurundan: son günün (pazar kapanışı) ECB kuru ile 7 gün
    önceki (en çok 7 gün geriye) ECB kuru; vade_istatistikleri ile aynı yol, pencere bir hafta. Veri yoksa ya da kur
    bayatsa (son ECB günü bu haftanın penceresinde değilse; denetim K1) None: kur ölçütü o hafta uygulanmaz."""
    if not seri or not ecb:
        return None
    son_gun = max(seri)
    gunler = [d for d in ecb if d <= son_gun]
    if not gunler or max(gunler) <= son_gun - timedelta(days=7):
        return None
    _, once = _deger_once(ecb, son_gun - timedelta(days=7))
    return _yuzde(ecb[max(gunler)], once)


def vade_istatistikleri(seri, ecb, vadeler=None):
    """Her vade için gram (₺), ons ($), parite ve dolar/TL değişimi; veri yetmiyorsa None."""
    if len(seri) < 2:
        raise ValueError("seri çok kısa")
    son_gun = max(seri)
    son = seri[son_gun]
    ilk_gun = min(seri)
    ecb_son_gun = max(d for d in ecb if d <= son_gun)
    sonuc = {}
    for v in vadeler or VADELER:
        hedef = son_gun - timedelta(days=v["pencere"])
        gun, once = _deger_once(seri, hedef)
        etiket, kisa_kayit = v["etiket"], False
        if gun is None and v["esnek"] and (son_gun - ilk_gun).days >= 3:
            gun, once = ilk_gun, seri[ilk_gun]
            etiket, kisa_kayit = f"Son {(son_gun - ilk_gun).days} gün", True
            hedef = ilk_gun
        _, dolar_once = _deger_once(ecb, hedef)
        pencere_gram = [seri[d]["gram"] for d in seri if (gun or hedef) <= d <= son_gun]
        parite = lambda x: (x["altin"] / x["gumus"]) if x and x.get("altin") else None
        sonuc[v["anahtar"]] = {
            "etiket": etiket,
            "kisa_kayit": kisa_kayit,
            "veri_yeterli": gun is not None,
            "baslangic": gun.isoformat() if gun else None,
            "gram": _yuzde(son["gram"], once["gram"] if once else None),
            "ons": _yuzde(son["gumus"], once["gumus"] if once else None),
            "parite": _yuzde(parite(son), parite(once)),
            "dolar": _yuzde(ecb[ecb_son_gun], dolar_once),
            "gram_en_yuksek": max(pencere_gram) if gun else None,
            "gram_en_dusuk": min(pencere_gram) if gun else None,
        }
    return sonuc


def onceki_girdisi(onceki):
    """Modele verilecek önceki pazar yorumu: {"tarih", "kisa": {"yon", "guc"}, …} ya da None."""
    if not onceki:
        return None
    return {"tarih": onceki["tarih"].isoformat(),
            **{k: {"yon": x["yon"], "guc": x["guc"]} for k, x in onceki.items() if k != "tarih"}}


def model_girdisi(seri, ecb, ist, bugun, kaynak_notu, gelismeler=None, kapanis=False, onceki=None):
    son_gun = max(seri)
    son = seri[son_gun]
    yuv = lambda x, n=2: None if x is None else round(x, n)
    parite = lambda x: yuv(x["altin"] / x["gumus"], 1) if x.get("altin") else None

    haftalik = {}
    for g, x in seri.items():
        haftalik[g.isocalendar()[:2]] = (g, x)            # her haftanın son kaydı
    haftalik = [{"hafta_son_gunu": g.isoformat(), "gram_tl": yuv(x["gram"]), "ons_usd": yuv(x["gumus"]),
                 "altin_gumus_paritesi": parite(x), "dolar_tl": yuv(x["dolar"], 3)}
                for g, x in list(haftalik.values())[-13:]]
    aylik_dolar = {}
    for g in sorted(ecb):
        aylik_dolar[g.strftime("%Y-%m")] = ecb[g]
    gunluk = list(seri.values())[-21:]
    oynaklik = [abs(b["gram"] / a["gram"] - 1) * 100 for a, b in zip(gunluk, gunluk[1:])]
    kur_hafta = haftalik_kur_degisimi(seri, ecb)
    son_10_gun = [{"tarih": g.isoformat(), "saat": x.get("saat"), "gram_tl": yuv(x["gram"]),
                   "ons_usd": yuv(x["gumus"]), "altin_gumus_paritesi": parite(x), "dolar_tl": yuv(x["dolar"], 3)}
                  for g, x in seri.items() if g > son_gun - timedelta(days=10)]
    return {
        "bugun": bugun.isoformat(),
        "son_veri": {"tarih": son_gun.isoformat(), "saat": son.get("saat"),
                     "not": "haftanın kapanış fiyatı (pazar günü alındı)" if kapanis else "botun son kaydı",
                     "gram_tl": yuv(son["gram"]), "ons_usd": yuv(son["gumus"]), "dolar_tl": yuv(son["dolar"], 3),
                     "altin_gumus_paritesi": parite(son)},
        "metal_verisi": kaynak_notu,
        "metal_kayit_baslangici": min(seri).isoformat(),
        "son_10_gun": son_10_gun,
        "vadeler": {k: {"pencere": x["etiket"], "veri_yeterli": x["veri_yeterli"],
                        "gram_degisim_yuzde": yuv(x["gram"]), "ons_degisim_yuzde": yuv(x["ons"]),
                        "parite_degisim_yuzde": yuv(x["parite"]), "dolar_tl_degisim_yuzde": yuv(x["dolar"]),
                        "gram_en_yuksek": yuv(x["gram_en_yuksek"]), "gram_en_dusuk": yuv(x["gram_en_dusuk"])}
                    for k, x in ist.items()},
        "haftalik_kapanislar": haftalik,
        "aylik_dolar_tl": [{"ay": a, "dolar_tl": yuv(d, 3)} for a, d in list(aylik_dolar.items())[-13:]],
        "gram_ortalama_gunluk_hareket_yuzde": yuv(sum(oynaklik) / len(oynaklik)) if oynaklik else None,
        "haftanin_gelismeleri": (gelismeler["metin"] if gelismeler else
                                 "YOK — bu hafta haber taraması yapılamadı. Güncel olaylardan, kurum adlarından "
                                 "söz etme; yalnızca fiyat ve kur verilerine dayan."),
        **({"onceki_yorum": onceki_girdisi(onceki)} if onceki else {}),
        **({"turkiye_oy_gunu": True} if oy_gunu_mu(bugun, gelismeler) else {}),
        # Rıdvan, 8–9 Kasım 2026: özette gerçek siyasi madde varsa model bunu yazmak zorunda (kural 9c); oy gününde değil
        **({"siyasi_gelisme_var": True} if siyasi_maddeler(gelismeler) and not oy_gunu_mu(bugun, gelismeler) else {}),
        # İ+ (Rıdvan, 30 Kasım 2026 15:09): kayda değer Türkiye gelişmesi varsa madde zorunlu (14a), yoksa yedek (14b)
        **({"dolar_tl_haftalik_degisim_yuzde": yuv(kur_hafta)} if kur_hafta is not None else {}),
        **turkiye_bayraklari(turkiye_degerlendir(gelismeler, oy_gunu_mu(bugun, gelismeler), kur_hafta, bugun)),
    }


def yon_degisti(yorum, onceki, anahtar):
    """Bu vadede ağır basan yön önceki pazar yorumundakinden farklı mı (önceki yoksa False)."""
    x = (onceki or {}).get(anahtar)
    return bool(x) and x.get("yon") in YONLER and (yorum.get(anahtar) or {}).get("yon") != x["yon"]


def degisim_temizle(yorum, onceki, vadeler=None):
    """Yön değişmeyen vadelerde "degisim" boşaltılır (model yanlışlıkla yazdıysa görünmesin)."""
    for v in vadeler or VADELER:
        alanlar = yorum.get(v["anahtar"]) or {}
        if not yon_degisti(yorum, onceki, v["anahtar"]):
            alanlar["degisim"] = ""
    return yorum


# ---------------------------------------------------------------- denetim

def _kucuk(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


def _siyasi_sorun(kucuk, oy_gunu=False):
    """Kişi/parti adı ya da oy gününde seçim sözü: sorun metni, yoksa None."""
    ad = next((m.group(0) for d in SIYASI_ADLAR for m in [re.search(d, kucuk)] if m), None)
    if ad:
        return f"kişi ya da parti adı ({ad!r}) — kurum adı kullan"
    if oy_gunu and re.search(OY_GUNU_SOZLERI, kucuk):
        return "bugün Türkiye'de oy verme günü: seçimle ilgili hiçbir şey yazılmaz"
    return None


def denetle(yorum, gelismeler=None, vadeler=None, onceki=None, oy_gunu=False):
    """Kurallara uymayan alanların listesi (boşsa yorum yayımlanabilir).

    gelismeler: haftanın gelişmeleri özeti; yorumdaki kurum/olay adları bu metinde geçmeli.
    onceki: önceki pazar yorumunun yönleri (main.onceki_yorum); yön değiştiyse "degisim" dolu olmalı.
    """
    ozet = _kucuk(gelismeler["metin"]) if gelismeler else ""
    hatalar = []
    for v in vadeler or VADELER:
        alanlar = yorum.get(v["anahtar"]) or {}
        if alanlar.get("yon") not in YONLER:
            hatalar.append(f"{v['anahtar']}.yon: 'yükseliş' ya da 'düşüş' olmalı (verilen: {alanlar.get('yon')!r})")
        if alanlar.get("guc") not in GUCLER:
            hatalar.append(f"{v['anahtar']}.guc: 'zayıf', 'orta' ya da 'belirgin' olmalı (verilen: {alanlar.get('guc')!r})")
        degisti = yon_degisti(yorum, onceki, v["anahtar"])
        if degisti and not (alanlar.get("degisim") or "").strip():
            hatalar.append(f"{v['anahtar']}.degisim: boş — ağır basan yön önceki yorumdakinden farklı "
                           f"({onceki[v['anahtar']]['yon']} → {alanlar.get('yon')}); değişikliğin nedenini yaz")
        denetlenecek = {**SINIR, **({"degisim": DEGISIM_SINIRI} if degisti else {})}
        for alan, sinir in denetlenecek.items():
            metin = (alanlar.get(alan) or "").strip()
            yer = f"{v['anahtar']}.{alan}"
            if not metin:
                if alan != "degisim":
                    hatalar.append(f"{yer}: boş")
                continue
            kelime = len(metin.split())
            if kelime > sinir + (DEGISIM_PAY if alan == "degisim" else PAY[alan]):
                hatalar.append(f"{yer}: {kelime} kelime (en fazla {sinir})")
            kucuk = _kucuk(metin)
            for desen, ad in YASAK:
                if re.search(desen, kucuk):
                    hatalar.append(f"{yer}: yasak ifade ({ad}): {metin!r}")
                    break
            siyasi = _siyasi_sorun(kucuk, oy_gunu)
            if siyasi:
                hatalar.append(f"{yer}: {siyasi}: {metin!r}")
            for grup, desenler in OLAY_GRUPLARI.items():
                bulunan = next((m.group(0) for d in desenler for m in [re.search(d, kucuk)] if m), None)
                if bulunan and not any(re.search(d, ozet) for d in desenler):
                    neden = "haber özetinde geçmiyor" if ozet else "bu hafta haber özeti yok"
                    hatalar.append(f"{yer}: güncel olay/kurum ({grup}: {bulunan!r}) — {neden}, kullanma")
    return hatalar


def haberler_ayikla(haberler, gelismeler=None, oy_gunu=False):
    """"Haftanın gelişmeleri" maddelerini denetler: (hatalar, geçerli maddeler).

    Her madde: konu listede, metin 1–14 kelime (küçük pay), yasak ifade yok, kurum/olay adı özette geçiyor, kaynak
    özetin kaynak alan adlarından biri. Özet yoksa liste her zaman boş döner (hata sayılmaz). Geçerli madde sayısı
    3'ten azsa ya da 4'ten fazlaysa hata yazılır; çağıran 4'ten fazlasını kırpar, 3'ten azında sayfayı düşürür.
    """
    if not gelismeler:
        return [], []
    ozet = _kucuk(gelismeler["metin"])
    alanlar = {k["alan"] for k in gelismeler.get("kaynaklar") or []}
    hatalar, gecerli, konular = [], [], set()
    for i, h in enumerate(haberler if isinstance(haberler, list) else []):
        yer, h = f"haberler[{i}]", h if isinstance(h, dict) else {}
        metin = (h.get("metin") or "").strip()
        kaynak = _alan_adi("https://" + (h.get("kaynak") or "").strip().split("://")[-1]) if h.get("kaynak") else ""
        sorun = None
        if h.get("konu") not in HABER_KONULARI:
            sorun = f"konu listede yok ({h.get('konu')!r})"
        elif not metin:
            sorun = "metin boş"
        elif len(metin.split()) > HABER_SINIRI + HABER_PAY:
            sorun = f"{len(metin.split())} kelime (en fazla {HABER_SINIRI})"
        elif kaynak not in alanlar:
            sorun = f"kaynak özette yok ({h.get('kaynak')!r}; olanlar: {', '.join(sorted(alanlar))})"
        else:
            kucuk = _kucuk(metin)
            ad = next((ad for desen, ad in YASAK if re.search(desen, kucuk)), None)
            if ad:
                sorun = f"yasak ifade ({ad}): {metin!r}"
            sorun = sorun or _siyasi_sorun(kucuk, oy_gunu)
            for grup, desenler in OLAY_GRUPLARI.items():
                bulunan = next((m.group(0) for d in desenler for m in [re.search(d, kucuk)] if m), None)
                if not sorun and bulunan and not any(re.search(d, ozet) for d in desenler):
                    sorun = f"güncel olay/kurum ({grup}: {bulunan!r}) haber özetinde geçmiyor"
        if not sorun and (h["konu"], _kucuk(metin)) in konular:
            sorun = "aynı madde iki kez"
        if sorun:
            hatalar.append(f"{yer}: {sorun}")
            continue
        konular.add((h["konu"], _kucuk(metin)))
        gecerli.append({"konu": h["konu"], "baslik": HABER_KONU_BASLIK[h["konu"]], "metin": metin, "kaynak": kaynak})
    if not hatalar and not HABER_EN_AZ <= len(gecerli) <= HABER_EN_COK:
        hatalar.append(f"haberler: {len(gecerli)} madde (en az {HABER_EN_AZ}, en fazla {HABER_EN_COK})")
    return hatalar, gecerli


# Başka bir ana bölümün adı, önek eşleşmesi ("## Daha uzun dönem (son 3 ay ve 1 yıl)", "### Uzun dönem bağlam"; denetim
# K17). Kısa "gümüş" yalnız tam ad: "**Gümüş ithalatı**" gibi alt başlık Türkiye bölümünü kapatmaz (denetim K5).
DIGER_BOLUMLER = r"^(gümüş$|gümüş bu hafta|dolar ve faiz|talep ve arz|daha uzun dönem|uzun dönem|önümüzdeki hafta)(?!\w)"
TAKVIM_ALT_BASLIK = r"takvim|yaklaşan|önümüzdeki"
# Türkiye ve Siyaset'ten SONRAKİ ana bölümler (Ö-B): numara 6 ve üstü ya da "daha uzun dönem", "uzun dönem",
# "önümüzdeki hafta". Yalnız bunların içindeki numarasız kalın **Türkiye**/**Siyaset** alt başlıktır, bölüm açmaz.
SONRAKI_BOLUM = r"^([6-9]|\d{2,})\s*[.)]|^(daha uzun dönem|uzun dönem|önümüzdeki hafta)(?!\w)"


def _bolum_satirlari(gelismeler):
    """Haber özetinin "Siyaset" ve "Türkiye" bölümlerindeki "bulunamadı" demeyen satırlar: [(bölüm, satır)].

    Bölüm başlığı ("## 4. Türkiye", "## 5) Siyaset", "**Siyaset**") bölümü değiştirir. Kalın başlıkla açılan bölümde
    düzey bilgisi yoktur: onu bir sonraki her başlık (kalın ya da "#") kapatır, main'deki gibi (denetim K-a).
    Alt başlık koruması (denetim K5) yalnız "#" başlıkla açılmış "Türkiye" bölümündedir: içindeki bilinmeyen alt başlık
    ("**Dolar/TL**", "### Bu hafta") bölümü sıfırlamaz, takvim alt başlığının ("**Takvim**") altındaki satırlar "Takvim:"
    önekiyle döner (takvim satırı sayılır); onu numaralı başlık ("6) …"), başka ana bölümün adıyla başlayan "#" başlık
    (DIGER_BOLUMLER; kalın olanı da) ve aynı ya da üst düzeydeki "#" başlık kapatır (denetim K17). "#" ile açılmış
    "Siyaset" bölümünü her başlık kapatır (main'deki gibi).
    Sonraki bir ana bölümün ("## 7. Önümüzdeki hafta", "## Daha uzun dönem"; SONRAKI_BOLUM) içindeki numarasız kalın
    "**Türkiye**" ya da "**Siyaset**" o bölümün alt başlığıdır, bölüm açmaz (denetim K-a/B): oradaki satırlar bu haftanın
    Türkiye ya da siyaset gelişmesi değildir (ör. 7. bölümün yaklaşan takvimi). "## 1."–"## 5." ve öbür başlıklardan
    sonra kalın Türkiye/Siyaset main'deki gibi bölüm açar (Ö-B: "## 1.–## 3." ardından 4. ve 5. bölümü kalın yazan
    karma biçim)."""
    metin = (gelismeler or {}).get("metin") or ""
    bolum, alt, duzey, dis, sonuc = None, None, None, None, []
    for satir in metin.splitlines():
        s = satir.strip()
        if not s:
            continue
        k = _kucuk(s)
        if s.startswith("#") or re.match(r"^\*\*[^*]{1,40}\*\*:?$", s):          # başlık ya da alt başlık
            baslik = k.strip("#*: ")
            bu_duzey = len(s) - len(s.lstrip("#")) or None                   # "#" sayısı; kalın başlıkta None
            numarali = bool(re.match(NUMARALI_BASLIK, baslik))
            diger = bool(re.match(DIGER_BOLUMLER, baslik))
            yeni = ("siyaset" if re.match(SIYASET_BOLUMU, baslik)
                    else "turkiye" if re.match(TURKIYE_BOLUMU, baslik) else None)
            sonra = bool(re.match(SONRAKI_BOLUM, baslik))                   # 6. ve sonrası, uzun dönem, önümüzdeki hafta
            if bu_duzey is not None and dis is not None and bu_duzey <= dis and not sonra:
                dis = None                                                   # başka ana bölüm bitti
            if yeni and bu_duzey is None and not numarali and dis is not None:
                continue                                                     # başka ana bölümün alt başlığı (B)
            if yeni:
                bolum, duzey, dis = yeni, bu_duzey, None
                alt = "takvim" if yeni == "turkiye" and re.search(TAKVIM_ALT_BASLIK, baslik) else None
                continue
            ust = bu_duzey is not None and duzey is not None and bu_duzey <= duzey
            if bolum == "turkiye" and duzey is not None:                     # "#" ile açılmış Türkiye: K5 ve K17
                if numarali or (diger and ust):
                    bolum = None
                elif re.search(TAKVIM_ALT_BASLIK, baslik):
                    alt = "takvim"
                elif diger or ust:
                    bolum = None
                else:
                    alt = None                                               # bilinmeyen alt başlık: bölüm sürer
            else:
                bolum = None                                                 # kalın bölüm ya da "#" Siyaset: kapanır
            if bolum is None:
                alt, duzey = None, None
                if bu_duzey is not None and sonra:
                    dis = bu_duzey                                           # sonraki bir ana bölüm açıldı (Ö-B)
            continue
        if bolum is None or re.search(BULUNAMADI, k):
            continue
        satir_ = s.lstrip("-•* ").strip()
        if alt == "takvim" and not re.match(TAKVIM_SATIRI, _kucuk(satir_)):
            satir_ = "Takvim: " + satir_
        sonuc.append((bolum, satir_))
    return sonuc


def _takvim_mi(satir):
    return bool(re.match(TAKVIM_SATIRI, _kucuk(satir)))


def siyasi_maddeler(gelismeler):
    """Haber özetindeki gerçek siyasi maddeler: [(bölüm, satır)] — "Siyaset" bölümünün "bulunamadı" demeyen satırları
    ("siyaset") ve "Türkiye" bölümünün siyasi söz içeren satırları ("turkiye"). Boşsa bu hafta siyasi gelişme yok.
    Türkiye bölümünün "Takvim:" satırları (yaklaşan takvim) siyasi madde sayılmaz: olmuş gelişme değiller."""
    return [(b, s) for b, s in _bolum_satirlari(gelismeler)
            if b == "siyaset" or (not _takvim_mi(s) and any(re.search(d, _kucuk(s)) for d in TURKIYE_SIYASI))]


def turkiye_maddeleri(gelismeler, oy_gunu=False):
    """Özetin "Türkiye" bölümündeki kaynaklı gerçek satırlar: [(tür, satır)], tür "haber" (bu haftanın gelişmesi) ya da
    "takvim" ("Takvim:" ile başlayan yaklaşan takvim). Boşsa Türkiye maddesi bu hafta zorunlu değildir (dayanak yok).
    Oy gününde seçimle ilgili satırlar sayılmaz (kural 9b). Rıdvan, 29 Kasım 2026 "A"."""
    sonuc = []
    for b, s in _bolum_satirlari(gelismeler):
        k = _kucuk(s)
        if b != "turkiye" or "(kaynak:" not in k or (oy_gunu and re.search(OY_GUNU_SOZLERI, k)):
            continue
        sonuc.append(("takvim" if _takvim_mi(s) else "haber", s))
    return sonuc


def siyaset_izi_var(yorum, vadeler=None):
    """Vade alanlarından birinde siyasi gelişmenin izi (SIYASET_IZLERI) var mı."""
    for v in vadeler or VADELER:
        alanlar = yorum.get(v["anahtar"]) or {}
        metin = _kucuk(" ".join(str(alanlar.get(a) or "") for a in ("durum", "seyir", "degisim", "izlenecek")))
        if any(re.search(d, metin) for d in SIYASET_IZLERI):
            return True
    return False


def turkiye_siyasi_madde_var(haberler):
    """Haber maddelerinde Türkiye'deki siyasi gelişmeyi anlatan "Türkiye" konulu madde var mı."""
    return any(h.get("konu") == "Türkiye" and any(re.search(d, _kucuk(h.get("metin") or "")) for d in TURKIYE_SIYASI)
               for h in haberler or [])


def siyaset_eksikleri(yorum, haberler, gelismeler=None, oy_gunu=False, vadeler=None, turkiye_olayi=False):
    """Zorunlu siyaset kuralının eksikleri (boşsa tamam ya da bu hafta gerekmiyor). Yalnız uyarı içindir; paylaşımı
    durdurmaz, yeniden istek açmaz (Rıdvan, 8 Kasım 2026: "yine çıkmazsa günlüğe uyarı, paylaşım durmaz").
    turkiye_olayi: aynı hafta kayda değer TCMB/TÜİK olayı ya da kur şoku (%1+) var; tek Türkiye maddesi onu anlatabilir
    (14a, denetim K10, K12),
    o zaman Türkiye siyasi gelişmesi için haber maddesi istenmez, yalnız vade izine bakılır."""
    maddeler = [] if oy_gunu else siyasi_maddeler(gelismeler)
    if not maddeler:
        return []
    eksik = []
    if any(b == "siyaset" for b, _ in maddeler):
        if not any(h.get("konu") == "Siyaset" for h in haberler or []):
            eksik.append("haberler: Siyaset konulu madde yok")
    elif not turkiye_olayi and not turkiye_siyasi_madde_var(haberler):
        eksik.append("haberler: Türkiye'deki siyasi gelişmeyi anlatan madde yok")
    if not siyaset_izi_var(yorum, vadeler):
        eksik.append("vadeler: siyasi gelişmenin etkisi hiçbir vadede anılmadı")
    return eksik


def _kur_metni(kur_yuzde):
    return ("haftalık dolar/TL bilinmiyor (ECB kuru bu hafta yenilenmedi ya da yok; kur ölçütü uygulanmadı)"
            if kur_yuzde is None else f"haftalık dolar/TL %{kur_yuzde:+.2f}".replace(".", ","))


def _tarih(bugun):
    if isinstance(bugun, str):
        try:
            return date.fromisoformat(bugun[:10])
        except ValueError:
            return None
    return bugun


def tufe_gunu(yil, ay):
    """TÜİK'in o ayki TÜFE açıklama günü: listede (TUIK_TUFE_GUNLERI) o aydan bir gün varsa o; yoksa kural yedeği
    (denetim Ö4): ayın 3'ü, cumartesi ya da pazarsa sonraki pazartesi."""
    liste = [g for g in TUIK_TUFE_GUNLERI if (g.year, g.month) == (yil, ay)]
    if liste:
        return liste[0]
    g = date(yil, ay, 3)
    return g + timedelta(days=(7 - g.weekday()) % 7) if g.weekday() >= 5 else g


def haftanin_olaylari(bugun):
    """Yorumun haftalık penceresinde (bugün ve önceki 6 gün) TCMB/TÜİK olayları: [(tür, gün)]. TCMB listelerden; TÜİK
    listeden ya da kural yedeğinden (tufe_gunu)."""
    bugun = _tarih(bugun)
    if not bugun:
        return []
    bas = bugun - timedelta(days=6)
    olaylar = [(ad, g) for ad, gunler in TURKIYE_OLAY_LISTELERI if gunler is not TUIK_TUFE_GUNLERI
               for g in gunler if bas <= g <= bugun]
    for yil, ay in dict.fromkeys([(bas.year, bas.month), (bugun.year, bugun.month)]):
        g = tufe_gunu(yil, ay)
        if bas <= g <= bugun:
            olaylar.append(("TÜİK enflasyon verisi", g))
    return sorted(olaylar, key=lambda x: x[1])


def takvim_bakim_uyarisi(bugun):
    """Bir TCMB listesinin (PPK, Enflasyon Raporu) kapsamı önümüzdeki TAKVIM_BAKIM_GUN gün içinde bitiyorsa (ya da
    bittiyse) uyarı metni; yoksa None. TÜİK için kural yedeği (tufe_gunu) olduğundan uyarı yok (denetim Ö4)."""
    bugun = _tarih(bugun)
    if not bugun:
        return None
    biten = [f"{ad} listesinin son günü {max(gunler):%d.%m.%Y}" for ad, gunler in TURKIYE_OLAY_LISTELERI
             if gunler is not TUIK_TUFE_GUNLERI and bugun >= max(gunler) - timedelta(days=TAKVIM_BAKIM_GUN)]
    return ("Olay takvimi bakımı (Türkiye maddesi): " + "; ".join(biten)
            + " — tcmb.gov.tr takviminden yeni tarihleri yorum.py'deki listelere ekle") if biten else None


def turkiye_degerlendir(gelismeler, oy_gunu=False, kur_yuzde=None, bugun=None):
    """İ+ (Rıdvan, 30 Kasım 2026 15:09; bağımsız denetimle): Türkiye maddesi bu hafta zorunlu mu, yedek mi — kodla.

    {"durum": "zorunlu" | "yedek" | None, "kayda_deger": [tür], "kacirildi": [tür],
     "neden": bilgi satırı için kısa metin, "dayanak": bool}.
    - TCMB/TÜİK: haftanın penceresinde bir olay (haftanin_olaylari; TÜİK için kural yedeği) ve özetin "Türkiye"
      bölümünde en az bir kaynaklı, takvim olmayan satır (oy gününde seçimle ilgili satırlar turkiye_maddeleri'nde
      düşer). Satırın olayı anıp anmadığına bakılmaz: olay haftası tarih listesinden kesin bilinir, metin eşleşmesi
      bayrağı düşürmesin (#58 sadeleştirme). Böyle satır yoksa "kacirildi" (tarama olayı kaçırdı; uyarı
      _turkiye_uyar'da), o olay zorunluluk doğurmaz.
    - Kur: |kur_yuzde| (iki basamak) >= TURKIYE_KUR_ESIGI ve özette kaynaklı kur satırı (KUR_SOZU). kur_yuzde None
      (kur yok ya da bayat) ise ölçüt uygulanmaz.
    - Siyasi: siyasi_maddeler "turkiye" satırı (kaynaklı); oy gününde bu dal hiç zorunluluk doğurmaz (CLAUDE.md:
      "Oy gününde zorunluluk yok").
    Haber özeti yoksa durum None."""
    bos = {"durum": None, "kayda_deger": [], "kacirildi": [], "dayanak": False}
    if not gelismeler:
        return {**bos, "neden": "haber özeti yok"}
    satirlar = turkiye_maddeleri(gelismeler, oy_gunu)
    haber = [s for t, s in satirlar if t == "haber"]
    olaylar = list(dict.fromkeys(ad for ad, _ in haftanin_olaylari(bugun)))
    kayda, notlar, kacirildi = [], [], []
    (kayda if haber else kacirildi).extend(olaylar)
    if kacirildi:
        notlar.append(f"bu hafta {', '.join(kacirildi)} vardı ama özetin Türkiye bölümünde kaynaklı satır yok")
    siyasi = (not oy_gunu) and any(b == "turkiye" and "(kaynak:" in _kucuk(s) for b, s in siyasi_maddeler(gelismeler))
    if siyasi:
        kayda.append("kuru etkileyen Türkiye siyasi gelişmesi")
    if kur_yuzde is not None and round(abs(kur_yuzde), 2) >= TURKIYE_KUR_ESIGI:
        if any(re.search(KUR_SOZU, _kucuk(s)) for s in haber):
            kayda.append(KUR_KAYDA_DEGER)
        else:
            notlar.append("kur eşiği aşıldı ama özette kaynaklı kur satırı yok")
    kur = _kur_metni(kur_yuzde)
    if kayda:
        return {"durum": "zorunlu", "kayda_deger": kayda, "kacirildi": kacirildi,
                "neden": f"{', '.join(kayda)}; {kur}", "dayanak": True}
    neden = "kayda değer gelişme yoktu" + (f" ({'; '.join(notlar)})" if notlar else "")
    if not satirlar:
        neden += "; özette Türkiye satırı yok"
    return {"durum": "yedek", "kayda_deger": [], "kacirildi": kacirildi,
            "neden": f"{neden}; {kur}", "dayanak": bool(satirlar)}


def turkiye_bayraklari(deger):
    """Model girdisine giden Türkiye bayrakları: zorunluysa 14a, yedekse (kullanılacak satır varsa) 14b."""
    if deger["durum"] == "zorunlu":
        return {"turkiye_maddesi_zorunlu": True, "turkiye_kayda_deger": deger["kayda_deger"]}
    if deger["durum"] == "yedek" and deger["dayanak"]:
        return {"turkiye_maddesi_yedek": True}
    return {}


TAKVIM_MADDESI = r"açıklanacak|açıklayacak|toplanacak|verecek|yapılacak|yayımlanacak"


# Geçmiş zamanlı fiilin son eki (denetim K13, K16). "-dı" ünlüden ya da yumuşak ünsüzden, "-tı" sert ünsüzden sonra gelir
# (yükseldi, geriledi, indirdi; tuttu, düştü, arttı): ünlüden sonra "-tı" ile biten adlar (fiyatı, ihracatı, hükümeti,
# notu) fiil sayılmaz. "-mış/-mıştır" biçimi de geçmiştir (indirmiş, indirmiştir).
GECMIS_ZAMAN = (r"([aıeiouöübcdgğlmnrvyz](dı|di|du|dü)|[çfhkpsşt](tı|ti|tu|tü))(lar|ler)?$"
                r"|(mış|miş|muş|müş)(lar|ler)?(tır|tir|tur|tür|dır|dir|dur|dür)?$")
# Ünlü + "-dı" ile biten sık adlar ve sayılar (fiil değil); kısa tutulur, aşırı ayrıntıya girilmez
GECMIS_ISTISNA = {"kredi", "krediler", "standardı", "taahhüdü", "geçmiş", "altmış", "yetmiş"}
# Yan cümle sınırı: noktalama ve " ve "
YAN_CUMLE = r"[;,.!?]|\s+ve\s+"


def _ana_fiil_gecmis(metin):
    """Maddede bu haftanın olmuş gelişmesini söyleyen bir yan cümle var mı: metin noktalama ve " ve " ile parçalanır,
    herhangi bir parçanın son sözcüğü geçmiş zamanlıysa (GECMIS_ZAMAN; GECMIS_ISTISNA dışında) evet. "TCMB faizi indirdi,
    bir sonraki toplantı ocakta yapılacak", ters sıra, iki cümle ve "indirmiştir" hâli de yakalanır (denetim K16)."""
    for parca in re.split(YAN_CUMLE, _kucuk(metin or "")):
        sozler = [w for w in (re.sub(r"[^\wçğıöşü]", "", x) for x in parca.split()) if w]
        if sozler and sozler[-1] not in GECMIS_ISTISNA and re.search(GECMIS_ZAMAN, sozler[-1]):
            return True
    return False


def _madde_turu(metin, gelismeler=None):
    """Türkiye maddesi yaklaşan takvimi mi anlatıyor ("takvim"), bu haftanın gelişmesini mi ("haber"). Takvim sayılması
    için gelecek zamanlı olması, hiçbir yan cümlesinin geçmiş zamanlı fiille bitmemesi ("TCMB faizi indirdi; bir sonraki
    toplantı ocakta yapılacak" haberdir; denetim K13, K16) ve (özet verilmişse) özetin Türkiye bölümünde "Takvim:" satırı
    bulunması gerekir; "önümüzdeki" sözü tek başına takvim yapmaz (denetim K6)."""
    if not re.search(TAKVIM_MADDESI, _kucuk(metin or "")) or _ana_fiil_gecmis(metin):
        return "haber"
    if gelismeler is not None and not any(t == "takvim" for t, _ in turkiye_maddeleri(gelismeler)):
        return "haber"
    return "takvim"


def turkiye_eksikleri(haberler, gelismeler=None, oy_gunu=False, zorunlu=None, kur_yuzde=None, bugun=None):
    """Türkiye maddesinin eksikleri (A, 29 Kasım 2026; İ+, 30 Kasım 2026 15:09). Boşsa tamam, bu hafta haber sayfası
    yok ya da madde yedek (eksik sayılmaz; bilgi satırı _turkiye_uyar'da). zorunlu: modele giden bayrak (None ise
    turkiye_degerlendir ile hesaplanır). Her zaman tek Türkiye maddesi (denetim K10); hangi kayda değer gelişmeyi
    anlattığına bakılmaz. Yalnız uyarı içindir; paylaşımı durdurmaz, yeniden istek açmaz."""
    if not gelismeler or not haberler:
        return []
    if zorunlu is None:
        zorunlu = turkiye_degerlendir(gelismeler, oy_gunu, kur_yuzde, bugun)["durum"] == "zorunlu"
    tr = [h for h in haberler if h.get("konu") == "Türkiye"]
    if len(tr) > 1:
        return [f"haberler: {len(tr)} Türkiye konulu madde (bir tane olmalı)"]
    if not zorunlu:
        return []
    if not tr:
        return ["haberler: Türkiye konulu madde yok (bu hafta kayda değer Türkiye gelişmesi vardı)"]
    if _madde_turu(tr[0].get("metin"), gelismeler) == "takvim":
        return ["haberler: Türkiye maddesi zorunluydu ama madde yaklaşan takvimi anlatıyor, bu haftanın gelişmesini değil"]
    return []


def haber_kirp(haberler, oncelikli=None):
    """En fazla HABER_EN_COK madde. `oncelikli` (konu ya da konu listesi, ör. ["Siyaset", "Türkiye"]; bir konu iki kez
    yazılırsa o konudan iki madde) konulu maddeler kırpmada korunur: ilk 4'te yoksa, sondan korunmayan bir maddenin
    yerine geçer (sona eklenir)."""
    if len(haberler) <= HABER_EN_COK:
        return haberler
    konular = [oncelikli] if isinstance(oncelikli, str) else [k for k in (oncelikli or []) if k]
    gerekli = {}
    for k in konular:
        gerekli[k] = gerekli.get(k, 0) + 1
    secili, kalan = list(haberler[:HABER_EN_COK]), list(haberler[HABER_EN_COK:])
    for konu, adet in gerekli.items():
        while sum(h["konu"] == konu for h in secili) < adet:
            aday = next((h for h in kalan if h["konu"] == konu), None)
            cikar = next((i for i in reversed(range(len(secili))) if secili[i]["konu"] not in gerekli), None)
            if aday is None or cikar is None:
                break
            kalan.remove(aday)
            secili = secili[:cikar] + secili[cikar + 1:] + [aday]
    return secili


# ---------------------------------------------------------------- yapay zekâ çağrısı

def _api(anahtar, govde, zaman_asimi=ZAMAN_ASIMI):
    """Claude Messages API'ye akışlı (streaming) istek; tamamlanan yanıtı sözlük olarak döndürür.

    Yüksek çabada düşünme dakikalar sürebilir; akışsız istekte bağlantı o süre boyunca sessiz kalır ve
    bazı ağlar boşta kalan bağlantıyı koparır. Akışta parçalar ve ping'ler sürekli gelir. Geçici
    hatalarda (429, 5xx, 529, bağlantı) SDK bekleyip yeniden dener.
    """
    import anthropic

    istemci = anthropic.Anthropic(api_key=anahtar, max_retries=4, timeout=zaman_asimi)
    try:
        with istemci.messages.stream(**govde) as akis:
            mesaj = akis.get_final_message()
    except (anthropic.AuthenticationError, anthropic.PermissionDeniedError) as e:
        raise RuntimeError(f"Claude API anahtarı geçersiz ya da yetkisiz (HTTP {e.status_code}): {str(e)[:300]}")
    except anthropic.APIStatusError as e:
        raise RuntimeError(f"Claude API hatası (HTTP {e.status_code}): {str(e)[:500]}")
    except anthropic.APIConnectionError as e:
        raise RuntimeError(f"Claude API'ye ulaşılamadı: {e}")
    cevap = mesaj.model_dump(mode="json", exclude_none=True)
    _harcama_ekle(cevap.get("model") or govde.get("model"), cevap.get("usage"))
    return cevap


def _harcama_ekle(model, kullanim):
    """Başarılı her çağrının token ve web arama sayısını API_HARCAMA_DOSYA'ya bir satır olarak ekler.

    Kredi takibi içindir (bot/bakiye.py fiyatlandırıp özel gumus-kayit deposuna yazar). Değişken
    tanımlı değilse hiçbir şey yapmaz; yazamazsa yalnızca uyarı verir, yorumu hiçbir zaman durdurmaz.
    """
    yol = os.environ.get("API_HARCAMA_DOSYA", "").strip()
    if not yol:
        return
    try:
        k = kullanim or {}
        satir = {"model": model,
                 "girdi": k.get("input_tokens") or 0,
                 "cikti": k.get("output_tokens") or 0,
                 "onbellek_yazma": k.get("cache_creation_input_tokens") or 0,
                 "onbellek_okuma": k.get("cache_read_input_tokens") or 0,
                 "arama": (k.get("server_tool_use") or {}).get("web_search_requests") or 0}
        with open(yol, "a", encoding="utf-8") as f:
            f.write(json.dumps(satir) + "\n")
    except Exception as e:  # noqa: BLE001 — kayıt hiçbir durumda yorumu durdurmamalı
        print(f"Uyarı: API harcaması kaydedilemedi ({type(e).__name__})", file=sys.stderr)


def _modeller():
    """Denenecek modeller, sırayla: asıl model ve (ondan farklıysa) yedek."""
    return list(dict.fromkeys((MODEL, YEDEK_MODEL)))


def _json_metni(cevap):
    """Yapısal yanıtın metni: birden çok metin bloğu gelirse yalnız sonuncusu (Opus 5.6 geçiş kılavuzu: önceki blok
    yarım JSON olabilir). Tek blokta eskisiyle aynı."""
    bloklar = [b.get("text", "") for b in cevap.get("content", []) if b.get("type") == "text"]
    dolu = [m for m in bloklar if m.strip()]
    return dolu[-1] if dolu else ""


def _cagir(anahtar, mesajlar, vadeler=None, modeller=None):
    """Yorum isteği. Asıl model hata verirse ya da yanıtı yarım kalırsa (stop_reason: refusal, max_tokens,
    schema_enforcement_failed…) aynı istek bir kez yedek modelle yapılır; o da olmazsa hata. modeller: denenecek modeller (varsayılan ikisi)."""
    modeller = modeller or _modeller()
    for model in modeller:
        try:
            cevap = _api(anahtar, {
                "model": model,
                "max_tokens": YANIT_SINIRI,
                "system": sistem(vadeler),
                "messages": mesajlar,
                "output_config": {"effort": CABA, "format": {"type": "json_schema", "schema": sema(vadeler)}},
            })
            if cevap.get("stop_reason") not in ("end_turn", "stop_sequence"):
                raise RuntimeError(f"Claude yanıtı tamamlanmadı (stop_reason: {cevap.get('stop_reason')})")
            break
        except Exception as e:  # noqa: BLE001 — SDK'nın kendi hataları da yedeğe düşmeli
            if model == modeller[-1]:
                raise
            print(f"::warning::Pazar yorumu {model} ile alınamadı ({e}); {modeller[-1]} ile deneniyor")
    return _json_metni(cevap), cevap


def _turkiye_uyar(haberler, gelismeler, oy_gunu, girdi=None):
    """Türkiye maddesi zorunluyken eksikse (ya da yalnız takvim anlatıyorsa) yalnız uyarı (paylaşım durmaz, yeniden
    istek yok; gece kontrolü görür); yedekse yalnız bilgi satırı (nedeni, haftalık kur ve maddenin türüyle). Sayım
    yapılmaz; satır iş akışı günlüğünde kalır. TCMB/TÜİK olayı varken tarama Türkiye satırı bulamadıysa ayrıca uyarı.
    Zorunluluk modele giden bayraklardan (girdi) okunur."""
    girdi = girdi or {}
    deger = turkiye_degerlendir(gelismeler, oy_gunu, girdi.get("dolar_tl_haftalik_degisim_yuzde"), girdi.get("bugun"))
    if deger["kacirildi"]:
        print(f"::warning::Türkiye: bu hafta {', '.join(deger['kacirildi'])} vardı ama haber taramasının Türkiye "
              "bölümünde kaynaklı satır yok (tarama olayı kaçırdı); bu olay Türkiye maddesini zorunlu kılmadı")
    zorunlu = bool(girdi.get("turkiye_maddesi_zorunlu"))
    eksik = turkiye_eksikleri(haberler, gelismeler, oy_gunu, zorunlu=zorunlu)
    tr = [h for h in haberler or [] if h.get("konu") == "Türkiye"]
    turler = "/".join(dict.fromkeys(_madde_turu(h.get("metin"), gelismeler) for h in tr))
    if eksik:
        print(f"::warning::Türkiye maddesi haftanın gelişmelerinde eksik ({'; '.join(eksik)}; {deger['neden']}); "
              f"özetteki Türkiye satırları: {[s for _, s in turkiye_maddeleri(gelismeler, oy_gunu)][:3]}")
    elif haberler and gelismeler:
        if zorunlu:
            print(f"Türkiye maddesi haftanın gelişmelerinde yer aldı (zorunlu; madde: {turler}; {deger['neden']}).")
        elif tr:
            print(f"Türkiye maddesi bu hafta yer buldu (yedek; madde: {turler}; {deger['neden']}).")
        else:
            print(f"Türkiye maddesi bu hafta yer bulmadı (yedek; {deger['neden']}).")


def yz_yorum(girdi, gelismeler=None, vadeler=None, onceki=None):
    """Claude'dan yorum alır; kurallara uymazsa hataları göstererek en fazla 2 kez yeniden ister."""
    anahtar = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not anahtar:
        return None
    mesajlar = [{"role": "user", "content":
                 "Bu haftanın gram gümüş verileri ve haftanın gelişmeleri aşağıda (JSON). "
                 f"{vade_basligi(vadeler or VADELER)} için yorumu yaz.\n\n" + json.dumps(girdi, ensure_ascii=False, indent=1)}]
    oy_gunu = bool(girdi.get("turkiye_oy_gunu"))
    bakim = takvim_bakim_uyarisi(girdi.get("bugun"))
    if bakim:
        print(f"::warning::{bakim}")
    son_saglam = None                       # vadeleri kurallara uyan son yanıt (haberler sorunlu olsa da)
    for tur in range(3):
        # Son denemede önce yedek model: kurallara uymama asıl modele özgüyse pazar paylaşımı yine de çıkar
        metin, cevap = _cagir(anahtar, mesajlar, vadeler, _modeller()[::-1] if tur == 2 else None)
        try:
            yorum = json.loads(metin)
        except ValueError:
            hatalar = ["yanıt geçerli JSON değil"]
        else:
            hatalar = denetle(yorum, gelismeler, vadeler, onceki, oy_gunu)
            haber_hatalari, haberler = haberler_ayikla(yorum.get("haberler"), gelismeler, oy_gunu)
            # Haber sayfası için en az 3 geçerli madde yeter: fazlası kırpılır, kuralsız madde atılır (yeniden istek
            # yok; her istek kredi harcar). 3'ten az geçerli madde varsa yorum yeniden istenir.
            haber_tamam = not gelismeler or len(haberler) >= HABER_EN_AZ
            if not hatalar:
                siyaset_var = not oy_gunu and bool(siyasi_maddeler(gelismeler))
                # Kırpmada zorunlu maddeler korunur: Siyaset (varsa) ve kayda değer Türkiye gelişmesi (İ+, Rıdvan,
                # 30 Kasım 2026 15:09; modele giden bayrak); yedek Türkiye maddesi korunmaz
                korunan = ((["Siyaset"] if siyaset_var else [])
                           + (["Türkiye"] if girdi.get("turkiye_maddesi_zorunlu") else []))
                yorum["haberler"] = haber_kirp(haberler, korunan) if len(haberler) >= HABER_EN_AZ else []
                son_saglam = yorum
                if haber_tamam:
                    kullanim = cevap.get("usage", {})
                    print(f"Yapay zekâ yorumu alındı ({cevap.get('model') or MODEL}, {kullanim.get('input_tokens')} girdi / "
                          f"{kullanim.get('output_tokens')} çıktı token, {tur + 1}. deneme)")
                    if haber_hatalari:
                        print(f"::warning::Haftanın gelişmeleri: kurala uymayan maddeler atıldı ({haber_hatalari}); "
                              f"{len(yorum['haberler'])} madde kaldı")
                    # Rıdvan, 8–9 Kasım 2026: siyasi gelişme varken yorumda yoksa uyarı; paylaşım durmaz
                    # TCMB/TÜİK olayı ya da kur şoku varsa tek Türkiye maddesi onu anlatabilir (K10, K12)
                    turkiye_olayi = bool(set(girdi.get("turkiye_kayda_deger") or [])
                                         & ({ad for ad, _ in TURKIYE_OLAY_LISTELERI} | {KUR_KAYDA_DEGER}))
                    eksik = siyaset_eksikleri(yorum, yorum["haberler"], gelismeler, oy_gunu, vadeler, turkiye_olayi)
                    if eksik:
                        print(f"::warning::Siyasi gelişme yorumda eksik ({'; '.join(eksik)}); özetteki siyasi maddeler: "
                              f"{[m for _, m in siyasi_maddeler(gelismeler)][:3]}")
                    elif siyaset_var:
                        # K12 atlaması (denetim K15): yalnız Türkiye siyasi gelişmesi var, tek Türkiye maddesi TCMB/TÜİK
                        # olayını ya da kur şokunu anlattı; siyasi gelişme yalnız vade metninde
                        haber_maddesi = (any(b == "siyaset" for b, _ in siyasi_maddeler(gelismeler))
                                         or turkiye_siyasi_madde_var(yorum["haberler"]))
                        print("Siyasi gelişme yorumda yer aldı (haber maddesi ve vade metni)." if haber_maddesi else
                              "Siyasi gelişme yorumda yer aldı (vade metni; haber maddesi tek Türkiye maddesine bırakıldı).")
                    _turkiye_uyar(yorum["haberler"], gelismeler, oy_gunu, girdi)
                    return degisim_temizle(yorum, onceki, vadeler)
            hatalar += haber_hatalari
        print(f"Uyarı: yorum kurallara uymadı ({tur + 1}. deneme): {hatalar}", file=sys.stderr)
        mesajlar += [{"role": "assistant", "content": metin},
                     {"role": "user", "content": "Şu sorunlar var, kurallara uyarak yeniden yaz:\n- "
                      + "\n- ".join(hatalar)}]
    if son_saglam is not None:
        # Yalnızca "Haftanın gelişmeleri" maddeleri uymadı: yorum yine yayımlanır. En az 3 geçerli madde varsa onlar,
        # yoksa sayfa çıkmaz (kaydırmalı 3 sayfa). Pazar paylaşımı haber sayfası yüzünden hiçbir zaman durmaz.
        if len(son_saglam["haberler"]) < HABER_EN_AZ:
            son_saglam["haberler"] = []
        print(f"::warning::Haftanın gelişmeleri maddeleri kurallara uymadı ({hatalar}); "
              + ("geçerli maddelerle devam" if son_saglam["haberler"] else "sayfa bu hafta çıkmayacak"))
        _turkiye_uyar(son_saglam["haberler"], gelismeler, oy_gunu, girdi)
        return degisim_temizle(son_saglam, onceki, vadeler)
    raise RuntimeError(f"Yapay zekâ yorumu 3 denemede kurallara uymadı: {hatalar}")


# ---------------------------------------------------------------- site için ayrıntılı açıklama (bot/pazar_sayfa.py)
# Rıdvan, 16 Kasım 2026 15:50: "Web sitesine girenler son pazarın yorumunu daha detaylı bir şekilde görmelerini
# istiyorum"; 16:06 "2- uygun": her vadeye ayrıntılı açıklama, pazar yorumundan sonra ayrı küçük bir istekle.
# Instagram'daki yorum değişmez; bu istek paylaşımdan sonra çalışır (paylas.yml → yayinla) ve yayımlanmış yorumun
# yönünü, gücünü ve içeriğini veri olarak alır, yalnızca ayrıntılandırır. Kurallar yorumla aynı (YASAK, rakam yok,
# kurum/olay adı yalnız haber özetinde geçiyorsa, kişi/parti adı yok). Denetimden geçmezse bir kez yeniden istenir;
# yine olmazsa sayfa açıklamasız çıkar. Haftalık ek maliyet birkaç sent (orta çaba, arama yok).
UZUN_SINIR = {"gerekce": 70, "donus": 50, "izleme": 50}
UZUN_PAY = 8
UZUN_CABA = os.environ.get("YZ_UZUN_CABA", "").strip() or "medium"
UZUN_YANIT_SINIRI = 16000
UZUN_ALAN_ADI = {"gerekce": "Neden bu yön", "donus": "Görünüm ne zaman değişebilir", "izleme": "İzlenecekler neden önemli"}


def uzun_sistem(oy_gunu=False):
    vade_satiri = "; ".join(f"{v['anahtar']} = {v['ad'].lower()} ({v['ufuk']})" for v in VADELER)
    return f"""Günlük Gümüş sitesinin "Pazar analizi" sayfası için Türkçe ayrıntılı açıklama yazıyorsun.
Girdi: bu haftanın Instagram'da yayımlanmış kısa ve orta vade gram gümüş yorumu, dönem istatistikleri (yüzde değişimler),
"Haftanın gelişmeleri" maddeleri ve web aramasıyla derlenmiş haftanın haber özeti. Vadeler: {vade_satiri}.

Görev: yayımlanmış yorumu AYRINTILANDIR. Ağır basan yönü, gücü ve yorumdaki görüşleri değiştirme, onlarla çelişme,
yeni bir tahmin ekleme. Her vade için üç alan:
- gerekce (en fazla {UZUN_SINIR['gerekce']} kelime): ağır basan yönün gerekçesi. Verilerde ne görülüyor (ons, dolar/TL,
  altın/gümüş paritesi hareketlerinin yönü ve büyüklüğü SÖZLE) ve haftanın gelişmelerindeki hangi etkenler bu yönü
  destekliyor.
- donus (en fazla {UZUN_SINIR['donus']} kelime): hangi gelişme ya da veri değişirse görünüm tersine dönebilir; karşı
  yönün de mümkün olduğunu temkinli dille anlat.
- izleme (en fazla {UZUN_SINIR['izleme']} kelime): yorumdaki "izlenecekler"in gram gümüşü hangi kanaldan (ons fiyatı mı,
  dolar/TL kuru mu) ve nasıl etkileyebileceği.

Kurallar (SPK III-37.1 md. 78–80; yönlendirici olmayan genel yorum):
1. Al, sat, tut, ekle, azalt gibi okura yönelik çağrı ve emir kipi yok. Hedef, destek, direnç, seviye, stop yok.
   "Fırsat", "kesin", "garanti", "mutlaka", "tavsiye", "öneri", "portföy", "pozisyon", "kazanç" sözleri yok. Abartı yok.
2. Hiç rakam yazma: sayı, yüzde, yıl, tarih rakamı yok (rakamlar sayfada ayrıca gösteriliyor). Büyüklüğü sözle anlat
   ("belirgin", "sınırlı", "sert").
3. Koşullu ve temkinli dil: "olabilir", "işaret ediyor", "baskı yaratmış olabilir". Kesinlik bildirme.
4. Kurum ve olay adları (Fed, TCMB, ECB, ABD yönetimi, seçim, gümrük vergisi, savaş, yaptırım…) yalnızca haftanın haber
   özetinde geçiyorsa kullanılabilir; özet yoksa hiç kullanma. Kişi ve parti adı hiçbir alanda yazılmaz (kurum adıyla).
5. Siyasi gelişmeler yalnızca ons, dolar ya da dolar/TL üzerindeki olası etkisiyle anlatılır; görüş, övgü, eleştiri,
   seçim tahmini yok. Haber özetinde olmayan olay uydurma.
6. Yalnız kısa ve orta vade; uzun vadeden söz etme. Model, şirket ya da "yapay zekâ" adı yazma.
7. Sade Türkçe, kısa cümleler; her alan tek paragraf.{chr(10) + "8. Bugün Türkiye'de oy verme günü: seçimle ilgili hiçbir şey yazma." if oy_gunu else ""}
Yanıt yalnızca istenen JSON."""


def uzun_sema():
    alanlar = {a: {"type": "string"} for a in UZUN_SINIR}
    vade = {"type": "object", "properties": alanlar, "required": list(UZUN_SINIR), "additionalProperties": False}
    return {"type": "object", "properties": {v["anahtar"]: vade for v in VADELER},
            "required": [v["anahtar"] for v in VADELER], "additionalProperties": False}


def uzun_denetle(uzun, gelismeler=None, oy_gunu=False):
    """Ayrıntılı açıklamada kurala uymayanlar (boşsa yayımlanabilir). Yorumla aynı yasaklar."""
    ozet = _kucuk((gelismeler or {}).get("metin") or "")
    hatalar = []
    for v in VADELER:
        alanlar = (uzun or {}).get(v["anahtar"]) or {}
        for alan, sinir in UZUN_SINIR.items():
            metin = (alanlar.get(alan) or "").strip()
            yer = f"{v['anahtar']}.{alan}"
            if not metin:
                hatalar.append(f"{yer}: boş")
                continue
            kelime = len(metin.split())
            if kelime > sinir + UZUN_PAY:
                hatalar.append(f"{yer}: {kelime} kelime (en fazla {sinir})")
            kucuk = _kucuk(metin)
            for desen, ad in YASAK:
                if re.search(desen, kucuk):
                    hatalar.append(f"{yer}: yasak ifade ({ad}): {metin!r}")
                    break
            if re.search(r"uzun vade", kucuk):
                hatalar.append(f"{yer}: uzun vade yazılmaz")
            siyasi = _siyasi_sorun(kucuk, oy_gunu)
            if siyasi:
                hatalar.append(f"{yer}: {siyasi}")
            for grup, desenler in OLAY_GRUPLARI.items():
                bulunan = next((m.group(0) for d in desenler for m in [re.search(d, kucuk)] if m), None)
                if bulunan and not any(re.search(d, ozet) for d in desenler):
                    hatalar.append(f"{yer}: güncel olay/kurum ({grup}: {bulunan!r}) haber özetinde geçmiyor, kullanma")
    return hatalar


def uzun_yaz(kayit):
    """Pazar kaydına (bot/pazar_sayfa.py) ayrıntılı açıklama: {"kisa": {gerekce, donus, izleme}, "orta": {…}} ya da None."""
    anahtar = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not anahtar:
        print("::warning::Ayrıntılı açıklama: ANTHROPIC_API_KEY yok.")
        return None
    gel = kayit.get("gelismeler") or {}
    oy_gunu = bool(gel.get("oy_gunu"))
    girdi = {
        "yorum_tarihi": kayit["tarih"],
        "veri_ani": kayit.get("veri_ani"),
        "yayimlanan_yorum": {v["anahtar"]: {k: kayit["yorum"][v["anahtar"]].get(k)
                                            for k in ("yon", "guc", "ozet", "durum", "seyir", "izlenecek", "degisim")}
                             for v in VADELER},
        "donem_istatistikleri": {v["anahtar"]: kayit.get("istatistik", {}).get(v["anahtar"]) for v in VADELER},
        "haftanin_gelismeleri_maddeleri": kayit.get("haberler") or [],
        "haftanin_haber_ozeti": gel.get("metin") or "Bu hafta haber özeti yok.",
    }
    mesajlar = [{"role": "user", "content": "Bu haftanın yayımlanmış yorumu ve verileri aşağıda (JSON). Her vade için "
                 "ayrıntılı açıklamayı yaz.\n\n" + json.dumps(girdi, ensure_ascii=False, indent=1, default=str)}]
    hatalar = []
    for tur in range(2):
        try:
            cevap = _api(anahtar, {
                "model": MODEL, "max_tokens": UZUN_YANIT_SINIRI, "system": uzun_sistem(oy_gunu), "messages": mesajlar,
                "output_config": {"effort": UZUN_CABA, "format": {"type": "json_schema", "schema": uzun_sema()}},
            }, zaman_asimi=300)
        except RuntimeError as e:
            print(f"::warning::Ayrıntılı açıklama isteği başarısız: {e}")
            return None
        metin = _json_metni(cevap)
        try:
            uzun = json.loads(metin)
        except ValueError:
            uzun, hatalar = None, ["yanıt geçerli JSON değil"]
        else:
            hatalar = uzun_denetle(uzun, gel, oy_gunu)
        if not hatalar and cevap.get("stop_reason") in ("end_turn", "stop_sequence"):
            k = cevap.get("usage", {})
            print(f"Ayrıntılı açıklama alındı ({MODEL}, {UZUN_CABA}; {k.get('input_tokens')} girdi / "
                  f"{k.get('output_tokens')} çıktı token, {tur + 1}. deneme)")
            return {v["anahtar"]: {a: uzun[v["anahtar"]][a].strip() for a in UZUN_SINIR} for v in VADELER}
        print(f"Uyarı: ayrıntılı açıklama kurallara uymadı ({tur + 1}. deneme): {hatalar}", file=sys.stderr)
        mesajlar += [{"role": "assistant", "content": metin or "{}"},
                     {"role": "user", "content": "Şu sorunlar var, kurallara uyarak yeniden yaz:\n- " + "\n- ".join(hatalar)}]
    print(f"::warning::Ayrıntılı açıklama 2 denemede kurallara uymadı ({hatalar}); sayfa açıklamasız çıkar.")
    return None


# ---------------------------------------------------------------- örnek (yerel önizleme)
# Örnekteki haberler uydurmadır; yalnızca görsel ve açıklama düzenini denemek içindir.

ORNEK_GELISMELER = {
    "metin": (
        "## 1. Gümüş bu hafta\nOns gümüş hafta başındaki gerilemenin ardından cuma günü haftayı yükselişle "
        "kapattı; altın da yükseldi (16.10). (kaynak: ornek-haber.com)\n"
        "## 2. Dolar ve faiz\nFed yetkilileri faiz indirimlerinde acele edilmeyeceğini söyledi; dolar haftayı "
        "yatay kapattı (15.10). (kaynak: ornek-ajans.com)\n"
        "## 3. Talep ve arz\nGüneş paneli üreticilerinden gelen talebin güçlü kaldığı bildirildi (14.10). "
        "(kaynak: ornek-haber.com)\n"
        "## 4. Türkiye\nDolar/TL hafta boyunca kademeli yükselişini sürdürdü (16.10). (kaynak: ornek-ajans.com)\n"
        "## 5. Daha uzun dönem\nGümüş son bir yılda belirgin yükseldi; arz açığının sürdüğü tahmin ediliyor. "
        "(kaynak: ornek-kurum.org)\n"
        "## 6. Önümüzdeki hafta\nABD enflasyon verisi ve TCMB faiz kararı takvimde. (kaynak: ornek-ajans.com)"),
    "kaynaklar": [{"url": "https://ornek-haber.com/a", "baslik": "Örnek haber", "alan": "ornek-haber.com"},
                  {"url": "https://ornek-ajans.com/b", "baslik": "Örnek ajans", "alan": "ornek-ajans.com"},
                  {"url": "https://ornek-ajans.com/c", "baslik": "Örnek ajans", "alan": "ornek-ajans.com"},
                  {"url": "https://ornek-kurum.org/d", "baslik": "Örnek kurum", "alan": "ornek-kurum.org"}],
    "arama": 5,
    "model": MODEL,
}

ORNEK_YORUM = {
    "kisa": {
        "yon": "yükseliş", "guc": "orta",
        "ozet": "Cuma toparlanması, kur desteği",
        "durum": "Hafta başında gerileyen ons cuma günü toparlandı; gram fiyattaki artışa dolar/TL de katkı verdi.",
        "seyir": "Ons toparlanmayı sürdürürse gram fiyat desteklenebilir; enflasyon verisi faiz beklentilerini "
                 "sertleştirirse dalgalanma artabilir.",
        "izlenecek": "ABD enflasyon verisi, TCMB kararı, ons",
        "degisim": "Ons cuma günü toparlandı, dolar/TL'deki artış da gram fiyatı destekledi.",
    },
    "orta": {
        "yon": "yükseliş", "guc": "zayıf",
        "ozet": "Kur desteği, ons belirleyici",
        "durum": "Kendi kayıtlarımız kısa; dolar/TL üç ayda istikrarlı yükseldi, Fed temkinli bir dil kullanıyor.",
        "seyir": "Kurdaki eğilim korunursa onstaki düşüşler gram fiyata daha az yansıyabilir; faiz indirimleri "
                 "gecikirse ons baskı altında kalabilir.",
        "izlenecek": "Fed faiz beklentileri, dolar/TL, sanayi talebi",
        "degisim": "",
    },
}

# Örnek önceki yorum: kısa vadede yön değişmiş, orta vadede aynı (değişiklik satırını önizlemede göstermek için).
ORNEK_ONCEKI = {"kisa": {"yon": "düşüş", "guc": "zayıf"}, "orta": {"yon": "yükseliş", "guc": "zayıf"}}

# Örnek "Haftanın gelişmeleri" maddeleri (ORNEK_GELISMELER'den; uydurma, yalnızca düzeni denemek için).
ORNEK_HABERLER = [
    {"konu": "Gümüş", "metin": "Ons gümüş hafta başında geriledi, cuma günü altınla birlikte toparlanarak haftayı kapattı.",
     "kaynak": "ornek-haber.com"},
    {"konu": "Dolar ve faiz", "metin": "Fed yetkilileri faiz indirimlerinde acele edilmeyeceğini söyledi; dolar haftayı yatay kapattı.",
     "kaynak": "ornek-ajans.com"},
    {"konu": "Talep ve arz", "metin": "Güneş paneli üreticilerinden gelen gümüş talebinin güçlü kaldığı bildirildi.",
     "kaynak": "ornek-haber.com"},
    {"konu": "Önümüzdeki hafta", "metin": "ABD enflasyon verisi ve TCMB faiz kararı takvimde.",
     "kaynak": "ornek-ajans.com"},
]


def ornek_veri(bugun):
    """Yerel önizleme için uydurma ama gerçekçi seri (12 Ekim'den beri kayıt + 1 yıllık ECB kuru)."""
    ecb, kur = {}, 41.6
    g = bugun - timedelta(days=380)
    while g <= bugun:
        if g.weekday() < 5:
            kur *= 1.00066
            ecb[g] = round(kur, 4)
        g += timedelta(days=1)
    kayitlar = {}
    ons = [64.8, 65.4, 65.1, 65.9, 66.3]
    gun = bugun - timedelta(days=bugun.weekday())        # bu haftanın pazartesi
    for i, o in enumerate(ons):
        d = gun + timedelta(days=i)
        dolar = max(x for x in ecb if x <= d)
        kayitlar[d] = {"saat": "20:00", "gumus": o, "altin": o * 66.4, "dolar": ecb[dolar],
                       "gram": o * ecb[dolar] / ONS_GRAM}
    return kayitlar, ecb


# ---------------------------------------------------------------- açıklama

# SPK III-37.1 Tebliği EK/3 uyarı notu, harfi harfine (RG 11.07.2013/28704; md. 79: metnin sonunda, dikkat çekici).
# Değiştirilmez; yapay zekâ cümlesi ayrı eklenir (25 Ekim 2026 yasal denetimi: önceki metin 2014 öncesi eski uyarıdan
# uyarlanmıştı ve standart nota bir cümle karışmıştı).
UYARI_EK3 = ("Burada yer alan yatırım bilgi, yorum ve tavsiyeleri yatırım danışmanlığı kapsamında değildir. "
             "Yatırım danışmanlığı hizmeti, yetkili kuruluşlar tarafından kişilerin risk ve getiri tercihleri "
             "dikkate alınarak kişiye özel sunulmaktadır. Burada yer alan yorum ve tavsiyeler ise genel niteliktedir. "
             "Bu tavsiyeler mali durumunuz ile risk ve getiri tercihlerinize uygun olmayabilir. Bu nedenle, sadece "
             "burada yer alan bilgilere dayanılarak yatırım kararı verilmesi beklentilerinize uygun sonuçlar "
             "doğurmayabilir.")
UYARI = UYARI_EK3
# Rıdvan, 25 Ekim 2026 09:29: yapay zekâ cümlesi uyarıdan sonra ayrı paragraf
YZ_NOTU = "Buradaki yorumlar üst düzey yapay zekâ ile üretilmiştir. Hata içerebilir."


def _nasil_kisa(gelismeler):
    """Açıklamadaki kısa hâli (#49; Rıdvan, 23 Kasım 2026 12:49: "açıklama gerekli şeyler dışında kısalmalı",
    "kimse okumaz gereksiz şeyler kalkmalı"). SPK III-37.1 md. 78'in istediği öğeler aynen: dayanak/varsayım (veri,
    haber, doğrulanmaz, uzman incelemesi yok), tahmin etiketi, güvence olmadığı, yenilenme sıklığı, çıkar beyanı.
    Uzun hâli sitedeki pazar sayfasında (_nasil_hazirlandi)."""
    if gelismeler:
        dayanak = ("Fiyat, kur ve pazar sabahı web aramasıyla derlenen haberlerden üst düzey yapay zekâ ile otomatik "
                   "üretilir; haberler doğrulanmaz, uzman incelemesi yoktur.")
    else:
        dayanak = ("Fiyat ve kur verilerinden üst düzey yapay zekâ ile otomatik üretilir; uzman incelemesi yoktur. "
                   "Bu hafta haber taraması yapılamadı.")
    return (f"Nasıl hazırlandı: {dayanak} Ağır basan yön kesin değil, bir tahmindir; alım-satım önerisi değildir, geçmiş "
            "hareketler gelecek için güvence değildir. Her pazar güncellenir. Bu yorum için hiçbir kurumdan ücret ya da "
            "menfaat alınmamıştır.")


def _nasil_hazirlandi(gelismeler):
    # Model ve şirket adı yazılmaz (Rıdvan, 15 Ekim 2026 20:31: "Kaldır"); "yapay zekâ ile" yeterli.
    if gelismeler:
        dayanak = ("Yorumlar aşağıdaki fiyat ve kur verileri ile pazar sabahı web aramasıyla derlenen "
                   "haftanın haberlerinden üst düzey yapay zekâ ile otomatik üretilir; haber özetleri ayrıca "
                   "doğrulanmaz ve yayından önce bir uzman tarafından incelenmez.")
    else:
        dayanak = ("Yorumlar aşağıdaki fiyat ve kur verilerinden üst düzey yapay zekâ ile otomatik üretilir; "
                   "yayından önce bir uzman tarafından incelenmez. Bu hafta haber taraması yapılamadığı için "
                   "yalnızca geçmiş fiyat ve kur hareketlerine dayanır.")
    return (f"Nasıl hazırlandı: {dayanak} Her vadede verilere göre ağır basan yön ve gücü belirtilir; bu bir "
            "değerlendirmedir, kesinlik ya da alım-satım önerisi değildir. Tahmin niteliğindedir; geçmiş hareketler gelecek için güvence "
            "değildir. Her pazar güncellenir. Bu yorum için hiçbir kurumdan ücret ya da menfaat alınmamıştır.")


# ---------------------------------------------------------------- seslendirme (pazar Reels'i)
# Rıdvan (17 Ekim 2026): pazar analizi sesli olsun, erkek sesiyle, analizin TAMAMI okunsun (kısaltma yok).
# Metni Claude'un yazdığı analizden kurulur (ayrı bir istek yok): ekranda ne varsa o okunur. Sahneler pazar
# Reels'iyle aynı: kapak, kısa ve orta vade, "Haftanın gelişmeleri" (9 Kasım 2026'dan beri; Rıdvan: "Sesli olan
# bölümde 4 sayfa olsun"), kapanış. Her sahne parçalar listesidir: [(öğe, metin)];
# öğe adları şablondaki (templates/yorum-reels.html) belirme anlarını sese göre ayarlamak için kullanılır.

# Haber sahnesinin okunuşu: başlık, her maddenin konusu ve cümlesi, sonda kaynak notu. Kaynak alan adları
# ("tr.investing.com") sesli okunmaz; ekranda ve açıklamada yazılıdır, not bunu söyler.
HABER_OKUMA_BASLIK = "Haftanın gelişmeleri, {hafta}."
HABER_OKUMA_NOT = "Haberler web aramasıyla derlendi; kaynaklar ekranda ve açıklamada."


def _haber_onek_a(konu):
    """Konu girişinin bugünkü (A) okunuşu: "Gümüş: ", Siyaset için "Gündemde, " (#66)."""
    return HABER_OKUMA_ONEK.get(konu) or f"{HABER_KONU_OKUMA.get(konu, konu)}: "


def _haber_onek(h, secim):
    """Bir haber maddesinin konu girişi (#70). secim None → bugünkü okunuş, birebir. Seçim varsa haftanın seçeneği;
    madde cümlesi konunun köküyle başlıyorsa ("Gündemde ateşkes …", "Türkiye'de …") giriş hiç okunmaz. Her hata A."""
    if secim is None:
        return _haber_onek_a(h["konu"])
    try:
        ilk = re.match(r"[^\s,.:;]+", h["metin"].strip())
        kok = GECIS_KOK.get(h["konu"])
        if kok and ilk and kok in _tr_kucuk(ilk.group(0)):
            return ""
        secenekler = GECIS_TABLOSU["haber_konu"][h["konu"]]
        if len(secenekler) > 3:   # uzun liste: haftaya göre kendi sırası (yuva k = 4)
            return secenekler[(secim["_hafta"] + 4) % len(secenekler)]
        i = secim.get("haber_konu", 0)
        return _haber_onek_a(h["konu"]) if i == 0 else secenekler[i]
    except Exception:
        return _haber_onek_a(h.get("konu", ""))


def haber_okuma(v, secim=None):
    """"Haftanın gelişmeleri" sahnesinin okunacak parçaları; haber yoksa boş liste (sahne de yok).
    secim: gecis_secimi() sonucu (#70); None → bugünkü okunuş, birebir."""
    haberler = v.get("haberler") or []
    if not haberler:
        return []
    hafta = v.get("hafta_araligi") or "bu hafta"
    sahne = [("baslik", _gecis("haber_baslik", secim, HABER_OKUMA_BASLIK, hafta=hafta))]
    for i, h in enumerate(haberler):
        onek = _haber_onek(h, secim)
        sahne.append((f"haber-{i}", f"{onek}{h['metin'].rstrip('.')}."))
    sahne.append(("haber-not", HABER_OKUMA_NOT))
    return sahne


# Siteye yönlendirme (#48; Rıdvan, 19 Kasım 2026 20:01: "web sitesinde daha detaylı analiz olduğunu kısa bir cümle ile
# söylememiz gerekir"; 20:09 "Üçünü de uygulayalım"; 20:16 "kısa süre içinde" ifadesi olmasın; 20:23 "Ayrıntılısı diye bir
# kalıp normalde kullanılmıyor. Daha ayrıntılı analiz sitemizde: Link bio da."). Kaydırmalının son sayfasında, sesli
# Reels'in kapanış sahnesinde ve okumasında. Açıklamada yok (Rıdvan, 23 Kasım 2026 12:49 "a": açıklama 2200 sınırına
# dayanıyor). Gecikme ifadesi eklenmez.
SITE_GORSEL = "Daha ayrıntılı analiz sitemizde · Link bio'da"
SITE_OKUMA = "Daha ayrıntılı analiz sitemizde, bağlantı profilde."


KAPANIS_YASAL_OKUMA = "Bu yorum üst düzey yapay zekâ ile üretilmiştir; bir değerlendirmedir, yatırım tavsiyesi değildir."
KAPANIS_SON_OKUMA = "Takip edin, kaçırmayın."


def kapanis_okuma(vadeler=None, secim=None):
    """Kapanış okuması. secim None → bugünkü metin, birebir (#70: yalnız site cümlesi ve son söz döner; yasal cümle
    ve "… her pazar saat on birde." hiç değişmez)."""
    site = _gecis("site", secim, SITE_OKUMA) if secim else SITE_OKUMA
    son = _gecis("son", secim, KAPANIS_SON_OKUMA) if secim else KAPANIS_SON_OKUMA
    return (f"{KAPANIS_YASAL_OKUMA} "
            f"{vade_basligi(vadeler or VADELER)} gümüş görünümü her pazar saat on birde. {site} {son}")


KAPANIS_OKUMA = kapanis_okuma()   # geriye uyum: hep bugünkü (A) metin


# ---------------------------------------------------------------- geçiş cümleleri (#70)
# Pazar Reels'inin SESLİ okumasında sahneler arası küçük geçiş cümleleri haftaya göre döner; ekrandaki hiçbir şey
# (şablonlar, kaydırmalı gönderi, açıklama) değişmez, öğe adları ve sahne sayısı da aynı kalır. Seçenekler yalnız bu
# tablodan gelir: model doğaçlama yazmaz, istem değişmez. Kapatmak: GECIS_CUMLELERI = False → hep A (bugünkü okunuş).
GECIS_CUMLELERI = True
GECIS_BASLANGIC = date(2026, 12, 20)   # 0. hafta
# Rıdvan'ın onay tablosu (#70; onay 14 Ara 2026 16:28 "uygun"). Her yuvada 0 = A = bugünkü metin, birebir.
GECIS_TABLOSU = {
    "ileri": ("Ayrıntılar geliyor.", "Şimdi ayrıntılara geçelim.", "Gelin, ayrıntılara bakalım."),
    "vade_baslik": ("{ad}, {ufuk}.", "{ad}, {ufuk}.", "{ad} görünümü, {ufuk}."),   # B = A (Rıdvan 14 Ara 15:59: "2 kere şimdi demesine gerek yok")
    "haber_baslik": (HABER_OKUMA_BASLIK, "Bu haftanın öne çıkan gelişmeleri, {hafta}.",
                     HABER_OKUMA_BASLIK),   # C = A (Rıdvan 14 Ara 15:59: "baştaki şimdi ve sondaki bakalım kelimeleri kalkıyor")
    "haber_konu": {
        "Gümüş": ("Gümüş: ", "Gümüş cephesinde, ", "Gümüşte, "),
        "Dolar ve faiz": ("Dolar ve faiz: ", "Dolar ve faiz tarafında, ", "Dolar ve faizde, "),
        "Talep ve arz": ("Talep ve arz: ", "Talep ve arz tarafında, ", "Talep ve arzda, "),
        "Türkiye": ("Türkiye: ", "Türkiye'de, ", "Türkiye cephesinde, "),
        "Siyaset": ("Gündemde, ", "Bu hafta gündemde, ", "Bu haftaki gündem, ", "Gündem, ", "Gündem; "),
        # okunuşu Gündem (#66). Rıdvan 14 Ara 16:15: "Gündemdeki gelişme" olmasın, "Bu haftaki gündem", "Gündem," ve
        # "Gündem;" kullanılsın; "Bu hafta gündemde" uygun ("Gündemden" çıktı). 5 seçenek kendi sırasıyla döner.
        "Önümüzdeki hafta": ("Önümüzdeki hafta: ", "Takvimde, ", "İleriye bakarsak, "),
    },
    "site": (SITE_OKUMA, "Daha ayrıntılı analizi sitemizde bulabilirsiniz, bağlantı profilde.",
             "Daha ayrıntılı analiz için sitemize uğrayın, bağlantı profilde."),
    "son": (KAPANIS_SON_OKUMA, "Takipte kalın, haftaya görüşmek üzere.", "Haftaya yine buradayız, takip edin."),
    # Açılış selamı (#74): GECIS_YUVALARI'nda değil, kendi bayrağı ve kendi sırasıyla döner (acilis_selami). A yok:
    # selam yoksa bugünkü okunuş. Yeni onaylı cümle listenin sonuna eklenir; dönüş liste uzunluğuyla kendiliğinden ayarlanır.
    "acilis": [
        "Merhaba, haftalık gümüş özetine hoş geldiniz.",
        "İyi pazarlar, geçen haftanın gümüş özetiyle buradayız.",
        "Günaydın, haftanın gümüş özeti karşınızda.",
        "Merhaba, gümüşte bir haftayı daha geride bıraktık.",
    ],
}
# Açılış selamı (#74; Rıdvan, 21 Aralık 2026: "2 b ve c olsun dönüşümlü olabilir. ek 2 tane de gerekiyor"; ses
# örneklerinden sonra "hepsi uygun" → D ve E de girdi): pazar Reels'inin kapak sahnesinin en başında, "Gümüş görünümü:
# …" cümlesinden önce yalnız okunur (ekran, öğe adları ve sahne sayısı değişmez). Durumsuz: w = (gelen pazar −
# ACILIS_BASLANGIC) // 7, cümle w % len(liste). Başlangıçtan önce, bayrak kapalıyken ya da her hatada selamsız.
ACILIS_SELAMI = True
ACILIS_BASLANGIC = date(2026, 12, 27)
GECIS_YUVALARI = ("ileri", "vade_baslik", "haber_baslik", "haber_konu", "site", "son")   # k = 1..6
# Çift okuma koruması: madde cümlesinin ilk kelimesi konunun kökünü içeriyorsa giriş okunmaz.
GECIS_KOK = {"Gümüş": "gümüş", "Dolar ve faiz": "dolar", "Talep ve arz": "talep", "Türkiye": "türkiye",
             "Siyaset": "gündem", "Önümüzdeki hafta": "önümüzdeki"}
_AYLAR_TR = ("Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım",
             "Aralık")


def _tr_kucuk(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


def _yorum_gunu(v, bugun=None):
    """Yorumun tarihi: bugun (date) verilmişse o; yoksa v["tarih"] ("20 Aralık 2026", main.yorum_hazirla); yoksa None."""
    try:
        if isinstance(bugun, date):
            return bugun
        t = (v or {}).get("tarih")
        if isinstance(t, date):
            return t
        gun, ay, yil = str(t).split()
        return date(int(yil), _AYLAR_TR.index(ay) + 1, int(gun))
    except Exception:
        return None


def gecis_secimi(gun):
    """{yuva: seçenek indeksi (0 = A)} ya da None (bayrak kapalı ya da tarih yok → bugünkü okunuş).
    Durumsuz: w = (gün − 20 Ara 2026) // 7, yuva k (1..6) için (w + k) % 3."""
    if not GECIS_CUMLELERI or not isinstance(gun, date):
        return None
    gun = gun + timedelta(days=(6 - gun.weekday()) % 7)   # gelen pazara (cumartesi denemesi pazarın okunuşunu göstersin)
    w = (gun - GECIS_BASLANGIC).days // 7
    secim = {y: (w + k) % 3 for k, y in enumerate(GECIS_YUVALARI, 1)}
    secim["_hafta"] = w   # 3'ten uzun listeler (Gündem) kendi uzunluğuyla döner
    return secim


def _gecis(yuva, secim, a_metni, **alan):
    """Bir yuvanın okunuşu; her hatada A (a_metni)."""
    try:
        i = (secim or {}).get(yuva, 0)
        return (GECIS_TABLOSU[yuva][i] if i else a_metni).format(**alan)
    except Exception:
        try:
            return a_metni.format(**alan)
        except Exception:
            return a_metni


def acilis_selami(gun):
    """#74: bu pazarın açılış selamı ya da "" (bayrak kapalı, tarih yok, başlangıçtan önce ya da herhangi bir hata)."""
    try:
        if not ACILIS_SELAMI or not isinstance(gun, date):
            return ""
        gun = gun + timedelta(days=(6 - gun.weekday()) % 7)   # gelen pazar (gecis_secimi ile aynı yuvarlama)
        if gun < ACILIS_BASLANGIC:
            return ""
        tablo = GECIS_TABLOSU["acilis"]
        if not isinstance(tablo, (list, tuple)):
            return ""
        liste = [c.strip() for c in tablo if isinstance(c, str) and c.strip()]
        return liste[((gun - ACILIS_BASLANGIC).days // 7) % len(liste)] if liste else ""
    except Exception:
        return ""


def _degisim_okuma(ad, deg):
    if not deg:
        return f"{ad} için veri yok"
    fiil = "geriledi" if deg["yon"] == "dusus" else "yükseldi"
    return f"{ad} {deg['metin']} {fiil}"


def seslendirme_parcalari(v, bugun=None):
    """Pazar Reels'inde okunacak metin, sahne sahne: [[(öğe, metin), …], …] (kapak, vadeler, varsa haberler,
    kapanış). v: main.yorum_hazirla'daki görsel verisi (vadeler: ad, ufuk, etiket, not, yorum, hucreler; haberler:
    konu, metin, kaynak; hafta_araligi; tarih). Geçiş cümleleri (#70) bugun'e, verilmezse v["tarih"]'e göre döner;
    tarih yoksa bugünkü okunuş."""
    try:
        secim = gecis_secimi(_yorum_gunu(v, bugun))
    except Exception:
        secim = None
    try:
        selam = acilis_selami(_yorum_gunu(v, bugun))
    except Exception:
        selam = ""
    deg = v["gram_deg"]
    fiil = "geriledi" if deg["yon"] == "dusus" else "yükseldi"
    # #74: selam aynı öğenin ("baslik") başında okunur; başlık ekranda yine ilk anda belirir
    kapak = [("baslik", f"{selam + ' ' if selam else ''}Gümüş görünümü: {vade_metni(v['vadeler'])}. {v['tarih']}."),
             ("fiyat", f"Gram gümüş {v['gram']} lira; bir haftada {deg['metin']} {fiil}.")]
    for x in v["vadeler"]:
        y = x["yorum"]
        kapak.append((f"vade-{x['anahtar']}",
                      f"{x['ad']}: {y['yon']} ağır basıyor, {GUC_ADI[y['guc']]}. {y['ozet']}."))
    kapak.append(("ileri", _gecis("ileri", secim, "Ayrıntılar geliyor.")))
    sahneler = [kapak]
    for x in v["vadeler"]:
        y = x["yorum"]
        veri = f"{x['etiket']}: " + ", ".join(_degisim_okuma(h["ad"], h["deg"]) for h in x["hucreler"]) + "."
        if x.get("not"):
            veri += f" {x['not']}."
        degisim = ([("degisim", f"Yön değişti. {x['onceki']['tarih_metni']} yorumunda {x['onceki']['yon']} ağır "
                                f"basıyordu. Nedeni: {y['degisim'].rstrip('.')}.")]
                   if x.get("onceki") and (y.get("degisim") or "").strip() else [])
        sahneler.append([
            ("baslik", _gecis("vade_baslik", secim, "{ad}, {ufuk}.", ad=x["ad"], ufuk=x["ufuk"],
                              ad_kucuk=_tr_kucuk(x["ad"]))),
            ("veri", veri),
            ("agir", f"Ağır basan: {y['yon']}, {GUC_ADI[y['guc']]}."),
            *degisim,
            ("durum", f"Durum. {y['durum']}"),
            ("seyir", f"Olası seyir. {y['seyir']}"),
            ("izle", f"İzlenecek: {y['izlenecek']}."),
        ])
    haber = haber_okuma(v, secim)
    if haber:
        sahneler.append(haber)
    sahneler.append([("kapanis", kapanis_okuma(v["vadeler"], secim))])
    return sahneler


def yon_metni(vade):
    """"▼ Düşüş ağır basıyor (orta güçte işaret)" — açıklamada ve görselde aynı ifade."""
    ok = "▲" if vade["yon"] == "yükseliş" else "▼"
    return f"{ok} {vade['yon'].capitalize()} ağır basıyor ({GUC_ADI[vade['guc']]})"


def aciklama(v, yorum, kaynak_satirlari, gelismeler=None, oy_gunu=False):
    vade_satirlari = [f"{x['ad']} ({x['ufuk']}): {yon_metni(yorum[x['anahtar']])} · {yorum[x['anahtar']]['ozet']}"
                      for x in v["vadeler"]]
    # SPK III-37.1 md. 78/2-c: yön değiştiyse değişiklik, gerekçesi ve önceki yorumun tarihi (25 Ekim 2026 denetimi)
    degisim_satirlari = [f"Değişiklik · {x['ad'].lower()}: {x['onceki']['tarih_metni']} yorumunda "
                         f"{x['onceki']['yon']} ağır basıyordu, bu hafta {yorum[x['anahtar']]['yon']}. "
                         f"Nedeni: {yorum[x['anahtar']]['degisim'].rstrip('.')}."
                         for x in v["vadeler"]
                         if x.get("onceki") and (yorum[x["anahtar"]].get("degisim") or "").strip()]
    alanlar = kaynak_alanlari(gelismeler)

    def kur(soru=True, kaynak_sayisi=None):
        satirlar = kaynak_satirlari
        if alanlar:
            secili = alanlar[:kaynak_sayisi] if kaynak_sayisi else alanlar
            ek = f" ve {len(alanlar) - len(secili)} kaynak daha" if len(secili) < len(alanlar) else ""
            satirlar += f"\nHaber kaynakları (web araması): {', '.join(secili)}{ek}"
        parcalar = [
            f"Haftalık gümüş görünümü | Üst düzey yapay zekâ yorumu · {v['tarih']}",
            f"Gram gümüş: {v['gram']} ₺ (haftalık {v['gram_deg']['isaret']} {v['gram_deg']['metin']}) · {v['veri_ani']}",
            "\n".join(vade_satirlari) + "\nAyrıntılar görsellerde, kaydırın →",
            "\n".join(degisim_satirlari) if degisim_satirlari else None,
            SECIM_NOTU if oy_gunu else None,   # Rıdvan, 6 Kasım 2026: "1 ama nedeni yazmalı"
            # Yorum sorusu kaldırıldı (Rıdvan, 25 Ekim 2026 09:19: "Soruyu kaldır").
            _nasil_kisa(gelismeler),
            "Uyarı: " + UYARI,
            YZ_NOTU,
            f"Veriler: {v['veri_ani']} itibarıyla.\n{satirlar}",
            HASHTAG,
        ]
        return "\n\n".join(p for p in parcalar if p)

    # Instagram sınırı 2200 karakter: haber kaynakları kısaltılır.
    for soru, sayi in [(False, None), (False, 6), (False, 4), (False, 3)]:
        metin = kur(soru, sayi)
        if len(metin) <= 2200:
            return metin
    raise RuntimeError(f"Açıklama Instagram sınırını aşıyor ({len(metin)} > 2200 karakter)")


def gecis_takvimi(bas, son):
    """#70: bas–son arasındaki her pazar için yuvaların seçeneği (A/B/C) — onay ve önizleme için."""
    gun = bas + timedelta(days=(6 - bas.weekday()) % 7)
    satirlar = []
    while gun <= son:
        s = gecis_secimi(gun) or {y: 0 for y in GECIS_YUVALARI}
        gundem = GECIS_TABLOSU["haber_konu"]["Siyaset"]
        g = gundem[(s["_hafta"] + 4) % len(gundem)].strip() if "_hafta" in s else "Gündemde,"
        selam = acilis_selami(gun)
        satirlar.append(f"{gun.isoformat()}  " + "  ".join(f"{y}={'ABC'[s[y]]}" for y in GECIS_YUVALARI)
                        + f"  gündem=\"{g}\"" + (f"  selam=\"{selam}\"" if selam else ""))
        gun += timedelta(days=7)
    return satirlar


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "gecis-takvim":
        print("\n".join(gecis_takvimi(date.fromisoformat(sys.argv[2]), date.fromisoformat(sys.argv[3]))))
    else:
        print("Kullanım: python bot/yorum.py gecis-takvim 2026-12-20 2027-01-10")
