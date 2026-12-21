# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""#67 sınaması: pazartesi sabahı "Haftaya yükselişle başladı" gününde goril balonu başlığın yerini alır (reels.html);
balon yoksa ya da düşerse başlık olduğu gibi kalır; balon hiçbir yazıya binmez. Ağ ve API yok; yerel Chromium (Playwright).
Çalıştırma: python bot/test_balon_baslik.py"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
os.environ.setdefault("ANTHROPIC_API_KEY", "")
import main  # noqa: E402
import insan  # noqa: E402
from jinja2 import Environment, FileSystemLoader  # noqa: E402

hatalar, sayac = [], [0]


def bekle(kosul, ad):
    sayac[0] += 1
    if not kosul:
        hatalar.append(ad)
        print("HATA:", ad)


env = Environment(loader=FileSystemLoader(str(main.SABLONLAR)), autoescape=True)
HAFTA_ART = {"metin": "Haftaya yükselişle başladı", "kural": "hafta", "yon": "artis"}
BASKA = {"metin": "80 lirayı aştı", "kural": "esik", "yon": "artis"}


def ornek(hal):
    for k, d in (("ORNEK_SENARYO", "goril-istif"), ("GORIL_ZORLA", hal)):
        os.environ[k] = d
    v = main.veri_hazirla(main.ornek_fiyatlar(), "@gunlukgumus")
    v.update(main.goril_alanlari(v, "reels", ornek=True))
    v.update({"buyuk_hareket": None, "ozel": None, "gunun_notu": None})
    return v


def ciz(v):
    return env.get_template("reels.html").render(**v)


for hal in ("istif", "gezinen"):
    uzun = max(insan.BALON[("pazartesi", hal)], key=len)
    v = ornek(hal)
    bekle(bool(v.get("maskot")), f"{hal}: maskot var")
    # 1) balon + bayrak: başlık yok, olağan "GRAM GÜMÜŞ" ve "1 gram" alt satırı var
    a = dict(v, gun_baslik=HAFTA_ART, goril_balon=uzun, balon_baslik_yerine=True)
    h = ciz(a)
    bekle('id="gun-baslik"' not in h and "Haftaya yükselişle başladı" not in h, f"{hal}: başlık balonun yerine gizli")
    bekle("GRAM GÜMÜŞ" in h and 'id="goril-balon"' in h, f"{hal}: balon ve olağan başlık var")
    bekle("1 gram · önceki güne göre" in h, f"{hal}: alt satır olağan")
    # yerleşim: en uzun pazartesi cümlesi hiçbir yazıya ve Reels düğmelerine binmez
    bekle(main.balon_yerlesimi_denetle("reels", a) == [], f"{hal}: balon yerleşimi temiz")
    bekle(main.goril_yerlesimi_denetle("reels", a, 7) is None, f"{hal}: goril yerleşimi temiz")
    # 2) balon düştüyse (goril_ciz / gorilsiz yol goril_balon=None yapar): başlık geri gelir
    h = ciz(dict(a, goril_balon=None))
    bekle('id="gun-baslik"' in h and "Haftaya yükselişle başladı" in h, f"{hal}: balon düşünce başlık geri")
    bekle("Gram gümüş · önceki güne göre" in h, f"{hal}: balon düşünce başlıklı alt satır")
    # 3) gorilsiz yol: başlık var, maskot ve balon yok
    h = ciz(dict(a, **main.GORIL_YOK, goril_balon=None))
    bekle('id="gun-baslik"' in h and 'class="maskot"' not in h, f"{hal}: gorilsizde başlık var")
    # 4) bayrak yoksa (öbür başlık) bugünkü davranış: başlık kalır
    h = ciz(dict(v, gun_baslik=BASKA, goril_balon=None, balon_baslik_yerine=False))
    bekle('id="gun-baslik"' in h and "80 lirayı aştı" in h, f"{hal}: öbür başlık aynen")
    # 5) bayrak hiç yoksa (eski veri, INSAN_YOK) şablon bugünkü gibi
    eski = {k: d for k, d in dict(v, gun_baslik=HAFTA_ART, goril_balon=None).items() if k != "balon_baslik_yerine"}
    yeni = dict(eski, **main.INSAN_YOK)
    bekle(ciz(eski) == ciz(yeni), f"{hal}: bayraksız çıktı INSAN_YOK ile aynı")
    # 6) balon var ama bayrak anahtarı hiç gelmiyor: başlık gizlenmez (ikinci denetim bulgusu 3b)
    h = ciz({k: d for k, d in a.items() if k != "balon_baslik_yerine"})
    bekle('id="gun-baslik"' in h and "Haftaya yükselişle başladı" in h, f"{hal}: bayraksız balonda başlık kalır")

