# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Aylık özetin "Son 1 yıl" satırı (Rıdvan, 1 Kasım 2026: "3 Uygun bence"); #60: baz metinlerinin yeri ve
"geçen ay sonu" etiketinin yerleşimi.

Çalıştırma: python bot/test_aylik.py
Ağ kullanmaz: MetalCharts ve ECB geçmişi sınamada elle verilir.
"""
import os
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import main  # noqa: E402

sonuc = []


def kontrol(kosul, ad, ayrinti=""):
    sonuc.append(bool(kosul))
    print(("TAMAM " if kosul else "HATA  ") + ad + ("" if kosul else f": {ayrinti}"))


SON = date(2026, 10, 30)

# 1) Kendi kaydı varsa o kullanılır (Ekim 2027'den itibaren), ağa gidilmez
gecmis = {date(2025, 10, 30): {"gram": 64.0}, date(2025, 10, 27): {"gram": 60.0}}
b = main.yillik_baz(gecmis, SON, metal={"XAG": {}}, kur={})
kontrol(b == {"tarih": "2025-10-30", "gram": 64.0, "kaynak": "kayit"}, "kendi kaydı: aynı gün", b)

gecmis = {date(2025, 10, 27): {"gram": 60.0}}       # 30 Ekim 2025 kaydı yok, 3 gün öncesi var (tolerans 4)
b = main.yillik_baz(gecmis, SON, metal={"XAG": {}}, kur={})
kontrol(b and b["tarih"] == "2025-10-27" and b["kaynak"] == "kayit", "kendi kaydı: en yakın önceki gün", b)

gecmis = {date(2025, 10, 20): {"gram": 60.0}}       # tolerans dışında → kendi kaydı sayılmaz
b = main.yillik_baz(gecmis, SON, metal={"XAG": {}}, kur={})
kontrol(b is None, "tolerans dışındaki eski kayıt kullanılmaz, MetalCharts da yoksa satır yok", b)

# 2) Kendi kaydı yoksa MetalCharts kapanışı × ECB kuru
metal = {"XAG": {date(2025, 10, 30): 48.0, date(2025, 10, 29): 47.0}}
kur = {date(2025, 10, 30): 42.0, date(2025, 10, 29): 41.9}
b = main.yillik_baz({}, SON, metal=metal, kur=kur)
beklenen = 48.0 * 42.0 / main.ONS_GRAM
kontrol(b and b["kaynak"] == "metalcharts" and b["tarih"] == "2025-10-30" and abs(b["gram"] - beklenen) < 1e-9,
        "MetalCharts × ECB, aynı gün", b)

metal = {"XAG": {date(2025, 10, 31): 49.0, date(2025, 10, 28): 47.5}}   # 31 Ekim hedeften sonra: alınmaz
kur = {date(2025, 10, 27): 41.8}                                         # kur 1 gün önceki
b = main.yillik_baz({}, SON, metal=metal, kur=kur)
kontrol(b and b["tarih"] == "2025-10-28" and b["kur_tarihi"] == "2025-10-27", "hedeften sonraki gün alınmaz; kur en yakın önceki", b)

kontrol(main.yillik_baz({}, SON, metal=None, kur={}) is None, "MetalCharts planı yok (None) → satır yok")
kontrol(main.yillik_baz({}, SON, metal={"XAG": {date(2025, 10, 30): 48.0}}, kur={}) is None, "kur yok → satır yok")


class Patlayan(dict):
    def get(self, *a):
        raise RuntimeError("bozuk")


kontrol(main.yillik_baz({}, SON, metal=Patlayan(), kur={}) is None, "hata satırı düşürür, fırlatmaz")
kontrol(main._yil_once(date(2028, 2, 29)) == date(2027, 2, 28), "29 Şubat → bir yıl önce 28 Şubat")

# 3) Görsel ve açıklama alanları
f = {"gram": 79.07, "yil": {"tarih": "2025-10-30", "gram": 65.12, "kaynak": "metalcharts"}}
a = main.yil_alanlari(f)
kontrol(a["yil_deg"] == {"yon": "artis", "isaret": "▲", "metin": "%21,4"}, "artış: ▲ %21,4 yeşil", a)
kontrol(a["yil_satiri"] == "Son 1 yıl: ▲ %21,4 (30 Ekim 2025: 65,12 ₺)", "açıklama satırı", a["yil_satiri"])
kontrol("MetalCharts günlük kapanışı" in a["yil_notu"] and "30 Ekim 2025" in a["yil_notu"], "kaynak notu", a["yil_notu"])
a = main.yil_alanlari({"gram": 60.0, "yil": {"tarih": "2025-10-30", "gram": 65.12, "kaynak": "kayit"}})
kontrol(a["yil_deg"]["yon"] == "dusus" and a["yil_deg"]["isaret"] == "▼", "düşüş de olduğu gibi yazılır (kırmızı ▼)", a)
kontrol("kaydına göredir" in a["yil_notu"], "kendi kaydında not", a["yil_notu"])
kontrol(main.yil_alanlari({"gram": 79.07, "yil": None}) == {}, "yıl yoksa alan yok")
kontrol(main.yil_alanlari({"gram": 79.07, "yil": {"tarih": "bozuk", "gram": 1}}) == {}, "bozuk veri satırı düşürür")

# 4) Örnek aylık özetin açıklaması: satır yerinde, uzunluk sınırı, satır yokken eskisiyle aynı
fo = main.ornek_aylik(kismi=True)
fo.update({"ons": 49.1, "ons_once": 58.9})            # gerçekte olduğu gibi "Ayın kaynağı" satırı da çıksın
v = main.aylik_veri_hazirla(fo, "gunlukgumus")
ack = main.aciklama_yaz(v, "ay")
satirlar = ack.splitlines()
i_kaynak = next(i for i, s in enumerate(satirlar) if s.startswith("Ayın kaynağı"))
kontrol(satirlar[i_kaynak + 1].startswith("Son 1 yıl: "), "açıklamada 'Ayın kaynağı'nın hemen altında", satirlar[:6])
kontrol(len(ack) <= 2200, "açıklama ≤ 2200 karakter", len(ack))
os.environ["ORNEK_YIL"] = "0"
fo0 = main.ornek_aylik(kismi=True)
fo0.update({"ons": 49.1, "ons_once": 58.9})
v0 = main.aylik_veri_hazirla(fo0, "gunlukgumus")
ack0 = main.aciklama_yaz(v0, "ay")
os.environ.pop("ORNEK_YIL")
kontrol("Son 1 yıl" not in ack0 and not v0.get("yil_deg"), "yıl yoksa açıklamada ve görselde yok")
kontrol(ack.replace(v["yil_satiri"] + "\n", "").replace(" " + v["yil_notu"], "") == ack0,
        "yıl satırı ve notu dışında açıklama aynı")

# 5) #60: baz metinleri kendi rakamının yanında (1 Aralık 2026 Kasım özetinde "önceki ayın son değerine göre"
#    "Son 1 yıl"ın altında kalıyordu)
for yil_, ek in [(2025, "e"), (2026, "ya"), (2027, "ye"), (2029, "a"), (2030, "a"), (2020, "ye"), (2000, "e"),
                 (2023, "e"), (2050, "ye"), (2070, "e")]:
    kontrol(main.yonelme_eki(yil_) == ek, f"yönelme eki {yil_}'{ek}", main.yonelme_eki(yil_))
a = main.yil_alanlari({"gram": 70.16, "yil": {"tarih": "2025-11-28", "gram": 77.18, "kaynak": "metalcharts"}})
kontrol(a["yil_baz_metin"] == "28 Kasım 2025'e göre" and a["yil_deg"]["metin"] == "%9,1", "yıl bazı: 28 Kasım 2025'e göre",
        a)

from jinja2 import Environment, FileSystemLoader  # noqa: E402

ENV = Environment(loader=FileSystemLoader(str(main.SABLONLAR)), autoescape=True)


def kasim(yil=True):
    """Kasım 2026 aylık özetinin gerçek günlük değerleri (1 Aralık 2026 paylaşımı; geçen ay sonu 30 Ekim: 79,07)."""
    f = main.ornek_fiyatlar()
    gun = [2, 3, 4, 5, 6, 9, 10, 11, 12, 13, 16, 17, 18, 19, 20, 23, 24, 25, 26, 27, 30]
    gram = [81.89, 79.94, 83.99, 85.1, 83.75, 84.88, 82.81, 84.05, 81.01, 79.32, 76.19, 77.04, 73.11, 72.29, 67.08,
            70.82, 66.59, 62.92, 67.77, 71.14, 70.16]
    f.update({"gram": 70.16, "gram_once": 79.0677, "ay": "2026-11-01", "kismi": False, "baz_tarih": "2026-10-30",
              "son_saat": "19:55", "gunluk": [{"tarih": f"2026-11-{g:02d}", "gram": x} for g, x in zip(gun, gram)],
              "donem_kayit": {}, "yil": ({"tarih": "2025-11-28", "gram": 77.18, "kaynak": "metalcharts"} if yil else None)})
    return f


def ciz(v):
    return ENV.get_template("ay.html").render(**{**v, **main.GORIL_YOK})


v = main.aylik_veri_hazirla(kasim(), "@gunlukgumus")
kontrol(v["baz_metin"] == "önceki ayın son değerine göre", "baz_metin anlamı ve sözü aynı (ozet_sayfa)", v["baz_metin"])
h = ciz(v)
i_rozet, i_aybaz, i_fiyat = h.find('id="fiyat-deg"'), h.find('id="ay-baz"'), h.find('id="fiyat"')
kontrol(0 < i_rozet < i_aybaz < i_fiyat and "önceki ayın son değerine göre</span>" in h[i_aybaz:i_fiyat],
        "aylık baz yüzde rozetinin hemen yanında, fiyattan önce")
i_yil = h.find('id="yil-satiri"')
yil_blok = h[i_yil:h.find("</div>", i_yil)]
kontrol("28 Kasım 2025&#39;e göre" in yil_blok and "önceki ayın" not in yil_blok,
        "'Son 1 yıl'ın altında yalnız kendi bazı", yil_blok[-200:])
v0 = main.aylik_veri_hazirla(kasim(yil=False), "@gunlukgumus")
h0 = ciz(v0)
kontrol('id="ay-baz"' not in h0 and "Türk lirası · 1 gram<br>önceki ayın son değerine göre" in h0,
        "yıl yoksa eski düzen: 'Türk lirası · 1 gram' + baz")
fk = main.ornek_aylik(kismi=True)
vk = main.aylik_veri_hazirla(fk, "@gunlukgumus")
hk = ciz(vk)
kontrol(vk["baz_metin"] == "13 Ekim'den bu yana" and "13 Ekim&#39;den bu\u00a0yana</span>" in hk[hk.find('id="ay-baz"'):],
        "kısmi ayda rozetin yanında 'X bu yana'", vk["baz_metin"])
kontrol(vk["grafik"]["onceki_y"] is None and vk["grafik"]["onceki_etiket"] is None and "geçen ay sonu" not in hk,
        "kısmi ayda kesikli çizgi ve etiketi yok")

# 6) #60: "geçen ay sonu" etiketi değeriyle ve çakışmasız yerde
gr = v["grafik"]
e = gr["onceki_etiket"]
kontrol(e["metin"] == "geçen ay sonu · 79,07", "etiket değeriyle", e)
kontrol(e["cakisma"] == 0 and e["konum"] != "sağ üst", "Kasım 2026: çakışmasız aday (eski sağ üst yer değil)", e)
kontrol(f'>{e["metin"]}</text>' in h and f'x="{e["x"]}" y="{e["y"]}" text-anchor="{e["yan"]}"' in h,
        "şablon hesaplanan yeri kullanır")


def kutu(e_):
    return main._yazi_kutusu(e_["x"], e_["y"], e_["metin"], e_["yan"], main.GRAFIK_ETIKET_PUNTO, main.GRAFIK_ETIKET_EM)


son = gr["isaretler"][-1]
eski = main._yazi_kutusu(gr["gen"], gr["onceki_y"] - 12, "geçen ay sonu", "end", 26, main.GRAFIK_ETIKET_EM)
deger_kutusu = main._yazi_kutusu(son["tx"], son["ty"], son["deger"], "middle", 28, main.GRAFIK_DEGER_EM)
kontrol(main._kesisim(eski, deger_kutusu) > 0, "sınama ölçüsü eski hatayı görüyor (sağ üstte '70,16'ya biniyordu)")


def cakismasiz(gr_, e_):
    k = kutu(e_)
    for m in gr_["isaretler"]:
        if main._kesisim(k, main._yazi_kutusu(m["tx"], m["ty"], m["deger"], "middle", 28, main.GRAFIK_DEGER_EM)):
            return f"değer etiketi {m['deger']}"
        r = main.GRAFIK_NOKTA_YARICAP
        if main._kesisim(k, (m["x"] - r, m["y"] - r, m["x"] + r, m["y"] + r)):
            return f"nokta {m['deger']}"
    for t in gr_["etiketler"]:
        if main._kesisim(k, main._yazi_kutusu(t["x"], t["y"], t["metin"], t["yan"], 26, main.GRAFIK_ETIKET_EM)):
            return f"tarih {t['metin']}"
    nok = [tuple(map(float, p.split(","))) for p in gr_["cizgi"].split()]
    if any(main._kutu_dogru_kesisim(k, a_, b_, main.GRAFIK_CIZGI_KALINLIK) for a_, b_ in zip(nok, nok[1:])):
        return "çizgi"
    if k[1] <= gr_["onceki_y"] <= k[3]:
        return "kesikli çizgi"
    if k[0] < 0 or k[1] < 0 or k[2] > gr_["gen"] or k[3] > gr_["yuk"]:
        return "grafik dışı"
    return None


import math  # noqa: E402

senaryolar = {"Kasım 2026": kasim()}
for ad, fn in [("yükselen", lambda i: 70 + 0.9 * i + 1.2 * math.sin(i)), ("düşen", lambda i: 90 - 0.9 * i),
               ("yatay", lambda i: 80 + 0.3 * math.sin(i * 1.3)), ("V", lambda i: 80 - 1.6 * min(i, 20 - i)),
               ("tepe", lambda i: 70 + 1.6 * min(i, 20 - i))]:
    f_ = kasim()
    for i, g in enumerate(f_["gunluk"]):
        g["gram"] = round(fn(i), 2)
    f_["gram"] = f_["gunluk"][-1]["gram"]
    f_["gram_once"] = f_["gunluk"][0]["gram"] - 0.4
    senaryolar[ad] = f_
for ad, f_ in senaryolar.items():
    gr_ = main.aylik_veri_hazirla(f_, "@gunlukgumus")["grafik"]
    e_ = gr_["onceki_etiket"]
    neden = cakismasiz(gr_, e_)
    kontrol(e_["cakisma"] == 0 and neden is None, f"{ad}: etiket hiçbir şeye değmiyor ({e_['konum']})", (e_, neden))

# Bütün adaylar çakışırsa en az çakışan seçilir
noktalar = [(0, 60), (800, 60)]                     # çizgi kesikli çizginin hemen üstünde: üst adaylar çizgiye değer
isaret = [{"x": 798, "y": 100, "tx": 732, "ty": 125, "deger": "70,16"},   # sağ alt: değer etiketi
          {"x": 16, "y": 100, "tx": 300, "ty": 125, "deger": "99,99"},   # sol alt: daha az binen değer etiketi
          {"x": 407, "y": 100, "tx": 407, "ty": 125, "deger": "88,88"}]  # orta alt
args = ("geçen ay sonu · 79,07", 75, 814, 226, noktalar, isaret, [])
e_ = main.onceki_etiketi_yerlestir(*args)
tum = main.onceki_etiketi_yerlestir(*args, hepsi=True)
YERLER = ["sağ üst", "sağ alt", "sol üst", "sol alt", "orta üst", "orta alt"]
kontrol([a_["konum"] for a_ in tum] == YERLER + [y_ + " uzak" for y_ in YERLER],
        "aday sırası (uçlar, orta, sonra aynıları bir satır uzakta)", [a_["konum"] for a_ in tum])
kontrol(all(a_["cakisma"] > 0 for a_ in tum[:6]), "bu düzende çizgiye bitişik altı yerin hepsi çakışıyor", tum[:6])
bos = [a_ for a_ in tum if a_["cakisma"] == 0]
kontrol(e_ == (bos[0] if bos else min(tum, key=lambda a_: a_["cakisma"])), "ilk boş aday, yoksa en az çakışan", (e_, tum))
zikzak = [(x_, 0 if (x_ // 20) % 2 else 226) for x_ in range(0, 815, 20)]   # çizgi her yeri tarıyor: hepsi çakışır
args = ("geçen ay sonu · 79,07", 113, 814, 226, zikzak, [], [])
e_ = main.onceki_etiketi_yerlestir(*args)
tum = main.onceki_etiketi_yerlestir(*args, hepsi=True)
kontrol(len(tum) == 12 and all(a_["cakisma"] > 0 for a_ in tum), "zikzak: 12 adayın hepsi çakışıyor",
        [(a_["konum"], a_["cakisma"]) for a_ in tum])
kontrol(e_["cakisma"] == min(a_["cakisma"] for a_ in tum) and e_ in tum, "hepsi çakışınca en az çakışan seçilir", e_)
tum_k = main.onceki_etiketi_yerlestir(gr["onceki_etiket"]["metin"], gr["onceki_y"], gr["gen"], gr["yuk"],
                                      [tuple(map(float, p_.split(","))) for p_ in gr["cizgi"].split()],
                                      gr["isaretler"], gr["etiketler"], taban=gr["taban"], hepsi=True)
ilk = next(a_ for a_ in tum_k if a_["cakisma"] == 0)
kontrol(ilk["konum"] == gr["onceki_etiket"]["konum"] and tum_k[0]["cakisma"] > 0,
        "Kasım 2026: ilk çakışmasız aday seçilir, sağ üst çakışıyor", [(a_["konum"], a_["cakisma"]) for a_ in tum_k])

# 6b) #80 (Rıdvan, 30 Aralık 2026 "uygun, depoya yaz"): en düşük değer ayın son günlerindeyse altındaki tarih yazısına
#     ("31 Aralık") değmez. Gerçek Aralık 2026 kayıtları (30 Aralık'a kadar); 31 Aralık için üç örnek kapanış.
ARALIK = [70.68, 72.26, 75.63, 75.85, 73.59, 73.91, 75.41, 73.12, 71.28, 69.13, 70.82, 68.68, 70.99, 70.71, 69.67, 68.37,
          68.58, 70.63, 70.44, 69.31, 68.84, 67.26]
ARALIK_GUN = [1, 2, 3, 4, 7, 8, 9, 10, 11, 14, 15, 16, 17, 18, 21, 22, 23, 24, 25, 28, 29, 30]


def tarihe_degen(gr_, eski=False):
    """Değer yazısıyla tarih yazısının kesiştiği ilk çift (yoksa None); eski=True: #80 öncesi yerler."""
    for m in gr_["isaretler"]:
        ty = m["ty"] + (6 if eski and m["ty"] > m["y"] else 0)
        k = main._yazi_kutusu(m["tx"], ty, m["deger"], "middle", 28, main.GRAFIK_DEGER_EM)
        for t in gr_["etiketler"]:
            y_ = gr_["yuk"] - 9 if eski else t["y"]
            if main._kesisim(k, main._yazi_kutusu(t["x"], y_, t["metin"], t["yan"], 26, main.GRAFIK_ETIKET_EM)):
                return m["deger"], t["metin"]
    return None


