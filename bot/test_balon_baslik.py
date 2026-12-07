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
for k in ("ORNEK_SENARYO", "GORIL_ZORLA"):
    os.environ.pop(k, None)

if hatalar:
    print(f"{len(hatalar)} HATA / {sayac[0]} denetim")
    sys.exit(1)
print(f"TAMAM: test_balon_baslik ({sayac[0]} denetim)")