bekle(main.INSAN_YOK["balon_baslik_yerine"] is False, "INSAN_YOK bayrağı kapalı")
bekle(main.INSAN_YOK["balon_kart_yerine"] is False and main.INSAN_YOK["tesekkur"] is None, "#74 INSAN_YOK yeni bayraklar kapalı")

# ---------------------------------------------------------------- #74: yeni balon cümleleri, özel anlar
# Bütün yeni cümleler 84 / 104 / 150 ₺'de, gün içi satırlı ve satırsız akşamda ve sabah Reels'inde hiçbir yazıya binmez.
import baslik  # noqa: E402
from datetime import datetime  # noqa: E402
GUN = datetime.now(main.TR_SAAT).date()
YENI_AKSAM = (insan.BALON[("cuma", "istif")][-3:] + [insan.tesekkur_cumlesi(e) for e in insan.esikler(10000)]
              + [insan.OZEL_ANLAR[(date_, "post")] for date_, t_ in insan.OZEL_ANLAR if t_ == "post"])
YENI_SABAH = [c for (d_, t_), c in insan.OZEL_ANLAR.items() if t_ == "reels"]


def fiyat(gram, once, gun_ici):
    f = {"gram": gram, "gram_once": once, "parite": 77.4, "parite_once": 76.83, "dolar": 50.26, "dolar_once": 50.23,
         "kur_tarihi": GUN.isoformat()}
    seri, g = {}, GUN
    for x in [once, once * 0.99, once * 1.02, once * 0.98, once * 1.03, once * 0.97]:
        g = baslik.onceki_is_gunu(g)
        seri[g.isoformat()] = round(x, 2)
    f["gecmis_gram"] = seri
    if gun_ici:
        f["gun_ici"] = [("10:00", gram * 1.012), ("12:35", gram * 0.995), ("16:35", gram * 0.988), ("19:55", gram)]
    return f


def kur(tur, taban, gun_ici, hal, poz="istif"):
    os.environ.update({"GORIL_ZORLA": hal, "GORIL_POZ": poz})
    os.environ.pop("ORNEK_SENARYO", None)
    v = main.veri_hazirla(fiyat(round(taban * (1.004 if hal == "istif" else 1.012), 2), taban, gun_ici), "@gunlukgumus", tur)
    v["parite_cumle"] = main.gorsel_parite_cumlesi(v, tur)
    v.update(main.goril_alanlari(v, tur, ornek=True))
    v.update({"buyuk_hareket": None, "ozel": None, "gunun_notu": None, "gun_baslik": None})
    v.update(main.kozmetik_alanlari(v, tur))
    return v


for taban in (84.05, 104.05, 150.05):
    for gun_ici in (True, False):
        for hal in ("istif", "gezinen"):
            v = kur("post", taban, gun_ici, hal)
            for c in YENI_AKSAM:
                binen = main.balon_yerlesimi_denetle("post", dict(v, goril_balon=c))
                bekle(binen == [], f"#74 akşam {taban} ₺ gün içi={gun_ici} {hal}: '{c}' binmiyor ({binen})")
    for hal in ("istif", "gezinen"):
        v = kur("reels", taban, False, hal)
        for c in YENI_SABAH:
            for b_ in (None, HAFTA_ART):
                a_ = dict(v, gun_baslik=b_, goril_balon=c, balon_baslik_yerine=bool(b_))
                binen = main.balon_yerlesimi_denetle("reels", a_)
                bekle(binen == [], f"#74 sabah {taban} ₺ {hal} başlık={bool(b_)}: '{c}' binmiyor ({binen})")