for son_ in (68.5, 66.4, 64.2):                      # 30 Aralık en düşük · 31 Aralık en düşük · manşetli düşüş
    f_ = kasim(yil=False)
    f_.update({"ay": "2026-12-01", "baz_tarih": "2026-11-30", "gram_once": 70.157, "gram": son_,
               "gunluk": [{"tarih": f"2026-12-{g:02d}", "gram": x} for g, x in zip(ARALIK_GUN + [31], ARALIK + [son_])]})
    v_ = main.aylik_veri_hazirla(f_, "@gunlukgumus")
    gr_ = v_["grafik"]
    kontrol(tarihe_degen(gr_) is None and gr_["onceki_etiket"]["cakisma"] == 0,
            f"Aralık 2026, son değer {son_}: en düşük değer tarihe değmiyor", (tarihe_degen(gr_), gr_["onceki_etiket"]))
    kontrol(tarihe_degen(gr_, eski=True) is not None, f"sınama ölçüsü eski hatayı görüyor ({son_})", gr_["isaretler"])
    h_ = ciz(v_)
    kontrol(all(f'x="{t["x"]}" y="{t["y"]}"' in h_ for t in gr_["etiketler"]) and all(t["y"] < gr_["yuk"] for t in gr_["etiketler"]),
            f"şablon tarihleri hesaplanan yere yazar ({son_})")
