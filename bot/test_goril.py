# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Goril maskotu sınamaları: python bot/test_goril.py   (yalnız kurallar: python bot/test_goril.py --hizli)

Kurallar (bot/goril.py) paket gerektirmez. Şablon, yerleşim denetimi ve gorilsiz yedek yol için jinja2, Playwright
ve ffmpeg gerekir; bunlar --hizli ile atlanır. Yavaş bölüm ~2 dakika sürer.
"""
import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

BOT = Path(__file__).resolve().parent
sys.path.insert(0, str(BOT))
for _d in ("GORIL_ZORLA", "GORIL_DENEME", "ORNEK_SENARYO", "ORNEK_HAFTA", "GORIL_POZ"):
    os.environ.pop(_d, None)
import goril  # noqa: E402

sayac = 0


def esit(ad, gercek, beklenen):
    global sayac
    sayac += 1
    if gercek != beklenen:
        raise AssertionError(f"{ad}: beklenen {beklenen!r}, gelen {gercek!r}")


ILK, SAL = date(2026, 10, 16), date(2026, 11, 3)
CMT, PAZAR = date(2026, 11, 7), date(2026, 11, 8)
ONCE = date(2026, 10, 15)                 # başlangıçtan önceki gün (gorilsiz kıyas: 13–15 Ekim)


# ---------------------------------------------------------------- kurallar (paketsiz)

def v_kur(yuzde, esik, ozel=None):
    """main.degisim / buyuk_hareket ile aynı karar: görseldeki 2 ondalık değer."""
    yon = "dusus" if yuzde < 0 else "artis"
    b = {"yon": yon} if round(abs(yuzde), 2) >= esik else None
    return {"ozel": ozel, "gram_deg": {"yuzde": yuzde, "yon": yon}, "buyuk_hareket": b}


aksam = [(3.40, "sevinen"), (2.00, "sevinen"), (1.9951, "sevinen"), (1.9949, "gezinen"), (1.99, "gezinen"),
         (0.50, "gezinen"), (-0.50, "gezinen"), (0.497, "gezinen"), (0.494, "istif"), (0.0, "istif"),
         (-0.30, "istif"), (-1.99, "gezinen"), (-1.996, "uzulen"), (-2.00, "uzulen"), (-3.10, "uzulen")]
for y, beklenen in aksam:
    esit(f"akşam {y:+}", goril.durum(v_kur(y, 2.0), "post", SAL), beklenen)
esit("özel gün önce gelir", goril.durum(v_kur(4.0, 2.0, ozel={"tur": "esik"}), "post", SAL), "ozel")
esit("özel gün sakin günde de", goril.durum(v_kur(0.1, 2.0, ozel={"tur": "zirve"}), "post", SAL), "ozel")

hafta = [(5.00, "sevinen"), (6.2, "sevinen"), (4.99, "gezinen"), (1.25, "gezinen"), (1.24, "istif"), (0.0, "istif"),
         (-1.24, "istif"), (-1.25, "gezinen"), (-4.99, "gezinen"), (-5.00, "uzulen")]
for y, beklenen in hafta:
    esit(f"hafta {y:+}", goril.durum(v_kur(y, 5.0), "hafta", CMT), beklenen)
esit("haftalıkta günlük özel gün verisi sayılmaz", goril.durum(v_kur(1.0, 5.0, ozel={"tur": "esik"}), "hafta", CMT), "istif")

# aylık özet (Rıdvan, 18 Ekim 2026): goril %5'te sevinir/üzülür (manşet %8'de kalır), %2–%5 gezinen, altı istif
AY = date(2026, 11, 2)
ay_ = [(9.0, "sevinen"), (8.0, "sevinen"), (5.0, "sevinen"), (4.99, "gezinen"), (2.0, "gezinen"), (1.99, "istif"),
       (0.0, "istif"), (-1.99, "istif"), (-2.0, "gezinen"), (-4.99, "gezinen"), (-5.0, "uzulen"), (-9.0, "uzulen")]
for y, beklenen in ay_:
    esit(f"ay {y:+}", goril.durum(v_kur(y, 8.0), "ay", AY), beklenen)
esit("aylık sevinen satırı", goril.sablon_verisi(v_kur(6.0, 8.0), "ay", AY)["goril_satiri"], "🦍 Goril bu ay sevinçli\n")

# dönem özel günü (haftalık ve aylık; bot/baslik.py → donem_ozel): kutlama sevinenin de önüne geçer
for tur_, gun_, esik_ in (("hafta", CMT, 5.0), ("ay", AY, 8.0)):
    for y in (0.3, 3.0, 9.0):
        vv = v_kur(y, esik_)
        vv["donem_ozel"] = {"tur": "esik", "esik": 100}
        esit(f"{tur_} dönem özel {y:+}", goril.durum(vv, tur_, gun_), "ozel")
    vv = v_kur(1.0, esik_)
    vv["donem_ozel"] = None
    esit(f"{tur_} dönem özel yok", goril.durum(vv, tur_, gun_), "istif")

# tarih ve tür
v = v_kur(3.0, 2.0)
esit("başlangıçtan önce yok", goril.durum(v, "post", ONCE), None)
esit("ilk gün var", goril.durum(v, "post", ILK), "sevinen")
esit("cumartesi akşam özeti yok", goril.durum(v, "post", CMT), None)
esit("pazar akşam özeti yok", goril.durum(v, "post", PAZAR), None)
esit("ilk cumartesi var", goril.durum(v_kur(6.0, 5.0), "hafta", date(2026, 10, 17)), "sevinen")
for tur in ("bilgi", "kisa", "yorum", "hikaye", "kart", "yasal"):
    esit(f"{tur} türünde goril yok", goril.durum(v, tur, SAL), None)
# sabah Reels'i (Rıdvan, 16 Ekim 2026 22:25): akşamla aynı kural, hafta sonu yok, özel gün var
for y, beklenen in aksam:
    esit(f"sabah {y:+}", goril.durum(v_kur(y, 2.0), "reels", SAL), beklenen)
esit("sabah özel gün", goril.durum(v_kur(0.2, 2.0, ozel={"tur": "esik"}), "reels", SAL), "ozel")
esit("cumartesi sabah Reels'i yok", goril.durum(v, "reels", CMT), None)
esit("sabah başlangıçtan önce yok", goril.durum(v, "reels", ONCE), None)
eski = goril.GORIL_ACIK
goril.GORIL_ACIK = False
esit("kapatma anahtarı", goril.durum(v, "post", SAL), None)
goril.GORIL_ACIK = eski

# şablon alanları ve açıklama satırı
s = goril.sablon_verisi(v_kur(3.0, 2.0), "post", SAL)
esit("sevinen alanları", (s["goril"], s["maskot"], s["maskot_js"]), ("sevinen", "goril/sevinen.svg", "goril/sevinen.js"))
esit("akşam sevinen satırı", s["goril_satiri"], "🦍 Goril bugün sevinçli\n")
esit("haftalık sevinen satırı", goril.sablon_verisi(v_kur(6.0, 5.0), "hafta", CMT)["goril_satiri"],
     "🦍 Goril bu hafta sevinçli\n")
for y, d in ((-3.0, "uzulen"), (1.0, "gezinen"), (0.1, "istif")):
    s = goril.sablon_verisi(v_kur(y, 2.0), "post", SAL)
    esit(f"{d} satırsız", (s["goril"], s["goril_satiri"]), (d, ""))
esit("özel gün satırsız", goril.sablon_verisi(v_kur(4.0, 2.0, ozel={"tur": "esik"}), "post", SAL)["goril_satiri"], "")
esit("goril yoksa boş alanlar", goril.sablon_verisi(v, "post", ONCE), goril.YOK)
for d in goril.DURUMLAR:
    for uzanti in ("svg", "js"):
        esit(f"{d}.{uzanti} var", (BOT.parent / "templates" / "goril" / f"{d}.{uzanti}").exists(), True)

# önizleme zorlaması
os.environ["GORIL_ZORLA"] = "uzulen"
esit("GORIL_ZORLA yalnız örnekle", goril.sablon_verisi(v, "post", ONCE)["goril"], None)
esit("GORIL_ZORLA örnekle, tarih öncesi de", goril.sablon_verisi(v, "post", ONCE, ornek=True)["goril"], "uzulen")
esit("GORIL_ZORLA sabah Reels'inde de", goril.sablon_verisi(v, "reels", SAL, ornek=True)["goril"], "uzulen")
esit("sabah sevinen satırı", goril.sablon_verisi(v_kur(3.0, 2.0), "reels", SAL)["goril_satiri"],
     "🦍 Goril bu sabah sevinçli\n")
esit("sabah satırında 'bugün' yok", "bugün" in goril.SATIR["reels"], False)
os.environ["GORIL_ZORLA"] = "ozel"
esit("özel gün zorlaması özel veri ister", goril.sablon_verisi(v, "post", SAL, ornek=True)["goril"], "sevinen")
esit("özel gün zorlaması haftalıkta yok", goril.sablon_verisi(v_kur(1.0, 5.0, ozel={"tur": "esik"}), "hafta", CMT,
                                                              ornek=True)["goril"], "istif")
_v = v_kur(1.0, 5.0)
_v["donem_ozel"] = {"tur": "esik", "esik": 100}
esit("özel gün zorlaması dönem özel veriyle", goril.sablon_verisi(_v, "hafta", CMT, ornek=True)["goril"], "ozel")

# kutlama satırı (Rıdvan, 18 Ekim 2026): kutlamanın nedeni açıklamanın 2. satırında
_e = {"tur": "esik", "esik": 100, "kisa": "100 lirayı aştı"}
_z = {"tur": "zirve", "pencere": 30, "ad": "1 ayın", "kisa": "son 1 ayın en yükseğinde kapandı"}
_ay = {"ay_adi": "Ekim 2026", "ay_de": "ekimde"}
esit("kutlama hafta eşik", goril.kutlama_satiri(_e, "hafta"), "🦍 Goril kutluyor: gram gümüş bu hafta 100 lirayı aştı")
esit("kutlama hafta zirve", goril.kutlama_satiri(_z, "hafta"),
     "🦍 Goril kutluyor: gram gümüş haftayı son 1 ayın en yükseğinde kapattı")
esit("kutlama ay eşik", goril.kutlama_satiri(_e, "ay", _ay), "🦍 Goril kutluyor: gram gümüş ekimde 100 lirayı aştı")
esit("kutlama ay zirve", goril.kutlama_satiri(_z, "ay", _ay),
     "🦍 Goril kutluyor: gram gümüş ekim sonunda son 1 ayın en yükseğinde")
esit("kutlama bilinmeyen biçim", goril.kutlama_satiri({"tur": "?"}, "hafta"), "")
_v = v_kur(1.0, 5.0)
_v["donem_ozel"] = _e
esit("kutlamada satır alanı", goril.sablon_verisi(_v, "hafta", CMT)["goril_satiri"],
     "🦍 Goril kutluyor: gram gümüş bu hafta 100 lirayı aştı\n")
_v = v_kur(1.0, 2.0, ozel={"tur": "esik"})
esit("günlük özel günde satır yok", goril.sablon_verisi(_v, "post", SAL)["goril_satiri"], "")
os.environ["GORIL_ZORLA"] = "kral"
esit("bilinmeyen hâl yok sayılır", goril.sablon_verisi(v, "post", ONCE, ornek=True)["goril"], None)
del os.environ["GORIL_ZORLA"]
os.environ["GORIL_DENEME"] = "istif"
esit("GORIL_DENEME (iş akışı denemesi) gerçek veriyle", goril.sablon_verisi(v, "post", ONCE)["goril"], "istif")
del os.environ["GORIL_DENEME"]

# takipci.md etiketi
esit("etiket", goril.etiket_ekle("Günlük özet", "istif"), "Günlük özet · goril: istif")
esit("etiket hâlsiz", goril.etiket_ekle("Günlük özet", None), "Günlük özet")
esit("etiket ayır", goril.etiket_ayir("Günlük özet · goril: istif"), ("Günlük özet", "istif"))
esit("etiket ayır, deneme", goril.etiket_ayir("Haftalık özet · goril: sevinen (deneme)"), ("Haftalık özet (deneme)", "sevinen"))
esit("etiket ayır, eski satır", goril.etiket_ayir("Günlük özet"), ("Günlük özet", None))
esit("etiket ayır, bozuk hâl", goril.etiket_ayir("Günlük özet · goril: ?"), ("Günlük özet", None))

# ---------------------------------------------------------------- #74 sakin gün pozları (paketsiz)
import re  # noqa: E402
from datetime import timedelta  # noqa: E402
KLASOR = BOT.parent / "templates" / "goril"
YENI = ("cay", "esneme", "gazete")   # saat pozu kaldırıldı (Rıdvan 21 Ara 2026)
esit("poz listesi", goril.POZLAR, ("istif",) + YENI)
esit("düşüş pozları", goril.POZ_DUSUS, ("istif", "cay", "gazete"))
onekler = {}
for poz in YENI + ("el",):
    svg_ = (KLASOR / f"{poz}.svg").read_text(encoding="utf-8")
    js_ = (KLASOR / f"{poz}.js").read_text(encoding="utf-8")
    esit(f"{poz}: svg kimliği", f'<svg id="goril-{poz}" viewBox="0 0 320 350"' in svg_, True)
    esit(f"{poz}: beden sınıfı ve baş işareti", svg_.count('class="goril-beden"') >= 2 and svg_.count('class="goril-bas"') == 1, True)
    esit(f"{poz}: baş bedenin içinde", bool(re.search(r'<g class="goril-beden">\s*<g id="g.-bas" class="goril-bas">', svg_)), True)
    esit(f"{poz}: okunur yazı yok", "<text" in svg_ or "<tspan" in svg_, False)
    ids = re.findall(r'id="([^"]+)"', svg_)
    on = {i.split("-")[0] for i in ids if i != f"goril-{poz}"}
    esit(f"{poz}: tek önek", len(on), 1)
    onekler[poz] = on.pop()
    esit(f"{poz}: betik kendi svg'sini arar ve window.kare'yi zincirler",
         f"getElementById('goril-{poz}')" in js_ and "const onceki = window.kare;" in js_, True)
    esit(f"{poz}: betikteki kimlikler svg'de var",
         all(i in ids for i in re.findall(r"\$\('([^']+)'\)", js_)), True)
    esit(f"{poz}: telif satırı", "Tüm hakları saklıdır" in svg_.split("\n")[0] and "Tüm hakları saklıdır" in js_.split("\n")[0], True)
eski_onek = set()
for d in goril.DURUMLAR:
    eski_onek |= {i.split("-")[0] for i in re.findall(r'id="([^"]+)"', (KLASOR / f"{d}.svg").read_text(encoding="utf-8"))
                  if not i.startswith("goril-")}
esit("saat pozu yok", not (KLASOR / "saat.svg").exists() and not (KLASOR / "saat.js").exists()
     and "saat" not in goril.POZLAR and "saat" not in goril.POZ_ADLARI, True)
esit("önekler birbirinden ve eski çizimlerden ayrı", len(set(onekler.values())) == 4 and not (set(onekler.values()) & eski_onek), True)

# durumsuz dizi: art arda iki adımda aynı poz yok (dün hangi yönde kapanmış olursa olsun), hepsi gelir
for tur_, k in goril.POZ_KAYMA.items():
    onceki = None
    gorulen = set()
    for n in range(700):
        o, d = goril.poz_dizisi(n, k)
        esit(f"{tur_} adım {n}: düşüş pozu", d in goril.POZ_DUSUS, True)
        if onceki:
            esit(f"{tur_} adım {n}: dünkünden farklı", o in onceki or d in onceki, False)
        onceki = {o, d}
        gorulen.add(o)
    esit(f"{tur_}: beş poz da döner", gorulen, set(goril.POZLAR))
POZ_PZT = date(2026, 12, 21)


def sakin(yuzde=0.2):
    return {"ozel": None, "gram_deg": {"yuzde": yuzde, "yon": "dusus" if yuzde < 0 else "artis"}, "buyuk_hareket": None}


# gerçek takvimde art arda iş günleri (cuma → pazartesi dahil), rastgele yönlerle
import random  # noqa: E402
rnd = random.Random(74)
for tur_ in ("reels", "post"):
    dun, gun_ = None, POZ_PZT
    while gun_ < date(2027, 12, 31):
        if gun_.weekday() < 5:
            p_ = goril.istif_pozu(sakin(rnd.choice((0.2, -0.2, 0.0, -0.004))), tur_, gun_)
            if dun:
                esit(f"{tur_} {gun_}: art arda iki gün aynı poz yok", p_ == dun, False)
            dun = p_
        gun_ += timedelta(days=1)
# zaman sırası (#74 denetim düzeltmesi): aynı günün sabahı ≠ akşamı, akşam ≠ ertesi iş gününün sabahı (cuma akşamı →
# pazartesi sabahı dahil); 260+ iş günü, rastgele yönler, 0 ihlal
rnd = random.Random(741)
sira, gun_ = [], POZ_PZT
while gun_ < POZ_PZT + timedelta(days=380):
    if gun_.weekday() < 5:
        for tur_ in ("reels", "post"):
            sira.append((gun_, tur_, goril.istif_pozu(sakin(rnd.choice((0.2, -0.2, 0.0, -0.004, 0.3))), tur_, gun_)))
    gun_ += timedelta(days=1)
ihlal = [(a_[0], a_[1], b_[1], a_[2]) for a_, b_ in zip(sira, sira[1:]) if a_[2] == b_[2]]
esit(f"zaman sırası: {len(sira) // 2} iş günü, art arda aynı poz yok ({ihlal[:3]})", (len(sira) >= 520, ihlal), (True, []))
# dizinin kendisi: her adımın iki olası pozu öncekinin iki olası pozuyla kesişmez (yön ne olursa olsun), iki öncekiyle de
_l = goril.gunluk_liste(3000)
esit("gunluk_liste: ardışık adımlar ayrık", [i for i in range(1, len(_l)) if set(_l[i]) & set(_l[i - 1])], [])
esit("gunluk_liste: aynı türün ardışık günleri ayrık (yumuşak kural hiç gevşemedi)",
     [i for i in range(2, len(_l)) if set(_l[i]) & set(_l[i - 2])], [])
esit("gunluk_liste: dört poz da döner", {o for o, _ in _l}, set(goril.POZLAR))
esit("gunluk_liste: düşüş pozu düşüş listesinde", all(d in goril.POZ_DUSUS for _, d in _l), True)
esit("gunluk_dizisi = listenin son öğesi", goril.gunluk_dizisi(57), _l[57])
print("#74 sabah/akşam poz takvimi:\n  " + "\n  ".join(goril.poz_takvimi(date(2026, 12, 21), date(2027, 1, 8))))
for tur_, gunler_ in (("hafta", [date(2026, 12, 26) + timedelta(days=7 * i) for i in range(60)]),
                     ("ay", [date(2027 + i // 12, i % 12 + 1, 4) for i in range(40)])):
    dun = None
    for gun_ in gunler_:
        p_ = goril.istif_pozu(sakin(rnd.choice((0.3, -0.3))), tur_, gun_)
        if dun:
            esit(f"{tur_} {gun_}: art arda aynı poz yok", p_ == dun, False)
        dun = p_
# düşüş günü (görselde ▼, %0,00 dahil) yalnız istif, çay, gazete
for i in range(60):
    g_ = POZ_PZT + timedelta(days=i)
    for y_ in (-0.004, -0.3):
        esit(f"{g_} düşüşte yalnız üçü", goril.istif_pozu(sakin(y_), "post", g_) in goril.POZ_DUSUS, True)
esit("çapadan önce olağan istif", goril.istif_pozu(sakin(), "post", POZ_PZT - timedelta(days=1)), "istif")
esit("hafta sonu günlük paylaşımda istif", goril.istif_pozu(sakin(), "post", date(2026, 12, 26)), "istif")
esit("bilinmeyen tür istif", goril.istif_pozu(sakin(), "kart", POZ_PZT), "istif")
esit("bozuk veri istif", goril.istif_pozu(None, "post", POZ_PZT), "istif")
_e = goril.POZ_ACIK
goril.POZ_ACIK = False
esit("kapatma bayrağı: hep istif", {goril.istif_pozu(sakin(), "post", POZ_PZT + timedelta(days=i)) for i in range(10)}, {"istif"})
goril.POZ_ACIK = _e
# poz dosyası okunamazsa olağan istif
_k = goril.POZ_KLASOR
with tempfile.TemporaryDirectory() as _d:
    goril.POZ_KLASOR = Path(_d)
    esit("poz dosyası yok: istif", {goril.istif_pozu(sakin(), "post", POZ_PZT + timedelta(days=i)) for i in range(10)}, {"istif"})
    (Path(_d) / "cay.svg").write_text("<svg/>", encoding="utf-8")
    (Path(_d) / "cay.js").write_text("", encoding="utf-8")
    esit("boş betik: istif", goril.poz_okunur_mu("cay"), False)
goril.POZ_KLASOR = _k
# şablon alanları: hâl "istif" kalır, yalnız çizim değişir; öbür hâllerde poz yok
for i in range(5):
    g_ = POZ_PZT + timedelta(days=i)
    sv = goril.sablon_verisi(sakin(), "post", g_)
    esit(f"{g_} alanlar", (sv["goril"], sv["maskot"], sv["maskot_js"]),
         ("istif", f"goril/{sv['goril_poz']}.svg", f"goril/{sv['goril_poz']}.js"))
esit("gezinende poz yok", goril.sablon_verisi(sakin(1.0), "post", POZ_PZT)["goril_poz"], None)
esit("etiket hâli istif kalır", goril.etiket_ekle("Günlük özet", goril.sablon_verisi(sakin(), "post", POZ_PZT)["goril"]),
     "Günlük özet · goril: istif")
os.environ["GORIL_POZ"] = "gazete"
esit("GORIL_POZ yalnız örnekle", goril.sablon_verisi(sakin(), "post", POZ_PZT)["goril_poz"] != "gazete" or
     goril.istif_pozu(sakin(), "post", POZ_PZT) == "gazete", True)
esit("GORIL_POZ örnekle", goril.sablon_verisi(sakin(), "post", POZ_PZT, ornek=True)["goril_poz"], "gazete")
os.environ["GORIL_POZ"] = "esneme"
esit("GORIL_POZ düşüş kuralını aşmaz", goril.sablon_verisi(sakin(-0.1), "post", POZ_PZT, ornek=True)["goril_poz"], "istif")
del os.environ["GORIL_POZ"]
# el sallayan (#74): dönüşüme girmez; yalnız özel balon günü (main.ozel_balon_pozu)
esit("el sallayan dönüşümde yok", goril.POZ_OZEL not in goril.POZLAR and goril.POZ_OZEL not in goril.POZ_DUSUS, True)
esit("el sallayan hiçbir gün dönüşümle gelmez",
     any(goril.istif_pozu(sakin(y_), t_, POZ_PZT + timedelta(days=i)) == "el"
         for i in range(400) for t_ in ("reels", "post", "hafta", "ay") for y_ in (0.2, -0.2)), False)
esit("el alanları", goril.el_alanlari(), {"goril_poz": "el", "maskot": "goril/el.svg", "maskot_js": "goril/el.js"})
_k = goril.POZ_KLASOR
with tempfile.TemporaryDirectory() as _d:
    goril.POZ_KLASOR = Path(_d)
    esit("el dosyası okunamazsa olağan istif", goril.el_alanlari()["goril_poz"], "istif")
goril.POZ_KLASOR = _k
_e = goril.POZ_ACIK
goril.POZ_ACIK = False
esit("poz bayrağı kapalıyken el de yok (olağan istif)", goril.el_alanlari()["goril_poz"], "istif")
goril.POZ_ACIK = _e
os.environ["GORIL_POZ"] = "el"
esit("GORIL_POZ=el önizleme", goril.sablon_verisi(sakin(), "post", POZ_PZT, ornek=True)["goril_poz"], "el")
esit("GORIL_POZ=el düşüşte istif", goril.sablon_verisi(sakin(-0.1), "post", POZ_PZT, ornek=True)["goril_poz"], "istif")
del os.environ["GORIL_POZ"]
esit("sitedeki goril değişmedi", "goril/istif.svg" in (BOT.parent / "templates" / "tanitim.html").read_text(encoding="utf-8"), True)
print("#74 poz takvimi (akşam):\n  " + "\n  ".join(goril.poz_takvimi(date(2026, 12, 21), date(2027, 1, 8))))

print(f"Kurallar: {sayac} sınama geçti.")
if "--hizli" in sys.argv:
    sys.exit(0)


# ---------------------------------------------------------------- bot ile (jinja2, Playwright, ffmpeg)

import main  # noqa: E402
from jinja2 import Environment, FileSystemLoader  # noqa: E402

# manşet kararı görseldeki yazıyla aynı (yuvarlama): her değer için rozet %2,00 ise manşet var
for i in range(0, 30001, 7):
    y = i / 10000
    d = main.degisim(100 * (1 + y / 100), 100)
    yazili = float(main.tr_sayi(abs(d["yuzde"]), 2).replace(".", "").replace(",", "."))
    esit(f"manşet yuvarlaması {y}", main.buyuk_hareket(d, "bugün", 2.0) is not None, yazili >= 2.0)
    esit(f"istif sınırı {y}", goril.durum({"ozel": None, "gram_deg": d,
                                           "buyuk_hareket": main.buyuk_hareket(d, "bugün", 2.0)}, "post", SAL)
         in ("istif",), yazili < 0.5)

# goril modülü bozuksa diğer her şey sürer
gercek_modul = sys.modules.pop("goril")
sys.modules["goril"] = None                       # import goril → ImportError
esit("goril modülü yoksa alanlar boş", main.goril_alanlari({"gram_deg": {"yuzde": 3}}, "post"), main.GORIL_YOK)
sys.modules["goril"] = gercek_modul


def ornek_veri(tur, senaryo=None, hafta=None, zorla=None, poz="istif"):
    # poz: #74 sakin gün pozu (GORIL_POZ); eski sınamalar olağan istifle (tarihten bağımsız) çalışır
    for k, deger in (("ORNEK_SENARYO", senaryo), ("ORNEK_HAFTA", hafta), ("GORIL_ZORLA", zorla), ("GORIL_POZ", poz)):
        if deger is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = deger
    if tur == "hafta":
        v = main.haftalik_veri_hazirla(main.ornek_haftalik(), "@gunlukgumus")
    else:
        v = main.veri_hazirla(main.ornek_fiyatlar(), "@gunlukgumus")
    v["pazar_hatirlatma"] = main.PAZAR_HATIRLATMA if tur == "hafta" else None
    v.update(main.goril_alanlari(v, tur, ornek=True))
    return v


# açıklama: 1. satır değişmez, 2. satır yalnız sevinen
for tur, senaryo, hafta_, d in (("reels", "goril-sevinen", None, "sevinen"), ("reels", "goril-istif", None, "istif"),
                                ("post", "goril-sevinen", None, "sevinen"), ("post", "goril-uzulen", None, "uzulen"),
                                ("post", "goril-istif", None, "istif"), ("hafta", None, "sevinen", "sevinen"),
                                ("hafta", None, "istif", "istif")):
    v = ornek_veri(tur, senaryo, hafta_, d)
    esit(f"{tur}/{d} hâli", v["goril"], d)
    a = main.aciklama_yaz(v, tur).split("\n")
    yok = dict(v, **main.GORIL_YOK)
    b = main.aciklama_yaz(yok, tur).split("\n")
    esit(f"{tur}/{d} 1. satır aynı", a[0], b[0])
    if d == "sevinen":
        esit(f"{tur}/{d} 2. satır", a[1], goril.SATIR[tur])
        esit(f"{tur}/{d} gerisi aynı", a[:1] + a[2:], b)
    else:
        esit(f"{tur}/{d} açıklama aynı", a, b)

# şablonlar: her hâl hatasız; goril yokken çıktı gorilsiz alanlarla aynı
env = Environment(loader=FileSystemLoader(str(main.SABLONLAR)), autoescape=True)
ornekler = [("post", "post", "goril-" + d, None, d) for d in ("sevinen", "uzulen", "gezinen", "istif")]
ornekler += [("post", "ozel", "esik", None, "ozel")]
ornekler += [("reels", "reels", "goril-" + d, None, d) for d in ("sevinen", "uzulen", "gezinen", "istif")]
ornekler += [("reels", "reels", None, None, d) for d in ("sevinen", "gezinen")]   # 3 haneli fiyat (100 ₺ üstü)
ornekler += [("reels", "ozel", "esik", None, "ozel")]
ornekler += [("hafta", "hafta", None, h, d) for h, d in (("sevinen", "sevinen"), ("uzulen", "uzulen"),
                                                         ("istif", "istif"), (None, "gezinen"))]
for tur, sablon, senaryo, hafta_, d in ornekler:
    v = ornek_veri(tur, senaryo, hafta_, d)
    esit(f"{sablon}/{d} şablon", "ozel" if v.get("ozel") else tur, sablon)
    html = env.get_template(f"{sablon}.html").render(**v)
    esit(f"{sablon}/{d} maskot içeride", 'id="goril-' in html and 'class="maskot"' in html, True)
    yok = dict(v, **main.GORIL_YOK)
    ham = {k: deger for k, deger in v.items() if k not in main.GORIL_YOK}
    esit(f"{sablon} gorilsiz çıktı", env.get_template(f"{sablon}.html").render(**yok),
         env.get_template(f"{sablon}.html").render(**ham))
    esit(f"{sablon} gorilsizde maskot yok", 'class="maskot"' in env.get_template(f"{sablon}.html").render(**yok), False)
    # yerleşim: bütün hâller kendi kutusunda fiyat ve yazılarla çakışmaz
    esit(f"{sablon}/{d} yerleşim temiz", main.goril_yerlesimi_denetle(sablon, v), None)
# kapak (profil ızgarası; Rıdvan 16 Ekim 2026): gorilli günde videodaki hâl kapakta da, gorilsizde kapak aynı
from playwright.sync_api import sync_playwright  # noqa: E402


def kapak_olc(v, tur, gun=None):
    k = main.kapak_verisi(tur, v)
    if gun:
        k["kapak_gun"] = gun
    html = env.get_template("kapak.html").render(**{**v, **k})
    gecici = main.SABLONLAR / "_kapak_sinama.html"
    gecici.write_text(html, encoding="utf-8")
    try:
        with sync_playwright() as p:
            t = p.chromium.launch()
            sf = t.new_page(viewport={"width": 1080, "height": 1920})
            sf.goto(gecici.as_uri())
            sf.evaluate("document.fonts.ready")
            sf.wait_for_timeout(300)
            r = sf.evaluate("""() => { const m = document.querySelector('.kapak-goril svg'); if (!m) return null;
                const b = m.getBoundingClientRect(), f = document.querySelector('.fiyat-satir').getBoundingClientRect();
                const y = s => { const r = document.createRange(); r.selectNodeContents(document.querySelector(s)); return r.getBoundingClientRect(); };
                const kes = (a, c) => a.left < c.right && a.right > c.left && a.top < c.bottom && a.bottom > c.top;
                return {h: b.height, ust: b.top, alt: b.bottom, sag: b.right, fiyat_ust: f.top,
                        carpar: ['.tur', '.gun', '.gun-alt'].some(s => kes(b, y('.kapak ' + s)))}; }""")
            t.close()
            return r
    finally:
        gecici.unlink(missing_ok=True)


# Goril boyu tarih yazısının genişliğine bağlı (kısa ay adında büyük): 280 px beklentisi kısa ay adıyla sabitlenir,
# yoksa sınama günün ayına göre düşer (ör. Kasım'da 229 px). Uzun ay adı aşağıda 150 px ile ayrıca sınanıyor.
for tur, senaryo, hafta_, d, gun, en_az in (("post", "goril-istif", None, "istif", "13 Ekim", 280),
                                            ("reels", "goril-sevinen", None, "sevinen", "13 Ekim", 280),
                                            ("post", "goril-istif", None, "istif", None, 150),
                                            ("hafta", None, None, "gezinen", None, 150),
                                            ("post", "goril-istif", None, "istif", "29 Temmuz", 150),
                                            ("post", "esik", None, "ozel", None, 150)):
    v = ornek_veri(tur, senaryo, hafta_, d)
    r = kapak_olc(v, tur, gun)
    esit(f"kapak/{tur}/{d}/{gun}: goril var", r is not None, True)
    esit(f"kapak/{tur}/{d}/{gun}: yeterince büyük ({r['h']:.0f} px)", r["h"] >= en_az, True)
    esit(f"kapak/{tur}/{d}/{gun}: fiyatın üstünde", r["alt"] <= r["fiyat_ust"] + 1, True)
    esit(f"kapak/{tur}/{d}/{gun}: ızgara kırpımında (y 240–1680)", r["ust"] >= 240 and r["alt"] <= 1680, True)
    esit(f"kapak/{tur}/{d}/{gun}: tarih yazılarına binmez", r["carpar"], False)
    yok = dict(v, **main.GORIL_YOK)
    ham = {k: deger for k, deger in v.items() if k not in main.GORIL_YOK}
    esit(f"kapak/{tur} gorilsiz çıktı aynı", env.get_template("kapak.html").render(**{**yok, **main.kapak_verisi(tur, yok)}),
         env.get_template("kapak.html").render(**{**ham, **main.kapak_verisi(tur, ham)}))
print(f"Şablon ve yerleşim: {sayac} sınama geçti.")

# büyük fiyat: goril rakama biner → denetim yakalar ve okunur özet verir (paylaşımı durdurmaz; Rıdvan, 16 Ekim 22:43)
v = ornek_veri("post", "goril-buyuk", None, "sevinen")
ozet_ = main.goril_yerlesimi_denetle("post", v)
esit("büyük fiyat çakışması yakalanır", bool(ozet_) and "fiyat" in ozet_, True)
esit("çakışma özeti okunur (seçici adı yok)", "#" in ozet_ or "." in ozet_.split("(")[0], False)


def yedek_dene(ad, v, beklenen_sure):
    with tempfile.TemporaryDirectory() as d:
        png, mp4 = Path(d) / "post-x.png", Path(d) / "post-x.mp4"
        t = time.time()
        sonuc = main.goril_ile_uret("post", v, png, mp4, 10)
        gecen = time.time() - t
        esit(f"{ad}: gorilsize düşer", sonuc, False)
        esit(f"{ad}: yarım dosya kalmaz", sorted(p.name for p in Path(d).iterdir()), [])
        esit(f"{ad}: süre sınırı içinde ({gecen:.0f} sn)", gecen < beklenen_sure, True)
    esit(f"{ad}: geçici şablon kalmaz", [p.name for p in main.SABLONLAR.glob("_*.html")], [])


# bozuk dosya: şablon bulunamaz
v = ornek_veri("post", "goril-sevinen", None, "sevinen")
yedek_dene("eksik maskot dosyası", dict(v, maskot="goril/_olmayan.svg"), 60)

# takılma: hareket sonsuz döngüye girer → süre sınırında süreç öldürülür
dongu = main.SABLONLAR / "goril" / "_sinama_dongu.js"
eski_sinir = goril.SURE_SINIRI
try:
    dongu.write_text("window.kare = function (t) { while (true) {} };\n", encoding="utf-8")
    goril.SURE_SINIRI = 25
    yedek_dene("takılan hareket", dict(v, maskot_js="goril/_sinama_dongu.js"), 40)
finally:
    goril.SURE_SINIRI = eski_sinir
    dongu.unlink(missing_ok=True)
print(f"Yedek yol: {sayac} sınama geçti.")


# ---------------------------------------------------------------- #74 pozları: yerleşim, kapak, balon, yedek yol
def poz_veri(tur, poz, gram=None, gun_ici=False, yuzde=0.2):
    if tur == "hafta":
        v_ = ornek_veri("hafta", None, "istif", "istif", poz)
        return v_
    f = main.ornek_fiyatlar()
    if gram:
        f["gram_once"] = gram
        f["gram"] = round(gram * (1 + yuzde / 100), 2)
    if gun_ici:
        g_ = f["gram"]
        f["gun_ici"] = [("10:00", g_ * 1.012), ("12:35", g_ * 0.995), ("16:35", g_ * 0.988), ("19:55", g_)]
    for k, deger in (("GORIL_ZORLA", "istif"), ("GORIL_POZ", poz)):
        os.environ[k] = deger
    for k in ("ORNEK_SENARYO", "ORNEK_HAFTA"):
        os.environ.pop(k, None)
    v_ = main.veri_hazirla(f, "@gunlukgumus", tur)
    v_["parite_cumle"] = main.gorsel_parite_cumlesi(v_, tur)
    v_.update(main.goril_alanlari(v_, tur, ornek=True))
    v_.update({"gunun_notu": None, "goril_balon": None})
    return v_


for poz in YENI + ("el",):
    for tur, gram, gun_ici in (("post", 84.05, True), ("post", 84.05, False), ("post", 104.05, True), ("post", 150.05, False),
                               ("reels", 84.05, False), ("reels", 104.05, False), ("reels", 150.05, False), ("hafta", None, False)):
        v = poz_veri(tur, poz, gram, gun_ici)
        esit(f"{poz}/{tur}/{gram}: poz seçildi", v.get("goril_poz"), poz)
        c_poz = main.goril_yerlesimi_denetle(tur, v, 13)
        if gram and gram > 100 and tur == "post":
            # 3 haneli fiyatta olağan istif de ₺'ye biniyor (bugünkü durum): poz ondan kötü olmamalı
            c_ist = main.goril_yerlesimi_denetle(tur, dict(v, **main._istif_alanlari()), 13)
            esit(f"{poz}/{tur}/{gram}/gün içi={gun_ici}: istiften kötü değil ({c_poz} / {c_ist})",
                 main._cakisma_ogeleri(c_poz or "") <= main._cakisma_ogeleri(c_ist or ""), True)
        else:
            esit(f"{poz}/{tur}/{gram}/gün içi={gun_ici}: yerleşim temiz", c_poz, None)
    # kapak (ızgara): poz kapakta da, tarih yazılarına binmez
    v = poz_veri("post", poz, 84.05)
    r = kapak_olc(v, "post", "13 Ekim")
    esit(f"kapak/{poz}: goril var ve büyük", r is not None and r["h"] >= 280, True)
    esit(f"kapak/{poz}: fiyatın üstünde, yazılara binmez", r["alt"] <= r["fiyat_ust"] + 1 and not r["carpar"], True)
    # açıklama pozdan etkilenmez
    esit(f"{poz}: açıklama olağan istifle aynı", main.aciklama_yaz(v, "post"), main.aciklama_yaz(dict(v, **main._istif_alanlari()), "post"))
print(f"#74 pozların yerleşimi ve kapağı: {sayac} sınama geçti.")

# balonun ok ucu her karede gorilin başını gösterir (balon.js → .goril-bas)
OK_OLC = """() => { const ok = document.getElementById('goril-balon-ok'); const bas = document.querySelector('.maskot .goril-bas');
  if (!ok || !bas) return null; const b = bas.getBoundingClientRect(); const kuyruk = document.getElementById('goril-balon-kuyruk').getBoundingClientRect();
  const balon = document.getElementById('goril-balon'); const o = balon.getBoundingClientRect().width / balon.offsetWidth;
  const p = ok.getAttribute('points').split(' ').map(x => x.split(',').map(Number));
  return {uc: kuyruk.left + p[2][0] * o, bas_sol: b.left, bas_sag: b.right, bas_ust: b.top, uc_y: kuyruk.top + p[2][1] * o}; }"""
for poz in ("istif",) + YENI + ("el",):
    for tur in ("post", "reels"):
        v = poz_veri(tur, poz, 84.05, tur == "post")
        v["goril_balon"] = "Cumartesi haftalık özette buluşalım." if tur == "post" else "Yeni yılın ilk haftası, hayırlı olsun!"
        html = env.get_template(f"{tur}.html").render(**v)
        gecici = main.SABLONLAR / "_balon_ok_sinama.html"
        gecici.write_text(html, encoding="utf-8")
        try:
            with sync_playwright() as p:
                t = p.chromium.launch()
                sf = t.new_page(viewport={"width": 1080, "height": 1920})
                sf.goto(gecici.as_uri())
                sf.evaluate("document.fonts.ready")
                sf.wait_for_timeout(200)
                for an in (None, 4.0, 6.3, 9.1):
                    if an is not None:
                        sf.evaluate(f"window.kare({an})")
                    r = sf.evaluate(OK_OLC)
                    if poz == "istif":   # istifte baş işareti yok: eski yol (bedenin en üstü), yalnız ölçülemediğini sına
                        esit(f"balon/{tur}/istif: baş işareti yok (eski yol)", r, None)
                        break
                    esit(f"balon/{tur}/{poz}/{an}: ok ucu başın hizasında ({r})",
                         r["bas_sol"] - 4 <= r["uc"] <= r["bas_sag"] + 4, True)
                    esit(f"balon/{tur}/{poz}/{an}: ok ucu başın üstünde", r["uc_y"] <= r["bas_ust"] + 2, True)
                t.close()
        finally:
            gecici.unlink(missing_ok=True)
print(f"#74 balon oku: {sayac} sınama geçti.")

# poz bir yazıya binerse olağan istife döner (goril_ciz); poz çizilemezse (takılma) istifle bir kez daha denenir
bozuk = KLASOR / "_sinama_poz.svg"
bozuk_js = KLASOR / "_sinama_poz.js"
try:
    bozuk.write_text((KLASOR / "cay.svg").read_text(encoding="utf-8").replace(
        '<ellipse cx="160" cy="338" rx="92" ry="9" fill="#000000" opacity="0.45"/>',
        '<g class="goril-beden"><rect x="-1500" y="-300" width="1660" height="650" fill="#333"/></g>', 1), encoding="utf-8")
    bozuk_js.write_text((KLASOR / "cay.js").read_text(encoding="utf-8"), encoding="utf-8")
    v = poz_veri("post", "cay", 84.05, True)
    v.update({"goril_poz": "_sinama_poz", "maskot": "goril/_sinama_poz.svg", "maskot_js": "goril/_sinama_poz.js"})
    with tempfile.TemporaryDirectory() as d:
        png, mp4 = Path(d) / "post-x.png", Path(d) / "post-x.mp4"
        esit("binen poz: gorilli üretim sürer", main.goril_ile_uret("post", v, png, mp4, 10), True)
        esit("binen poz: olağan istife döndü", (v["goril_poz"], v["maskot"]), ("istif", "goril/istif.svg"))
        esit("binen poz: istif temiz, çakışma yok", v.get("goril_cakisma"), None)
    bozuk_js.write_text("window.kare = function (t) { while (true) {} };\n", encoding="utf-8")
    v = poz_veri("post", "cay", 84.05, True)
    v.update({"goril_poz": "_sinama_poz", "maskot": "goril/cay.svg", "maskot_js": "goril/_sinama_poz.js"})
    eski_sinir, eski_bir = goril.SURE_SINIRI, main._goril_ile_uret_bir
    cagri = []

    def _bir(*a, **k):   # ilk deneme (takılan poz) 25 sn'de kesilir; istif denemesi olağan sınırla
        goril.SURE_SINIRI = 25 if not cagri else eski_sinir
        cagri.append(1)
        return eski_bir(*a, **k)
    main._goril_ile_uret_bir = _bir
    main.butce.baslat("post")   # süre bütçesi bu sınamadan başlasın (uzun sınama dizisi bütçeyi çoktan bitirdi)
    try:
        with tempfile.TemporaryDirectory() as d:
            png, mp4 = Path(d) / "post-x.png", Path(d) / "post-x.mp4"
            t0 = time.time()
            esit("takılan poz: istifle yeniden denenir ve gorilli çıkar", main.goril_ile_uret("post", v, png, mp4, 10), True)
            esit("takılan poz: iki deneme", len(cagri), 2)
            esit("takılan poz: olağan istif", v["maskot_js"], "goril/istif.js")
    finally:
        goril.SURE_SINIRI, main._goril_ile_uret_bir = eski_sinir, eski_bir
    # istif de çizilemezse gorilsiz (her iki deneme düşer)
    v = poz_veri("post", "cay", 84.05, True)
    v.update({"goril_poz": "_sinama_poz", "maskot": "goril/cay.svg", "maskot_js": "goril/_sinama_poz.js"})   # takılır
    _ist = main._istif_alanlari
    main._istif_alanlari = lambda: {"goril_poz": "istif", "maskot": "goril/_olmayan2.svg", "maskot_js": "goril/istif.js"}
    goril.SURE_SINIRI = 25
    main.butce.baslat("post")
    try:
        yedek_dene("poz ve istif çizilemezse", v, 90)
    finally:
        main._istif_alanlari = _ist
        goril.SURE_SINIRI = eski_sinir
finally:
    bozuk.unlink(missing_ok=True)
    bozuk_js.unlink(missing_ok=True)
    os.environ.pop("GORIL_POZ", None)
    os.environ.pop("GORIL_ZORLA", None)
esit("geçici dosya kalmadı", [p.name for p in KLASOR.glob("_*")] + [p.name for p in main.SABLONLAR.glob("_*.html")], [])
# el sallayan bağlantısı (main.ozel_balon_pozu): yalnız özel balon + istif hâli; balon düşerse olağan istif
v = poz_veri("post", "cay", 84.05, True)
esit("özel balon: el sallayan", main.ozel_balon_pozu(dict(v, ozel_balon=True, goril_balon="x"))["goril_poz"], "el")
esit("olağan balon: değişmez", main.ozel_balon_pozu(dict(v, ozel_balon=False, goril_balon="x")), {})
esit("balon yoksa değişmez", main.ozel_balon_pozu(dict(v, ozel_balon=True, goril_balon=None)), {})
esit("gezinen hâlde değişmez", main.ozel_balon_pozu(dict(v, ozel_balon=True, goril_balon="x", goril="gezinen")), {})
esit("gorilsizde değişmez", main.ozel_balon_pozu(dict(v, ozel_balon=True, goril_balon="x", **main.GORIL_YOK)), {})
v = poz_veri("post", "el", 84.05, True)
v["goril_balon"] = "Çok uzun bir balon " * 30         # her yazıya binen balon: düşer → el sallayan da düşer, olağan istif
main.butce.baslat("post")
with tempfile.TemporaryDirectory() as d:
    png, mp4 = Path(d) / "post-x.png", Path(d) / "post-x.mp4"
    esit("balon düşen el: gorilli sürer", main.goril_ile_uret("post", v, png, mp4, 10), True)
    esit("balon düşen el: olağan istif ve balonsuz", (v["goril_poz"], v["goril_balon"]), ("istif", None))
print(f"#74 poz yedek yolu: {sayac} sınama geçti.")


# uçtan uca (botun kendi yolu, ayrı süreç): gorilli ve gorilsize düşen akşam özeti
def hazirla(senaryo, zorla):
    with tempfile.TemporaryDirectory() as d:
        ortam = {k: deger for k, deger in os.environ.items() if k not in ("ORNEK_HAFTA", "GORIL_DENEME")}
        ortam.update(ORNEK_SENARYO=senaryo, GORIL_ZORLA=zorla)
        r = subprocess.run([sys.executable, str(BOT / "main.py"), "hazirla", "--tur", "post", "--cikti", d, "--ornek"],
                           env=ortam, capture_output=True, text=True, timeout=400)
        if r.returncode != 0:
            raise AssertionError(f"hazirla hata verdi:\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
        meta = json.loads((Path(d) / "meta.json").read_text(encoding="utf-8"))
        esit(f"{senaryo}: video var", (Path(d) / meta["dosya"]).exists(), True)
        return meta, r.stdout + r.stderr


meta, cikti = hazirla("goril-sevinen", "sevinen")
esit("uçtan uca gorilli: meta", meta["goril"], "sevinen")
esit("uçtan uca gorilli: 2. satır", meta["aciklama"].split("\n")[1], goril.SATIR["post"])
esit("uçtan uca gorilli: uyarı yok", "Goril" in cikti and "gorilsiz" in cikti, False)
# Karta hafifçe değmesi sorun değil (Rıdvan, 12 Kasım 2026 18:39: "gorili ufaltma . biraz karta değmesi problem değil."):
# örnek veride gün içi satırı yok ve tarih kartlı güne düşerse sevinen goril karta değebilir; başka yazıya binmemeli.
esit("uçtan uca gorilli: çakışma yok (kart dışında)", (meta.get("goril_cakisma") or "kart").count("kart") > 0, True)
meta, cikti = hazirla("goril-buyuk", "sevinen")
esit("uçtan uca büyük fiyat: goril kalır", meta["goril"], "sevinen")
esit("uçtan uca büyük fiyat: satır var", meta["aciklama"].split("\n")[1], goril.SATIR["post"])
esit("uçtan uca büyük fiyat: çakışma metada", "fiyat" in (meta.get("goril_cakisma") or ""), True)
esit("uçtan uca büyük fiyat: bildirim satırı", "::warning::Goril üst üste biniyor" in cikti, True)
esit("uçtan uca büyük fiyat: gorilsize düşmez", "gorilsiz" in cikti, False)

print(f"Tamam: {sayac} sınama geçti.")
