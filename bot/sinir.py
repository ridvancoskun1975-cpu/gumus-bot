# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Günlük paylaşım sınırı (Rıdvan): takipçileri rahatsız etmemek için günde en fazla 4 (14 Ekim 2026 21:23; önce 3).
5. ve sonrası Rıdvan onaylamadan gitmez.

NE SAYILIR (Rıdvan, 19 Ekim 2026: "takipçiler bizden gelecek, bizle ilgili görecekleri post, bildirim, reels,
hikâye sayısından bahsediyorum"): takipçinin bizden gördüğü her şey ayrı ayrı sayılır — akış gönderisi, Reels ve
hikâye. Akşam özetinin hikâye kopyası, rehber hikâye videosu ve pazar yorumunun Reels'i de birer tanedir (önceden
bir çalıştırma = bir paylaşım sayılıyordu, hikâye kopyaları sayılmıyordu).

Bir çalıştırmanın gerçek sayısı: yayinla işi paylaştığı her şeyi sayar (bot/main.py → _GORUNEN) ve iş akışı bunu
"gorunen-<deneme>-<sayı>" adlı küçük bir eser olarak saklar. Eseri olmayan (19 Ekim 2026'dan önceki ya da sayıyı
yazamadan biten) çalıştırmalar türüne göre tahmin edilir (TAHMIN; tür "onizleme-<tür>" eserinden okunur).

HİKÂYE ÖNCE DÜŞER (Rıdvan, 19 Ekim 2026 "uygun"): bir çalıştırmanın tamamı günü 4'ün üstüne çıkaracaksa ama hikâye
kopyası olmadan sığıyorsa, çalıştırma hikâyesiz paylaşır (kontrol işinin "hikaye=yok" çıktısı → yayinla'da HIKAYE).
Hikâye kopyası takipçinin akışta zaten gördüğü videodur. Pratikte rehber gününün ve aylık özet gününün akşam
özeti hikâyesiz gider. Hikâyesiz de sığmıyorsa çalıştırma durur ve Rıdvan'ın onayını bekler.

Gün Türkiye saatine göre. Sayım GitHub'ın çalıştırma geçmişinden yapılır (Instagram'a istek atılmaz); Instagram
uygulamasından elle yapılan paylaşımlar sayılmaz.