# sakin gün pozlarıyla da (balon ve goril birlikte)
for poz in ("cay", "esneme", "gazete", "saat", "el"):
    for gun_ici in (True, False):
        v = kur("post", 84.05, gun_ici, "istif", poz)
        bekle(v.get("goril_poz") == poz, f"#74 {poz}: poz seçildi")
        c = max(YENI_AKSAM, key=len)
        bekle(main.balon_yerlesimi_denetle("post", dict(v, goril_balon=c)) == [], f"#74 {poz} gün içi={gun_ici}: balon binmiyor")
        bekle(main.goril_yerlesimi_denetle("post", dict(v, goril_balon=c), 13) is None, f"#74 {poz} gün içi={gun_ici}: goril temiz")

# 31 Aralık akşamı: balon kartın yerine (şablon kartı gizler, çerçeve kartsız düzende); balon düşerse kart geri gelir
v = kur("post", 84.05, True, "istif")
kart = insan.gecmis_karti(v, {}, "post", GUN, zorla="gecmis", ons=52.0)
a_ = dict(v, gunun_notu=kart, goril_balon="Yılın son özeti. İyi seneler!", balon_kart_yerine=True)
h = env.get_template("post.html").render(**a_)
bekle('id="not-karti"' not in h and "YIL ÖNCE" not in h and 'id="goril-balon"' in h, "#74 31 Ara: kart gizli, balon var")
bekle(h == env.get_template("post.html").render(**dict(a_, gunun_notu=None, balon_kart_yerine=False)),
      "#74 31 Ara: görsel kartsız akşamla birebir (yalnız balon)")
bekle(main.balon_yerlesimi_denetle("post", a_) == [] and main.goril_yerlesimi_denetle("post", a_, 13) is None,
      "#74 31 Ara: balon ve goril temiz")
h = env.get_template("post.html").render(**dict(a_, goril_balon=None))
bekle('id="not-karti"' in h and "YIL ÖNCE" in h, "#74 31 Ara: balon düşünce kart geri")
h = env.get_template("post.html").render(**dict(a_, **main.GORIL_YOK))
bekle('id="not-karti"' in h, "#74 31 Ara: gorilsiz yolda kart geri")
h = env.get_template("post.html").render(**dict(a_, balon_kart_yerine=False))
bekle('id="not-karti"' in h and 'id="goril-balon"' in h, "#74 bayraksız: bugünkü gibi kart ve balon")
eski = {k: d for k, d in dict(v, gunun_notu=kart).items() if k not in ("balon_kart_yerine", "tesekkur")}
bekle(env.get_template("post.html").render(**eski) == env.get_template("post.html").render(**{**eski, **main.INSAN_YOK, "goril_balon": eski.get("goril_balon"), "gunun_notu": kart}),
      "#74 bayrak hiç yoksa şablon bugünkü gibi")
# açıklama ve kayıt: balon kartın yerine çıktıysa kart satırı düşer; balon düştüyse kalır
b_ = dict(a_)
main.balon_kart_uzlastir(b_)
bekle(b_["gunun_notu"] is None and "yıl önce" not in main.aciklama_yaz(b_, "post"), "#74 31 Ara: açıklamada kart satırı yok")
b_ = dict(a_, goril_balon=None)
main.balon_kart_uzlastir(b_)
bekle(b_["gunun_notu"] == kart and "yıl önce" in main.aciklama_yaz(b_, "post"), "#74 31 Ara balon düştü: kart açıklamada")
b_ = dict(v, goril_balon="x", tesekkur=2000)
main.balon_kart_uzlastir(b_)
bekle(b_["tesekkur"] == 2000, "#74 teşekkür balonu çıktıysa kayıt eşiği kalır")
b_ = dict(v, goril_balon=None, tesekkur=2000)
main.balon_kart_uzlastir(b_)
bekle(b_["tesekkur"] is None, "#74 balon düştüyse teşekkür kaydedilmez (sonraki uygun akşam)")
for k in ("GORIL_ZORLA", "GORIL_POZ", "ORNEK_SENARYO"):
    os.environ.pop(k, None)
for k in ("ORNEK_SENARYO", "GORIL_ZORLA"):
    os.environ.pop(k, None)

if hatalar:
    print(f"{len(hatalar)} HATA / {sayac[0]} denetim")
    sys.exit(1)
print(f"TAMAM: test_balon_baslik ({sayac[0]} denetim)")