for ad, f_ in senaryolar.items():
    kontrol(tarihe_degen(main.aylik_veri_hazirla(f_, "@gunlukgumus")["grafik"]) is None, f"{ad}: değer tarihe değmiyor")

# 7) #60 haftalık özet (Rıdvan, 1 Aralık 2026 20:31 "Haftalık özeti de aynı şekilde düzelt"): "geçen hafta · 67,08",
#    aynı yerleştirme işleviyle; ölçüler templates/hafta.html (etiket 32 px, değer 30 px, gün adları yuk + 36,
#    çizim alanı -40 … yuk + 42)
def hafta(degerler=(70.82, 66.59, 62.92, 67.77, 71.14), once=67.0845, kismi=False):
    """Varsayılan: 23–27 Kasım 2026 haftasının gerçek değerleri (28 Kasım 2026 paylaşımı; geçen hafta 20 Kasım)."""
    f = main.ornek_fiyatlar()
    f.update({"gram": degerler[-1], "gram_once": degerler[0] if kismi else once, "son_saat": "19:55", "kismi": kismi,
              "baz_tarih": "2026-11-23" if kismi else "2026-11-20", "donem_kayit": {},
              "gunluk": [{"tarih": f"2026-11-{23 + i}", "gram": x} for i, x in enumerate(degerler)]})
    return f