Sınır doluysa ve onay yoksa kontrol işi hata verip durur: hiçbir şey üretilmez ve paylaşılmaz, GitHub
"Run failed" e-postası gönderir. Onay yalnızca Claude sohbetinden verilir (Rıdvan GitHub'a girmez):
  - tek paylaşım için: Rıdvan "onayla" der, Claude aynı türü Run workflow → onay: true ile yeniden başlatır
    (onaylı çalıştırma hikâyesiyle birlikte tam gider);
  - bir günün tamamı için: Rıdvan izin verirse Claude GUN_SINIRI'na o günü yazar (aşağıda).
Claude onay işaretini ya da GUN_SINIRI'nı Rıdvan sohbette açıkça onaylamadan KULLANMAZ.

ÇİFT PAYLAŞIM KİLİDİ (Rıdvan, 3 Kasım 2026: "çift paylaşım da olmasın lütfen"): GitHub'ın zamanlı çalışmayı
geç başlatması ya da hiç başlatmaması (3 Kasım 2026 sabah Reels'i hiç başlamadı; önceki günler 40–90 dk gecikme)
yüzünden aynı tür bir günde birden çok kez tetiklenebilir: asıl cron, yedek cron (paylas.yml), nöbetçi (nobetci.yml)
ve elle başlatma. Bu tür (TEKIL) bugün zaten paylaşıldıysa çalıştırma paylaşmadan, HATA VERMEDEN biter
(kontrol çıktısı tekrar=evet → uret ve yayinla atlanır). Yalnız onay=true (Rıdvan sohbette açıkça istedi) kilidi aşar;
pazar Reels'ini yeniden gönderme (tür yorum, konu reels-tekrar) kilide takılmaz.
Paylaşılmış sayılan: bugün yayinla işi başarıyla bitmiş ya da bir şey paylaşıp hata vermiş ("yarım") aynı tür.
Sürmekte olan çalıştırma sayılmaz: concurrency grubu yüzünden aynı anda tek çalıştırma yürür, sürüyor görünen
bizden sonra sıradadır; o kendi sırası gelince bu kilide takılır.

GECE YARISI KURALI (4 Kasım 2026): GitHub 3 Kasım 19:10 TR zamanlı çalışmasını 5,5 saat geç, 4 Kasım 00:43'te
başlattı; gün değiştiği için kilit onu "4 Kasım'ın akşam özeti" saydı ve 00:44'te ikinci bir özet (gönderi + hikâye)
gitti (Rıdvan 3 Kasım'da "çift paylaşım da olmasın lütfen" demişti). İki önlem:
  - Geç kalan zamanlı çalışma (gec_kalmis): cron'un asıl tetik anı (son_tetik) başka bir TR gününe aitse ya da o türün
    son saati (SON_SAAT; nöbetçiyle aynı pencere) geçtiyse zamanlı çalışma paylaşmadan, hata vermeden biter
    (tekrar=evet). Elle ve nöbetçinin başlattığı çalışmalar (workflow_dispatch) etkilenmez. Paylaşım gitmediyse
    nöbetçi haber verir.
  - Kilit, gece 00:00–05:00 (GECE_SONU) arasında giden paylaşımı 05:00'ten SONRAKİ çalıştırmalar için o günün
    paylaşımı saymaz: o, bir önceki günün gecikmiş işidir ve günün asıl paylaşımını durdurmamalı. Gecenin içinde
    gelen bir çalıştırma ise o gece gideni görür ve durur. Günlük sınır sayımı yine sayar (takipçi onu gördü).
  - Gece kilidi (gözden geçirme, 4 Kasım 2026): 00:00–05:00 arasında günde bir giden tür (TEKIL) onaysız hiç
    paylaşılmaz; elle başlatılan da (kontrol çıktısı tekrar=evet). Yalnız onay=true aşar.

Kullanım (iş akışında): python3 bot/sinir.py --yayin true|false --onay true|false [--tur T] [--konu N] [--cron C]
Yalnızca standart kitaplık kullanır (kontrol işi Python paketi kurmadan çalışır).
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

GUNLUK_SINIR = 4
# Rıdvan'ın sohbette onayladığı gün istisnaları: {"YYYY-AA-GG" (TR): o gün izin verilen toplam (görünen içerik)}.
GUN_SINIRI = {
    # 14 Ekim 2026 06:10: gece 2 rehber hikâyesi gitti; 13:50 Rehber #3 ve 19:50 akşam özetine (4. ve 5.) onay verdi.
    # (O günün sayısı eski ölçüyle, çalıştırma başınaydı.)
    "2026-10-14": 5,
    # 4 Kasım 2026 ~13:35: gece 00:44'te GitHub gecikmesiyle ikinci akşam özeti (gönderi + hikâye) gitti, güne 2 sayıldı.
    # Rıdvan "Bugün 6'ya izin ver" dedi: rehber #8 hikâye videosuyla (öne çıkana eklensin), akşam özeti hikâyesiz.
    "2026-11-04": 6,
}
# Sabah hikâyesi (#56; Rıdvan, 27 Kasım 2026: hikâyede gün boyu dünkü akşamın fiyatı kalıyordu): hafta içi sabah
# Reels'i hikâyeye de gider ve 1 sayılır. bot/main.py → SABAH_HIKAYE ile aynı olmalı (test_sabah_hikaye.py denetler).
SABAH_HIKAYE = True
# Fiyat hikâyeleri muaf (#56b; Rıdvan, 30 Kasım 2026 15:52: "akşam özetinin hikayesiz gitmesi kullanıcının eski fiyatı
# görme riski taşımıyor mu?"; 15:58: "a yı uygulamak istiyorum ama … aylık özet gününde aylık özetin hikayesi de gitsin
# bence"). Rehber günü (çarşamba) ve aylık özet günü (ayın rehbersiz ilk iş günü) iki FİYAT hikâyesi — sabah Reels'inin
# hikâyesi ve akşam özetinin hikâyesi — günlük sınıra sayılmaz; o günlerde ikisi de gider (hikâyede eski fiyat kalmaz).
# Çarşamba: sabah R + H, rehber R + rehber hikâye videosu, akşam G + H = 6; aylık gün: sabah R + H, aylık özet + hikâyesi,
# akşam G + H = 6. Muafiyet yalnız sabah Reels'i (sabah_5e_izin) ve akşam özeti (fiyat_muaf, fiyat_muaf_sayim)
# çalıştırmasının KENDİ kararında uygulanır: başka hiçbir içerik (rehber, aylık özet, elle tanıtım, arşiv …) bu yerleri
# kullanamaz, onlar fiyat hikâyelerini sayar. Kapalı hâlden (5'li) tek fark akşam özetinin hikâyesinin de gitmesidir;
# 20:00'den sonra karar yok, bu yüzden muafiyet hiçbir paylaşımı (akşam özeti dahil) 5'li düzende gitmeyecekken durdurmaz.
# Olağan gün (4), arşiv günü, cumartesi ve pazar değişmez. Önceden var olan taşma durumları eskisi gibi: rehber bölümü
# 2 hikâye videosu olursa rehber 3 sayılır; sabah R 1 (hikâyesi muaf) + rehber 3 = 4, akşam özeti 5. olur ve onaysız
# durur (bu değişiklikten önce de duruyordu), onayla hikâyesiyle gider. Onay işaretinin davranışı değişmedi.
# False: #56'nın 30 Kasım 15:10'da main'e alınan "5'li" düzeni (SABAH_HIKAYE_5E_IZIN'in açık hâli): o günler yalnız sabah
# hikâyesi 5. yeri alır, akşam özeti hikâyesiz gider (sabah_5e_izin). A düzenine (gün 4, iki hikâye de düşer) dönüş
# ayarı yok; gerekirse Rıdvan'ın kararıyla ayrıca eklenir. CLAUDE.md → "Günlük sınır" istisnası.
FIYAT_HIKAYESI_MUAF = True
# Kitap tanıtımı muaf (Rıdvan, 9 Aralık 2026 14:33: "sayılar artabilir sorun yok. reels, hikaye ve post olarak çıkacak
# hepsi"): 2027 kitap baskısının geri sayım içerikleri (bot/kitap_tanitim.py → GUNLER: 12, 19, 26 ve 28 Aralık 2026; her
# gün sesli Reels + aynı videonun hikâyesi + akış gönderisi) günlük sınıra sayılmaz ve olağan paylaşımlardan hiçbiri
# (hikâyeler dahil) bunlar yüzünden düşmez. Kitap içeriklerinin sayısı ayrı "kitap-gorunen-<deneme>-<sayı>" eserinde
# durur; yalnız o günlerde sayıma katılmaz (başka gün olursa katılır). GUN_SINIRI ve onay işareti değişmez; başka hiçbir
# içerik bu muafiyeti kullanamaz. False: kitap içerikleri o günün sayısına eklenir (olağan kurallar).
# Yayında tanıtımı da aynı muafiyetle (Rıdvan, 14 Aralık 2026 16:26: "01 ocak için ücretsiz kitap yayında tanıtımı istiyorum.
# sonraki haftalarda 1 er kere. 3 hafta yeterli."; sınıra sayılmamasını onayladı): bot/kitap_tanitim.py → YAYINDA_GUNLER
# (1 Ocak 2027 cuma sabah Reels'inden sonra; 9, 16 ve 23 Ocak 2027 cumartesi haftalık özetten sonra). Yalnız bu iki takvimin
# günleri; başka gün kitap içeriği olursa sayılır.
KITAP_TANITIM_MUAF = True
KITAP_ESER_ONEKI = "kitap-gorunen-"
# Ayda iki öneri postu (bot/fikir_postu.py, #73) ve yıl sonu kıyas Reels'i (bot/kiyas.py, #79): muafiyetleri yok, her zaman o çalıştırmanın sayısına eklenir.
FIKIR_ESER_ONEKI = "fikir-gorunen-"
# Bir çalıştırmanın takipçiye gösterdiği içerik sayısı (gerçek sayı eserde yoksa ve bu çalıştırma için):
# reels sabah Reels'i + sabah hikâyesi (SABAH_HIKAYE, #56; önce hikâyesiz 1); post akşam özeti + hikâyesi;
# hafta / ay özet + hikâyesi; yorum kaydırmalı +
# Reels (25 Ekim 2026'dan beri hikâyesiz; main.PAZAR_HIKAYE); bilgi rehber Reels'i + müzikli rehber hikâye videosu (60 sn'yi aşan bölümde 2 video olabilir);
# kisa rehber arşivi Reels'i; kart; yasal kaydırmalı; hikaye elle rehber hikâyesi.
TAHMIN = {"reels": 2 if SABAH_HIKAYE else 1, "post": 2, "hafta": 2, "ay": 2, "yorum": 2, "bilgi": 2, "kisa": 1,
          "kart": 1, "yasal": 1, "hikaye": 1, "tanitim": 1}   # tanitim: bilgi sayfasının bir kezlik tanıtım Reels'i (hikâyesiz)
# Günde bir kez giden türler (çift paylaşım kilidi). hikaye (elle, bölüm no ile) ve tanitim kapsam dışı.
TEKIL = {"reels", "post", "hafta", "ay", "yorum", "bilgi", "kisa", "kart", "yasal"}
# Hikâye kopyası düşerse kalan sayı (yalnız bu türlerde hikâye bir kopyadır ve bırakılabilir)
HIKAYESIZ = {"post": 1, "hafta": 1, "ay": 1, "bilgi": 1}   # yorum: 25 Ekim 2026'dan beri hikâyesiz (2)
if SABAH_HIKAYE:
    HIKAYESIZ["reels"] = 1
TR = ZoneInfo("Europe/Istanbul")
IS_AKISI = "paylas.yml"
YAYIN_ISI = "yayinla"
SURUYOR = {"queued", "in_progress", "waiting", "pending", "requested"}
# Kilit bu saatten (TR) önce giden paylaşımı o günün paylaşımı saymaz (gece yarısı kuralı, yukarıda).
GECE_SONU = (5, 0)
# Bir türün o gün başlatılabileceği son saat (TR). Zamanlı çalışma (gec_kalmis) ve nöbetçi (bot/nobetci.py) aynı
# pencereyi kullanır: sabah Reels'i akşam özetinin yanında gitmesin; akşam özeti 22:30 (paylaşım işi Instagram
# engelinde ~3 saate kadar yeniden dener, gece yarısını geçmesin; geçerse main.yayinla durur).
SON_SAAT = {"reels": (18, 30), "bilgi": (18, 30), "ay": (18, 30), "kisa": (18, 30), "post": (22, 30),
            "hafta": (21, 0), "yorum": (21, 0)}


class SayilamadiHatasi(RuntimeError):
    pass


# ---------------------------------------------------------------- sabah hikâyesi için yer ayırma (#56)
# Sabah hikâyesi günün İLK hikâye kopyasıdır ama söz verilmiş paylaşımların önüne geçmemeli: 20:00 akşam özeti (taahhüt,
# hikâyesiz en az 1) ve 14:00 dilimi (rehber Reels'i + "Rehber" öne çıkanını besleyen rehber hikâye videosu 2, aylık
# özet + hikâyesi 2, rehber arşivi Reels'i 1). Sabah çalıştırması bunlara yer ayırır; sığmıyorsa yalnız sabah
# hikâyesi düşer (Reels gider). Olağan gün 4 (sabah Reels + hikâye, akşam gönderi + hikâye). Rehber ve aylık özet
# gününde sabah hikâyesi düşer, gün yine 4 (sabah Reels, rehber Reels + hikâye videosu, akşam özeti hikâyesiz):
# sabah hikâyesi kalsaydı akşam özeti hikâyesiz de 5. olur ve onaysız DURURDU (taahhüt bozulurdu).
# Arşiv Reels'i gününde sabah hikâyesi kalır, akşam hikâyesi düşer (2 + 1 + 1 = 4).
# Gece yarısı kuralı burada da geçerli (bugun_paylasildi ile aynı): 00:00–05:00 arasında giden dünkü gecikmiş akşam
# özeti günlük sayıya girer ama "bugünün akşam özeti gitti" sayılmaz; 20:00 için yine yer ayrılır.
OGLE_TURLERI = ("bilgi", "ay", "kisa")
MUAF_GUNLERI = ("bilgi", "ay")   # FIYAT_HIKAYESI_MUAF (ve kapalıyken 5'li düzen) yalnız rehber günü ve aylık özet günü
FIYAT_TURLERI = ("reels", "post")   # fiyat hikâyesi taşıyan çalıştırmalar: sabah Reels'i, akşam özeti
TAAHHUT_GUNLERI = range(0, 5)   # pazartesi–cuma: 20:00 akşam özeti


def ogle_plani(gun):
    """(tür ya da None, sayı): bugünün 14:00 zamanlı dilimi takipçiye kaç içerik gösterecek (paylas.yml "Türü
    belirle" ile aynı sıra: rehber bölümü, aylık özet, rehber arşivi). Okunamazsa güvenli taraf: ("?", 2)."""
    if gun.weekday() not in TAAHHUT_GUNLERI:
        return None, 0
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import aylik
        import bilgi
        if bilgi.bugunun_bolumu(gun):
            return "bilgi", TAHMIN["bilgi"]
        if aylik.bugun_mu(gun):
            return "ay", TAHMIN["ay"]
        if bilgi.bugunun_arsiv_bolumu(gun):
            return "kisa", TAHMIN["kisa"]
        return None, 0
    except Exception as e:   # takvim okunamadı: sabah hikâyesi düşsün, söz verilen paylaşımlar yer bulsun
        print(f"::warning::14:00 takvimi okunamadı ({type(e).__name__}: {e}); sabah hikâyesi için güvenli taraf "
              "(rehber varmış gibi yer ayrılır).")
        return "?", 2


def sabah_rezervi(tur, simdi, sayilan):
    """(sayı, açıklama): sabah Reels'inin hikâyesi gitmeden önce günün geri kalanına ayrılacak yer. Yalnız tür reels
    (sabah hikâyesi açıkken), pazartesi–cuma. Bugün zaten paylaşılmış (ya da süren) dilimler yeniden ayrılmaz."""
    if tur != "reels" or not SABAH_HIKAYE:
        return 0, ""
    gun = simdi.astimezone(TR).date()
    if gun.weekday() not in TAAHHUT_GUNLERI:
        return 0, ""
    gunduz = not gece_mi(simdi)
    gitmis = _bugun_gitmis(sayilan, gunduz)
    toplam_, parcalar = 0, []
    o_tur, o_sayi = ogle_plani(gun)
    if o_sayi and not (gitmis & set(OGLE_TURLERI)):
        toplam_ += o_sayi
        parcalar.append(f"14:00 {o_tur} {o_sayi}")
    if "post" not in gitmis:
        toplam_ += HIKAYESIZ["post"]
        parcalar.append(f"20:00 akşam özeti {HIKAYESIZ['post']}")
    return toplam_, ", ".join(parcalar)


def _bugun_gitmis(sayilan, gunduz):
    """Bugün giden (ya da süren) türler. Gündüz çalışan için 00:00–05:00 arasında gidenler sayılmaz: onlar dünün
    gecikmiş işidir (bugun_paylasildi ile aynı gece yarısı kuralı; Ö1, #56 denetimi)."""
    return {x[3] for x in sayilan
            if x[2] in ("paylaşıldı", "yarım", "sürüyor") and not (gunduz and gece_mi(x[1]))}


def muaf_gun_mu(simdi):
    """Bugün (TR) rehber günü ya da aylık özet günü mü (hafta içi, 14:00 diliminin takvimi)."""
    gun = simdi.astimezone(TR).date()
    return gun.weekday() in TAAHHUT_GUNLERI and ogle_plani(gun)[0] in MUAF_GUNLERI


def fiyat_muaf(tur, simdi):
    """FIYAT_HIKAYESI_MUAF: bu akşam özeti çalıştırması bugün fiyat hikâyesi muafiyetiyle mi karar verir (yalnız post,
    yalnız rehber günü ve aylık özet günü). Sabah Reels'i muaf günde sabah_5e_izin ile karar verir: sabah hikâyesi
    sayılmadan Reels + 14:00 dilimi + 20:00 akşam özeti 4'e sığıyorsa gider (5'li düzenle aynı karar, aynı sonuç);
    rehber, aylık özet ve başka içerik sabah hikâyesini sayar (5'li düzenle aynı). Böylece muafiyetin 5'li düzenden tek
    farkı akşam özetinin hikâyesinin de gitmesidir; o 20:00'den sonra hiçbir kararı etkilemez."""
    return bool(SABAH_HIKAYE and FIYAT_HIKAYESI_MUAF and tur == "post" and muaf_gun_mu(simdi))


def fiyat_muaf_sayim(sayilan, simdi):
    """Muaf günde fiyat hikâyeleri düşülmüş sayım: bugünkü sabah Reels'i ve akşam özeti çalıştırmaları en çok 1 sayılır
    (Reels / gönderi; hikâyeleri sayılmaz). Gündüz çalışan için 00:00–05:00 arasında giden dünkü gecikmiş paylaşım
    bugünün fiyat hikâyesi değildir, tam sayılır (gece yarısı kuralı)."""
    gunduz = not gece_mi(simdi)
    return [x[:4] + (min(x[4], 1),) if x[3] in FIYAT_TURLERI and not (gunduz and gece_mi(x[1])) else x
            for x in sayilan]


def sabah_5e_izin(tur, simdi, sayilan):
    """Rehber günü ve aylık özet günü sabah hikâyesinin yeri (#56, Rıdvan 30 Kasım 14:32 "3- b"): 1 ya da 0.
    reels: sabah hikâyesi 5. yer hesabıyla gidebilir (FIYAT_HIKAYESI_MUAF açık da kapalı da). post: yalnız muafiyet
    KAPALIYKEN (30 Kasım 15:10 main'deki 5'li düzen): bugün sabah hikâyesi gerçekten gittiyse (sabah Reels'i
    çalıştırması 2 saydı) akşam özeti 5. olarak YALNIZ hikâyesiz gidebilir (onayla da); muafiyet açıkken akşam özeti
    fiyat_muaf ile karar verir. Başka tür bu yeri hiç kullanamaz."""
    if not SABAH_HIKAYE or tur not in FIYAT_TURLERI:
        return 0
    if not muaf_gun_mu(simdi):
        return 0
    if tur == "reels":
        return 1
    if FIYAT_HIKAYESI_MUAF:
        return 0
    gunduz = not gece_mi(simdi)
    sabah_hikayeli = any(x[3] == "reels" and x[2] in ("paylaşıldı", "yarım") and x[4] >= 2
                         and not (gunduz and gece_mi(x[1])) for x in sayilan)
    return 1 if sabah_hikayeli else 0


def _zaman(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc) if s else None


def bugunun_siniri(gun):
    return GUN_SINIRI.get(gun.isoformat(), GUNLUK_SINIR)


def _eserden(adlar):
    """(gerçek görünen sayı ya da None, tür ya da None) — çalıştırmanın eser adlarından."""
    gorunen, tur = None, None
    for a in adlar:
        if a.startswith("gorunen-"):
            try:
                gorunen = (gorunen or 0) + int(a.rsplit("-", 1)[1])
            except ValueError:
                pass
        elif a.startswith("onizleme-"):
            tur = a[len("onizleme-"):]
    return gorunen, tur


def _ek_eserden(adlar, onek=KITAP_ESER_ONEKI):
    """Kitap tanıtımının (bot/kitap_tanitim.py) ya da öneri postunun (FIKIR_ESER_ONEKI) bu çalıştırmada takipçiye
    gösterdiği içerik sayısı (eser yoksa 0)."""
    n = 0
    for a in adlar:
        if a.startswith(onek):
            try:
                n += int(a.rsplit("-", 1)[1])
            except ValueError:
                pass
    return n


def kitap_muaf(gun):
    """KITAP_TANITIM_MUAF: bu gün (TR) kitap tanıtımı günü mü (Aralık geri sayımı ya da Ocak "yayında" günü); öyleyse kitap
    içerikleri günlük sınıra sayılmaz."""
    if not KITAP_TANITIM_MUAF:
        return False
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import kitap_tanitim
        return gun in kitap_tanitim.GUNLER or gun in kitap_tanitim.YAYINDA_GUNLER
    except Exception as e:   # takvim okunamadı: güvenli taraf, sayılır
        print(f"::warning::Kitap tanıtımı takvimi okunamadı ({type(e).__name__}: {e}); kitap içerikleri sayılıyor.")
        return False


def paylasim_sayisi(calistirmalar, isler, simdi, bu_calistirma, eserler=None):
    """Bugün (TR) bot takipçiye kaç içerik gösterdi ya da göstermek üzere.
    calistirmalar: [{"id": ...}], isler: {calistirma_id: [iş sözlükleri]} (GitHub API biçimi),
    eserler: {calistirma_id: [eser adları]}.
    Döner: [(calistirma_id, zaman, durum, tür, sayı)], zamana göre sıralı. durum: "paylaşıldı", "sürüyor" ya da
    "yarım" (paylaşım işi hata verdi ama bir şey paylaştı)."""
    eserler = eserler or {}
    bugun = simdi.astimezone(TR).date()
    sayilan = []
    for c in calistirmalar:
        if c["id"] == bu_calistirma:
            continue
        gercek, tur = _eserden(eserler.get(c["id"], []))
        kitap = _ek_eserden(eserler.get(c["id"], []))
        fikir = _ek_eserden(eserler.get(c["id"], []), FIKIR_ESER_ONEKI)
        for i in isler.get(c["id"], []):
            if i.get("name") != YAYIN_ISI:
                continue
            if i.get("status") in SURUYOR:
                zaman = _zaman(i.get("started_at")) or simdi
                sayilan.append((c["id"], zaman, "sürüyor", tur, gercek or TAHMIN.get(tur, 2)))
            elif i.get("status") == "completed":
                zaman = _zaman(i.get("completed_at"))
                if not zaman or zaman.astimezone(TR).date() != bugun:
                    continue
                # Kitap tanıtımı (KITAP_TANITIM_MUAF): o günlerde sayılmaz, başka gün olursa çalıştırmanın sayısına eklenir
                ek = fikir + (0 if not kitap or kitap_muaf(zaman.astimezone(TR).date()) else kitap)
                if i.get("conclusion") == "success":
                    # gerçek sayı 0 olabilir (ikinci kilit paylaşmadan bitirdi: tür zaten paylaşılmış, gün artmaz)
                    sayilan.append((c["id"], zaman, "paylaşıldı", tur,
                                    (gercek if gercek is not None else TAHMIN.get(tur, 2)) + ek))
                elif gercek or ek:
                    sayilan.append((c["id"], zaman, "yarım", tur, (gercek or 0) + ek))
    return sorted(sayilan, key=lambda x: x[1])


def toplam(sayilan):
    return sum(x[4] for x in sayilan)


def bugun_paylasildi(sayilan, tur, simdi=None):
    """Bu tür bugün paylaşıldıysa o kayıt (calistirma_id, zaman, durum, tür, sayı), yoksa None.
    Yalnız bitmiş çalıştırmalar ("paylaşıldı" ya da "yarım"); sürenler sayılmaz (sıradakiler).
    Gece yarısı kuralı: 00:00–05:00 arasında giden paylaşım, 05:00'ten SONRAKİ bir çalıştırmayı durdurmaz (dünün
    gecikmiş işidir). Gecenin içindeki bir çalıştırma ise o gece gidenleri görür (Rıdvan, 4 Kasım 2026 16:22:
    "dikkat çift paylaşım olmamalı"): gece iki kez gelen aynı tür ikinci kez gitmez."""
    gunduz = not gece_mi(simdi or datetime.now(timezone.utc))
    for kayit in sayilan:
        if kayit[3] == tur and kayit[2] in ("paylaşıldı", "yarım") and not (gunduz and gece_mi(kayit[1])):
            return kayit
    return None


def gece_mi(zaman):
    """00:00–05:00 TR arası mı (gece yarısı kuralı: bu saatte giden paylaşım bir önceki günün gecikmiş işidir)."""
    yerel = zaman.astimezone(TR)
    return (yerel.hour, yerel.minute) < GECE_SONU


# ---------------------------------------------------------------- geç kalan zamanlı çalışma

def _alan(metin, en_az, en_cok):
    """Cron alanı → izin verilen değerler kümesi ('*', 'n', 'a-b', 'a,b', '*/k', 'a-b/k')."""
    degerler = set()
    for parca in metin.split(","):
        adim = 1
        if "/" in parca:
            parca, a = parca.split("/", 1)
            adim = int(a)
        if parca == "*":
            bas, son = en_az, en_cok
        elif "-" in parca:
            bas, son = (int(x) for x in parca.split("-", 1))
        else:
            bas = son = int(parca)
        degerler.update(range(bas, son + 1, adim))
    return degerler


def son_tetik(cron, simdi, geri_saat=8 * 24):
    """cron'un (UTC, GitHub gibi) simdi'den önceki ya da ona eşit son tetik anı; bulunamaz ya da okunamazsa None."""
    try:
        dk, sa, gun, ay, hg = cron.split()
        dakikalar, saatler = _alan(dk, 0, 59), _alan(sa, 0, 23)
        gunler, aylar = _alan(gun, 1, 31), _alan(ay, 1, 12)
        haftagunleri = {g % 7 for g in _alan(hg, 0, 7)}   # 0 ve 7 pazar
    except ValueError:
        return None
    gun_serbest, hg_serbest = gun == "*", hg == "*"
    t = simdi.astimezone(timezone.utc).replace(second=0, microsecond=0)
    for _ in range(geri_saat * 60 + 1):
        if t.minute in dakikalar and t.hour in saatler and t.month in aylar:
            g_ok, h_ok = t.day in gunler, (t.isoweekday() % 7) in haftagunleri
            # Cron kuralı: gün ve haftagünü ikisi de kısıtlıysa biri yeter
            if (g_ok and h_ok) if (gun_serbest or hg_serbest) else (g_ok or h_ok):
                return t
        t -= timedelta(minutes=1)
    return None


def gec_kalmis(cron, tur, simdi):
    """Zamanlı çalışma paylaşmamalı mı: neden metni ya da None. cron boşsa (elle/nöbetçi) ya da okunamazsa None."""
    if not cron:
        return None
    # Dış tetik (dis-tetik/Kod.gs) penceresi cron dakikasından SONRA başlar (test_dis_tetik denetler), bu yüzden
    # erken gelme payı yok: pay, 23 saat geciken çalışmayı ertesi gün hedeften önce paylaştırırdı (denetim, 4 Kasım).
    tetik = son_tetik(cron, simdi)
    if tetik is None:
        return None
    yerel, asil = simdi.astimezone(TR), tetik.astimezone(TR)
    gecikme = max(0, int((simdi - tetik).total_seconds() // 60))
    if asil.date() != yerel.date():
        return (f"{asil:%d.%m %H:%M} TR zamanlı çalışması {gecikme // 60} sa {gecikme % 60} dk geç başladı "
                f"(ertesi gün, {yerel:%H:%M}); gece yarısı kuralı")
    s, d = SON_SAAT.get(tur, (23, 59))
    if (yerel.hour, yerel.minute) >= (s, d):
        return (f"{asil:%H:%M} TR zamanlı çalışması {gecikme // 60} sa {gecikme % 60} dk geç başladı "
                f"({yerel:%H:%M}); {tur} için son saat {s:02d}:{d:02d}")
    return None


# ---------------------------------------------------------------- GitHub

def _github(yol):
    istek = urllib.request.Request(
        f"{os.environ.get('GITHUB_API_URL', 'https://api.github.com')}/{yol}",
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
                 "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(istek, timeout=30) as r:
        return json.load(r)


def _veriyi_al(simdi):
    depo = os.environ["GITHUB_REPOSITORY"]
    # Dünün TR gece yarısından beri başlayanlar: gece yarısından önce başlayıp sonra paylaşan da yakalanır.
    bas = (datetime.combine(simdi.astimezone(TR).date() - timedelta(days=1), datetime.min.time(), TR)
           .astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    calistirmalar, sayfa = [], 1
    while True:
        v = _github(f"repos/{depo}/actions/workflows/{IS_AKISI}/runs?created=%3E%3D{bas}&per_page=100&page={sayfa}")
        calistirmalar += v.get("workflow_runs", [])
        if len(v.get("workflow_runs", [])) < 100:
            break
        sayfa += 1
    isler, eserler = {}, {}
    for c in calistirmalar:
        isler[c["id"]] = _github(f"repos/{depo}/actions/runs/{c['id']}/jobs?per_page=100").get("jobs", [])
        # Eserler yalnızca paylaşım işi gerçekten çalışmış (atlanmamış) çalıştırmalar için okunur
        if any(i.get("name") == YAYIN_ISI and i.get("conclusion") != "skipped" for i in isler[c["id"]]):
            eserler[c["id"]] = [a["name"] for a in _github(
                f"repos/{depo}/actions/runs/{c['id']}/artifacts?per_page=100").get("artifacts", [])]
    return calistirmalar, isler, eserler


def say(simdi=None, deneme_sayisi=3, ara_sn=20):
    simdi = simdi or datetime.now(timezone.utc)
    bu = int(os.environ.get("GITHUB_RUN_ID", "0"))
    son_hata = None
    for d in range(deneme_sayisi):
        try:
            calistirmalar, isler, eserler = _veriyi_al(simdi)
            return paylasim_sayisi(calistirmalar, isler, simdi, bu, eserler)
        except (urllib.error.URLError, OSError, ValueError, KeyError) as e:
            son_hata = e
            if d + 1 < deneme_sayisi:
                time.sleep(ara_sn)
    raise SayilamadiHatasi(f"GitHub çalıştırma geçmişi okunamadı: {son_hata}")


# ---------------------------------------------------------------- iş akışı

def _ozet(metin):
    yol = os.environ.get("GITHUB_STEP_SUMMARY")
    if yol:
        with open(yol, "a", encoding="utf-8") as f:
            f.write(metin + "\n")


def _liste(sayilan):
    return ", ".join(f"{z.astimezone(TR):%H:%M} {t or '?'} {n} ({d})" for _, z, d, t, n in sayilan) or "yok"


def _cikti(hikaye, tekrar="hayir"):
    """kontrol işinin çıktısı: hikaye=tam ya da yok (yayinla işi buna göre hikâye kopyasını paylaşır);
    tekrar=evet ise bu tür bugün zaten paylaşılmıştır, uret ve yayinla atlanır (çift paylaşım kilidi)."""
    yol = os.environ.get("GITHUB_OUTPUT")
    if yol:
        with open(yol, "a", encoding="utf-8") as f:
            f.write(f"hikaye={hikaye}\ntekrar={tekrar}\n")


def kontrol(yayin, onay, tur, konu, simdi=None, cron=""):
    """0: devam, 1: dur (paylaşılmaz). Sınır doluysa önce hikâye kopyası düşer; o da yetmezse onay olmadan durur;
    sayılamazsa da durur. GITHUB_OUTPUT'a hikaye=tam|yok yazar."""
    simdi = simdi or datetime.now(timezone.utc)
    ne = tur + (f" #{konu}" if konu else "")
    sinir = bugunun_siniri(simdi.astimezone(TR).date())
    plan = TAHMIN.get(tur, 1)
    # Pazar Reels'ini yeniden gönderme (main.pazar_reels_tekrar; elle, tür: yorum, konu: reels-tekrar): o gün yorum
    # zaten paylaşılmıştır, yalnız gitmeyen Reels gider. Kilit bunu durdurmaz; sayısı 1.
    reels_tekrar = tur == "yorum" and konu == "reels-tekrar"
    if reels_tekrar:
        plan = 1
    # Geç kalan zamanlı çalışma (gece yarısı kuralı): onay işareti zamanlı çalışmada yoktur; deneme etkilenmez.
    gec = gec_kalmis(cron, tur, simdi) if yayin else None
    if gec:
        print(f"::notice::Geç kalan zamanlı çalışma: {gec}. {ne} paylaşılmadan bitiyor; bu bir hata değil. "
              "Paylaşım o gün gitmediyse nöbetçi haber verir.")
        _ozet(f"Geç kalan zamanlı çalışma: {gec}. **{ne}** paylaşılmadı.")
        _cikti("tam", "evet")
        return 0
    # Gece kilidi (gözden geçirme, 4 Kasım 2026): 00:00–05:00 TR arasında günde bir giden tür onaysız paylaşılmaz.
    # Bu saatte gelen çalışma ancak dünün gecikmiş işidir; yeni günün paylaşımı sanılıp ikinci kez gitmesin (00:44
    # olayı). Zamanlı ve dilimli çalışmayı gec_kalmis zaten durdurur; bu, elle başlatılanı da kapsar. Onay aşar.
    if yayin and not onay and tur in TEKIL and gece_mi(simdi):
        saat = simdi.astimezone(TR).strftime("%H:%M")
        print(f"::notice::Gece kilidi: saat {saat} TR (00:00–05:00); {ne} onaysız paylaşılmaz, paylaşmadan bitiyor. "
              "Bu bir hata değil. Gerçekten şimdi gitmesi isteniyorsa Run workflow → onay: true (yalnız Rıdvan "
              "sohbette açıkça isterse).")
        _ozet(f"Gece kilidi: saat {saat} TR; **{ne}** onaysız paylaşılmadı.")
        _cikti("tam", "evet")
        return 0
    try:
        sayilan = say(simdi)
    except SayilamadiHatasi as e:
        if not yayin or onay:
            print(f"::warning::Bugünkü paylaşımlar sayılamadı ({e}); "
                  + ("deneme çalıştırması, paylaşım yok." if not yayin else "onaylı paylaşım, devam."))
            _cikti("tam")
            return 0
        print(f"::error::Bugünkü paylaşımlar sayılamadı ({e}). Güvenli taraf: {ne} onaysız paylaşılmadı. "
              "Paylaşılsın istersen Claude'a 'onayla' de.")
        _ozet(f"### ⛔ Paylaşılmadı: {ne}\nBugünkü paylaşımlar sayılamadı. Paylaşılsın istersen Claude'a "
              "**onayla** de.")
        _cikti("tam")
        return 1
    n = toplam(sayilan)
    print(f"Bugün (TR) takipçinin gördüğü içerik: {n} ({_liste(sayilan)}). Günlük sınır {sinir} "
          "(akış + Reels + hikâye birlikte).")
    onceki = bugun_paylasildi(sayilan, tur, simdi) if tur in TEKIL and not reels_tekrar else None
    if onceki and yayin and not onay:
        saat = onceki[1].astimezone(TR).strftime("%H:%M")
        print(f"::notice::Çift paylaşım kilidi: {ne} bugün {saat} TR'de zaten paylaşıldı (çalıştırma {onceki[0]}). "
              "Bu çalıştırma paylaşmadan bitiyor; bu bir hata değil. Yeniden paylaşılması gerçekten isteniyorsa "
              "Run workflow → onay: true (yalnız Rıdvan sohbette açıkça isterse).")
        _ozet(f"Çift paylaşım kilidi: **{ne}** bugün {saat} TR'de zaten paylaşıldı; bu çalıştırma paylaşmadı.")
        _cikti("tam", "evet")
        return 0
    if onceki and yayin and onay:
        print(f"Dikkat: {ne} bugün {onceki[1].astimezone(TR):%H:%M} TR'de zaten paylaşılmıştı; onay verildiği için "
              "ikinci kez paylaşılacak.")
    if not yayin:
        print(f"Deneme çalıştırması: paylaşım yok, sınır uygulanmaz (bu tür tam giderse {plan} içerik).")
        _cikti("tam")
        return 0
    rezerv, rezerv_ne = sabah_rezervi(tur, simdi, sayilan)
    ek = sabah_5e_izin(tur, simdi, sayilan)   # 0, ya da muafiyet kapalıyken rehber/aylık günü sabah hikâyesinin 5. yeri
    if fiyat_muaf(tur, simdi):
        # Rehber günü / aylık özet günü akşam özeti (#56b): sabah ve akşam fiyat hikâyeleri sınıra sayılmaz. Gönderi 1
        # sayılır, hikâyesi her zaman onunla gider (onaylı yolda da; onayın davranışı değişmedi).
        n = toplam(fiyat_muaf_sayim(sayilan, simdi))
        plan, rezerv, rezerv_ne, ek = HIKAYESIZ[tur], 0, "", 0
        print(f"Fiyat hikâyesi muafiyeti (FIYAT_HIKAYESI_MUAF; rehber / aylık özet günü): sabah ve akşam fiyat "
              f"hikâyeleri sayılmadan bugün {n}; akşam özeti {plan} sayılır, hikâyesi onunla gider.")
    if n + plan <= sinir and n + plan + rezerv <= sinir + (ek if tur == "reels" else 0):
        print(f"Sınır tamam: bu çalıştırma {plan} içerik gösterecek, gün {n + plan} olacak"
              + (f" (sonrası için ayrılan: {rezerv_ne})" if rezerv else "")
              + (f"; sabah hikâyesi rehber / aylık özet gününün 5. yerinde (sınıra sayılmaz), gün en çok {sinir + 1}"
                 if ek and rezerv and n + plan + rezerv > sinir else "") + ".")
        _cikti("tam")
        return 0
    if tur == "post" and ek and n + HIKAYESIZ["post"] <= sinir + 1:
        # Bugün sabah hikâyesi 5. yerle gitti (rehber günü / ayın ilk iş günü): akşam özeti 5. olarak yalnız hikâyesiz
        # gider. Onay da hikâyeyi geri getirmez (aşağıda onay kolu).
        print("::notice::Günlük sınır: bugün sabah hikâyesine 5. yer verildi (5'li düzen, FIYAT_HIKAYESI_MUAF kapalı). "
              f"Akşam özeti {n + HIKAYESIZ['post']}. içerik olarak gidiyor, hikâye BİLEREK gitmiyor (önce hikâye kopyası düşer). "
              "Bu bir hata değil.")
        _ozet(f"Günlük sınır: **akşam özeti** hikâyesiz gidiyor (sabah hikâyesine 5. yer; bugün {n}).")
        _cikti("yok")
        return 0
    if rezerv and n + plan <= sinir and n + HIKAYESIZ[tur] <= sinir:
        # Sabah hikâyesi kendi başına sığıyor ama günün söz verilmiş paylaşımlarının yerini alırdı: onay olsa da düşer
        # (onay o paylaşım içindir; akşam özetini durdurmaya izin değildir).
        print(f"::notice::Günlük sınır: sabah hikâyesi düşüyor. Bugün {n} içerik gösterildi; sabah Reels'i hikâyesiyle "
              f"{n + plan} yapacaktı, sonrası için ayrılan yer: {rezerv_ne} (toplam {n + plan + rezerv} > {sinir}). "
              f"Reels gidiyor, hikâye BİLEREK gitmiyor (Rıdvan, 19 Ekim 2026: önce hikâye kopyası düşer). "
              "Bu bir hata değil.")
        _ozet(f"Günlük sınır: **sabah hikâyesi** gitmiyor; yer ayrıldı: {rezerv_ne} (bugün {n}, sınır {sinir}).")
        _cikti("yok")
        return 0
    if onay and tur == "post" and ek:
        # 5'li düzen (FIYAT_HIKAYESI_MUAF kapalı): bugün sabah hikâyesi 5. yeri kullandı. Onay akşam özetini geçirir ama
        # hikâyesiyle değil (onaylı yolda gün en çok 1 artar; ör. rehber 2 video gününde 6, 7 değil).
        print(f"::notice::Bu çalıştırmayla gün {n + HIKAYESIZ['post']} olacak; Rıdvan onayladı, akşam özeti gidiyor. "
              "Bugün sabah hikâyesine 5. yer verildiği için (5'li düzen) hikâye BİLEREK gitmiyor; "
              "onay hikâyeyi geri getirmez. Bu bir hata değil.")
        _ozet(f"Bugün {n + HIKAYESIZ['post']}. içeriğe kadar (**{ne}**, hikâyesiz), Rıdvan'ın onayıyla.")
        _cikti("yok")
        return 0
    if onay:
        print(f"Bu çalıştırmayla gün {n + plan} olacak; Rıdvan onayladı, devam (hikâyesiyle tam).")
        _ozet(f"Bugün {n + plan}. içeriğe kadar (**{ne}**), Rıdvan'ın onayıyla.")
        _cikti("tam")
        return 0
    if tur in HIKAYESIZ and n + HIKAYESIZ[tur] <= sinir:
        print(f"::notice::Günlük sınır: hikâye kopyası düşüyor. Bugün {n} içerik gösterildi; {ne} hikâyesiyle "
              f"{n + plan} yapacaktı, hikâyesiz {n + HIKAYESIZ[tur]}. Paylaşım gidiyor, hikâye BİLEREK gitmiyor "
              "(Rıdvan, 19 Ekim 2026: önce hikâye kopyası düşer). Bu bir hata değil.")
        _ozet(f"Günlük sınır: **{ne}** hikâyesiz gidiyor (bugün {n} içerik gösterildi, sınır {sinir}).")
        _cikti("yok")
        return 0
    print(f"::error::Günlük sınır: bugün takipçiye {n} içerik gösterildi ({_liste(sayilan)}). Bu çalıştırma "
          f"({ne}) günü {n + HIKAYESIZ.get(tur, plan)}'e çıkaracaktı; onayın olmadan paylaşılmadı. "
          "Paylaşılsın istersen Claude'a 'onayla' de.")
    _ozet(f"### ⛔ Paylaşılmadı: günlük sınır ({sinir}) aşılacaktı\n"
          f"Bugün gösterilenler (TR saati, tür, sayı): {_liste(sayilan)}.\n\n"
          f"Bu çalıştırma: **{ne}**. Hiçbir şey üretilmedi, paylaşılmadı. "
          "Paylaşılsın istersen Claude'a **onayla** de.")
    _cikti("tam")
    return 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--yayin", choices=["true", "false"], required=True)
    ap.add_argument("--onay", choices=["true", "false"], default="false")
    ap.add_argument("--tur", default="")
    ap.add_argument("--konu", default="")
    ap.add_argument("--cron", default="", help="zamanlı çalışmanın cron'u (github.event.schedule); elle boş")
    a = ap.parse_args()
    return kontrol(a.yayin == "true", a.onay == "true", a.tur, a.konu, cron=a.cron.strip())


if __name__ == "__main__":
    sys.exit(main())
