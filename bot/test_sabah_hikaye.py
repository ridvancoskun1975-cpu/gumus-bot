# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Sabah hikâyesi (#56) sınamaları: paylaşım (main._yayinla) ve günlük sınır sayımı (sinir.kontrol). Ağ yok.
Çalıştır: python bot/test_sabah_hikaye.py

Rıdvan, 27 Kasım 2026 14:57: "Adam sabah bakıyor 71 lira. Akşamdan kalan reals 67 lira. Çünkü sabah reals çıkmıyor.
Sanırım sabah reals çıkması gerekiyor." Sabah Reels'i hikâyeye de gider; hikâye hatası Reels'i ve günün öbür
paylaşımlarını bozmaz, hikâye iki kez gitmez; günlük sınırda 1 sayılır ve söz verilmiş paylaşımlara yer ayırır.
"""
import contextlib
import io
import json
import os
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import main  # noqa: E402
import sinir  # noqa: E402

gecen = 0


def esit(a, b, ad):
    global gecen
    assert a == b, f"{ad}: {a!r} != {b!r}"
    gecen += 1


def utc(*a):
    return datetime(*a, tzinfo=timezone.utc)


# ---------------------------------------------------------------- sabah hikâyesi paylaşımı (main._yayinla)
cagrilar = []
hikaye_hata = [None]


def sahte_istek(yontem, yol, **kw):
    cagrilar.append((yol, kw.get("media_type"), kw.get("is_ai_generated")))
    if kw.get("media_type") == "STORIES":
        if hikaye_hata[0]:
            raise hikaye_hata[0]
        return {"id": "hk"}
    if yol.endswith("/media_publish"):
        return {"id": "9001" if kw.get("creation_id") == "hk" else "8001"}
    if yol == "me/media":
        return {"data": []}
    return {"id": "rk", "permalink": "p"}


main._istek = sahte_istek
main.hesap_bilgisi = lambda: {"user_id": "u"}
main._url_hazir_mi = lambda *a, **k: None
main._hazir_olmasini_bekle = lambda *a, **k: None
main._reels_konteyneri = lambda kid, url, meta, taban: sahte_istek("POST", f"{kid}/media", media_type="REELS")


def paylas(meta, hikaye_env=None, bekle_dk=0):
    cagrilar.clear()
    main._GORUNEN[0] = 0
    with tempfile.TemporaryDirectory() as d:
        if hikaye_env:
            os.environ["HIKAYE"] = hikaye_env
        (Path(d) / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
        cikti = io.StringIO()
        try:
            with contextlib.redirect_stdout(cikti):
                main.yayinla(Path(d), "https://ornek.test/", bekle_dk)
        finally:
            os.environ.pop("HIKAYE", None)
    hikaye_sayisi = sum(1 for y, t, _ in cagrilar if t == "STORIES")
    return main._GORUNEN[0], hikaye_sayisi, cikti.getvalue()


reels = {"tur": "reels", "dosya": "reels.mp4", "aciklama": "a"}
esit(main.SABAH_HIKAYE, sinir.SABAH_HIKAYE, "main ve sinir sabah hikâyesi ayarı aynı")
esit("reels" in main.HIKAYE_TURLERI, main.SABAH_HIKAYE, "sabah Reels'i hikâye türlerinde")
n, h, log = paylas(reels)
esit((n, h), (2, 1), "sabah: Reels + hikâye = 2")
esit([u for u, t, _ in cagrilar if t == "STORIES"], ["u/media"], "sabah hikâyesi bir kez, akşamla aynı yoldan")
esit(any(ai for _, t, ai in cagrilar if t == "STORIES"), False, "müzikli sabah Reels'i: hikâyede yapay zekâ etiketi yok")
n, h, log = paylas(reels, "yok")
esit((n, h), (1, 0), "sınır: sabah hikâyesi düşer, Reels gider")
esit("BİLEREK" in log, True, "sabah hikâyesi düşünce günlükte bilerek yazar")

# Hikâye hatası Reels'i bozmaz, yeniden deneme olmaz, çift paylaşım yok
hikaye_hata[0] = main.ErisimEngeli("Instagram API hatası (500): geçici")
n, h, log = paylas(reels)
esit((n, h), (1, 1), "hikâye geçici engel: Reels sayıldı, hikâye bir kez denendi")
esit(sum(1 for y, t, _ in cagrilar if t == "REELS"), 1, "hikâye hatasında Reels yeniden paylaşılmaz")
esit("::warning::Hikâye paylaşılamadı" in log, True, "hikâye hatası uyarı olarak yazılır")
hikaye_hata[0] = RuntimeError("Instagram API hatası (400): bozuk")
esit(paylas(reels)[:2], (1, 1), "kalıcı hikâye hatası: Reels gider")
hikaye_hata[0] = None

# Reels'ten önce geçici engel: yayinla baştan dener; hikâye yine bir kez gider
deneme = [0]
asil_reels_kabi = main._reels_konteyneri


def engelli_reels(kid, url, meta, taban):
    deneme[0] += 1
    if deneme[0] == 1:
        raise main.ErisimEngeli("Instagram API hatası (500): geçici")
    return sahte_istek("POST", f"{kid}/media", media_type="REELS")


main._reels_konteyneri = engelli_reels
main.YENIDEN_DENEME_SN = 0
with contextlib.redirect_stdout(io.StringIO()):
    sonuc = paylas(reels, bekle_dk=5)
esit(sonuc[:2], (2, 1), "Reels'ten önce geçici engel: yeniden denemede Reels + hikâye birer kez")
main._reels_konteyneri = asil_reels_kabi

# Yeniden çalıştırma (Re-run): Reels bugün Instagram'da varsa ne Reels ne hikâye ikinci kez gider
asil_ig = main.instagram_bugun_paylasildi
main.instagram_bugun_paylasildi = lambda meta, **kw: ("8001", "10:00")
n, h, log = paylas(reels)
esit(h, 0, "ikinci kilit: hikâye ikinci kez gitmez")
main.instagram_bugun_paylasildi = asil_ig


# ---------------------------------------------------------------- günlük sınır: hafta (sinir.kontrol)
def karar(simdi, tur, onceki, onay=False):
    """onceki: bugün paylaşılmış [(tür, sayı)] ya da [(tür, sayı, zaman)] → (çıkış, hikaye)"""
    kayit = [(i, x[2] if len(x) > 2 else simdi - timedelta(hours=1), "paylaşıldı", x[0], x[1])
             for i, x in enumerate(onceki)]
    sinir.say = lambda simdi=None, **kw: kayit
    with tempfile.NamedTemporaryFile("w+", delete=False) as f:
        yol = f.name
    os.environ["GITHUB_OUTPUT"] = yol
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            kod = sinir.kontrol(True, onay, tur, "", simdi=simdi)
        cikti = dict(x.split("=", 1) for x in open(yol, encoding="utf-8").read().split())
    finally:
        os.environ.pop("GITHUB_OUTPUT", None)
        os.unlink(yol)
    return kod, cikti.get("hikaye")


sinir.GUN_SINIRI = {}


def gun(simdiler, sira, onceki=None):
    """Günün zamanlı çalıştırmaları sırayla; her biri kontrol kararına göre sayılır. → (kararlar, toplam)"""
    onceki, kararlar = list(onceki or []), []
    for simdi, tur in zip(simdiler, sira):
        kod, hk = karar(simdi, tur, onceki)
        esit(kod, 0, f"{simdi:%d.%m %H:%M} {tur} onaysız gider")
        kararlar.append(hk)
        onceki.append((tur, sinir.HIKAYESIZ[tur] if hk == "yok" else sinir.TAHMIN[tur], simdi))
    return kararlar, sum(x[1] for x in onceki)


def saatler(y, a, g):
    return [utc(y, a, g, 7, 0), utc(y, a, g, 11, 0), utc(y, a, g, 17, 0)]   # 10:00, 14:00, 20:00 TR


# Rıdvan, 30 Kasım 2026 15:58 (#56b): rehber günü ve aylık özet günü iki fiyat hikâyesi sınıra sayılmaz
# (FIYAT_HIKAYESI_MUAF açık). Kapalı hâl = 30 Kasım 15:10 main'deki 5'li düzen; ayar yerelde kapatılarak sınanır.
esit(sinir.FIYAT_HIKAYESI_MUAF, True, "muafiyet açık (Rıdvan, 15:58)")
CMT, PZR = utc(2026, 12, 5, 7, 0), utc(2026, 12, 6, 8, 0)   # 10:00 TR / 11:00 TR


def takvim_hali(ozel):
    """1–3 ve 9 Aralık 2026 gerçek takvimi; ozel: rehber ve aylık özet günü (tam kararlar, toplam)."""
    esit(sinir.ogle_plani(datetime(2026, 12, 1).date()), ("ay", 2), "1 Aralık aylık özet günü")
    esit(sinir.ogle_plani(datetime(2026, 12, 2).date()), ("bilgi", 2), "2 Aralık çarşamba rehber günü (#9)")
    esit(sinir.ogle_plani(datetime(2026, 12, 3).date()), (None, 0), "3 Aralık olağan gün")
    esit(sinir.ogle_plani(datetime(2026, 12, 9).date()), ("bilgi", 2), "9 Aralık çarşamba rehber günü (#10)")
    for g, sira, ad in [(1, ["reels", "ay", "post"], "aylık"), (2, ["reels", "bilgi", "post"], "rehber"),
                        (9, ["reels", "bilgi", "post"], "rehber")]:
        esit(gun(saatler(2026, 12, g), sira), ozel, f"{g} Aralık ({ad})")
    esit(gun([utc(2026, 12, 3, 7, 0), utc(2026, 12, 3, 17, 0)], ["reels", "post"]), (["tam", "tam"], 4),
         "3 Aralık (olağan): 4, hiçbir hikâye düşmez")
    esit(gun(saatler(2026, 11, 25), ["reels", "kisa", "post"]), (["tam", "tam", "yok"], 4),
         "arşiv günü (25 Kasım düzeni): sabah hikâyesi kalır, akşam hikâyesi düşer, 4")
    esit(gun([CMT], ["hafta"]), (["tam"], 2), "cumartesi: haftalık özet + hikâyesi 2")
    esit(gun([PZR], ["yorum"]), (["tam"], 2), "pazar: kaydırmalı + Reels 2")


# ---- açık (varsayılan): Çrş ve aylık gün 6 = sabah R + H, rehber/aylık + hikâyesi, akşam G + H
takvim_hali((["tam", "tam", "tam"], 6))
gunun_4u = [("reels", 2), ("bilgi", 2)]    # Çrş 14:00 sonrası (sabah hikâyesi dahil gerçek sayı)
esit(karar(utc(2026, 12, 2, 17, 0), "post", gunun_4u), (0, "tam"), "Çrş 20:00: akşam özeti hikâyesiyle (6)")
# Başka hiçbir içerik muafiyeti kullanamaz: fiyat hikâyelerini sayar
for tur in ("kisa", "tanitim", "hikaye"):
    esit(karar(utc(2026, 12, 2, 15, 0), tur, gunun_4u), (1, "tam"), f"Çrş: elle {tur} 5. olarak gidemez")
esit(karar(utc(2026, 12, 2, 11, 0), "bilgi", [("reels", 2)]), (0, "tam"), "Çrş: rehber Reels + hikâye videosu (4)")
esit(karar(utc(2026, 12, 2, 11, 0), "bilgi", [("reels", 2), ("hikaye", 1)]), (0, "yok"),
     "Çrş: rehber sabah hikâyesini sayar (5. olacaksa rehber hikâyesi düşer)")
esit(sinir.fiyat_muaf("bilgi", utc(2026, 12, 2, 11, 0)), False, "muafiyet yalnız akşam özetinin kararında")
esit(sinir.fiyat_muaf("post", utc(2026, 12, 3, 17, 0)), False, "olağan günde muafiyet yok")
# Önceden var olan taşma (rehber 2 hikâye videosu, rehber 3 sayılır): eskisi gibi akşam özeti onaysız durur, onayla gider
iki_video = [("reels", 2), ("bilgi", 3)]
esit(karar(utc(2026, 12, 2, 17, 0), "post", iki_video), (1, "tam"), "rehber 2 video: akşam özeti onaysız durur (eskisi gibi)")
esit(karar(utc(2026, 12, 2, 17, 0), "post", iki_video, onay=True), (0, "tam"), "rehber 2 video: onayla gider")
# Ö1: Çrş 00:44'te giden dünkü (salı) akşam özeti (2) bugünün fiyat hikâyesi değildir, tam sayılır
gece_sali = ("post", 2, utc(2026, 12, 1, 21, 44))
esit(sinir.toplam(sinir.fiyat_muaf_sayim([(1, gece_sali[2], "paylaşıldı", "post", 2),
                                          (2, utc(2026, 12, 2, 7, 5), "paylaşıldı", "reels", 2)], utc(2026, 12, 2, 17, 0))),
     3, "gece giden dünkü özet tam (2), bugünkü sabah Reels'i 1 sayılır")


# 20:00 akşam özeti bu değişiklik yüzünden hiçbir senaryoda durmamalı: muafiyet açıkken akşam özetinin kararı,
# kapalıyken (5'li düzen) gittiği her durumda da gider; ve öbür bütün çalıştırmaların kararı iki hâlde aynıdır.
def iki_hal(simdi, tur, onceki, onay=False):
    sonuc = []
    for m in (False, True):
        sinir.FIYAT_HIKAYESI_MUAF = m
        sonuc.append(karar(simdi, tur, onceki, onay))
    sinir.FIYAT_HIKAYESI_MUAF = True
    return sonuc


import itertools  # noqa: E402
for g, ogle in [(1, "ay"), (2, "bilgi"), (3, None), (9, "bilgi")]:
    for r, o, e, onay in itertools.product((0, 1, 2), (0, 1, 2, 3), (0, 1, 2), (False, True)):
        onceki = ([("reels", r)] if r else []) + ([(ogle or "kisa", o)] if o else []) + ([("hikaye", e)] if e else [])
        bes, muaf = iki_hal(utc(2026, 12, g, 17, 0), "post", onceki, onay)
        if bes[0] == 0:
            esit(muaf[0], 0, f"{g} Ara akşam özeti: 5'li düzende giden muafiyette de gider ({onceki}, onay={onay})")
        for tur, saat in (("reels", 7), (ogle or "kisa", 11), ("tanitim", 15), ("hikaye", 15)):
            b2, m2 = iki_hal(utc(2026, 12, g, saat, 0), tur, onceki, onay)
            esit(m2, b2, f"{g} Ara {tur}: iki hâlde aynı karar ({onceki}, onay={onay})")

# ---- kapalı (5'li düzen, 30 Kasım 15:10 main): Çrş ve aylık gün 5, akşam özeti hikâyesiz
sinir.FIYAT_HIKAYESI_MUAF = False
try:
    takvim_hali((["tam", "tam", "yok"], 5))
    esit(karar(utc(2026, 12, 2, 17, 0), "post", gunun_4u, onay=True), (0, "yok"), "5'li: onayla da akşam hikâyesi yok")
    esit(karar(utc(2026, 12, 2, 17, 0), "post", iki_video, onay=True), (0, "yok"), "5'li, rehber 2 video: onaylı hikâyesiz")
    esit(sinir.sabah_5e_izin("post", utc(2026, 12, 2, 17, 0), [(1, utc(2026, 12, 1, 22, 0), "paylaşıldı", "reels", 2)]),
         0, "5'li: gece giden Reels bugünün sabah hikâyesi sayılmaz")
finally:
    sinir.FIYAT_HIKAYESI_MUAF = True

# Ö1 — gece yarısı kuralı (olağan gün, iki hâlde aynı): dünkü akşam özeti 00:44'te gitti (2, bugüne sayılır). Gündüz sabah
# çalıştırması onu "bugünün akşam özeti gitti" saymamalı; yoksa sabah hikâyesi gider ve 20:00 akşam özeti hikâyesiz de
# 5. olup onaysız DURURDU.
gece = ("post", 2, utc(2026, 12, 2, 21, 44))   # 3 Aralık 00:44 TR
esit(sinir._bugun_gitmis([(1, gece[2], "paylaşıldı", "post", 2)], gunduz=True), set(),
     "gündüz: gece giden akşam özeti bugün gitmiş sayılmaz")
esit(sinir._bugun_gitmis([(1, gece[2], "paylaşıldı", "post", 2)], gunduz=False), {"post"},
     "gece içindeki çalıştırma o gece gideni görür")
esit(sinir.sabah_rezervi("reels", utc(2026, 12, 3, 7, 0), [(1, gece[2], "paylaşıldı", "post", 2)])[0], 1,
     "00:44'te gitmiş dünkü özete rağmen 20:00 için 1 ayrılır")
k, t = gun([utc(2026, 12, 3, 7, 0), utc(2026, 12, 3, 17, 0)], ["reels", "post"], onceki=[gece])
esit((k, t), (["yok", "yok"], 4),
     "00:44'te 2 sayılmış gün: sabah hikâyesi düşer, 20:00 akşam özeti onaysız durmaz (hikâyesiz), 4")
# Sabah Reels'i geç gelirse (14:00 dilimi gitmiş) yeniden yer ayrılmaz; akşam gitmişse akşama yer ayrılmaz
esit(karar(utc(2026, 12, 3, 12, 0), "reels", [("hikaye", 2)]), (0, "yok"), "olağan gün: 2 + 2 + akşam 1 = 5 → hikâyesiz")
esit(karar(utc(2026, 12, 3, 18, 0), "reels", [("post", 2)]), (0, "tam"), "akşam gitmişse akşama yer ayrılmaz")
esit(karar(utc(2026, 12, 3, 7, 0), "reels", [("hikaye", 2)], onay=True), (0, "yok"),
     "onay sabah hikâyesine akşam özetinin yerini vermez")

# Takvim okunamazsa güvenli taraf
import bilgi as _bilgi  # noqa: E402
_eski = _bilgi.bugunun_bolumu


def _bozuk(g):
    raise ValueError("bozuk")


_bilgi.bugunun_bolumu = _bozuk
with contextlib.redirect_stdout(io.StringIO()):
    esit(sinir.ogle_plani(datetime(2026, 12, 3).date()), ("?", 2), "takvim okunamazsa 14:00'e 2 ayrılır")
    esit(sinir.muaf_gun_mu(utc(2026, 12, 3, 17, 0)), False, "takvim okunamazsa muafiyet yok (güvenli taraf)")
_bilgi.bugunun_bolumu = _eski

print(f"Tamam: {gecen} sınama geçti.")