def hafta_cakismasiz(gr_, e_):
    k = main._yazi_kutusu(e_["x"], e_["y"], e_["metin"], e_["yan"], 32, main.GRAFIK_ETIKET_EM)
    for n in gr_["noktalar"]:
        if main._kesisim(k, main._yazi_kutusu(n["x"], n["y"] - 26, n["deger"], "middle", 30, main.GRAFIK_DEGER_EM)):
            return f"değer etiketi {n['deger']}"
        r = main.GRAFIK_NOKTA_YARICAP
        if main._kesisim(k, (n["x"] - r, n["y"] - r, n["x"] + r, n["y"] + r)):
            return f"nokta {n['deger']}"
        if main._kesisim(k, main._yazi_kutusu(n["x"], gr_["yuk"] + 36, n["gun"], "middle", 32, main.GRAFIK_ETIKET_EM)):
            return f"gün {n['gun']}"
    nok = [(n["x"], n["y"]) for n in gr_["noktalar"]]
    if any(main._kutu_dogru_kesisim(k, a_, b_, main.GRAFIK_CIZGI_KALINLIK) for a_, b_ in zip(nok, nok[1:])):
        return "çizgi"
    if k[1] <= gr_["onceki_y"] <= k[3]:
        return "kesikli çizgi"
    if k[0] < 0 or k[1] < -40 or k[2] > gr_["gen"] or k[3] > gr_["yuk"] + 42:
        return "grafik dışı"
    return None


