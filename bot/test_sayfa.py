# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Bilgi sayfası sınamaları (18 Ekim 2026 düzeni): son pazar analizi düğmesi, 404 sayfası, kaldırılan tablolar.
Ağa çıkmaz. Çalıştır: python bot/test_sayfa.py"""
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sayfa  # noqa: E402

bot = sayfa.bot
gecen = 0


def kontrol(ad, kosul, ek=""):
    global gecen
    if not kosul:
        print("HATA", ad, ek)
        sys.exit(1)
    gecen += 1
    print("TAMAM", ad)


B = sayfa.PAZAR_BASLIK
MEDYA = {"data": [
    {"caption": "Gram gümüş 90 ₺ ...", "media_type": "VIDEO", "permalink": "https://i/p/reels-pzt/",
     "timestamp": "2026-10-19T07:05:00+0000"},
    {"caption": f"{B} · 18 Ekim 2026\n...", "media_type": "VIDEO", "permalink": "https://i/reel/yorum-reels/",
     "timestamp": "2026-10-18T08:09:00+0000"},
    {"caption": f"{B} · 18 Ekim 2026\n...", "media_type": "CAROUSEL_ALBUM", "permalink": "https://i/p/yorum-kay/",
     "timestamp": "2026-10-18T08:07:00+0000"},
    {"caption": f"{B} · 11 Ekim 2026", "media_type": "CAROUSEL_ALBUM", "permalink": "https://i/p/eski/",
     "timestamp": "2026-10-11T08:07:00+0000"},
]}

os.environ.pop("IG_TOKEN", None)
kontrol("anahtar yoksa düğme yok", sayfa.son_pazar_analizi() is None)
os.environ["IG_TOKEN"] = "deneme"
bot._istek = lambda *a, **kw: MEDYA
kontrol("en yeni pazarın kaydırmalısı", sayfa.son_pazar_analizi() == {"url": "https://i/p/yorum-kay/", "tarih": "18 Ekim"},
        sayfa.son_pazar_analizi())
bot._istek = lambda *a, **kw: {"data": [MEDYA["data"][1]]}
kontrol("kaydırmalı yoksa Reels", sayfa.son_pazar_analizi()["url"] == "https://i/reel/yorum-reels/")
bot._istek = lambda *a, **kw: {"data": [MEDYA["data"][0]]}
bot._istek = lambda *a, **kw: {"data": [dict(MEDYA["data"][2], caption=sayfa.ESKI_PAZAR_BASLIK + " · 18 Ekim 2026")]}
kontrol("eski başlıklı yorum da bulunur", (sayfa.son_pazar_analizi() or {}).get("url") == "https://i/p/yorum-kay/")
bot._istek = lambda *a, **kw: {"data": [MEDYA["data"][0]]}
kontrol("yorum yoksa düğme yok", sayfa.son_pazar_analizi() is None)


def hata(*a, **kw):
    raise RuntimeError("Instagram API hatası (500)")


bot._istek = hata
kontrol("istek hatasında düğme yok, sayfa durmaz", sayfa.son_pazar_analizi() is None)

# Pazar yorumunun açıklaması bu başlıkla başlıyor mu (bot/yorum.py → aciklama)
kontrol("yorum açıklaması PAZAR_BASLIK ile başlar",
        f'f"{B} · ' in (Path(__file__).resolve().parent / "yorum.py").read_text(encoding="utf-8"))

# Sayfa üretimi: örnek kayıtlarla, düğmeli ve düğmesiz
# Düğme yazısında kırılmayan boşluk var (29 Ekim 2026 tanıtım kartı düzeltmesi: telefonda satır kaymasın)
DUGME_YAZI = "Son pazar analizi&nbsp;· 18\u00a0Ekim"
cikti = Path(tempfile.mkdtemp())
gecmis = sayfa.ornek_gecmis()
FIKIR_CANLI = sayfa.FIKIR_KUTUSU   # canlıdaki ayar; aşağıdaki sınamalar kutunun açık hâlini de denetler
sayfa.FIKIR_KUTUSU = True
sayfa.uret(cikti, gecmis, pazar={"url": "https://i/p/yorum-kay/", "tarih": "18 Ekim"}, kati=True)
ana = (cikti / "index.html").read_text(encoding="utf-8")
kontrol("düğme ana sayfada", DUGME_YAZI in ana and 'href="https://i/p/yorum-kay/"' in ana)
hesap = (cikti / "hesap" / "100-gram-gumus-kac-tl" / "index.html").read_text(encoding="utf-8")
kontrol("düğme alt sayfalarda da (tanıtım kartı)", DUGME_YAZI in hesap)
# Kitap ilk ekranda (Rıdvan, 12 Aralık 2026 19:28: "Kitap linki en üstte olmasa bile ilk girişte görülecek şekilde
# olmalı."): ana sayfada fiyatın altında, fiyat kutularından önce; öbür sayfalarda tanıtım kartının altında;
# rehber sayfasında yalnız tam kart. Baskı öncesi ("yakında") ve sonrası ("indir") aynı yerde.
KITAP = '<a class="kart-bag pdf-kucuk"'
rehber_s = (cikti / "rehber" / "index.html").read_text(encoding="utf-8")
kontrol("kitap kartı ana sayfada ilk ekranda (kahraman içinde, kutulardan önce)",
        ana.index('class="kahraman"') < ana.index(KITAP) < ana.index('class="kutular"'))
kontrol("kitap kartı ana sayfada iki yerde (ilk ekran + rehber bölümü), tanıtım kartının altında değil",
        ana.count(KITAP) == 2 and KITAP not in ana[ana.index('class="davet"'):ana.index('id="hesap-makinesi"')])
kontrol("kitap kartı alt sayfalarda tanıtım kartının altında",
        hesap.count(KITAP) == 1 and hesap.index('class="davet"') < hesap.index(KITAP))
kontrol("rehber sayfasında küçük kitap kartı yok (tam kart var)",
        KITAP not in rehber_s and rehber_s.count('class="pdf-kart"') == 1)
kontrol("geri sayım betiği sayfa başına en çok bir kez",
        all(s.count("Geri sayım: sayfa") <= 1 for s in (ana, hesap, rehber_s)))
kontrol("tablolar ve üstteki Hesap makinesi düğmesi yok",
        "Kaç gram eder?</caption>" not in ana and "Kaç lira eder?" not in ana and 'href="#hesap-makinesi"' not in ana)
kontrol("hesap makinesi ve Bütün hesaplar duruyor", 'id="hesap"' in ana and 'href="hesap/"' in ana)
bulunamadi = (cikti / "404.html").read_text(encoding="utf-8")
url = sayfa.site_adresi()
kontrol("404: noindex, yönlendirme, tam adresler",
        'name="robots" content="noindex"' in bulunamadi and f'content="5; url={url}"' in bulunamadi
        and f"url('{url}fonts/" in bulunamadi and f'href="{url}hesap/"' in bulunamadi and "Sayfa bulunamadı" in bulunamadi)
kontrol("robots.txt site haritasını gösterir",
        (cikti / "robots.txt").read_text(encoding="utf-8") == f"User-agent: *\nAllow: /\n\nSitemap: {url}sitemap.xml\n")
import bilgi  # noqa: E402
kontrol("paylaşımlardaki site adı bilgi sayfasının alan adıyla aynı", sayfa.ALAN_ADI == f"https://{bilgi.SITE}/")
kontrol("adres alan adı", url == "https://gunlukgumus.com/" and "github.io" not in ana
        and "github.io" not in (cikti / "sitemap.xml").read_text(encoding="utf-8"))
cikti2 = Path(tempfile.mkdtemp())
sayfa.uret(cikti2, gecmis, pazar=None, kati=True)
kontrol("pazar yoksa düğme yok", "Son pazar analizi" not in (cikti2 / "index.html").read_text(encoding="utf-8"))

# Gün içi güncelleme (Rıdvan, 20 Ekim 2026): bugünün değeri daha yeni gün içi noktadan, gecmis.json'a yazılmaz
from datetime import datetime as _dt  # noqa: E402
import re as _re  # noqa: E402
_s = _dt(2026, 10, 20, 12, 40, tzinfo=bot.TR_SAAT)
_g = {"2026-10-19": {"saat": "20:10", "gumus": 57.0, "altin": 4150.0, "dolar": 49.5, "kur_tarihi": "2026-10-19", "gram": 90.7},
      "2026-10-20": {"saat": "10:25", "gumus": 57.7, "altin": 4180.0, "dolar": 49.5, "kur_tarihi": "2026-10-19", "gram": 91.8}}
_n = {"gumus": 58.1, "altin": 4190.0, "dolar": 49.5, "kur_tarihi": "2026-10-19", "gram": 92.47}
_gi = {"gunler": {"2026-10-20": [{"saat": "10:25", **_n}, {"saat": "12:35", "kaynak": "kayit", **_n}]}}
_m = sayfa.gun_ici_ile(_g, _s, _gi)
kontrol("gün içi: bugünün değeri 12:35 noktası", _m["2026-10-20"]["saat"] == "12:35" and _m["2026-10-20"]["gram"] == 92.47
        and "kaynak" not in _m["2026-10-20"])
kontrol("gün içi: gecmis değişmedi", _g["2026-10-20"]["saat"] == "10:25" and _m["2026-10-19"] == _g["2026-10-19"])
kontrol("gün içi: akşam kaydı daha yeniyse dokunmaz",
        sayfa.gun_ici_ile({**_g, "2026-10-20": {**_g["2026-10-20"], "saat": "20:05"}}, _s.replace(hour=20, minute=30), _gi)["2026-10-20"]["saat"] == "20:05")
kontrol("gün içi: eksik nokta atlanır",
        sayfa.gun_ici_ile(_g, _s, {"gunler": {"2026-10-20": [{"saat": "12:35", "gram": 92.0}]}}) is _g)
kontrol("gün içi: hafta sonu dokunmaz", sayfa.gun_ici_ile(_g, _s.replace(day=24), _gi) is _g)
kontrol("gün içi: dosya yoksa günlük kayıtlar", sayfa.gun_ici_ile(_g, _s, {}) is _g)
_c3 = Path(tempfile.mkdtemp())
_v = sayfa.uret(_c3, _m, simdi=_s, pazar=None, kati=True)
_ana = (_c3 / "index.html").read_text(encoding="utf-8")
kontrol("gün içi: sayfada 12:35 fiyatı", "92,47" in _ana and "12:35" in _v["guncelleme"])
kontrol("güncelleme saatleri metni", sayfa._site_guncelleme({"guncelleme": "Hafta içi ~10:00 ve ~20:00"})
        == "Hafta içi ~10:00, ~12:35, ~16:35 ve ~20:00" and "~10:00, ~12:35, ~16:35 ve ~20:00" in _ana)
_y = (bot.KOK / ".github" / "workflows" / "kaydet.yml").read_text(encoding="utf-8")
_cron = _re.search(r"cron: '(\d+) ([\d,]+) ", _y)
_tr = {f"{int(h) + 3:02d}:{int(_cron.group(1)):02d}" for h in _cron.group(2).split(",")}
kontrol("site saatleri gün içi kayıt saatlerinde", set(sayfa.SITE_ARA_SAATLER) <= _tr and "14:35" not in sayfa.SITE_ARA_SAATLER
        and "sayfa.yml/dispatches" in _y)

kontrol("tanıtım kartı: gün içinde güncellenen fiyat",
        _v["tanitim"]["satir"][0] == "Gün içinde güncellenen fiyat" and "<span>Gün içinde güncellenen fiyat</span>" in _ana
        and "sık" not in " ".join(_v["tanitim"]["satir"]))
kontrol("Google açıklaması: gün içinde güncellenen fiyat",
        _re.search(r'<meta name="description" content="Gram gümüş fiyatı [^"]*\. Gün içinde güncellenen fiyat\. Gram', _ana) is not None)

# Öneri Kutusu (#61; Rıdvan, 16 Aralık 2026 14:53 "uygun depoya yaz. ve yayına al")
FIKIR = "💡 Bir fikrim var</a>"
fikir = (cikti / "fikir" / "index.html").read_text(encoding="utf-8")
kontrol("öneri sayfası: ortak uç, uygulama adı, tuzak alanı, 3 sn beklemesi",
        f'UC = "{sayfa.FIKIR_UCU}"' in fikir and "uygulama: 'gunluk-gumus'" in fikir and "platform: 'web'" in fikir
        and "web_sitesi: el('web').value" in fikir and "3200 - (simdi() - acildi)" in fikir)
kontrol("öneri bağlantısı ana sayfada düğme, her sayfanın altında",
        ana.count(FIKIR) == 2 and all(s.count(FIKIR) == 1 for s in (hesap, rehber_s, bulunamadi, fikir)))
kontrol("öneri sayfası: e-posta, ad ya da telefon alanı yok",
        not _re.search(r'type="(email|tel)"|autocomplete="(email|name|tel)"', fikir) and "IP adresinizi kaydetmiyoruz. Fikirler yapay zekâ yardımıyla ayıklanır." in fikir
        and "IP adresinizi kaydetmiyoruz" in ana)
kontrol("öneri sayfası site haritasında", f"<loc>{url}fikir/</loc>" in (cikti / "sitemap.xml").read_text(encoding="utf-8"))
_c4 = Path(tempfile.mkdtemp())
sayfa.FIKIR_KUTUSU = False
sayfa.uret(_c4, gecmis, pazar=None, kati=True)
sayfa.FIKIR_KUTUSU = True
_a4 = (_c4 / "index.html").read_text(encoding="utf-8")
# Öneri sayfasındaki hata siteyi durdurmaz (ikinci denetim, 16 Aralık 2026)
import jinja2 as _j2  # noqa: E402
_gt = _j2.Environment.get_template


def _bozuk_uret(kac, **k):
    """fikir.html'in kac'ıncı yazımından itibaren hata verir."""
    say = [0]

    def al(self, ad, *a, **kw):
        if ad == "fikir.html":
            say[0] += 1
            if say[0] >= kac:
                raise RuntimeError("deneme")
        return _gt(self, ad, *a, **kw)
    d = Path(tempfile.mkdtemp())
    _j2.Environment.get_template = al
    try:
        sayfa.uret(d, gecmis, pazar=None, kati=True, **k)
    finally:
        _j2.Environment.get_template = _gt
    return d, say[0]


_d, _ = _bozuk_uret(1)
kontrol("öneri sayfası üretilemezse site üretilir, bağlantı çıkmaz",
        "fikrim var" not in (_d / "index.html").read_text(encoding="utf-8") and not (_d / "fikir").exists()
        and "fikir/" not in (_d / "sitemap.xml").read_text(encoding="utf-8"))
_d, _n2 = _bozuk_uret(2, pazar_kayitlar={"2026-10-11": {}})
kontrol("öneri sayfasının ikinci yazımı hata verirse site ve ilk sayfa kalır",
        _n2 == 2 and (_d / "fikir" / "index.html").exists() and FIKIR in (_d / "index.html").read_text(encoding="utf-8"))
kontrol("FIKIR_KUTUSU kapalıyken sayfa, bağlantı ve yasal cümle yok",
        not (_c4 / "fikir").exists() and "fikrim var" not in _a4 and "gg_fikir" not in _a4
        and "fikir/" not in (_c4 / "sitemap.xml").read_text(encoding="utf-8"))
_uc = sayfa.FIKIR_UCU.split("//")[1]
_sayfalar = [f.read_text(encoding="utf-8") for f in _c4.rglob("*.html")]
kontrol("FIKIR_KUTUSU kapalıyken hiçbir sayfa uca istek atmaz, bağlantı vermez",
        len(_sayfalar) > 20 and not any(_uc in s or 'fikir/"' in s or "gg_cihaz" in s for s in _sayfalar))
# Site, yorum okuma ve öneri postu birlikte açılıp kapanır: biri açık kalırsa kapalı kutuya yazı gider ya da
# takipçi olmayan sayfaya yönlenir (23 Aralık 2026)
import fikir_postu  # noqa: E402
import yorum_topla  # noqa: E402
kontrol("öneri kutusu, yorum okuma ve öneri postu aynı durumda",
        FIKIR_CANLI == yorum_topla.YORUM_TOPLA == fikir_postu.FIKIR_POSTU)

# Gizlilik sayfası (#78): sayfa, her sayfada bağlantısı, üst menüde İletişim; hata ve kapalı hâl siteyi durdurmaz
giz = (cikti / "gizlilik" / "index.html").read_text(encoding="utf-8")
GIZ = 'gizlilik/">Gizlilik</a>'
kontrol("gizlilik sayfasında künye, haklar, başvuru ve tarih var",
        sayfa.KUNYE["ad"] in giz and giz.count("mailto:" + sayfa.KUNYE["eposta"]) >= 3 and "11. maddesine göre" in giz
        and "En geç 30 gün içinde" in giz and f"Son güncelleme: {sayfa.GIZLILIK_TARIHI}" in giz)
kontrol("gizlilik kısa açılır: ayrıntı kapalı dört başlıkta, özet ve veri sorumlusu dışarıda",
        giz.count("<details id=\"g-") == 4 and "<details open" not in giz
        and "yurt dışındaki sunucularda durur" in giz.split("<details")[0]
        and "Veri sorumlusu: " + sayfa.KUNYE["ad"] in giz.split("</details>")[-1])
_gt_gun = _dt.fromisoformat(sayfa.GIZLILIK_ISO)
kontrol("gizlilik tarihi iki biçimde aynı gün",
        sayfa.GIZLILIK_TARIHI == f"{_gt_gun.day} {bot.AYLAR[_gt_gun.month - 1]} {_gt_gun.year}")
kontrol("gizlilik bağlantısı her sayfanın altında iki kez (Sayfalar, İletişim)",
        all(s.count(GIZ) == 2 for s in (ana, hesap, rehber_s, bulunamadi, giz)))
kontrol("üst menüde İletişim sekmesi, altında künye",
        all('<li><a href="#iletisim">İletişim</a></li>' in s and 'id="iletisim"' in s for s in (ana, hesap, rehber_s, giz)))
kontrol("gizlilikte hizmet sağlayıcılar yazılı, model adı hiçbir sayfada yok",
        all(a in giz for a in ("GitHub", "Google", "Meta"))
        and not any("Claude" in s or "Anthropic" in s for s in (ana, hesap, rehber_s, bulunamadi, giz)))
kontrol("öneri kutusu canlıda açılırsa gizlilik metni onu da anlatır",
        not FIKIR_CANLI or "öneri kutusu" in giz.lower())
kontrol("gizlilik sayfası site haritasında",
        f"<loc>{url}gizlilik/</loc><lastmod>{sayfa.GIZLILIK_ISO}</lastmod>" in (cikti / "sitemap.xml").read_text(encoding="utf-8"))


def _gizlilik_uret(acik=True, bozuk=False, fikir_da=False):
    d, eski = Path(tempfile.mkdtemp()), sayfa.GIZLILIK
    _gt, say = _j2.Environment.get_template, [0]

    def getir(self, ad, *a, **k):
        say[0] += ad == "fikir.html"
        if (bozuk and ad == "gizlilik.html") or (fikir_da and ad == "fikir.html" and say[0] > 1):
            raise RuntimeError("deneme")
        return _gt(self, ad, *a, **k)
    sayfa.GIZLILIK, _j2.Environment.get_template = acik, getir
    try:
        sayfa.uret(d, gecmis, pazar=None, kati=True)
    finally:
        sayfa.GIZLILIK, _j2.Environment.get_template = eski, _gt
    return d


for _ad, _ayar in (("kapalıyken", {"acik": False}), ("üretilemezse", {"bozuk": True})):
    _gd = _gizlilik_uret(**_ayar)
    kontrol(f"gizlilik {_ad} site üretilir, sayfa ve bağlantı yok, eski iletişim cümlesi durur",
            not (_gd / "gizlilik").exists() and "gizlilik/" not in (_gd / "sitemap.xml").read_text(encoding="utf-8")
            and all("gizlilik/" not in f.read_text(encoding="utf-8") and "yalnızca size yanıt vermek" in f.read_text(encoding="utf-8")
                    for f in _gd.rglob("*.html") if f.name != sayfa.GOOGLE_DOGRULAMA))

_gd = _gizlilik_uret(bozuk=True, fikir_da=True)
kontrol("gizlilik ve öneri sayfasının ikinci yazımı birlikte hata verirse site yine üretilir",
        (_gd / "index.html").exists() and 'gizlilik/"' not in (_gd / "index.html").read_text(encoding="utf-8"))

print(f"\ntest_sayfa: {gecen} sınama geçti")