vh = main.haftalik_veri_hazirla(hafta(), "@gunlukgumus")
gh = vh["grafik"]
eh = gh["onceki_etiket"]
kontrol(eh["metin"] == "geçen hafta · 67,08", "haftalık etiket değeriyle", eh)
kontrol(eh["cakisma"] == 0 and hafta_cakismasiz(gh, eh) is None, "23–27 Kasım: etiket hiçbir şeye değmiyor",
        (eh, hafta_cakismasiz(gh, eh)))
eski_h = main._yazi_kutusu(gh["gen"], gh["onceki_y"] - 12, "geçen hafta", "end", 32, main.GRAFIK_ETIKET_EM)
nok_h = [(n["x"], n["y"]) for n in gh["noktalar"]]
kontrol(any(main._kutu_dogru_kesisim(eski_h, a_, b_, main.GRAFIK_CIZGI_KALINLIK) for a_, b_ in zip(nok_h, nok_h[1:])),
        "sınama ölçüsü eski hatayı görüyor (sağ üstteki 'geçen hafta'nın üstünden çizgi geçiyordu)")
tum_h = main.onceki_etiketi_yerlestir(eh["metin"], gh["onceki_y"], gh["gen"], gh["yuk"], nok_h,
                                      [{"x": n["x"], "y": n["y"], "tx": n["x"], "ty": n["y"] - 26, "deger": n["deger"]}
                                       for n in gh["noktalar"]],
                                      [{"x": n["x"], "y": gh["yuk"] + 36, "metin": n["gun"], "yan": "middle"}
                                       for n in gh["noktalar"]],
                                      hepsi=True, ust_sinir=-40, alt_sinir=gh["yuk"] + 42, etiket_punto=32, deger_punto=30)
kontrol(len(tum_h) == 12 and all(a_["cakisma"] > 0 for a_ in tum_h[:6]) and eh["konum"].endswith(" uzak")
        and eh == next(a_ for a_ in tum_h if a_["cakisma"] == 0),
        "23–27 Kasım: çizgiye bitişik altı yerin hepsi dolu, ilk boş 'uzak' yer seçilir",
        [(a_["konum"], a_["cakisma"]) for a_ in tum_h])
hh = ENV.get_template("hafta.html").render(**{**vh, **main.GORIL_YOK, "pazar_hatirlatma": None})
kontrol(f'x="{eh["x"]}" y="{eh["y"]}" text-anchor="{eh["yan"]}" class="grafik-etiket">{eh["metin"]}</text>' in hh,
        "haftalık şablon hesaplanan yeri kullanır")
kontrol(vh["baz_gorsel"] == "Önceki haftanın son değerine göre" and vh["baz_metin"] == "önceki haftanın son değerine göre",
        "haftalık baz sözleri aynı")
for ad, (deg, once) in {**main.ORNEK_HAFTALAR, "yükselen": ((60, 62, 64, 66, 68), 59.5), "düşen": ((68, 66, 64, 62, 60), 68.5),
                        "V": ((70, 64, 60, 64, 70), 69.0), "tepe": ((60, 66, 70, 66, 60), 61.0),
                        "yatay": ((70, 70.1, 69.9, 70.05, 70), 70.02)}.items():
    g_ = main.haftalik_veri_hazirla(hafta(deg, once), "@gunlukgumus")["grafik"]
    e_ = g_["onceki_etiket"]
    neden = hafta_cakismasiz(g_, e_)
    kontrol(e_["cakisma"] == 0 and neden is None, f"haftalık {ad}: etiket hiçbir şeye değmiyor ({e_['konum']})", (e_, neden))
vk = main.haftalik_veri_hazirla(hafta(kismi=True), "@gunlukgumus")
hk = ENV.get_template("hafta.html").render(**{**vk, **main.GORIL_YOK, "pazar_hatirlatma": None})
kontrol(vk["grafik"]["onceki_etiket"] is None and "geçen hafta" not in hk, "kısmi haftada kesikli çizgi ve etiketi yok")

# 8) Yerleştirme hata verirse veri yine hazırlanır, etiket None olur ve şablon eski sabit etiketi yazar (paylaşım durmaz)
_asil = main.onceki_etiketi_yerlestir


def _patlayan(*a, **k):
    raise RuntimeError("bozuk")


main.onceki_etiketi_yerlestir = _patlayan
try:
    va = main.aylik_veri_hazirla(kasim(), "@gunlukgumus")
    vh2 = main.haftalik_veri_hazirla(hafta(), "@gunlukgumus")
finally:
    main.onceki_etiketi_yerlestir = _asil
kontrol(va["grafik"]["onceki_etiket"] is None and va["grafik"]["onceki_y"] is not None
        and '>geçen ay sonu</text>' in ciz(va), "aylık: yerleştirme hatasında etiket None, eski sabit etiket yazılır")
kontrol(vh2["grafik"]["onceki_etiket"] is None and vh2["grafik"]["onceki_y"] is not None
        and '>geçen hafta</text>' in ENV.get_template("hafta.html").render(**{**vh2, **main.GORIL_YOK, "pazar_hatirlatma": None}),
        "haftalık: yerleştirme hatasında etiket None, eski sabit etiket yazılır")

print(f"\ntest_aylik: {sum(sonuc)}/{len(sonuc)} sınama geçti")
sys.exit(0 if all(sonuc) else 1)
