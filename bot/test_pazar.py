# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Pazar Reels'i ve cumartesi hatırlatması sınamaları (ağ yok). Çalıştır: python bot/test_pazar.py

- Pazar Reels'inin paylaşımı patlarsa (geçici engel dahil) hata dışarı sızmaz: yayinla() baştan denerse
  kaydırmalı gönderi ikinci kez gitmesin.
- Cumartesi hatırlatması KURAL: her cumartesi (ve yalnızca cumartesi) görselde ve açıklamada çıkar; kayıt okunamasa
  da düşmez; pazar yorumu ve haftalık özet takvimde durmalı.
"""
import re
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import main  # noqa: E402
import yorum as yorum_  # noqa: E402

gecen = 0


def kontrol(kosul, ad):
    global gecen
    assert kosul, ad
    gecen += 1


# 1) Reels paylaşımı hata verirse (engel, ağ, kapak) yorum_reelsi sessizce uyarır, hikâye denenmez
cagrilar = []
eski = (main._url_hazir_mi, main._istek, main.hikaye_paylas)
try:
    main._url_hazir_mi = lambda *a, **k: None
    for hata in (main.ErisimEngeli("API access blocked"), RuntimeError("konteyner işlenemedi")):
        def patla(*a, _h=hata, **k):
            raise _h
        main._istek = patla
        main.hikaye_paylas = lambda *a, **k: cagrilar.append("hikaye")
        main.yorum_reelsi("1", {"dosya": "r.mp4", "kapak": "k.jpg", "kapak_ms": 11500, "aciklama": "x"}, "https://ornek/")
    kontrol(cagrilar == [], "Reels gitmediyse hikâye de gitmez, hata sızmaz")

    # Başarılı akış: konteyner → publish → hikâye
    istekler = []
    def sahte(yontem, yol, **p):
        istekler.append((yontem, yol, p.get("media_type")))
        return {"id": "42", "status_code": "FINISHED"}
    main._istek = sahte
    main._hazir_olmasini_bekle = lambda *a, **k: None
    main.yorum_reelsi("1", {"dosya": "r.mp4", "kapak": "k.jpg", "kapak_ms": 11500, "aciklama": "x"}, "https://ornek/")
    kontrol(("POST", "1/media", "REELS") in istekler and ("POST", "1/media_publish", None) in istekler,
            "Reels konteyneri ve yayın")
    # Pazar hikâyesi 25 Ekim 2026'dan beri kapalı (main.PAZAR_HIKAYE): Reels gider, hikâye gitmez
    kontrol(cagrilar == ([] if not main.PAZAR_HIKAYE else ["hikaye"]), "pazar hikâyesi yalnız PAZAR_HIKAYE açıksa")
    kontrol(main.PAZAR_HIKAYE is False, "pazar hikâyesi kapalı (Rıdvan, 25 Ekim 2026)")
finally:
    main._url_hazir_mi, main._istek, main.hikaye_paylas = eski

# 2) Cumartesi hatırlatması — KURAL (Rıdvan, 15 Ekim 2026 23:22): "her cumartesi bu yazı çıkmalı"
gun = date(2026, 10, 17)
for i in range(2 * 366):                      # iki yıl boyunca her gün: cumartesi evet, diğer günler hayır
    g = gun + timedelta(days=i)
    kontrol(main.pazar_yorumu_yarin(g) is (g.weekday() == 5), f"{g}: hatırlatma yalnızca ve her cumartesi")

# Kayıt dosyası okunamasa da (ör. önbellek boş) cumartesi hatırlatması düşmez: takvime/kayda bakılmaz
eski_oku = main.gecmis_oku
try:
    def patla():
        raise RuntimeError("kayıt yok")
    main.gecmis_oku = patla
    kontrol(main.pazar_yorumu_yarin(date(2026, 10, 24)) is True, "kayıt okunamasa da cumartesi hatırlatma var")
finally:
    main.gecmis_oku = eski_oku

# Söz boş kalmasın: haftalık özet cumartesi, pazar yorumu pazar zamanlı (biri takvimden çıkarsa kural konuşulur)
akis = (Path(__file__).parent.parent / ".github" / "workflows" / "paylas.yml").read_text(encoding="utf-8")
kontrol("cron: '10 6 * * 6'" in akis, "haftalık özet her cumartesi zamanlı (09:10 başlar, 09:55'e kadar bekler)")
kontrol("cron: '10 7 * * 0'" in akis, "pazar yorumu her pazar zamanlı (hatırlatmanın sözü; 10:10 başlar, 10:55'e kadar bekler)")

# Haftalık özet her zaman hafta şablonuyla çizilir (özel gün şablonunda şerit yok): gerçek veride özel gün yok
f = main.ornek_haftalik()
f.pop("gecmis_gram", None)                    # haftalik_fiyatlari_al() bu anahtarı hiç vermez
v = main.haftalik_veri_hazirla(f, "@gunlukgumus")
kontrol(not v.get("ozel"), "haftalık özet özel gün şablonuna geçmez")

kontrol("Yarın ~11:00" not in main.aciklama_yaz(v, "hafta"), "hatırlatma yoksa açıklamada da yok")
v["pazar_hatirlatma"] = main.PAZAR_HATIRLATMA
metin = main.aciklama_yaz(v, "hafta")
kontrol("Yarın ~11:00 · Pazar derin analizi: kısa ve orta vade. Kaçırmayın." in metin, "açıklamada hatırlatma")
kontrol(len(metin) <= 2200, "açıklama 2200 sınırında")
# #48 (Rıdvan, 19 Kasım 2026 20:30): cumartesi yalnız açıklamada site satırı; görsel değişmez
kontrol(main.PAZAR_SITE_SATIRI in metin and main.PAZAR_SITE_SATIRI in main.aciklama_yaz({**v, "pazar_hatirlatma": None}, "hafta"),
        "haftalık açıklamada pazar site satırı")
kontrol("ayrıntılısı" not in (main.PAZAR_SITE_SATIRI + yorum_.SITE_GORSEL + yorum_.SITE_OKUMA).lower()
        and "kısa süre" not in (main.PAZAR_SITE_SATIRI + yorum_.SITE_GORSEL + yorum_.SITE_OKUMA).lower(), "#48 yasak ifadeler yok")
kontrol(yorum_.SITE_OKUMA in yorum_.kapanis_okuma(), "kapanış okumasında site cümlesi")

# Görselde (Reels ve hikâyesi aynı şablondan) şerit; site satırı görselde yok (#48)
from jinja2 import Environment, FileSystemLoader  # noqa: E402
html = Environment(loader=FileSystemLoader(str(main.SABLONLAR)), autoescape=True).get_template("hafta.html").render(**v)
kontrol('id="hatirlatma"' in html and "Pazar derin analizi" in html and "Yarın ~11:00" in html, "görselde hatırlatma")
kontrol("gunlukgumus.com/pazar" not in html and "Daha ayrıntılı" not in html, "cumartesi görseline site satırı eklenmedi")

# 3) Pazar yorumu yasal metinleri (25 Ekim 2026 yasal denetimi)
import copy  # noqa: E402
import yorum  # noqa: E402

# SPK III-37.1 EK/3 uyarı notu harfi harfine (RG 11.07.2013/28704); yapay zekâ cümlesi ayrı ve sonra gelir
EK3 = ("Burada yer alan yatırım bilgi, yorum ve tavsiyeleri yatırım danışmanlığı kapsamında değildir. Yatırım "
       "danışmanlığı hizmeti, yetkili kuruluşlar tarafından kişilerin risk ve getiri tercihleri dikkate alınarak "
       "kişiye özel sunulmaktadır. Burada yer alan yorum ve tavsiyeler ise genel niteliktedir. Bu tavsiyeler mali "
       "durumunuz ile risk ve getiri tercihlerinize uygun olmayabilir. Bu nedenle, sadece burada yer alan bilgilere "
       "dayanılarak yatırım kararı verilmesi beklentilerinize uygun sonuçlar doğurmayabilir.")
kontrol(yorum.UYARI_EK3 == EK3, "EK/3 uyarı notu harfi harfine")
kontrol(yorum.UYARI == EK3 and "yapay zekâ" in yorum.YZ_NOTU, "yapay zekâ cümlesi EK/3'ten ayrı")

# Yön değişikliği (md. 78/2-c): yön değiştiyse gerekçe zorunlu; değişmediyse gerekçe görünmez
onceki = {"tarih": date(2026, 10, 18), **yorum.ORNEK_ONCEKI}          # kısa: düşüş → bu hafta yükseliş; orta aynı
yz = copy.deepcopy(yorum.ORNEK_YORUM)
kontrol(yorum.denetle(yz, yorum.ORNEK_GELISMELER, onceki=onceki) == [], "örnek yorum denetimden geçer (önceki yorumla)")
kontrol(yorum.yon_degisti(yz, onceki, "kisa") and not yorum.yon_degisti(yz, onceki, "orta"), "yön değişimi doğru")
bos = copy.deepcopy(yz)
bos["kisa"]["degisim"] = ""
kontrol(any(h.startswith("kisa.degisim: boş") for h in yorum.denetle(bos, yorum.ORNEK_GELISMELER, onceki=onceki)),
        "yön değişti ama gerekçe yok → hata")
rakam = copy.deepcopy(yz)
rakam["kisa"]["degisim"] = "Ons yüzde 3 yükseldi."
kontrol(any("kisa.degisim" in h for h in yorum.denetle(rakam, yorum.ORNEK_GELISMELER, onceki=onceki)),
        "gerekçede rakam/yüzde yasağı geçerli")
fazla = copy.deepcopy(yz)
fazla["orta"]["degisim"] = "Model yön değişmediği hâlde yazdı."
kontrol(yorum.denetle(fazla, yorum.ORNEK_GELISMELER, onceki=onceki) == [], "yön aynıysa gerekçe hata sayılmaz")
kontrol(yorum.degisim_temizle(fazla, onceki)["orta"]["degisim"] == "", "yön aynıysa gerekçe boşaltılır")
kontrol(yorum.denetle(yz, yorum.ORNEK_GELISMELER) == [], "önceki yorum yoksa (ilk hafta) gerekçe aranmaz")
kontrol("onceki_yorum" in yorum.model_girdisi(*yorum.ornek_veri(date(2026, 10, 25)), {}, date(2026, 10, 25), "x",
                                                onceki=onceki) and
        "onceki_yorum" not in yorum.model_girdisi(*yorum.ornek_veri(date(2026, 10, 25)), {}, date(2026, 10, 25), "x"),
        "modele önceki yorum yalnızca varsa gider")

# Önceki yorum Instagram açıklamasından okunur: bugünkü sayılmaz, en yenisi alınır
def sahte_medya(yontem, yol, **p):
    satir = "Kısa vade (1–4 hafta): {} ağır basıyor ({} eğilim) · x\nOrta vade (1–6 ay): {} ağır basıyor ({} eğilim) · y"
    return {"data": [
        {"caption": "Haftalık gümüş görünümü | Üst düzey yapay zekâ yorumu · 25 Ekim 2026\n\n"
                    + satir.format("▲ Yükseliş", "belirgin", "▲ Yükseliş", "orta"), "timestamp": "2026-10-25T08:10:00+0000"},
        {"caption": "Gram gümüş fiyatı bugün: 86,33 ₺", "timestamp": "2026-10-23T17:20:00+0000"},
        {"caption": "Haftalık gümüş görünümü | Üst düzey yapay zekâ yorumu · 18 Ekim 2026\n\n"
                    + satir.format("▼ Düşüş", "hafif", "▲ Yükseliş", "orta"), "timestamp": "2026-10-18T08:12:00+0000"},
        {"caption": "Haftalık gümüş görünümü | Yapay zekâ yorumu · 11 Ekim 2026\n\n"
                    + satir.format("▲ Yükseliş", "orta", "▼ Düşüş", "orta"), "timestamp": "2026-10-11T08:12:00+0000"},
    ]}
import os  # noqa: E402
eski_istek, eski_token = main._istek, os.environ.get("IG_TOKEN")
try:
    main._istek, os.environ["IG_TOKEN"] = sahte_medya, "x"
    o = main.onceki_yorum(date(2026, 10, 25))
    kontrol(o == {"tarih": date(2026, 10, 18), "kisa": {"yon": "düşüş", "guc": "zayıf"},
                  "orta": {"yon": "yükseliş", "guc": "orta"}}, f"önceki yorum 18 Ekim'den okunur: {o}")
    # Yeni güç etiketi (28 Ekim 2026: "zayıf / orta güçte / güçlü işaret") de okunur; açıklama yon_metni ile yazılır
    yeni = (f"Kısa vade (1–4 hafta): {yorum.yon_metni({'yon': 'düşüş', 'guc': 'belirgin'})} · x\n"
            f"Orta vade (1–6 ay): {yorum.yon_metni({'yon': 'yükseliş', 'guc': 'zayıf'})} · y")
    main._istek = lambda *a, **k: {"data": [{"caption": "Haftalık gümüş görünümü | Üst düzey yapay zekâ yorumu · "
                                                         "1 Kasım 2026\n\n" + yeni, "timestamp": "2026-11-01T08:10:00+0000"}]}
    o = main.onceki_yorum(date(2026, 11, 8))
    kontrol(o and o["kisa"] == {"yon": "düşüş", "guc": "belirgin"} and o["orta"] == {"yon": "yükseliş", "guc": "zayıf"},
            f"yeni etiketli açıklama da okunur: {o}")
    def patla(*a, **k):
        raise RuntimeError("ağ yok")
    main._istek = patla
    kontrol(main.onceki_yorum(date(2026, 10, 25)) is None, "okunamazsa None (yorum yine yazılır)")
finally:
    main._istek = eski_istek
    if eski_token is None:
        os.environ.pop("IG_TOKEN", None)
    else:
        os.environ["IG_TOKEN"] = eski_token

# Açıklama ve sesli okuma: değişiklik, önceki yorumun tarihi ve gerekçe; 2200 sınırı
vadeler = [{**v, "etiket": v["etiket"], "not": "", "yorum": yz[v["anahtar"]],
            "onceki": ({**onceki["kisa"], "tarih_metni": "18 Ekim"} if v["anahtar"] == "kisa" else None),
            "hucreler": [{"ad": "Gram gümüş", "deg": None}]} for v in yorum.VADELER]
v = {"tarih": "25 Ekim 2026", "gram": "86,33", "gram_deg": {"isaret": "▲", "metin": "%1,2", "yon": "artis"},
     "veri_ani": "25 Ekim Pazar kapanışı", "vadeler": vadeler}
uzun = {**yorum.ORNEK_GELISMELER, "kaynaklar": [{"alan": f"kaynak{i}.com.tr"} for i in range(12)]}
metin = yorum.aciklama(v, yz, "Gram fiyatı … hesaplanmıştır.\nMetal fiyatları: MetalCharts (metalcharts.org)", uzun)
kontrol("Değişiklik · kısa vade: 18 Ekim yorumunda düşüş ağır basıyordu, bu hafta yükseliş. Nedeni: Ons cuma" in metin,
        "açıklamada değişiklik satırı")
kontrol("Değişiklik · orta vade" not in metin, "yön aynıysa açıklamada satır yok")
kontrol("Uyarı: " + EK3 + "\n\n" + yorum.YZ_NOTU + "\n\n" in metin, "açıklamada EK/3 harfi harfine, YZ notu ayrı paragraf")
kontrol(len(metin) <= 2200, f"açıklama 2200 sınırında ({len(metin)})")
okuma = [m for sahne in yorum.seslendirme_parcalari(v) for _, m in sahne]
kontrol(any(m.startswith("Yön değişti. 18 Ekim yorumunda düşüş ağır basıyordu. Nedeni:") for m in okuma),
        "sesli okumada değişiklik")

# Görselde (kaydırmalı ve Reels) yalnız yön değişen vadede not
env = Environment(loader=FileSystemLoader(str(main.SABLONLAR)), autoescape=True)
ortak = {**v, "gun": "Pazar", "hesap": "@gunlukgumus", "veri_tarihi": "25.10.2026", "toplam": 3}
kontrol("Yön değişti." in env.get_template("yorum.html").render(**ortak, sayfa=1)
        and "Yön değişti." not in env.get_template("yorum.html").render(**ortak, sayfa=2), "kaydırmalıda not")
kontrol(env.get_template("yorum-reels.html").render(**ortak, sahne_sureleri=[8, 8, 8]).count("Yön değişti.") == 1,
        "Reels'te not")

# 4) Instagram açıklama sınırı (25 Ekim 2026: Reels açıklaması 2213 karakterle reddedildi)
uzun = "Başlık\n\n" + "x" * 2000 + "\n\nHaber kaynakları (web araması): " + ", ".join(f"kaynak{i}.com.tr" for i in range(12)) + "\n\n#gümüş"
k = main.aciklama_sigdir(uzun)
kontrol(main.ig_uzunluk(k) <= main.IG_HEDEF and "kaynak daha" in k and k.endswith("#gümüş"), "haber kaynakları kısaltılarak sığar")
kontrol(main.aciklama_sigdir("kısa") == "kısa", "kısa açıklamaya dokunulmaz")
kontrol(main.ig_uzunluk("🎙") == 2, "emoji Instagram'da 2 sayılır")
s2 = main._yorum_sesli_metin(uzun.replace("Başlık", "Uyarı: başlık"))
kontrol("🎙" in s2 and main.ig_uzunluk(s2) <= main.IG_SINIR, "seslendirme notu sığdırılarak eklenir")

# 5) "Haftanın gelişmeleri" sayfası (Rıdvan, 30 Ekim 2026): 3–4 kaynaklı madde, yorum yok; sorunluysa sayfa düşer
G = yorum.ORNEK_GELISMELER
hatalar, hb = yorum.haberler_ayikla(yorum.ORNEK_HABERLER, G)
kontrol(hatalar == [] and len(hb) == 4 and hb[1]["baslik"] == "DOLAR VE FAİZ", "örnek maddeler denetimden geçer")
kontrol(yorum.haberler_ayikla(yorum.ORNEK_HABERLER, None) == ([], []), "haber özeti yoksa sayfa yok, hata da yok")
bozuk = copy.deepcopy(yorum.ORNEK_HABERLER)
bozuk[0]["kaynak"] = "uydurma.com"
bozuk[1]["metin"] = "Ons yüzde 3 yükseldi."
bozuk[2]["metin"] = "Gümüş almak için fırsat doğdu."
bozuk[3]["metin"] = "Savaş haberleri gümüşü etkiledi."
h, g = yorum.haberler_ayikla(bozuk, G)
kontrol(len(h) == 4 and g == [] and "kaynak özette yok" in h[0] and "rakam" in h[1] and "fırsat" in h[2]
        and "savaş" in h[3], "kaynak, rakam, yönlendirme ve özette olmayan olay reddedilir")
kontrol(any("madde" in x for x in yorum.haberler_ayikla(yorum.ORNEK_HABERLER[:2], G)[0]), "2 madde yetmez")
www = [{**x, "kaynak": "www." + x["kaynak"]} for x in yorum.ORNEK_HABERLER]
kontrol(yorum.haberler_ayikla(www, G)[0] == [], "kaynak alan adı www ile de kabul")
kontrol("haberler" in yorum.sema()["required"] and yorum.sema()["properties"]["haberler"]["type"] == "array",
        "Claude'a giden şemada haberler")

# yz_yorum: vadeler uyar, maddeler 3 denemede uymazsa yorum yine yayımlanır, sayfa düşer (pazar paylaşımı durmaz)
import os  # noqa: E402
eski_cagir, eski_anahtar = yorum._cagir, os.environ.get("ANTHROPIC_API_KEY")
os.environ["ANTHROPIC_API_KEY"] = "sahte"
try:
    import json as _json
    yanit = {**copy.deepcopy(yorum.ORNEK_YORUM), "haberler": bozuk}
    yorum._cagir = lambda *a, **k: (_json.dumps(yanit, ensure_ascii=False), {"usage": {}})
    sonuc = yorum.yz_yorum({}, G)
    kontrol(sonuc["haberler"] == [] and sonuc["kisa"]["ozet"] == yorum.ORNEK_YORUM["kisa"]["ozet"],
            "maddeler uymazsa yorum yine çıkar, haber sayfası yok")
    cagri = []
    yorum._cagir = lambda *a, **k: (cagri.append(1), (_json.dumps(yanit, ensure_ascii=False), {"usage": {}}))[1]
    besinci = {"konu": "Türkiye", "metin": "Dolar/TL hafta boyunca kademeli yükselişini sürdürdü.", "kaynak": "ornek-ajans.com"}
    yanit = {**copy.deepcopy(yorum.ORNEK_YORUM), "haberler": yorum.ORNEK_HABERLER + [besinci]}
    sonuc = yorum.yz_yorum({}, G)
    kontrol(len(sonuc["haberler"]) == 4 and len(cagri) == 1, "5 madde gelirse ilk 4'ü kalır, yeniden istek yok")
    cagri.clear()
    yanit = {**copy.deepcopy(yorum.ORNEK_YORUM), "haberler": yorum.ORNEK_HABERLER[:3] + bozuk[:1]}
    sonuc = yorum.yz_yorum({}, G)
    kontrol(len(sonuc["haberler"]) == 3 and len(cagri) == 1, "kuralsız madde atılır, 3 madde yeter, yeniden istek yok")
    cagri.clear()
    yanit = {**copy.deepcopy(yorum.ORNEK_YORUM), "haberler": bozuk}
    yorum.yz_yorum({}, G)
    kontrol(len(cagri) == 3, "geçerli madde 3'ten azsa yeniden istenir (en çok 3 istek)")
    yanit = {**copy.deepcopy(yorum.ORNEK_YORUM), "haberler": yorum.ORNEK_HABERLER}
    kontrol(len(yorum.yz_yorum({}, G)["haberler"]) == 4, "uyan maddeler ilk denemede alınır")
finally:
    yorum._cagir = eski_cagir
    if eski_anahtar is None:
        os.environ.pop("ANTHROPIC_API_KEY", None)
    else:
        os.environ["ANTHROPIC_API_KEY"] = eski_anahtar

# Model (25 Aralık 2026): asıl model Opus 5.6; hata ya da yarım yanıtta aynı istek bir kez 5.5 ile (pazar durmaz)
import contextlib as _cl  # noqa: E402
import io as _io  # noqa: E402
eski_api, eski_model = yorum._api, yorum.MODEL
_IYI = {"stop_reason": "end_turn", "usage": {}, "content": [{"type": "text", "text": _json.dumps(
    {**copy.deepcopy(yorum.ORNEK_YORUM), "haberler": yorum.ORNEK_HABERLER}, ensure_ascii=False)}]}
_KAYNAKLI = {"stop_reason": "end_turn", "usage": {}, "content": [{"type": "text", "text": "Ons gümüş geriledi (24.12).",
             "citations": [{"url": "https://www.aa.com.tr/x", "title": "x"}]}]}
_KAYNAKSIZ = {"stop_reason": "end_turn", "usage": {}, "content": [{"type": "text", "text": "bulunamadı"}]}


def _sahte_api(yanitlar, istekler):
    def cagir(anahtar, govde, zaman_asimi=None):
        istekler.append(govde["model"])
        y = yanitlar[min(len(istekler), len(yanitlar)) - 1]
        if isinstance(y, Exception):
            raise y
        return {**y, "model": govde["model"]}
    return cagir


def _dene(is_, *yanitlar):
    """is_ sahte API ile: (sonuç ya da hata, istenen modeller, günlük)."""
    istekler, gunluk = [], _io.StringIO()
    yorum._api = _sahte_api(yanitlar, istekler)
    with _cl.redirect_stdout(gunluk):
        try:
            s = is_()
        except RuntimeError as e:
            s = e
    return s, istekler, gunluk.getvalue()


try:
    A, B = "claude-opus-5-6", "claude-opus-5-5"
    kontrol((yorum.MODEL, yorum.YEDEK_MODEL, yorum.CABA) == (A, B, "xhigh") or os.environ.get("YZ_MODEL"),
            "asıl model Opus 5.6, yedek 5.5, çaba ekstra yüksek")
    yorum.MODEL = A
    _yaz = lambda: yorum._cagir("sahte", [{"role": "user", "content": "x"}])  # noqa: E731
    _tara = lambda: yorum.haftanin_gelismeleri(date(2026, 12, 27), "sahte")   # noqa: E731
    s, m, g = _dene(_yaz, _IYI)
    kontrol(m == [A] and s[1]["model"] == A and "::warning::" not in g, "yorum 5.6 ile, tek istek")
    s, m, g = _dene(_yaz, RuntimeError("HTTP 400"), _IYI)
    kontrol(m == [A, B] and s[1]["model"] == B and "::warning::" in g, "5.6 hata verirse 5.5, uyarıyla")
    for neden in ("refusal", "max_tokens", "schema_enforcement_failed"):
        s, m, g = _dene(_yaz, {**_IYI, "stop_reason": neden}, _IYI)
        kontrol(m == [A, B] and s[1]["model"] == B, f"yarım yanıtta ({neden}) 5.5")
    s, m, g = _dene(_yaz, RuntimeError("bir"), RuntimeError("iki"))
    kontrol(m == [A, B] and str(s) == "iki", "ikisi de olmazsa hata, sonsuz deneme yok")
    s, m, g = _dene(_tara, _KAYNAKLI)
    kontrol(m == [A] and s["model"] == A and len(s["kaynaklar"]) == 1, "haber taraması 5.6 ile, tek istek")
    s, m, g = _dene(_tara, RuntimeError("HTTP 400"), _KAYNAKLI)
    kontrol(m == [A, B] and s["model"] == B, "tarama hatasında 5.5")
    s, m, g = _dene(_tara, _KAYNAKSIZ)
    kontrol(m == [A] and s is None, "kaynaksız özette burada yeniden tarama yok (kredi)")
    s, m, g = _dene(_tara, RuntimeError("bir"))
    kontrol(m == [A, B] and s is None, "tarama ikisinde de olmazsa None (yorum haberlesiz yazılır)")
    s, m, g = _dene(_yaz, AssertionError("boş akış"), _IYI)
    kontrol(m == [A, B] and s[1]["model"] == B, "SDK'nın kendi hatasında da 5.5")
    _iki = {**_IYI, "content": [{"type": "text", "text": '{"kisa": {'}] + _IYI["content"]}
    s, m, g = _dene(_yaz, _iki)
    kontrol(m == [A] and _json.loads(s[0])["kisa"], "iki metin bloğunda JSON sonuncudan okunur")
    kontrol(yorum._json_metni({"content": []}) == "", "metin bloğu yoksa boş")
    os.environ["ANTHROPIC_API_KEY"] = "sahte"
    _bozuk = {**_IYI, "content": [{"type": "text", "text": "{}x"}]}
    s, m, g = _dene(lambda: yorum.yz_yorum({}, yorum.ORNEK_GELISMELER), _bozuk, _bozuk, _IYI)
    kontrol(m == [A, A, B] and s["kisa"], "kurallara iki kez uymazsa üçüncü deneme 5.5 ile")
    s, m, g = _dene(lambda: yorum.yz_yorum({}, yorum.ORNEK_GELISMELER), _bozuk, _bozuk, RuntimeError("529"), _IYI)
    kontrol(m == [A, A, B, A] and s["kisa"], "üçüncü denemede 5.5 hata verirse 5.6 yazar")
    s, m, g = _dene(lambda: yorum.yz_yorum({}, yorum.ORNEK_GELISMELER), _bozuk)
    kontrol(m == [A, A, B] and isinstance(s, RuntimeError), "üç denemede de olmazsa hata, dördüncü istek yok")
    yorum.MODEL = B
    s, m, g = _dene(_yaz, RuntimeError("bir"))
    kontrol(m == [B] and isinstance(s, RuntimeError), "asıl model zaten 5.5 ise ikinci istek yok")
finally:
    yorum._api, yorum.MODEL = eski_api, eski_model
    if eski_anahtar is None:
        os.environ.pop("ANTHROPIC_API_KEY", None)
    else:
        os.environ["ANTHROPIC_API_KEY"] = eski_anahtar

# Şablon: 4. sayfa yalnız haber varsa; Reels açıklaması kaydırmalının sayfa sayısını söyler
s4 = env.get_template("yorum.html").render(**{**ortak, "sayfa": 3, "toplam": 4, "haberler": hb, "hafta_araligi": "26–30 Ekim"})
kontrol("<h2>Haftanın gelişmeleri</h2>" in s4 and "kaynak: ornek-ajans.com" in s4 and "04 / 04" in s4, "4. sayfa çizilir")
kontrol("<h2>Haftanın gelişmeleri</h2>" not in env.get_template("yorum.html").render(**{**ortak, "sayfa": 2, "haberler": []}),
        "haber yoksa 3. sayfa orta vade")
kontrol(main.hafta_araligi(date(2026, 11, 1)) == "26–30 Ekim" and main.hafta_araligi(date(2026, 10, 4)) == "28 Eylül – 2 Ekim",
        "hafta aralığı")

# 5b) Pazar Reels'i 4 sayfa (Rıdvan, 9 Kasım 2026: "Sesli olan bölümde 4 sayfa olsun"): haber sayfası Reels'e girer ve
#     tamamı okunur (başlık, her maddenin konusu ve cümlesi, kaynak notu); kaynak alan adları okunmaz, ekranda yazılı.
vh = {**v, "haberler": hb, "hafta_araligi": "26–30 Ekim"}
# 5b–5d bugünkü (A) okunuşu sınar: geçiş cümleleri (#70) burada kapalı; dönüşüm 5e'de
_gecis_eski, yorum.GECIS_CUMLELERI = yorum.GECIS_CUMLELERI, False
p = yorum.seslendirme_parcalari(vh)
yorum.GECIS_CUMLELERI = _gecis_eski
kontrol(len(p) == len(yorum.VADELER) + 3 and p[-2][0][1].startswith("Haftanın gelişmeleri, 26–30 Ekim")
        and [a for a, _ in p[-2]] == ["baslik"] + [f"haber-{i}" for i in range(len(hb))] + ["haber-not"]
        and all(h["konu"] + ": " + h["metin"] in m for h, (_, m) in zip(hb, p[-2][1:]))
        and p[-2][-1][1] == yorum.HABER_OKUMA_NOT and p[-1][0][0] == "kapanis",
        "haber sahnesi kapanıştan önce okunur: başlık, her madde, kaynak notu")
kontrol(not any(h["kaynak"] in m for h in hb for _, m in p[-2]), "kaynak alan adları okunmaz (ekranda ve açıklamada)")
# 5c) Siyaset konulu madde okura "Gündem" olarak görünür ve okunur (Rıdvan, 9 Kasım 2026: "aslında bu sadece bir haber";
#     "gündem"); "siyaset" kelimesi ne görselde ne seste.
hs = [{"konu": "Siyaset", "baslik": yorum.HABER_KONU_BASLIK["Siyaset"], "metin": "ABD ara seçimlerinin ardından dolar zayıfladı",
       "kaynak": "ornek.com"}] + hb[:2]
ps = yorum.haber_okuma({**v, "haberler": hs, "hafta_araligi": "2–6 Kasım"})
kontrol(yorum.HABER_KONU_BASLIK["Siyaset"] == "GÜNDEM" and ps[1][1].startswith("Gündemde, ABD ara seçimlerinin")
        and not any("siyaset" in m.lower() for _, m in ps), "Siyaset maddesi GÜNDEM başlığıyla, 'Gündemde, …' diye okunur")
# 5d) #66 (Rıdvan, 6 Aralık 2026 11:19 "A"): "Gündem:" + "gerginlik" ses modelinde "gerilim" okundu → yalnız Gündem
#     cümleye katılır; öbür konular "Konu: …" kalır.
kontrol(not any(m.startswith("Gündem:") for _, m in ps) and ps[2][1].startswith(f"{hb[0]['konu']}: ")
        and ps[1][1] == "Gündemde, ABD ara seçimlerinin ardından dolar zayıfladı.",
        "#66: Gündem cümleye katılır (\"Gündemde, …\"), öbür konular \"Konu: …\" kalır")
kontrol(len(yorum.seslendirme_parcalari(v)) == len(yorum.VADELER) + 2 and yorum.haber_okuma({"haberler": []}) == [],
        "haber sayfası yoksa haber sahnesi yok")
r4 = env.get_template("yorum-reels.html").render(**{**ortak, "haberler": hb, "hafta_araligi": "26–30 Ekim"},
                                                sahne_sureleri=[8, 8, 8, 12])
govde4 = r4.split("</style>", 1)[1]
kontrol("<h2>Haftanın gelişmeleri</h2>" in govde4 and govde4.count("04 / 04") == 1 and 'haber-sahne" id="s3"' in govde4
        and all(f"kaynak: {h['kaynak']}" in govde4 for h in hb) and "kapanis" not in govde4,
        "Reels'te 4. sahne haber sayfası (sayaç 04 / 04, kaynaklar yazılı); müzikli sürümde kapanış yok")
r5 = env.get_template("yorum-reels.html").render(**{**ortak, "haberler": hb, "hafta_araligi": "26–30 Ekim", "sesli": True,
                                                   "haber_g": {"baslik": 0, "haber-1": 0.33, "haber-not": 0.9}},
                                                sahne_sureleri=[8, 8, 8, 12, 5])
kontrol('kapanis" id="s4"' in r5 and 'data-g="0.33"' in r5 and 'data-g="0.9"' in r5,
        "sesli Reels'te kapanış 5. sahne; haber öğeleri kendi cümlesi okunurken belirir")
r3 = env.get_template("yorum-reels.html").render(**{**ortak, "haberler": []}, sahne_sureleri=[8, 8, 8, 5])
kontrol("<h2>Haftanın gelişmeleri</h2>" not in r3 and "03 / 03" in r3 and 'kapanis" id="s3"' in r3,
        "haber sayfası yoksa Reels eskisi gibi 3 sayfa + kapanış")
kontrol(main.YORUM_REELS_HABER_SN >= 10, "müzikli (yedek) sürümde haber sahnesi okunabilecek kadar uzun")

# 5e) #70 geçiş cümleleri (ONAY BEKLİYOR): sesli okumada 6 yuva haftaya göre A/B/C döner; ekran, öğe adları ve sahne
#     sayısı değişmez; bayrak kapalıyken birebir bugünkü okunuş; her hata A; yasal cümle her hafta aynen.
YASAL = "Bu yorum üst düzey yapay zekâ ile üretilmiştir; bir değerlendirmedir, yatırım tavsiyesi değildir."
# 5e #70'in kendi okunuşunu sınar: #74 açılış selamı burada kapalı (kendi sınaması 5f'de)
_selam_eski, yorum.ACILIS_SELAMI = yorum.ACILIS_SELAMI, False
vg = {**v, "haberler": hb, "hafta_araligi": "14–18 Aralık", "tarih": "20 Aralık 2026"}
vg["vadeler"] = [{**x, "onceki": None} for x in vg["vadeler"]]


def _duz(parcalar):
    return [[(a, m) for a, m in sahne] for sahne in parcalar]


def _adlar(parcalar):
    return [[a for a, _ in sahne] for sahne in parcalar]


# Bugünkü okunuş (değişiklikten önceki metin, elle yazılmış): bayrak kapalıyken birebir bu
_gecis_eski = yorum.GECIS_CUMLELERI
yorum.GECIS_CUMLELERI = False
try:
    kapali = yorum.seslendirme_parcalari(vg)
finally:
    yorum.GECIS_CUMLELERI = _gecis_eski
kontrol(dict(kapali[0])["ileri"] == "Ayrıntılar geliyor."
        and [dict(s_)["baslik"] for s_ in kapali[1:3]] == ["Kısa vade, 1–4 hafta.", "Orta vade, 1–6 ay."]
        and kapali[3][0][1] == "Haftanın gelişmeleri, 14–18 Aralık."
        and [m for _, m in kapali[3][1:-1]] == [f"{h['konu']}: {h['metin'].rstrip('.')}." for h in hb]
        and kapali[-1] == [("kapanis", YASAL + " Kısa ve orta vade gümüş görünümü her pazar saat on birde. "
                            "Daha ayrıntılı analiz sitemizde, bağlantı profilde. Takip edin, kaçırmayın.")],
        "#70 bayrak kapalı: okunuş birebir bugünkü")
kontrol(yorum.KAPANIS_OKUMA == yorum.kapanis_okuma() and "Takip edin, kaçırmayın." in yorum.KAPANIS_OKUMA
        and yorum.SITE_OKUMA in yorum.KAPANIS_OKUMA, "#70 KAPANIS_OKUMA geriye uyum: A metni")
kontrol(yorum.GECIS_TABLOSU["haber_baslik"][0] == yorum.HABER_OKUMA_BASLIK
        and yorum.GECIS_TABLOSU["site"][0] == yorum.SITE_OKUMA
        and all(yorum.GECIS_TABLOSU["haber_konu"][k][0] == yorum._haber_onek_a(k) for k in yorum.HABER_KONULARI)
        and set(yorum.GECIS_TABLOSU["haber_konu"]) == set(yorum.HABER_KONULARI)
        and all(len(yorum.GECIS_TABLOSU[y]) == 3 for y in yorum.GECIS_YUVALARI if y != "haber_konu")
        and all(len(x) == 3 for k, x in yorum.GECIS_TABLOSU["haber_konu"].items() if k != "Siyaset")
        and len(yorum.GECIS_TABLOSU["haber_konu"]["Siyaset"]) == 5,
        "#70 tabloda her yuvanın A'sı bugünkü metin, 3'er seçenek (Gündem 5), bütün konular var")
# Gündem girişi 5 seçeneğinin hepsi 5 haftada bir kez gelir; ardışık iki hafta aynı değil; "Gündemdeki gelişme" ve
# "Gündemden" yok (Rıdvan 14 Ara 16:15)
_gh = {"konu": "Siyaset", "metin": "Hürmüz Boğazı'ndaki gelişmeler risk primini azalttı."}
_go = [yorum._haber_onek(_gh, yorum.gecis_secimi(date(2026, 12, 20) + timedelta(days=7 * i))) for i in range(10)]
kontrol(set(_go[:5]) == set(yorum.GECIS_TABLOSU["haber_konu"]["Siyaset"]) and all(_go[i] != _go[i + 1] for i in range(9))
        and not any("Gündemden" in x or "gelişme" in x for x in _go),
        "#70 Gündem girişi 5 seçenek sırayla döner; Gündemden ve 'Gündemdeki gelişme' yok")

# Her hafta: öğe adları ve sahne sayısı aynı, yasal cümle aynen; ardışık haftalarda yuva tekrarlanmaz; 3 haftada A/B/C
pazar0 = date(2026, 12, 20)
haftalar = [pazar0 + timedelta(days=7 * i) for i in range(-10, 11)]
secimler = [yorum.gecis_secimi(g) for g in haftalar]
for g, sc in zip(haftalar, secimler):
    pg = yorum.seslendirme_parcalari(vg, bugun=g)
    kontrol(_adlar(pg) == _adlar(kapali), f"#70 {g}: öğe adları ve sahne sayısı aynı")
    kontrol(pg[-1][0][1].startswith(YASAL + " Kısa ve orta vade gümüş görünümü her pazar saat on birde. "),
            f"#70 {g}: yasal cümle ve yayın saati aynen")
    kontrol(all(m.startswith("Ağır basan: ") for s_ in pg[1:3] for a, m in s_ if a == "agir")
            and pg[3][-1][1] == yorum.HABER_OKUMA_NOT
            and all(h["metin"].rstrip(".") in m for h, (_, m) in zip(hb, pg[3][1:-1])),
            f"#70 {g}: yalnız geçiş cümleleri değişir (Ağır basan, kaynak notu, madde cümleleri aynen)")
    kontrol(pg[0][:-1] == kapali[0][:-1] and pg[1][1:] == kapali[1][1:] and pg[2][1:] == kapali[2][1:],
            f"#70 {g}: kapak satırları ve vade gövdesi birebir")
for y in yorum.GECIS_YUVALARI:
    seri = [sc[y] for sc in secimler]
    kontrol(all(a != b for a, b in zip(seri, seri[1:])), f"#70 {y}: ardışık iki hafta aynı seçenek yok")
    kontrol(all(set(seri[i:i + 3]) == {0, 1, 2} for i in range(len(seri) - 2)), f"#70 {y}: her 3 haftada A, B, C")
kontrol(all(len(set(sc.values())) > 1 for sc in secimler), "#70 her hafta yuvalar karışık")
kontrol(secimler[10] == {"ileri": 1, "vade_baslik": 2, "haber_baslik": 0, "haber_konu": 1, "site": 2, "son": 0, "_hafta": 0}
        and yorum.gecis_secimi(date(2026, 12, 14)) == secimler[10] and yorum.gecis_secimi(date(2026, 12, 19)) == secimler[10]
        and yorum.gecis_secimi(date(2026, 12, 21)) == secimler[11] and yorum.gecis_secimi(date(2026, 12, 13)) == secimler[9],
        "#70 20 Ara 2026 = 0. hafta; pazartesi–pazar gelen pazarın seçimini alır (cumartesi denemesi pazarı gösterir); önceki tarihler de çalışır")

# Örnek seçenekler gerçekten okunur (27 Ara: ileri C, vade A, haber başlığı B, konu C, site A, son B)
p27 = yorum.seslendirme_parcalari({**vg, "tarih": "27 Aralık 2026"})
kontrol(dict(p27[0])["ileri"] == "Gelin, ayrıntılara bakalım." and dict(p27[1])["baslik"] == "Kısa vade, 1–4 hafta."
        and p27[3][0][1] == "Bu haftanın öne çıkan gelişmeleri, 14–18 Aralık." and p27[3][1][1].startswith("Gümüşte, Ons")
        and p27[-1][0][1].endswith("Daha ayrıntılı analiz sitemizde, bağlantı profilde. Takipte kalın, haftaya görüşmek üzere."),
        "#70 27 Ara: v['tarih']'ten doğru seçenekler")
p3 = yorum.seslendirme_parcalari(vg, bugun=date(2027, 1, 3))
kontrol(dict(p3[1])["baslik"] == "Kısa vade, 1–4 hafta." and dict(p3[2])["baslik"] == "Orta vade, 1–6 ay."
        and p3[3][0][1] == "Haftanın gelişmeleri, 14–18 Aralık."
        and p3[-1][0][1].endswith("Daha ayrıntılı analizi sitemizde bulabilirsiniz, bağlantı profilde. Haftaya yine buradayız, takip edin."),
        "#70 3 Oca: B/C seçenekleri, ad küçük harfle")
p20 = yorum.seslendirme_parcalari(vg)
kontrol(dict(p20[1])["baslik"] == "Kısa vade görünümü, 1–4 hafta." and dict(p20[0])["ileri"] == "Şimdi ayrıntılara geçelim."
        and p20[3][2][1].startswith("Dolar ve faiz tarafında, Fed"), "#70 20 Ara: seçenekler")

# Çift okuma koruması (bayrak açıkken; Türkçe İ/ı dikkatli)
cift = [{"konu": "Siyaset", "metin": "Gündemde ateşkes konuşuldu."},
        {"konu": "Türkiye", "metin": "Türkiye'de enflasyon beklentinin altında kaldı."},
        {"konu": "Gümüş", "metin": "GÜMÜŞ haftayı yükselişle kapattı."},
        {"konu": "Dolar ve faiz", "metin": "Doların gücü haftanın son gününde azaldı."},
        {"konu": "Önümüzdeki hafta", "metin": "Önümüzdeki hafta ABD enflasyon verisi açıklanacak."},
        {"konu": "Talep ve arz", "metin": "Sanayi talebi güçlü kaldı."}]
for g in haftalar[8:11]:
    pc = yorum.haber_okuma({"haberler": cift, "hafta_araligi": "x"}, yorum.gecis_secimi(g))
    m = [x for _, x in pc[1:-1]]
    kontrol(m[:5] == [h["metin"] for h in cift[:5]] and not any("Gündemde, Gündemde" in x or "Türkiye'de, Türkiye" in x for x in m),
            f"#70 {g}: konu kökü cümlenin başındaysa giriş okunmaz")
    kontrol(m[5] != cift[5]["metin"] and m[5].endswith(cift[5]["metin"]), f"#70 {g}: kök yoksa giriş okunur")
kontrol(yorum.haber_okuma({"haberler": cift, "hafta_araligi": "x"})[1][1] == "Gündemde, Gündemde ateşkes konuşuldu.",
        "#70 seçim yokken (bayrak kapalı) okunuş birebir bugünkü, koruma da yok")

# Hata yolları: o yuvada A; seslendirme kırılmaz
for tarih_ in (None, "", "bozuk", "32 Aralık 2026", "20 Decembre 2026"):
    vt = {**vg, "tarih": tarih_}
    yorum.GECIS_CUMLELERI = False
    try:
        beklenen = _duz(yorum.seslendirme_parcalari(vt))
    finally:
        yorum.GECIS_CUMLELERI = _gecis_eski
    kontrol(_duz(yorum.seslendirme_parcalari(vt)) == beklenen, f"#70 tarih yok/bozuk ({tarih_!r}): bugünkü okunuş")
kontrol(yorum._yorum_gunu({"tarih": "20 Aralık 2026"}) == date(2026, 12, 20)
        and yorum._yorum_gunu({"tarih": date(2027, 1, 3)}) == date(2027, 1, 3)
        and yorum._yorum_gunu({"tarih": "x"}, bugun=date(2026, 12, 27)) == date(2026, 12, 27), "#70 tarih kaynağı")
garip = [{"konu": "Bilinmeyen", "metin": "Bir şey oldu."}, {"konu": "Gümüş", "metin": None}]
kontrol(yorum._haber_onek(garip[0], {"haber_konu": 1}) == "Bilinmeyen: "
        and yorum._haber_onek(garip[1], {"haber_konu": 2}) == "Gümüş: ", "#70 beklenmeyen konu ya da bozuk madde: A")
kontrol(yorum._gecis("ileri", {"ileri": 7}, "Ayrıntılar geliyor.") == "Ayrıntılar geliyor."
        and yorum._gecis("yok", {"yok": 1}, "{ad}, {ufuk}.", ad="Kısa vade", ufuk="1–4 hafta") == "Kısa vade, 1–4 hafta."
        and yorum._gecis("vade_baslik", {"vade_baslik": 1}, "{ad}, {ufuk}.", ad="Kısa vade", ufuk="1–4 hafta")
        == "Kısa vade, 1–4 hafta.", "#70 bozuk indeks, yuva ya da eksik alan: A")
_tablo_eski = yorum.GECIS_TABLOSU
yorum.GECIS_TABLOSU = {}
try:
    kontrol(_duz(yorum.seslendirme_parcalari(vg)) == _duz(kapali), "#70 tablo bozuksa her yuva A")
finally:
    yorum.GECIS_TABLOSU = _tablo_eski
kontrol(yorum._tr_kucuk("İLERİ IŞIK") == "ileri ışık", "#70 Türkçe küçük harf (İ/ı)")

# Takvim çıktısı (onay için): python bot/yorum.py gecis-takvim 2026-12-20 2027-01-10
tk = yorum.gecis_takvimi(date(2026, 12, 20), date(2027, 1, 3))
print("#70 geçiş takvimi:\n  " + "\n  ".join(tk))
kontrol(len(tk) == 3 and tk[0].startswith("2026-12-20  ileri=B  vade_baslik=C  haber_baslik=A  haber_konu=B  site=C  son=A")
        and tk[2].startswith("2027-01-03  ileri=A  vade_baslik=B  haber_baslik=C  haber_konu=A  site=B  son=C"),
        "#70 takvim çıktısı")
yorum.ACILIS_SELAMI = _selam_eski

# 5f) #74 açılış selamı (Rıdvan, 21 Aralık 2026: "b ve c olsun dönüşümlü olabilir. ek 2 tane de gerekiyor"; ses
#     örneklerinden sonra "hepsi uygun"): kapak sahnesinin en başında, "Gümüş görünümü: …"dan önce yalnız okunur;
#     27 Aralık 2026 pazarından başlar, dört onaylı cümle haftaya göre bu sırayla döner; ayrı bayrak; her hata selamsız.
SELAMLAR = ["Merhaba, haftalık gümüş özetine hoş geldiniz.",
            "İyi pazarlar, geçen haftanın gümüş özetiyle buradayız.",
            "Günaydın, haftanın gümüş özeti karşınızda.",
            "Merhaba, gümüşte bir haftayı daha geride bıraktık."]
kontrol(list(yorum.GECIS_TABLOSU["acilis"]) == SELAMLAR, "#74 selam tablosu: onaylı dört cümle, bu sırayla")
kontrol(yorum.ACILIS_SELAMI is True and yorum.ACILIS_BASLANGIC == date(2026, 12, 27), "#74 selam açık, 27 Ara 2026'dan")
kontrol("acilis" not in yorum.GECIS_YUVALARI and yorum.GECIS_YUVALARI
        == ("ileri", "vade_baslik", "haber_baslik", "haber_konu", "site", "son"), "#74 #70 yuvaları ve sırası değişmedi")
_p0 = date(2026, 12, 27)
_sel = [yorum.acilis_selami(_p0 + timedelta(days=7 * i)) for i in range(12)]
kontrol(_sel[:4] == SELAMLAR and _sel[4:8] == SELAMLAR and all(_sel[i] != _sel[i + 1] for i in range(11)),
        "#74 selam haftaya göre sırayla döner, art arda iki pazar aynı değil")
kontrol(yorum.acilis_selami(date(2026, 12, 20)) == "" and yorum.acilis_selami(date(2026, 12, 26)) == SELAMLAR[0]
        and yorum.acilis_selami(date(2026, 12, 21)) == SELAMLAR[0] and yorum.acilis_selami(date(2027, 1, 3)) == SELAMLAR[1],
        "#74 başlangıçtan önce selam yok; hafta içi tarih gelen pazarın selamını alır (cumartesi denemesi)")
# #70 geçiş seçimi selamdan etkilenmez
kontrol(all(yorum.gecis_secimi(_p0 + timedelta(days=7 * i)) == secimler[11 + i] for i in range(9)),
        "#74 #70 geçiş seçimleri aynen")
# okunuş: yalnız kapağın ilk öğesinin başına eklenir; öğe adları, sahne sayısı, öbür her şey birebir
_vs = {**vg, "tarih": "27 Aralık 2026"}
_acik = yorum.seslendirme_parcalari(_vs)
yorum.ACILIS_SELAMI = False
try:
    _kapali = yorum.seslendirme_parcalari(_vs)
finally:
    yorum.ACILIS_SELAMI = _selam_eski
kontrol(_acik[0][0] == ("baslik", SELAMLAR[0] + " " + _kapali[0][0][1]) and _kapali[0][0][1].startswith("Gümüş görünümü: "),
        "#74 selam 'Gümüş görünümü'nden önce, aynı öğede")
kontrol(_adlar(_acik) == _adlar(_kapali) and _acik[0][1:] == _kapali[0][1:] and _acik[1:] == _kapali[1:],
        "#74 selam dışında okunuş, öğe adları ve sahne sayısı birebir")
kontrol(dict(yorum.seslendirme_parcalari({**vg, "tarih": "3 Ocak 2027"})[0])["baslik"].startswith(SELAMLAR[1] + " Gümüş görünümü:")
        and dict(yorum.seslendirme_parcalari(vg, bugun=date(2027, 1, 10))[0])["baslik"].startswith(SELAMLAR[2] + " ")
        and dict(yorum.seslendirme_parcalari(vg, bugun=date(2027, 1, 17))[0])["baslik"].startswith(SELAMLAR[3] + " "),
        "#74 3, 10, 17 Ocak: B, D, E sırasıyla")
kontrol(dict(yorum.seslendirme_parcalari(vg)[0])["baslik"].startswith("Gümüş görünümü: "), "#74 20 Ara: selam yok")
# #70 kapalıyken de selam kendi bayrağıyla okunur (ayrı bayrak)
_gecis_eski2, yorum.GECIS_CUMLELERI = yorum.GECIS_CUMLELERI, False
try:
    kontrol(dict(yorum.seslendirme_parcalari(_vs)[0])["baslik"].startswith(SELAMLAR[0] + " "), "#74 #70 kapalıyken selam var")
finally:
    yorum.GECIS_CUMLELERI = _gecis_eski2
# hata yolları: selamsız
for tarih_ in (None, "", "bozuk", "32 Aralık 2026"):
    kontrol(dict(yorum.seslendirme_parcalari({**vg, "tarih": tarih_})[0])["baslik"].startswith("Gümüş görünümü: "),
            f"#74 tarih yok/bozuk ({tarih_!r}): selamsız")
for bozuk in ([], None, ["", "  "], [None, 3], "x"):
    _t = dict(yorum.GECIS_TABLOSU)
    _t["acilis"] = bozuk
    _tab_eski, yorum.GECIS_TABLOSU = yorum.GECIS_TABLOSU, _t
    try:
        kontrol(yorum.acilis_selami(_p0) == "" and dict(yorum.seslendirme_parcalari(_vs)[0])["baslik"]
                .endswith("Gümüş görünümü: " + _kapali[0][0][1].split("Gümüş görünümü: ", 1)[1]),
                f"#74 selam listesi bozuk ({bozuk!r}): kırılmaz")
    finally:
        yorum.GECIS_TABLOSU = _tab_eski
_t = {k: x for k, x in yorum.GECIS_TABLOSU.items() if k != "acilis"}
_tab_eski, yorum.GECIS_TABLOSU = yorum.GECIS_TABLOSU, _t
try:
    kontrol(yorum.acilis_selami(_p0) == "", "#74 selam yuvası yoksa selamsız")
finally:
    yorum.GECIS_TABLOSU = _tab_eski
# liste uzayınca (ileride yeni onaylı cümle) dönüş kendiliğinden: 5 cümleyle 5 haftada bir
_t = dict(yorum.GECIS_TABLOSU)
_t["acilis"] = SELAMLAR + ["Beşinci deneme cümlesi."]
_tab_eski, yorum.GECIS_TABLOSU = yorum.GECIS_TABLOSU, _t
try:
    _s5 = [yorum.acilis_selami(_p0 + timedelta(days=7 * i)) for i in range(10)]
    kontrol(_s5[:5] == _t["acilis"] and _s5[5:] == _t["acilis"], "#74 liste uzunluğu değişince dönüş doğru")
finally:
    yorum.GECIS_TABLOSU = _tab_eski
kontrol(all(len(x) <= 60 and not any(c.isdigit() for c in x) for x in SELAMLAR), "#74 selamlarda rakam yok (para okunuşu etkilenmez)")
tk2 = yorum.gecis_takvimi(date(2026, 12, 27), date(2027, 1, 17))
print("#74 selam takvimi:\n  " + "\n  ".join(tk2))
kontrol(all(f'selam="{x}"' in t for x, t in zip(SELAMLAR, tk2)), "#74 takvim çıktısında selam")


# 6) Siyasi gelişmeler (Rıdvan, 6 Kasım 2026; Projede claude/pazar-siyaset.md): kurum adı serbest, kişi/parti adı yok;
#    Türkiye'de oy günü seçimle ilgili hiçbir şey yazılmaz ve açıklamada nedeni yazılır.
GS = {**yorum.ORNEK_GELISMELER, "metin": yorum.ORNEK_GELISMELER["metin"]
      + "\n## 5. Siyaset\nABD yönetimi yeni gümrük vergilerini açıkladı (05.11). (kaynak: ornek-ajans.com)"}
siy = copy.deepcopy(yorum.ORNEK_HABERLER)
siy[3] = {"konu": "Siyaset", "metin": "ABD yönetimi yeni gümrük vergilerini açıkladı.", "kaynak": "ornek-ajans.com"}
h, g = yorum.haberler_ayikla(siy, GS)
kontrol(h == [] and g[3]["baslik"] == "GÜNDEM", "Siyaset maddesi kurum adıyla kabul, başlığı GÜNDEM")
siy[3]["metin"] = "Trump yeni gümrük vergilerini açıkladı."
kontrol("kişi ya da parti adı" in " ".join(yorum.haberler_ayikla(siy, GS)[0]), "kişi adı reddedilir")
yz = copy.deepcopy(yorum.ORNEK_YORUM)
yz["kisa"]["durum"] = "Erdoğan'ın açıklaması sonrası kur yükseldi, gram fiyat destek buldu."
kontrol(any("kişi ya da parti adı" in x for x in yorum.denetle(yz, GS)), "yorumda kişi adı reddedilir")
yz = copy.deepcopy(yorum.ORNEK_YORUM)
yz["kisa"]["izlenecek"] = "Seçim sonuçları, ons, kur"
kontrol(not any("oy verme" in x for x in yorum.denetle(yz, {**GS, "metin": GS["metin"] + " seçim"})),
        "oy günü değilse seçim sözü (özette varsa) serbest")
kontrol(any("oy verme" in x for x in yorum.denetle(yz, {**GS, "metin": GS["metin"] + " seçim"}, oy_gunu=True)),
        "oy günü seçim sözü reddedilir")
kontrol(yorum.oy_gunu_mu(date(2026, 11, 8), {"oy_gunu": True}) and not yorum.oy_gunu_mu(date(2026, 11, 8), None),
        "oy günü bayraktan")
yorum.SECIM_GUNLERI.add(date(2026, 11, 8))
kontrol(yorum.oy_gunu_mu(date(2026, 11, 8), None), "oy günü listeden")
yorum.SECIM_GUNLERI.discard(date(2026, 11, 8))

# 7) Siyasi gelişme zorunluluğu (Rıdvan, 8–9 Kasım 2026: 8 Kasım yorumunda özette siyaset vardı, yorumda yoktu; "Başla"):
#    özette gerçek siyasi madde varsa modele bayrak gider, haber sayfasında SİYASET maddesi korunur, vade metninde iz
#    aranır; eksikse yalnız uyarı (paylaşım durmaz, yeniden istek yok). Oy gününde zorunluluk yok.
#    HB: siyasetsiz 4 madde (ORNEK_HABERLER başka bir işte değişebilir; bu bölüm ona bağlı kalmasın)
HB = [{"konu": "Gümüş", "metin": "Ons gümüş hafta başında geriledi, cuma günü altınla birlikte toparlanarak haftayı kapattı.",
       "kaynak": "ornek-haber.com"},
      {"konu": "Dolar ve faiz", "metin": "Fed yetkilileri faiz indirimlerinde acele edilmeyeceğini söyledi; dolar haftayı yatay kapattı.",
       "kaynak": "ornek-ajans.com"},
      {"konu": "Talep ve arz", "metin": "Güneş paneli üreticilerinden gelen gümüş talebinin güçlü kaldığı bildirildi.",
       "kaynak": "ornek-haber.com"},
      {"konu": "Önümüzdeki hafta", "metin": "ABD enflasyon verisi ve TCMB faiz kararı takvimde.", "kaynak": "ornek-ajans.com"}]
kontrol(yorum.haberler_ayikla(HB, GS)[0] == [], "HB maddeleri denetimden geçer")
kontrol(yorum.siyasi_maddeler(yorum.ORNEK_GELISMELER) == [] and yorum.siyasi_maddeler(None) == [],
        "örnek özette ve özet yokken siyasi madde yok")
m = yorum.siyasi_maddeler(GS)
kontrol(len(m) == 1 and m[0][0] == "siyaset" and m[0][1].startswith("ABD yönetimi"), "Siyaset bölümündeki madde sayılır")
G_yok = {**GS, "metin": yorum.ORNEK_GELISMELER["metin"] + "\n## 5. Siyaset\n- Gümrük vergisi, bütçe ve yaptırımlarla ilgili "
         "bu hafta emtiayla ilişkilendirilen bir haber bulunamadı.\n## 7. Önümüzdeki hafta\nÖnümüzdeki haftaya ait bir siyasi takvim bulunamadı."}
kontrol(yorum.siyasi_maddeler(G_yok) == [], "'bulunamadı' satırları siyasi madde sayılmaz (başka bölümdeki 'siyasi' de)")
G_tr = {**yorum.ORNEK_GELISMELER, "metin": yorum.ORNEK_GELISMELER["metin"].replace(
    "## 4. Türkiye\nDolar/TL hafta boyunca kademeli yükselişini sürdürdü (16.10). (kaynak: ornek-ajans.com)",
    "## 4. Türkiye\nDolar/TL hafta boyunca kademeli yükselişini sürdürdü (16.10). (kaynak: ornek-ajans.com)\n"
    "Hükümetin bütçe açıklaması sonrası kur haftayı yükselişle kapattı (16.10). (kaynak: ornek-ajans.com)")}
m = yorum.siyasi_maddeler(G_tr)
kontrol(len(m) == 1 and m[0][0] == "turkiye" and "Hükümet" in m[0][1], "Türkiye bölümünde siyasi sözlü satır sayılır")
kontrol("**Siyaset**" in "**Siyaset**" and yorum.siyasi_maddeler({"metin": "**Siyaset**\nKongre bütçeyi onayladı (05.11). (kaynak: a.com)"})
        == [("siyaset", "Kongre bütçeyi onayladı (05.11). (kaynak: a.com)")], "kalın başlık da bölüm sayılır")
# bayrak
_mg = lambda g, gun=date(2026, 11, 8): yorum.model_girdisi(*(lambda k, e: (yorum.seri_kur(k, e), e,
        yorum.vade_istatistikleri(yorum.seri_kur(k, e), e)))(*yorum.ornek_veri(gun)), gun, "x", g)
kontrol(_mg(GS).get("siyasi_gelisme_var") is True and "siyasi_gelisme_var" not in _mg(yorum.ORNEK_GELISMELER),
        "modele bayrak yalnız siyasi madde varken gider")
kontrol("siyasi_gelisme_var" not in _mg({**GS, "oy_gunu": True}) and _mg({**GS, "oy_gunu": True}).get("turkiye_oy_gunu"),
        "oy gününde bayrak yok (seçimle ilgili hiçbir şey yazılmaz)")
kontrol('"siyasi_gelisme_var": true' in yorum.SISTEM and "9c." in yorum.SISTEM and "kural 9c" in yorum.SISTEM,
        "istemde zorunluluk kuralı (9c) ve haber maddesi bağı (14)")
# eksikler ve iz
kontrol(yorum.siyaset_eksikleri(yorum.ORNEK_YORUM, HB, GS)
        == ["haberler: Siyaset konulu madde yok", "vadeler: siyasi gelişmenin etkisi hiçbir vadede anılmadı"],
        "siyaset varken yorumda yoksa iki eksik")
kontrol(yorum.siyaset_eksikleri(yorum.ORNEK_YORUM, HB, GS, oy_gunu=True) == []
        and yorum.siyaset_eksikleri(yorum.ORNEK_YORUM, HB, yorum.ORNEK_GELISMELER) == [],
        "oy gününde ve siyasi madde yokken eksik aranmaz")
siy_ok = copy.deepcopy(HB)
siy_ok[3] = {"konu": "Siyaset", "metin": "ABD yönetimi yeni gümrük vergilerini açıkladı.", "kaynak": "ornek-ajans.com"}
yz = copy.deepcopy(yorum.ORNEK_YORUM)
yz["kisa"]["seyir"] = "ABD yönetiminin gümrük kararı doları güçlendirirse ons baskı görebilir; ılımlı veri toparlanmayı destekleyebilir."
kontrol(yorum.siyaset_eksikleri(yz, siy_ok, GS) == [] and yorum.denetle(yz, GS) == [], "siyaset hem haberde hem vadede: tamam")
kontrol(yorum.siyaset_eksikleri(yz, HB, GS) == ["haberler: Siyaset konulu madde yok"], "yalnız haber maddesi eksik")
tr_h = copy.deepcopy(HB)
tr_h[3] = {"konu": "Türkiye", "metin": "Hükümetin bütçe açıklaması sonrası dolar/TL haftayı yükselişle kapattı.", "kaynak": "ornek-ajans.com"}
yz_tr = copy.deepcopy(yorum.ORNEK_YORUM)
yz_tr["kisa"]["durum"] = "Hükümetin bütçe açıklaması sonrası kur yükseldi, gram fiyat destek buldu."
kontrol(yorum.siyaset_eksikleri(yz_tr, tr_h, G_tr) == [] and "Türkiye'deki siyasi" in
        " ".join(yorum.siyaset_eksikleri(yz_tr, HB, G_tr)), "Türkiye siyaseti: Türkiye konulu siyasi madde yeter")
# kırpma: 5 madde gelirse Siyaset korunur
bes = HB + [siy_ok[3]]
kontrol([h["konu"] for h in yorum.haber_kirp(bes, "Siyaset")] == ["Gümüş", "Dolar ve faiz", "Talep ve arz", "Siyaset"]
        and [h["konu"] for h in yorum.haber_kirp(bes)][-1] == "Önümüzdeki hafta" and yorum.haber_kirp(bes[:4], "Siyaset") == bes[:4],
        "kırpmada Siyaset maddesi korunur, yoksa ilk 4")
# yz_yorum: eksikte yalnız uyarı, tek istek; Siyaset maddesi 5. sıradaysa yine sayfada
os.environ["ANTHROPIC_API_KEY"] = "sahte"
try:
    import io, contextlib
    cagri = []
    yanit = {**copy.deepcopy(yorum.ORNEK_YORUM), "haberler": copy.deepcopy(HB)}
    yorum._cagir = lambda *a, **k: (cagri.append(1), (_json.dumps(yanit, ensure_ascii=False), {"usage": {}}))[1]
    cikti = io.StringIO()
    with contextlib.redirect_stdout(cikti):
        sonuc = yorum.yz_yorum({"siyasi_gelisme_var": True}, GS)
    kontrol(len(cagri) == 1 and "::warning::Siyasi gelişme yorumda eksik" in cikti.getvalue() and len(sonuc["haberler"]) == 4,
            "siyaset eksikse yalnız uyarı, yeniden istek yok, yorum çıkar")
    cagri.clear()
    yanit = {**copy.deepcopy(yz), "haberler": bes}
    cikti = io.StringIO()
    with contextlib.redirect_stdout(cikti):
        sonuc = yorum.yz_yorum({"siyasi_gelisme_var": True}, GS)
    kontrol(len(cagri) == 1 and "::warning::Siyasi" not in cikti.getvalue() and "yer aldı" in cikti.getvalue()
            and [h["konu"] for h in sonuc["haberler"]][-1] == "Siyaset", "5. sıradaki Siyaset maddesi kırpmada korunur, uyarı yok")
    cagri.clear()
    yanit = {**copy.deepcopy(yorum.ORNEK_YORUM), "haberler": copy.deepcopy(HB)}
    cikti = io.StringIO()
    with contextlib.redirect_stdout(cikti):
        sonuc = yorum.yz_yorum({}, yorum.ORNEK_GELISMELER)
    kontrol(len(cagri) == 1 and "Siyasi" not in cikti.getvalue(), "siyasi madde yokken siyaset satırı yazılmaz")
finally:
    yorum._cagir = eski_cagir
    if eski_anahtar is None:
        os.environ.pop("ANTHROPIC_API_KEY", None)
    else:
        os.environ["ANTHROPIC_API_KEY"] = eski_anahtar

# 8) Türkiye maddesi: A (Rıdvan, 29 Kasım 2026 11:39; 29 Kasım yorumunda hiç Türkiye maddesi çıkmamıştı), ince ayar
#    (30 Kasım 14:35–14:37) ve İ+ (30 Kasım 15:09 "Önerim İ+ uygun"; bağımsız denetimle): Türkiye maddesi yalnız KAYDA
#    DEĞER gelişme varsa zorunlu (14a): haftada TCMB/TÜİK tarih listesinde olay + özette kaynaklı Türkiye satırı, haftalık
#    dolar/TL mutlak %1+ ya da kuru etkileyen siyasi gelişme (oy gününde değil). Değilse sıradan haber ve takvim yedek (14b).
istek = yorum._arastirma_istegi(date(2026, 11, 29))
tr_bolum = istek.split("## 4. Türkiye", 1)[1].split("## 5.", 1)[0]
kontrol("önümüzdeki iki haftanın Türkiye takvimi" in tr_bolum and "Takvim:" in tr_bolum and "Takvim: bulunamadı" in tr_bolum
        and "TÜİK enflasyon" in tr_bolum and "TCMB faiz toplantısı" in tr_bolum and "Bu hafta: bulunamadı" in tr_bolum,
        "haber taraması Türkiye bölümünde ~2 haftalık takvimi kaynaklı ister, yoksa 'bulunamadı'")
S = yorum.SISTEM
kontrol('"turkiye_maddesi_zorunlu": true' in S and '"turkiye_maddesi_yedek": true' in S and '"turkiye_kayda_deger"' in S
        and "turkiye_iki_madde" not in S and "14a." in S and "14b." in S and "14c." in S and "kural 14a" in S
        and "kural 14b" in S and "turkiye_takvimi_yedek" not in S,
        "istemde Türkiye kuralları: 14a (kayda değer, zorunlu, tek madde), 14b (yedek), 14c; iki madde bayrağı yok")
k9c = S.split("9c.", 1)[1].split("\n9b.", 1)[0]
k14a = S.split("14a.", 1)[1].split("\n14b.", 1)[0]
kontrol("tek \"Türkiye\" maddesi" in k9c and "yalnız bir \"Türkiye\" maddesi" in k14a and "daha önemli olanı" in k14a
        and "\"durum\" ya da \"seyir\"" in k14a, "K10: tek Türkiye maddesi; öbür kayda değer gelişme vade metninde anılır")
kontrol("TCMB ya da TÜİK gelişmesi özette geçiyor ama maddeye girmezse aynı biçimde vade metninde anılır" in k14a
        and "özette geçmiyorsa vade metninde de anma" in k14a and "Siyasi gelişme maddeye girmezse 9c'nin vade yükümlülüğü yine geçerlidir" in k14a
        and "Özette olmayan hiçbir şeyi yazma, gelişmeyi uydurma." in k14a,
        "#58: 14a — TCMB/TÜİK gelişmesi vade metninde yalnız özette geçiyorsa anılır (uydurma yok); 9c'nin siyasi vade yükümlülüğü aynı")
k14b = S.split("14b.", 1)[1].split("14c.", 1)[0]
kontrol("hepsi belirginse Türkiye maddesi yazma" in k14b and "Belirgin:" in k14b and "Zayıf:" in k14b
        and "yalnız bir işlem gününe ait" in k14b and "yalnız 3 madde" in k14b and "rakam ve tarih yazmadan" in k14b
        and "zorunlu siyasi madde dahil" in k14b and "beklenti anketi" in k14b,
        "14b: belirgin ve zayıf örneklerle tanımlı; sıradan haber ve takvim yedek; takvim rakamsız ve tarihsiz")
kontrol("seçimle ilgili olamaz" in S.split("14c.", 1)[1].split("\n15.", 1)[0], "14c: oy gününde Türkiye maddesi seçimle ilgili olamaz")
kontrol(yorum.TURKIYE_KUR_ESIGI == 1.0, "kur eşiği tek sabitte: %1")
# olay listeleri (resmî takvimden; tcmb.gov.tr ve TÜİK 2026 veri takvimi)
kontrol(date(2026, 12, 10) in yorum.TCMB_PPK_GUNLERI and date(2027, 6, 10) in yorum.TCMB_PPK_GUNLERI
        and date(2027, 12, 16) in yorum.TCMB_PPK_GUNLERI and date(2027, 11, 18) in yorum.TCMB_ENFLASYON_RAPORU_GUNLERI
        and date(2026, 11, 12) in yorum.TCMB_ENFLASYON_RAPORU_GUNLERI and date(2027, 5, 13) in yorum.TCMB_ENFLASYON_RAPORU_GUNLERI
        and date(2026, 12, 3) in yorum.TUIK_TUFE_GUNLERI and date(2026, 10, 5) in yorum.TUIK_TUFE_GUNLERI
        and all(g.weekday() < 5 for _, gs in yorum.TURKIYE_OLAY_LISTELERI for g in gs),
        "TCMB/TÜİK olay listeleri resmî takvimdeki günleri içerir, hepsi iş günü")
kontrol(yorum.haftanin_olaylari(date(2026, 11, 8)) == [("TÜİK enflasyon verisi", date(2026, 11, 3))]
        and yorum.haftanin_olaylari(date(2026, 10, 25)) == [("TCMB faiz kararı", date(2026, 10, 22))]
        and yorum.haftanin_olaylari(date(2026, 11, 15)) == [("TCMB Enflasyon Raporu", date(2026, 11, 12))]
        and yorum.haftanin_olaylari(date(2026, 11, 29)) == [] and yorum.haftanin_olaylari("2026-11-08T00:00") != [],
        "haftanın olayları: TÜİK 3 Kas → 8 Kas, PPK 22 Eki → 25 Eki, ER 12 Kas → 15 Kas, 29 Kas boş")
kontrol(yorum.haftanin_olaylari(date(2026, 11, 9)) != [] and yorum.haftanin_olaylari(date(2026, 11, 10)) == [],
        "pencere bugün ve önceki 6 gün (7 gün önceki olay girmez)")
kontrol(yorum.tufe_gunu(2026, 6) == date(2026, 6, 5) and yorum.tufe_gunu(2026, 10) == date(2026, 10, 5)
        and yorum.tufe_gunu(2027, 1) == date(2027, 1, 4) and yorum.tufe_gunu(2027, 4) == date(2027, 4, 5)
        and yorum.tufe_gunu(2027, 2) == date(2027, 2, 3) and yorum.tufe_gunu(2027, 7) == date(2027, 7, 5),
        "Ö4: TÜFE günü listede varsa o, yoksa kural: ayın 3'ü, hafta sonuysa pazartesi")
kontrol(yorum.haftanin_olaylari(date(2027, 1, 10)) == [("TÜİK enflasyon verisi", date(2027, 1, 4))]
        and yorum.haftanin_olaylari(date(2027, 2, 7)) == [("TÜİK enflasyon verisi", date(2027, 2, 3))]
        and yorum.haftanin_olaylari(date(2027, 1, 3)) == [],
        "Ö4: 2027'de liste gelmeden de TÜFE haftaları yakalanır (ay başı penceresi iki ayı kapsar)")
pazarlar = [date(2026, 11, 29) + timedelta(days=7 * i) for i in range(7)]
kontrol(pazarlar[-1] == date(2027, 1, 10) and all(yorum.takvim_bakim_uyarisi(g) is None for g in pazarlar),
        "Ö4: bugünden 10 Ocak'a kadar pazarlarda bakım uyarısı yok")
u = yorum.takvim_bakim_uyarisi(date(2027, 12, 5))
u2 = yorum.takvim_bakim_uyarisi(date(2027, 11, 28))
kontrol(u and "TCMB faiz kararı" in u and "TÜİK" not in u
        and u2 and "TCMB Enflasyon Raporu" in u2 and "TCMB faiz kararı" not in u2
        and yorum.takvim_bakim_uyarisi(date(2027, 6, 27)) is None and yorum.takvim_bakim_uyarisi(None) is None,
        "Ö4: TCMB 2027 listeleri (Ara PPK, Kas ER) bitmeden 14 gün önce bakım uyarısı; TÜİK için uyarı yok")
ORN = yorum.ORNEK_GELISMELER
TR_HABER = "## 4. Türkiye\nDolar/TL hafta boyunca kademeli yükselişini sürdürdü (16.10). (kaynak: ornek-ajans.com)"
assert TR_HABER in ORN["metin"]
TAKVIM = ("## 4. Türkiye\nBu hafta: bulunamadı.\n"
          "Takvim: TÜİK kasım ayı enflasyon verisini 3.12'de açıklayacak. (kaynak: aa.com.tr)\n"
          "- Takvim: TCMB Para Politikası Kurulu 11.12'de toplanacak; Meclis bütçe görüşmeleri sürüyor. (kaynak: tcmb.gov.tr)")
EK_KAYNAK = [{"url": "https://www.aa.com.tr/x", "baslik": "AA", "alan": "aa.com.tr"},
             {"url": "https://www.tcmb.gov.tr/y", "baslik": "TCMB", "alan": "tcmb.gov.tr"}]
tr_ozet = lambda bolum: {**ORN, "metin": ORN["metin"].replace(TR_HABER, bolum), "kaynaklar": ORN["kaynaklar"] + EK_KAYNAK}
GT = tr_ozet(TAKVIM)
tm = yorum.turkiye_maddeleri(GT)
kontrol([t for t, _ in tm] == ["takvim", "takvim"] and tm[1][1].startswith("Takvim: TCMB"),
        "takvim satırları ('Takvim:', madde imli de) sayılır, 'bulunamadı' satırı sayılmaz")
kontrol(yorum.siyasi_maddeler(GT) == [], "takvim satırındaki siyasi söz (Meclis) siyasi madde sayılmaz")
kontrol([t for t, _ in yorum.turkiye_maddeleri(ORN)] == ["haber"], "bu haftanın Türkiye satırı haber sayılır")
G_bos = tr_ozet("## 4. Türkiye\nBu hafta: bulunamadı.\nTakvim: bulunamadı.")
G_kaynaksiz = tr_ozet("## 4. Türkiye\nTakvim: TCMB toplantısı ay ortasında.")
kontrol(yorum.turkiye_maddeleri(G_bos) == [] and yorum.turkiye_maddeleri(G_kaynaksiz) == []
        and yorum.turkiye_maddeleri(None) == [], "bulunamadı ve kaynaksız satır Türkiye dayanağı sayılmaz")
# K5: kalın ya da # alt başlık Türkiye bölümünü sıfırlamaz; takvim alt başlığının satırları takvim sayılır
G_alt = tr_ozet("## 4. Türkiye\n**Dolar/TL**\nDolar/TL haftayı yatay kapattı (06.11). (kaynak: aa.com.tr)\n**Takvim**\n"
                "- TÜİK kasım enflasyonunu 3.12'de açıklayacak. (kaynak: aa.com.tr)\n### Yaklaşan takvim\n"
                "TCMB 10.12'de toplanacak. (kaynak: tcmb.gov.tr)")
tm = yorum.turkiye_maddeleri(G_alt)
kontrol([t for t, _ in tm] == ["haber", "takvim", "takvim"] and tm[1][1].startswith("Takvim: TÜİK"),
        "alt başlıklar (**Dolar/TL**, **Takvim**, ### Yaklaşan takvim) bölümü sıfırlamaz, takvim satırları korunur")
kontrol(yorum._bolum_satirlari({"metin": "## 4. Türkiye\n**Takvim**\nA (kaynak: a.com)\n## 5. Siyaset\nB (kaynak: a.com)\n"
                                         "**Daha uzun dönem**\nC (kaynak: a.com)"})
        == [("turkiye", "Takvim: A (kaynak: a.com)"), ("siyaset", "B (kaynak: a.com)")],
        "bir sonraki bölüm başlığı (numaralı ya da bilinen ad) bölümü yine değiştirir")
# K17 (main'e göre gerileme): main her başlıkta bölümü kapatıyordu; "6)" biçimli, önekle bilinen adlı ya da aynı düzeydeki
# "#" başlık bölümü yine kapatır (main'deki gibi), alt başlıklar (K5) kapatmaz
bs = yorum._bolum_satirlari
UZUN = "Hükümetin seçim takvimi ve kur politikası uzun dönemde belirleyici (kaynak: a.com)"
for kapat in ("## 6) Daha uzun dönem", "## Daha uzun dönem (son 3 ay ve 1 yıl)", "### Uzun dönem bağlam",
              "**6) Daha uzun dönem**", "## Önümüzdeki hafta", "## Piyasa notları"):
    kontrol(bs({"metin": f"## 5. Siyaset\nB (kaynak: a.com)\n{kapat}\n{UZUN}"}) == [("siyaset", "B (kaynak: a.com)")]
            and bs({"metin": f"## 4. Türkiye\nA (kaynak: a.com)\n{kapat}\n{UZUN}"}) == [("turkiye", "A (kaynak: a.com)")],
            f"K17: '{kapat}' Siyaset ve Türkiye bölümünü kapatır (main'deki gibi; uzun dönem satırı sayılmaz)")
G_K17 = {**ORN, "metin": ORN["metin"] + "\n## 7. Siyaset\n- Bu hafta emtiayla ilişkilendirilen siyasi haber bulunamadı.\n"
         "## 8) Daha uzun dönem\n" + UZUN}
kontrol(yorum.siyasi_maddeler(G_K17) == [] and "siyasi_gelisme_var" not in _mg(G_K17),
        "K17: '## 8) Daha uzun dönem' altındaki siyasi sözlü satır siyasi madde sayılmaz, bayrak gitmez (main'deki gibi)")
G_K17b = {"metin": "## 4) Türkiye\nDolar/TL yatay seyretti (06.11). (kaynak: a.com)\n## 5) Siyaset\n"
                   "ABD Kongresi geçici bütçeyi onayladı, hükümet kapanması önlendi (05.11). (kaynak: a.com)\n"
                   "## 6) Daha uzun dönem\n" + UZUN}
kontrol(bs(G_K17b) == [("turkiye", "Dolar/TL yatay seyretti (06.11). (kaynak: a.com)"),
                       ("siyaset", "ABD Kongresi geçici bütçeyi onayladı, hükümet kapanması önlendi (05.11). (kaynak: a.com)")]
        and [b for b, _ in yorum.siyasi_maddeler(G_K17b)] == ["siyaset"] and len(yorum.turkiye_maddeleri(G_K17b)) == 1,
        "K17: '## 4) Türkiye' ve '## 5) Siyaset' biçimi tanınır; ABD satırı Türkiye satırı sayılmaz")
kontrol(bs({"metin": "## 4. Türkiye\n**Gümüş ithalatı**\nA (kaynak: a.com)\n**Önümüzdeki hafta**\nB (kaynak: a.com)\n"
                     "## Takvim\nC (kaynak: a.com)\n## Gümüş\nD (kaynak: a.com)"})
        == [("turkiye", "A (kaynak: a.com)"), ("turkiye", "Takvim: B (kaynak: a.com)"), ("turkiye", "Takvim: C (kaynak: a.com)")],
        "K17/K5: kısa 'gümüş' yalnız tam ad; kalın 'Önümüzdeki hafta' ve '## Takvim' Türkiye'de takvim alt başlığı kalır")
# K-a (main'e göre gerileme): kalın başlıkla açılan bölümü bir sonraki her başlık kapatır (main'deki gibi); K5 koruması
# yalnız "#" ile açılmış Türkiye bölümünde. Başka ana bölümün (ör. "## 7. Önümüzdeki hafta") içindeki numarasız kalın
# "**Türkiye**"/"**Siyaset**" alt başlıktır, bölüm açmaz (B): oradaki satır bu haftanın gelişmesi değil (yaklaşan takvim).
KA_K = ORN["kaynaklar"] + [{"url": "https://a.com", "baslik": "a", "alan": "a.com"}]
KA_TR = "## 4. Türkiye\nDolar/TL yatay seyretti (06.11). (kaynak: a.com)\n"
KA_SY = "## 5. Siyaset\n- Bu hafta siyasi haber bulunamadı.\n"
KA = {"A": KA_TR + "**Siyaset ve kur**\n**Takvim**\nTCMB PPK 10.12'de toplanacak; Meclis bütçe oylaması sürüyor. (kaynak: a.com)\n"
           + KA_SY,
      "B": KA_TR + KA_SY + "## 7. Önümüzdeki hafta\n**Türkiye**\nTCMB 10.12'de toplanacak. (kaynak: a.com)\n**ABD**\n"
           "ABD'de hükümet kapanması riski sürüyor, Kongre bütçeyi görüşecek. (kaynak: a.com)",
      "C": KA_TR + "**Siyaset**\n- Bu hafta siyasi haber bulunamadı.\n## Kaynaklar\n- Hükümet açıklaması ve seçim haberi (kaynak: a.com)"}
for ad, m in KA.items():
    g = {**ORN, "metin": m, "kaynaklar": KA_K}
    girdi = _mg(g, date(2026, 11, 29))      # olaysız hafta (_mg'nin varsayılanı 8 Kas TÜİK haftası; #58 sadeleştirme)
    kontrol(yorum.siyasi_maddeler(g) == []
            and yorum.turkiye_maddeleri(g) == [("haber", "Dolar/TL yatay seyretti (06.11). (kaynak: a.com)")]
            and "siyasi_gelisme_var" not in girdi and "turkiye_maddesi_zorunlu" not in girdi
            and yorum.turkiye_degerlendir(g, kur_yuzde=0.3, bugun=date(2026, 11, 29))["durum"] == "yedek",
            f"K-a/{ad}: kalın bölüm bir sonraki başlıkta kapanır; siyasi madde yok, bayrak yok, Türkiye yedek (main: [] )")
# B'nin siyasi sözlü çeşidi: main burada takvim satırını Türkiye siyasi maddesi sayıyordu (yanlış bayrak); artık saymaz
G_B2 = {**ORN, "metin": KA_TR + KA_SY + "## 7. Önümüzdeki hafta\n**Türkiye**\nMeclis bütçe oylamasını 10.12'de yapacak. "
        "(kaynak: a.com)\n**ABD**\nKongre bütçeyi görüşecek. (kaynak: a.com)", "kaynaklar": KA_K}
kontrol(yorum.siyasi_maddeler(G_B2) == [] and "siyasi_gelisme_var" not in _mg(G_B2),
        "K-a/B: '## 7. Önümüzdeki hafta' içindeki **Türkiye** alt başlığının takvim satırı siyasi madde sayılmaz")
# main'deki gibi kalan: üst bağlamsız kalın bölümler, numaralı kalın Türkiye, Siyaset içindeki **Türkiye**
kontrol(bs({"metin": "**Türkiye**\nA (kaynak: a.com)\n**ABD**\nB (kaynak: a.com)\n**Siyaset**\nC (kaynak: a.com)\n"
                     "**Kaynaklar**\nD (kaynak: a.com)"}) == [("turkiye", "A (kaynak: a.com)"), ("siyaset", "C (kaynak: a.com)")],
        "K-a: '#' başlıksız özette kalın Türkiye/Siyaset bölüm açar, sonraki her kalın başlık kapatır (main'deki gibi)")
kontrol(bs({"metin": "## 3. Talep ve arz\nX (kaynak: a.com)\n**4. Türkiye**\nA (kaynak: a.com)\n**5. Siyaset**\nB (kaynak: a.com)"})
        == [("turkiye", "A (kaynak: a.com)"), ("siyaset", "B (kaynak: a.com)")],
        "K-a: numaralı kalın Türkiye/Siyaset başlığı başka ana bölümden sonra da bölüm açar")
kontrol(bs({"metin": "## 5. Siyaset\nA (kaynak: a.com)\n**Türkiye**\nB (kaynak: a.com)\n### Bu hafta\nC (kaynak: a.com)"})
        == [("siyaset", "A (kaynak: a.com)"), ("turkiye", "B (kaynak: a.com)")],
        "K-a: Siyaset içindeki **Türkiye** Türkiye bölümü açar; '#' Siyaset bölümünü her başlık kapatır (main'deki gibi)")
kontrol(bs({"metin": "## 7. Önümüzdeki hafta\n**Türkiye**\nX (kaynak: a.com)\n## Kaynaklar\n**Türkiye**\nA (kaynak: a.com)"})
        == [("turkiye", "A (kaynak: a.com)")],
        "K-a/B: başka ana bölüm aynı düzeydeki '#' başlıkla bitince kalın Türkiye yine bölüm açar")
# Ö-B (07be4bd'de gerileme): "bölüm açmaz" kuralı yalnız SONRAKİ ana bölümlerde (SONRAKI_BOLUM: numara 6+, "daha uzun
# dönem", "uzun dönem", "önümüzdeki hafta"). Karma biçimde ("## 1.–## 3." ardından 4. ve 5. bölüm numarasız kalın)
# 07be4bd iki bölümü de atlıyordu; main açıyordu, artık yine açar.
KARMA = ("## 1. Gümüş\nOns haftayı yükselişle kapattı (06.11). (kaynak: a.com)\n## 2. Dolar ve faiz\n"
         "Fed faizi sabit tuttu (05.11). (kaynak: a.com)\n## 3. Talep ve arz\nSanayi talebi güçlü (04.11). (kaynak: a.com)\n"
         "**Türkiye**\nDolar/TL yatay seyretti (06.11). (kaynak: a.com)\n**Siyaset**\n"
         "ABD Kongresi bütçeyi onayladı (05.11). (kaynak: a.com)\n")
KARMA_BEKLENEN = [("turkiye", "Dolar/TL yatay seyretti (06.11). (kaynak: a.com)"),
                  ("siyaset", "ABD Kongresi bütçeyi onayladı (05.11). (kaynak: a.com)")]
for ek_ in ("", "## 6. Daha uzun dönem\n" + UZUN, "## 7. Önümüzdeki hafta\n**Türkiye**\nTCMB 10.12'de toplanacak. (kaynak: a.com)\n"
            "**Siyaset**\nKongre bütçeyi görüşecek. (kaynak: a.com)"):
    kontrol(bs({"metin": KARMA + ek_}) == KARMA_BEKLENEN,
            f"Ö-B: karma biçim (1–3 '#', 4–5 kalın) main gibi Türkiye ve Siyaset açar; sonraki bölüm: {ek_[:24]!r}")
G_KARMA = {**ORN, "metin": KARMA, "kaynaklar": KA_K}
kontrol([b for b, _ in yorum.siyasi_maddeler(G_KARMA)] == ["siyaset"] and len(yorum.turkiye_maddeleri(G_KARMA)) == 1,
        "Ö-B: karma biçimde siyasi madde ve Türkiye satırı sayılır (bayraklar düşmez)")
G_IC = {**ORN, "metin": "## 1. Gümüş\nOns yükseldi (24.10). (kaynak: a.com)\n## 2. Dolar ve faiz\n"
        "Fed faiz beklentileri geriledi (23.10). (kaynak: a.com)\n**Türkiye**\n"
        "TCMB politika faizini sabit tuttu (22.10). (kaynak: a.com)\n## 3. Talep ve arz\nSanayi talebi güçlü (21.10). (kaynak: a.com)",
        "kaynaklar": KA_K}
kontrol(yorum.turkiye_maddeleri(G_IC) == [("haber", "TCMB politika faizini sabit tuttu (22.10). (kaynak: a.com)")]
        and yorum.turkiye_degerlendir(G_IC, kur_yuzde=0.2, bugun=date(2026, 10, 25))["kayda_deger"] == ["TCMB faiz kararı"],
        "Ö-B: '## 2.' içindeki **Türkiye** altındaki TCMB satırı Türkiye satırıdır; PPK haftasında zorunlu")
for baslik_ in ("## 6. Piyasa notları", "## 6) Daha uzun dönem", "## Daha uzun dönem (son 3 ay)", "## Uzun dönem bağlam",
                "## Önümüzdeki hafta", "## 10. Ekler"):
    kontrol(bs({"metin": f"{KA_TR}{KA_SY}{baslik_}\n**Türkiye**\nX (kaynak: a.com)\n**Siyaset**\nY (kaynak: a.com)"})
            == [("turkiye", "Dolar/TL yatay seyretti (06.11). (kaynak: a.com)")],
            f"Ö-B: sonraki ana bölüm ({baslik_}) içindeki kalın Türkiye/Siyaset bölüm açmaz (B)")
# kayda değer tespiti: TCMB/TÜİK tarih listesinden (metinden değil)
# #58 sadeleştirme (30 Kasım 2026, ana sohbet kararı): olay haftası tarih listesinden kesin bilinir; özetin Türkiye
# bölümünde EN AZ BİR kaynaklı, takvim olmayan satır varsa zorunlu, satırın olayı anıp anmadığına bakılmaz (eski
# _olayi_aniyor/OLAY_SOZLERI her daraltmada yaygın TÜFE cümlelerini kaçırıp bayrağı düşürüyordu). Hangi satırın
# yazılacağını model seçer (14a: olayı anlatan satır varsa o, yoksa en önemli kaynaklı Türkiye satırı).
dg = yorum.turkiye_degerlendir
TUIK_G, PPK_G, ER_G, BOS_G = date(2026, 11, 8), date(2026, 10, 25), date(2026, 11, 15), date(2026, 11, 29)
G_TUIK = tr_ozet("## 4. Türkiye\nTÜİK'e göre ekimde yıllık enflasyon yükseldi (03.11). (kaynak: aa.com.tr)\n"
                 "Dolar/TL hafta boyunca kademeli yükseldi (06.11). (kaynak: ornek-ajans.com)")
G_TCMB = tr_ozet("## 4. Türkiye\nTCMB politika faizini sabit tuttu (22.10). (kaynak: tcmb.gov.tr)")
d = dg(G_TUIK, kur_yuzde=0.3, bugun=TUIK_G)
kontrol(d["durum"] == "zorunlu" and d["kayda_deger"] == ["TÜİK enflasyon verisi"] and d["kacirildi"] == [],
        "TÜİK açıklama haftası + kaynaklı Türkiye satırı: zorunlu")
kontrol(dg(G_TCMB, kur_yuzde=0.3, bugun=PPK_G)["kayda_deger"] == ["TCMB faiz kararı"]
        and dg(G_TCMB, kur_yuzde=0.3, bugun=ER_G)["kayda_deger"] == ["TCMB Enflasyon Raporu"],
        "PPK ve Enflasyon Raporu haftası + kaynaklı Türkiye satırı: zorunlu")
# K9 beklentisi değişti: önceden olayı anmayan satır yedek + "tarama kaçırdı" idi; artık olay haftası listeden kesin
# bilindiği için kaynaklı herhangi bir Türkiye satırı zorunluluk doğurur (model 14a'ya göre en önemli satırı yazar)
d = dg(ORN, kur_yuzde=0.3, bugun=TUIK_G)
kontrol(d["durum"] == "zorunlu" and d["kayda_deger"] == ["TÜİK enflasyon verisi"] and d["kacirildi"] == [],
        "#58 (eski K9): TÜİK haftasında yalnız 'Dolar/TL yükseldi' satırı da zorunlu (satırın olayı anması aranmaz)")
kontrol(dg(G_TUIK, kur_yuzde=0.3, bugun=PPK_G)["kayda_deger"] == ["TCMB faiz kararı"]
        and dg(G_TCMB, kur_yuzde=0.3, bugun=TUIK_G)["kayda_deger"] == ["TÜİK enflasyon verisi"],
        "#58 (eski K9): satır başka kurumun olayını ansa da (TÜİK satırı PPK haftasında) olay haftası zorunlu, ad olayın adı")
d = dg(GT, kur_yuzde=0.3, bugun=TUIK_G)
kontrol(d["durum"] == "yedek" and d["kacirildi"] == ["TÜİK enflasyon verisi"] and "kaynaklı satır yok" in d["neden"],
        "olay var ama özette yalnız 'Takvim:' satırları var: yedek, tarama kaçırdı")
G_YALNIZ_TAKVIM = tr_ozet("## 4. Türkiye\nTakvim: TÜİK kasım ayı enflasyon verisini 3.12'de açıklayacak. (kaynak: aa.com.tr)")
G_BULUNAMADI = tr_ozet("## 4. Türkiye\nBu hafta: bulunamadı.")
for ad, g in (("yalnız 'Takvim:' satırı", G_YALNIZ_TAKVIM), ("'Bu hafta: bulunamadı'", G_BULUNAMADI),
              ("kaynaksız satır", tr_ozet("## 4. Türkiye\nYıllık enflasyon geriledi (03.11)."))):
    for gun, olay in ((TUIK_G, "TÜİK enflasyon verisi"), (PPK_G, "TCMB faiz kararı"), (ER_G, "TCMB Enflasyon Raporu")):
        d = dg(g, kur_yuzde=0.3, bugun=gun)
        kontrol(d["durum"] == "yedek" and d["kayda_deger"] == [] and d["kacirildi"] == [olay]
                and f"bu hafta {olay} vardı ama özetin Türkiye bölümünde kaynaklı satır yok" in d["neden"],
                f"#58: olay haftasında Türkiye bölümünde {ad} varken yedek + kaçırdı ({olay})")
G_OZET = tr_ozet("## 4. Türkiye\nTCMB PPK toplantı özetini yayımladı (30.10). (kaynak: tcmb.gov.tr)")
G_FED = tr_ozet("## 4. Türkiye\nFed'in faiz kararı sonrası dolar/TL yükseldi (30.10). (kaynak: aa.com.tr)")
G_ANKET = tr_ozet("## 4. Türkiye\nTCMB piyasa katılımcıları anketinde yıl sonu enflasyon beklentisi yükseldi (20.11). (kaynak: aa.com.tr)")
G_ENF = tr_ozet("## 4. Türkiye\nEkimde yıllık enflasyon geriledi (03.11). (kaynak: aa.com.tr)")
G_MB = tr_ozet("## 4. Türkiye\nMerkez Bankası politika faizini sabit tuttu (22.10). (kaynak: aa.com.tr)")
G_ABD = tr_ozet("## 4. Türkiye\nABD merkez bankasının faiz kararı sonrası kur yükseldi (22.10). (kaynak: aa.com.tr)")
# değişmedi: olaysız haftada hiçbir TCMB/TÜİK sözü zorunluluk doğurmaz (kur %1 altında, siyasi söz yok)
for g in (G_TCMB, G_OZET, G_FED, G_ANKET, G_ENF, G_MB, G_ABD, G_TUIK):
    d = dg(g, kur_yuzde=0.3, bugun=BOS_G)
    kontrol(d["durum"] == "yedek" and d["kayda_deger"] == [] and d["kacirildi"] == [],
            f"olaysız haftada TCMB/TÜİK sözü zorunluluk doğurmaz: {g['metin'].split('## 4. Türkiye')[1].splitlines()[1][:60]}")
kontrol(not hasattr(yorum, "_olayi_aniyor") and not hasattr(yorum, "OLAY_SOZLERI") and not hasattr(yorum, "TUIK_DISI"),
        "#58: metin eşleşmesi (_olayi_aniyor, OLAY_SOZLERI, TUIK_DISI) kaldırıldı; bayrağı etkileyemez")
# Doğrulayıcının yanlış negatif listesi (07be4bd'de yedek dönüyordu): her biri tek satır olarak TÜİK haftasında zorunlu
TUFE_YANLIS_NEGATIF = (
    "Tüketici enflasyonu aylık bazda yüzde 1,3 arttı", "Enflasyon yıllık yüzde 31,2'ye geriledi",
    "Enflasyon geçen ay yüzde 1,3 arttı", "Yıllık tüketici enflasyonu yüzde 31,2'ye geriledi",
    "Enflasyon yüzde 31,2 ile beklentilerin altında geldi; lira değer kazandı",
    "Enflasyon yüzde 31,2 ile son dört yılın en düşük seviyesine indi",
    "Enflasyonun yavaşlaması TCMB'nin faiz indirimi beklentisini güçlendirdi",
    # ilk doğrulamanın listesi
    "Enflasyon aylık bazda yüzde 1,3, yıllık bazda yüzde 31,2 oldu", "Aylık bazda enflasyon yüzde 1,3 oldu",
    "Enflasyon yüzde 31,2'ye geriledi", "Türkiye'de enflasyon yüzde 31,2'ye geriledi",
    "Enflasyon beklentilerin altında gelince lira değer kazandı", "Enflasyon beklentilerin altında geldi, yıllık bazda yüzde 31,2",
    "Yıllık bazda enflasyon yüzde 31,2'ye geriledi", "Enflasyon, kasım ayında yüzde 1,3 arttı",
    "Enflasyondaki düşüş beklentilerden hızlı oldu", "Enflasyon beklentisinin altında gelen kasım verisi liraya destek oldu",
    "Enflasyon tahminlerin altında kaldı")
TUFE_G = date(2026, 12, 6)                          # TÜİK 3 Aralık 2026 (listede), pazar 6 Aralık
for satir in TUFE_YANLIS_NEGATIF:
    g = tr_ozet(f"## 4. Türkiye\n- {satir} (03.12). (kaynak: aa.com.tr)")
    d = dg(g, kur_yuzde=0.3, bugun=TUFE_G)
    kontrol(d["durum"] == "zorunlu" and d["kayda_deger"] == ["TÜİK enflasyon verisi"] and d["kacirildi"] == []
            and _mg(g, TUFE_G).get("turkiye_maddesi_zorunlu") is True,
            f"#58: TÜİK haftasında tek TÜFE satırı zorunlu (bayrak modele gider): {satir}")
    kontrol(dg(g, kur_yuzde=0.3, bugun=BOS_G)["durum"] == "yedek", f"#58: aynı satır olaysız haftada yedek: {satir}")
# Eski K11/K14 beklentileri değişti: PPK haftasında "Fed'in faiz kararı sonrası dolar/TL" ya da TÜİK haftasında yabancı
# enflasyon, anket, Enflasyon Raporu satırı da artık zorunluluk doğurur (olay listeden kesin; satır kaynaklı Türkiye satırı)
d = dg(G_FED, kur_yuzde=0.3, bugun=PPK_G)
kontrol(d["durum"] == "zorunlu" and d["kayda_deger"] == ["TCMB faiz kararı"] and d["kacirildi"] == [],
        "#58 (eski K11): PPK haftasında yalnız 'Fed'in faiz kararı sonrası dolar/TL yükseldi' satırı: zorunlu")
G_FAIZ = tr_ozet("## 4. Türkiye\nMevduat faizleri haftada geriledi (22.10). (kaynak: aa.com.tr)")
kontrol(all(dg(g, bugun=PPK_G)["durum"] == "zorunlu" for g in (G_MB, G_ABD, G_FAIZ)),
        "#58 (eski K11): PPK haftasında 'merkez bankası', 'ABD merkez bankası', 'mevduat faizi' satırları da zorunlu")
kontrol(dg(G_ANKET, kur_yuzde=0.3, bugun=TUIK_G)["durum"] == "zorunlu",
        "#58 (eski K14): TÜİK haftasında anket satırı da zorunlu (model 14a ile en önemli satırı seçer)")
d = dg(ORN, kur_yuzde=0.4, bugun=BOS_G)
kontrol(d["durum"] == "yedek" and d["neden"] == "kayda değer gelişme yoktu; haftalık dolar/TL %+0,40",
        "sıradan kur cümlesi (eşiğin altında, olaysız hafta) yedek")
kontrol(dg(ORN, kur_yuzde=0.99, bugun=BOS_G)["durum"] == "yedek" and dg(ORN, kur_yuzde=0.994, bugun=BOS_G)["durum"] == "yedek",
        "kur %0,99: eşiğin altında, yedek")
kontrol(dg(ORN, kur_yuzde=1.0, bugun=BOS_G)["kayda_deger"] == ["dolar/TL'de belirgin haftalık hareket"], "kur %1,00: eşikte, zorunlu")
kontrol(dg(ORN, kur_yuzde=1.0, bugun=BOS_G)["kayda_deger"] == [yorum.KUR_KAYDA_DEGER] and yorum.KUR_KAYDA_DEGER in yorum.SISTEM
        and Path(yorum.__file__).read_text(encoding="utf-8").count(yorum.KUR_KAYDA_DEGER) == 2,
        "K15: kur gelişmesinin adı tek sabitte (KUR_KAYDA_DEGER; kodda yalnız sabit ve istemin 14a listesi)")
kontrol(dg(ORN, kur_yuzde=-1.2, bugun=BOS_G)["durum"] == "zorunlu" and "%-1,20" in dg(ORN, kur_yuzde=-1.2)["neden"],
        "kur −%1,2: mutlak değer, zorunlu")
G_REZERV = tr_ozet("## 4. Türkiye\nTCMB'nin döviz rezervleri arttı (27.11). (kaynak: tcmb.gov.tr)\n"
                   "Para Politikası Kurulu üyeleri sunum yaptı (26.11). (kaynak: tcmb.gov.tr)")
d = dg(G_REZERV, kur_yuzde=1.5, bugun=BOS_G)
kontrol(d["durum"] == "yedek" and "kaynaklı kur satırı yok" in d["neden"], "K4: rezerv ve 'kurul' satırı kur satırı sayılmaz")
kontrol(dg(GT, kur_yuzde=1.5, bugun=BOS_G)["durum"] == "yedek", "kur eşiği aşıldı ama yalnız takvim varsa yedek")
d = dg(ORN, bugun=BOS_G)
kontrol(d["durum"] == "yedek" and "yenilenmedi" in d["neden"], "kur bilinmiyorsa (bayat ya da yok) kur ölçütü uygulanmaz, nedeni yazılı")
kontrol(dg(G_tr, kur_yuzde=0.2, bugun=BOS_G)["kayda_deger"] == ["kuru etkileyen Türkiye siyasi gelişmesi"],
        "kuru etkileyen Türkiye siyasi gelişmesi kayda değer")
kontrol(dg(G_tr, oy_gunu=True, kur_yuzde=0.2, bugun=BOS_G)["durum"] == "yedek",
        "Ö3: oy gününde siyasi dal zorunluluk doğurmaz (seçimle ilgisi olmayan siyasi satır da)")
G_K10 = tr_ozet("## 4. Türkiye\nTCMB politika faizini sabit tuttu (22.10). (kaynak: tcmb.gov.tr)\n"
                "Hükümetin bütçe açıklaması sonrası kur haftayı yükselişle kapattı (23.10). (kaynak: ornek-ajans.com)")
d = dg(G_K10, kur_yuzde=0.2, bugun=PPK_G)
kontrol(d["kayda_deger"] == ["TCMB faiz kararı", "kuru etkileyen Türkiye siyasi gelişmesi"] and "iki_madde" not in d
        and yorum.turkiye_bayraklari(d) == {"turkiye_maddesi_zorunlu": True, "turkiye_kayda_deger": d["kayda_deger"]},
        "K10: PPK ve Türkiye siyasi gelişmesi aynı hafta: ikisi de kayda değer, tek Türkiye maddesi (iki madde bayrağı yok)")
kontrol(dg(GT, kur_yuzde=0.2, bugun=BOS_G)["durum"] == "yedek" and dg(GT, bugun=BOS_G)["dayanak"] and not dg(G_bos, bugun=BOS_G)["dayanak"]
        and "Türkiye satırı yok" in dg(G_bos, bugun=BOS_G)["neden"] and dg(None)["durum"] is None,
        "yalnız takvim yedek; özette Türkiye satırı yoksa yedek ama dayanak yok; özet yoksa durum yok")
# haftalık kur: botun ECB kurundan (cuma–cuma); K1: kur bayatsa None
ecb_k = {date(2026, 11, 20): 40.0, date(2026, 11, 23): 40.1, date(2026, 11, 27): 40.4}
seri_k = {date(2026, 11, 27): {"dolar": 40.4}, date(2026, 11, 29): {"dolar": 40.4}}
kontrol(abs(yorum.haftalik_kur_degisimi(seri_k, ecb_k) - 1.0) < 1e-9 and yorum.haftalik_kur_degisimi({}, ecb_k) is None,
        "haftalık dolar/TL değişimi ECB kurundan, 7 gün önceki son değere göre")
ecb_b = {date(2026, 11, 13): 40.0, date(2026, 11, 20): 40.5}
kontrol(yorum.haftalik_kur_degisimi(seri_k, ecb_b) is None, "K1: son ECB günü bu haftanın penceresinde değilse (bayat) None")
# oy günü: seçim satırı ne siyasi ne kayda değer; olay haftasında TCMB/TÜİK yine zorunlu
G_oy = tr_ozet("## 4. Türkiye\nSeçim öncesi kur dalgalandı (16.10). (kaynak: ornek-ajans.com)\n"
               "Takvim: TCMB faiz kararını ay ortasında açıklayacak. (kaynak: ornek-ajans.com)")
kontrol([t for t, _ in yorum.turkiye_maddeleri(G_oy, oy_gunu=True)] == ["takvim"]
        and len(yorum.turkiye_maddeleri(G_oy)) == 2, "oy gününde seçimle ilgili Türkiye satırı dayanak sayılmaz, kur/TCMB sayılır")
kontrol(dg(G_oy, oy_gunu=True, kur_yuzde=0.2, bugun=BOS_G)["durum"] == "yedek" and dg(G_oy, kur_yuzde=0.2, bugun=BOS_G)["durum"] == "zorunlu",
        "seçim satırı başka gün kayda değer (siyasi), oy gününde değil")
G_oy_kur = tr_ozet("## 4. Türkiye\nSeçim öncesi kur dalgalandı (16.10). (kaynak: ornek-ajans.com)\n"
                   "TCMB politika faizini sabit tuttu (22.10). (kaynak: ornek-ajans.com)")
kontrol(dg(G_oy_kur, oy_gunu=True, bugun=PPK_G)["kayda_deger"] == ["TCMB faiz kararı"], "oy gününde PPK haftası yine zorunlu")
# bayraklar: zorunlu → 14a + tür listesi (+ iki madde), yedek → 14b; kur modele de gider
B_Z, B_Y, B_2 = "turkiye_maddesi_zorunlu", "turkiye_maddesi_yedek", "turkiye_iki_madde"
m = _mg(G_TUIK, TUIK_G)
kontrol(m.get(B_Z) is True and m.get("turkiye_kayda_deger") == ["TÜİK enflasyon verisi"] and B_Y not in m and B_2 not in m,
        "TÜİK haftasında zorunlu bayrağı ve türü gider")
m = _mg(ORN, BOS_G)
kontrol(m.get(B_Y) is True and B_Z not in m and abs(m["dolar_tl_haftalik_degisim_yuzde"]) < yorum.TURKIYE_KUR_ESIGI,
        "olaysız haftada sıradan kur satırı yedek bayrağıyla gider, kur değişimi girdide")
kontrol(B_2 not in _mg(G_K10, PPK_G) and _mg(G_K10, PPK_G).get(B_Z) and _mg(GT, BOS_G).get(B_Y) and B_Z not in _mg(GT, BOS_G),
        "iki madde bayrağı hiç gitmez; yalnız takvim yedek")
kontrol(not ({B_Z, B_Y} & set(_mg(G_bos, BOS_G))) and not ({B_Z, B_Y} & set(_mg(None, BOS_G))), "Türkiye satırı ya da özet yoksa bayrak yok")
kontrol(_mg({**G_oy, "oy_gunu": True}, BOS_G).get(B_Y) and B_Z not in _mg({**G_oy, "oy_gunu": True}, BOS_G),
        "oy gününde seçim + takvim: yedek")
# denetim: takvim maddesi kurallardan geçer; rakam ve tarih yasak
TR_T = {"konu": "Türkiye", "metin": "Kasım enflasyon verisi önümüzdeki hafta açıklanacak; TCMB'nin yılın son faiz kararı ay ortasında.",
        "kaynak": "tcmb.gov.tr"}
TR_H = {"konu": "Türkiye", "metin": "Dolar/TL hafta boyunca kademeli yükselişini sürdürdü.", "kaynak": "ornek-ajans.com"}
TR_S = {"konu": "Türkiye", "metin": "Hükümetin bütçe açıklaması sonrası dolar/TL haftayı yükselişle kapattı.", "kaynak": "ornek-ajans.com"}
TR_K = {"konu": "Türkiye", "metin": "TCMB politika faizini sabit tuttu.", "kaynak": "tcmb.gov.tr"}
h4 = copy.deepcopy(HB[:3]) + [TR_T]
h, g = yorum.haberler_ayikla(h4, GT)
kontrol(h == [] and g[3]["baslik"] == "TÜRKİYE" and len(TR_T["metin"].split()) <= yorum.HABER_SINIRI,
        "takvim maddesi (rakamsız, tarihsiz, en çok 14 kelime) denetimden geçer, başlığı TÜRKİYE")
kontrol(any("rakam" in x for x in yorum.haberler_ayikla([{**TR_T, "metin": "Kasım enflasyon verisi 3 Aralık'ta açıklanacak."}], GT)[0]),
        "takvim maddesinde tarih (rakam) reddedilir")
kontrol(any("oy verme" in x for x in yorum.haberler_ayikla(
        [{"konu": "Türkiye", "metin": "Seçim öncesi kur dalgalandı.", "kaynak": "ornek-ajans.com"}], G_oy, oy_gunu=True)[0]),
        "oy gününde seçimle ilgili Türkiye maddesi reddedilir")
kontrol(yorum._madde_turu(TR_T["metin"], GT) == "takvim" and yorum._madde_turu(TR_H["metin"], GT) == "haber"
        and yorum._madde_turu("Dolar/TL önümüzdeki dönem beklentileriyle haftayı yükselişle kapattı.", GT) == "haber"
        and yorum._madde_turu(TR_T["metin"], ORN) == "haber",
        "K6: madde türü; 'önümüzdeki' takvim yapmaz, özette 'Takvim:' satırı yoksa gelecek zamanlı madde de haber sayılır")
TR_IND = {"konu": "Türkiye", "metin": "TCMB faizi indirdi; bir sonraki toplantı ocakta yapılacak.", "kaynak": "tcmb.gov.tr"}
kontrol(yorum._madde_turu(TR_IND["metin"], GT) == "haber" and yorum._madde_turu("Kasım enflasyon verisi önümüzdeki hafta açıklanacak.", GT) == "takvim"
        and yorum.turkiye_eksikleri(HB[:3] + [TR_IND], GT, zorunlu=True) == [],
        "K13: özette 'Takvim:' satırı olsa da ana fiili geçmiş zamanlı karar maddesi haberdir (zorunlu haftada uyarı yok)")
for m_ in ("TCMB faizi indirdi, bir sonraki toplantı ocakta yapılacak.", "TCMB faizi indirdi ve ocakta yeniden toplanacak.",
           "TCMB faizi indirdi. Bir sonraki toplantı ocakta yapılacak.", "Bir sonraki toplantı ocakta yapılacak; TCMB faizi indirdi.",
           "TCMB faizi indirmiştir; bir sonraki toplantı ocakta yapılacak.", "TCMB faizi sabit tuttu, karar ocakta yeniden verilecek."):
    kontrol(yorum._madde_turu(m_, GT) == "haber" and yorum.turkiye_eksikleri(HB[:3] + [{**TR_IND, "metin": m_}], GT, zorunlu=True) == [],
            f"K16: geçmiş zamanlı yan cümlesi olan madde haberdir: {m_}")
for m_ in (TR_T["metin"], "Kasım enflasyon verisi, dış ticareti ve kredi rakamları açıklanacak.",
           "TCMB faiz kararını ay ortasında açıklayacak, gündemde konut kredi.", "Altın fiyatı ve enflasyon verisi önümüzdeki hafta açıklanacak."):
    kontrol(yorum._madde_turu(m_, GT) == "takvim", f"K16: '-tı/-di' ile biten ad (ticareti, kredi, fiyatı) takvimi haber yapmaz: {m_}")
kontrol(all(yorum._ana_fiil_gecmis(w) for w in ("yükseldi", "geriledi", "tuttu", "düştü", "kapattı", "açıkladılar", "indirmiş",
                                                 "indirmiştir", "artmışlardır", "yüksekti"))
        and not any(yorum._ana_fiil_gecmis(w) for w in ("kredi", "fiyatı", "hükümeti", "ihracatı", "kredi notu", "kesinti",
                                                         "açıklanacaktır", "beklenmektedir", "")),
        "K16: geçmiş zaman eki ses uyumuyla (-dı ünlü/yumuşak ünsüzden, -tı sert ünsüzden sonra); -mıştır da geçmiş")
# eksikler
ek = yorum.turkiye_eksikleri
kontrol(ek(HB[:3] + [TR_H], G_TUIK, bugun=TUIK_G) == [] and ek(HB, None) == [] and ek([], G_TUIK, bugun=TUIK_G) == [],
        "Türkiye maddesi varken, özet ya da haber sayfası yokken eksik yok")
e = ek(HB, G_TUIK, bugun=TUIK_G)
kontrol(len(e) == 1 and "kayda değer" in e[0], "kayda değer gelişme varken Türkiye maddesi yoksa eksik")
kontrol(ek(HB, ORN, kur_yuzde=0.4, bugun=BOS_G) == [] and ek(HB, GT, bugun=BOS_G) == [] and ek(HB, G_bos, bugun=BOS_G) == [],
        "yedekte (sıradan haber, takvim, satır yok) eksik değil")
kontrol("takvimi anlatıyor" in ek(HB[:3] + [TR_T], GT, zorunlu=True)[0], "K6: zorunlu haftada madde yalnız takvim anlatıyorsa uyarı")
kontrol(ek(HB[:3] + [TR_S], G_K10, bugun=PPK_G) == [] and ek(HB[:3] + [TR_K], G_K10, bugun=PPK_G) == []
        and "bir tane olmalı" in ek(HB[:2] + [TR_K, TR_S], G_K10, bugun=PPK_G)[0],
        "K10: PPK + Türkiye siyasi haftasında hangisi seçilirse seçilsin tek Türkiye maddesi kabul; iki madde uyarılır")
# kırpma işlevi
SIY = {"konu": "Siyaset", "metin": "ABD yönetimi yeni gümrük vergilerini açıkladı.", "kaynak": "ornek-ajans.com"}
konular = lambda hs: [h["konu"] for h in hs]
kontrol(konular(yorum.haber_kirp(HB + [TR_T], ["Türkiye"])) == ["Gümüş", "Dolar ve faiz", "Talep ve arz", "Türkiye"],
        "5. sıradaki Türkiye maddesi kırpmada korunur (korunan konularda)")
kontrol(konular(yorum.haber_kirp(HB + [SIY, TR_T], ["Siyaset", "Türkiye"])) == ["Gümüş", "Dolar ve faiz", "Siyaset", "Türkiye"],
        "Siyaset ve Türkiye birlikte korunur (6 maddeden)")
kontrol(konular(yorum.haber_kirp(HB[:3] + [TR_T, SIY], ["Siyaset", "Türkiye"])) == ["Gümüş", "Dolar ve faiz", "Türkiye", "Siyaset"],
        "ilk 4'teki Türkiye maddesi Siyaset için çıkarılmaz")
kontrol(konular(yorum.haber_kirp(HB[:3] + [TR_T, SIY], ["Siyaset"])) == ["Gümüş", "Dolar ve faiz", "Talep ve arz", "Siyaset"],
        "Türkiye korunan konularda değilse Siyaset için çıkarılabilir")
kontrol(yorum.haber_kirp(HB, ["Siyaset", "Türkiye"]) == HB and konular(yorum.haber_kirp(HB + [SIY], "Siyaset"))[-1] == "Siyaset",
        "4 maddede kırpma yok; tek konu (eski çağrı) hâlâ çalışır")
# yz_yorum
os.environ["ANTHROPIC_API_KEY"] = "sahte"
try:
    def _calistir(haberler, girdi, gel, yz_=None):
        cagri.clear()
        global yanit
        yanit = {**copy.deepcopy(yz_ or yorum.ORNEK_YORUM), "haberler": haberler}
        yorum._cagir = lambda *a, **k: (cagri.append(1), (_json.dumps(yanit, ensure_ascii=False), {"usage": {}}))[1]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            son = yorum.yz_yorum(girdi, gel)
        return son, out.getvalue()
    Z = {B_Z: True, "turkiye_kayda_deger": ["TÜİK enflasyon verisi"], "dolar_tl_haftalik_degisim_yuzde": 0.3, "bugun": "2026-11-08"}
    Y = {B_Y: True, "dolar_tl_haftalik_degisim_yuzde": 0.4, "bugun": "2026-10-18"}
    sonuc, out = _calistir(copy.deepcopy(HB), Z, G_TUIK)
    kontrol(len(cagri) == 1 and "::warning::Türkiye maddesi haftanın gelişmelerinde eksik" in out and "TÜİK enflasyon verisi" in out
            and len(sonuc["haberler"]) == 4 and "(yedek" not in out,
            "kayda değer gelişme varken madde yoksa yalnız uyarı (nedeniyle), yeniden istek yok, yorum ve sayfa çıkar")
    sonuc, out = _calistir(copy.deepcopy(HB) + [TR_H], Z, G_TUIK)
    kontrol(len(cagri) == 1 and "::warning::Türkiye" not in out
            and "yer aldı (zorunlu; madde: haber; TÜİK enflasyon verisi; haftalık dolar/TL %+0,30)" in out
            and konular(sonuc["haberler"]) == ["Gümüş", "Dolar ve faiz", "Talep ve arz", "Türkiye"],
            "zorunluyken 5. sıradaki Türkiye maddesi kırpmada korunur; bilgi satırında maddenin türü")
    sonuc, out = _calistir(copy.deepcopy(HB[:3]) + [{"konu": "Türkiye", "metin": "TCMB faiz kararını ay ortasında açıklayacak.",
                                                      "kaynak": "ornek-ajans.com"}], Z,
                           {**G_TUIK, "metin": G_TUIK["metin"].replace("## 5.", "Takvim: TCMB faiz kararını ay ortasında açıklayacak. "
                                                                     "(kaynak: ornek-ajans.com)\n## 5.", 1)})
    kontrol("::warning::Türkiye maddesi" in out and "takvimi anlatıyor" in out, "K6: zorunlu haftada takvim maddesi çıkarsa uyarı")
    sonuc, out = _calistir(copy.deepcopy(HB), Y, ORN)
    kontrol(len(cagri) == 1 and "::warning::Türkiye" not in out and konular(sonuc["haberler"]) == konular(HB)
            and "Türkiye maddesi bu hafta yer bulmadı (yedek; kayda değer gelişme yoktu; haftalık dolar/TL %+0,40)." in out,
            "yedekte 4 madde doluysa Türkiye girmez: uyarı yok, bilgi satırında neden ve haftalık kur")
    sonuc, out = _calistir(copy.deepcopy(HB) + [TR_H], Y, ORN)
    kontrol("::warning::Türkiye" not in out and "yer bulmadı (yedek" in out and konular(sonuc["haberler"]) == konular(HB),
            "yedekte 5. sıradaki sıradan kur maddesi kırpmada korunmaz")
    sonuc, out = _calistir(copy.deepcopy(HB[:3]) + [TR_T], {B_Y: True, "bugun": "2026-10-18"}, GT)
    kontrol("Türkiye maddesi bu hafta yer buldu (yedek; madde: takvim; kayda değer gelişme yoktu; haftalık dolar/TL bilinmiyor" in out
            and "::warning::Türkiye" not in out and konular(sonuc["haberler"])[-1] == "Türkiye",
            "yedek takvim 4. madde olarak girerse bilgi satırı 'yer buldu (yedek; madde: takvim'")
    sonuc, out = _calistir(copy.deepcopy(HB), {B_Y: True, "bugun": "2026-11-08"}, GT)
    kontrol("::warning::Türkiye: bu hafta TÜİK enflasyon verisi vardı" in out and "tarama olayı kaçırdı" in out
            and "yer bulmadı (yedek" in out, "olay haftasında özette yalnız takvim satırı varsa uyarı (tarama olayı kaçırdı), madde yedek")
    # #58 (eski K9): olay haftasında yalnız sıradan kur satırı varsa artık zorunlu; "tarama kaçırdı" uyarısı yok
    bay9 = yorum.turkiye_bayraklari(dg(ORN, kur_yuzde=0.4, bugun=TUIK_G))
    z9 = {**bay9, "dolar_tl_haftalik_degisim_yuzde": 0.4, "bugun": "2026-11-08"}
    sonuc, out = _calistir(copy.deepcopy(HB), z9, ORN)
    kontrol(bay9 == {B_Z: True, "turkiye_kayda_deger": ["TÜİK enflasyon verisi"]} and "tarama olayı kaçırdı" not in out
            and "::warning::Türkiye maddesi haftanın gelişmelerinde eksik" in out and len(cagri) == 1,
            "#58 (eski K9): TÜİK haftasında yalnız kur satırı: zorunlu bayrağı; madde yoksa eksik uyarısı, kaçırdı uyarısı yok")
    sonuc, out = _calistir(copy.deepcopy(HB[:3]) + [TR_H], z9, ORN)
    kontrol("::warning::Türkiye" not in out and "yer aldı (zorunlu; madde: haber; TÜİK enflasyon verisi" in out
            and konular(sonuc["haberler"])[-1] == "Türkiye",
            "#58: TÜİK haftasında kur satırından yazılan Türkiye maddesi zorunluluğu karşılar, uyarı yok")
    # olay haftasında Türkiye bölümünde yalnız "Bu hafta: bulunamadı": yedek, bayrak yok, kaçırdı uyarısı
    bay_b = yorum.turkiye_bayraklari(dg(G_BULUNAMADI, kur_yuzde=0.4, bugun=TUIK_G))
    sonuc, out = _calistir(copy.deepcopy(HB), {**bay_b, "dolar_tl_haftalik_degisim_yuzde": 0.4, "bugun": "2026-11-08"},
                           G_BULUNAMADI)
    kontrol(bay_b == {} and "::warning::Türkiye: bu hafta TÜİK enflasyon verisi vardı" in out and "tarama olayı kaçırdı" in out
            and "::warning::Türkiye maddesi" not in out and "yer bulmadı (yedek" in out,
            "#58: olay haftasında Türkiye bölümü 'bulunamadı' ise yedek + 'tarama olayı kaçırdı' uyarısı")
    sonuc, out = _calistir(copy.deepcopy(HB), {B_Y: True, "bugun": "2027-12-05"}, GT)
    kontrol("::warning::Olay takvimi bakımı (Türkiye maddesi)" in out, "TCMB liste kapsamı bitince bakım uyarısı günlüğe düşer")
    sonuc, out = _calistir(copy.deepcopy(HB), {B_Y: True, "bugun": "2026-11-29"}, GT)
    kontrol("bakımı" not in out, "liste sonu uzaksa bakım uyarısı yok")
    sonuc, out = _calistir(copy.deepcopy(HB), {B_Z: True, "dolar_tl_haftalik_degisim_yuzde": -1.2, "bugun": "2026-10-18",
                                               "turkiye_kayda_deger": ["dolar/TL'de belirgin haftalık hareket"]}, ORN)
    kontrol("::warning::Türkiye maddesi" in out and "%-1,20" in out, "kur eşiği aşıldığı hafta Türkiye maddesi yoksa uyarı")
    # siyasi + Türkiye
    GST = {**G_TUIK, "metin": G_TUIK["metin"] + "\n## 5. Siyaset\nABD yönetimi yeni gümrük vergilerini açıkladı (05.11). (kaynak: ornek-ajans.com)"}
    sonuc, out = _calistir(copy.deepcopy(HB) + [SIY, TR_H], {"siyasi_gelisme_var": True, **Z}, GST, yz)
    kontrol(len(cagri) == 1 and "::warning::Siyasi" not in out and "::warning::Türkiye" not in out
            and konular(sonuc["haberler"]) == ["Gümüş", "Dolar ve faiz", "Siyaset", "Türkiye"],
            "kayda değer Türkiye ve siyasi madde birlikte zorunlu: 6 maddeden ikisi de korunur, 4 madde")
    sonuc, out = _calistir(copy.deepcopy(HB) + [SIY, TR_H], {"siyasi_gelisme_var": True, **Y}, GST, yz)
    kontrol("::warning::Siyasi" not in out and "::warning::Türkiye" not in out and "yer bulmadı (yedek" in out
            and konular(sonuc["haberler"]) == ["Gümüş", "Dolar ve faiz", "Talep ve arz", "Siyaset"],
            "yedekte 6 maddeden Siyaset korunur, Türkiye korunmaz")
    zs = yorum.turkiye_bayraklari(dg(G_tr, kur_yuzde=0.2, bugun=BOS_G))
    sonuc, out = _calistir(copy.deepcopy(HB[:3]) + [TR_S], {"siyasi_gelisme_var": True, **zs, "bugun": "2026-11-29"}, G_tr, yz_tr)
    kontrol(zs.get(B_Z) and B_2 not in zs and len(cagri) == 1 and "::warning::Türkiye" not in out and "::warning::Siyasi" not in out
            and yorum.siyaset_eksikleri(yz_tr, sonuc["haberler"], G_tr) == [],
            "olaysız haftada Türkiye'deki siyasi gelişmeyi anlatan Türkiye maddesi iki zorunluluğu birden karşılar")
    # K10: ABD siyaseti + Türkiye siyaseti + PPK aynı hafta: sayfada tek Türkiye maddesi, Dolar ve faiz düşmüyor
    G_K10S = {**G_K10, "metin": G_K10["metin"] + "\n## 5. Siyaset\nABD yönetimi yeni gümrük vergilerini açıkladı (21.10). (kaynak: ornek-ajans.com)"}
    zk = {"siyasi_gelisme_var": True, **yorum.turkiye_bayraklari(dg(G_K10S, kur_yuzde=0.2, bugun=PPK_G)),
          "dolar_tl_haftalik_degisim_yuzde": 0.2, "bugun": "2026-10-25"}
    sonuc, out = _calistir(copy.deepcopy(HB) + [SIY, TR_K], zk, G_K10S, yz)
    kontrol(len(cagri) == 1 and "::warning::Siyasi" not in out and "::warning::Türkiye" not in out
            and konular(sonuc["haberler"]) == ["Gümüş", "Dolar ve faiz", "Siyaset", "Türkiye"]
            and sum(k == "Türkiye" for k in konular(sonuc["haberler"])) == 1,
            "K10: ABD + Türkiye siyaseti + PPK: tek Türkiye maddesi (TCMB), Siyaset korunur, Dolar ve faiz düşmez, uyarı yok")
    zk2 = {"siyasi_gelisme_var": True, **yorum.turkiye_bayraklari(dg(G_K10, kur_yuzde=0.2, bugun=PPK_G)),
           "dolar_tl_haftalik_degisim_yuzde": 0.2, "bugun": "2026-10-25"}
    for madde, ad in ((TR_K, "TCMB"), (TR_S, "siyasi")):
        sonuc, out = _calistir(copy.deepcopy(HB[:3]) + [madde], zk2, G_K10, yz_tr)
        kontrol("::warning::Siyasi" not in out and "::warning::Türkiye" not in out and konular(sonuc["haberler"])[-1] == "Türkiye",
                f"K10: PPK + Türkiye siyaseti haftasında {ad} maddesi seçilse de kabul (siyasi vade metninde), uyarı yok")
    yz_yok = copy.deepcopy(yorum.ORNEK_YORUM)
    yz_yok["kisa"]["durum"] = "Ons haftayı yükselişle kapattı; gram fiyat da yükseldi."
    yz_yok["orta"]["durum"] = "Faiz beklentileri ve kur gram fiyatta belirleyici olmayı sürdürdü."
    yz_yok["kisa"]["izlenecek"] = yz_yok["orta"]["izlenecek"] = "Ons, kur"
    sonuc, out = _calistir(copy.deepcopy(HB[:3]) + [TR_K], zk2, G_K10, yz_yok)
    kontrol("::warning::Siyasi gelişme yorumda eksik" in out and "Türkiye'deki siyasi" not in out,
            "K10: siyasi gelişme vade metninde de yoksa yalnız vade eksiği uyarılır (haber maddesi istenmez)")
    # #58 (eski K11): PPK haftasında yalnız "Fed'in faiz kararı sonrası dolar/TL" satırı varsa artık zorunlu
    bay11 = yorum.turkiye_bayraklari(dg(G_FED, kur_yuzde=0.3, bugun=PPK_G))
    sonuc, out = _calistir(copy.deepcopy(HB), {**bay11, "dolar_tl_haftalik_degisim_yuzde": 0.3, "bugun": "2026-10-25"}, G_FED)
    kontrol(bay11.get(B_Z) is True and bay11["turkiye_kayda_deger"] == ["TCMB faiz kararı"] and "tarama olayı kaçırdı" not in out
            and "::warning::Türkiye maddesi haftanın gelişmelerinde eksik" in out,
            "#58 (eski K11): PPK haftasında Fed satırı → zorunlu; madde yoksa eksik uyarısı, kaçırdı uyarısı yok")
    # K12: Türkiye siyasi gelişmesi + kur şoku aynı hafta; model kur maddesini seçerse siyasi haber maddesi istenmez
    zk3 = {"siyasi_gelisme_var": True, **yorum.turkiye_bayraklari(dg(G_tr, kur_yuzde=1.4, bugun=BOS_G)),
           "dolar_tl_haftalik_degisim_yuzde": 1.4, "bugun": "2026-11-29"}
    kontrol(zk3.get("turkiye_kayda_deger") == ["kuru etkileyen Türkiye siyasi gelişmesi", "dolar/TL'de belirgin haftalık hareket"],
            "K12: Türkiye siyasi gelişmesi ve kur şoku aynı hafta kayda değer")
    sonuc, out = _calistir(copy.deepcopy(HB[:3]) + [TR_H], zk3, G_tr, yz_tr)
    kontrol("::warning::Siyasi" not in out and "::warning::Türkiye" not in out and konular(sonuc["haberler"])[-1] == "Türkiye",
            "K12: kur maddesi seçilirse siyasi haber maddesi istenmez (siyasi vade metninde), uyarı yok")
    kontrol("Siyasi gelişme yorumda yer aldı (vade metni; haber maddesi tek Türkiye maddesine bırakıldı)." in out
            and "(haber maddesi ve vade metni)" not in out, "K15: K12 atlamasında günlük satırı doğru (yalnız vade metni)")
    sonuc, out = _calistir(copy.deepcopy(HB[:3]) + [TR_S], zk3, G_tr, yz_tr)
    kontrol("Siyasi gelişme yorumda yer aldı (haber maddesi ve vade metni)." in out and "bırakıldı" not in out,
            "K15: Türkiye maddesi siyasi gelişmeyi anlatırsa günlükte 'haber maddesi ve vade metni'")
    sonuc, out = _calistir(copy.deepcopy(HB[:3]) + [TR_H], zk3, G_tr, yz_yok)
    kontrol("::warning::Siyasi gelişme yorumda eksik" in out and "Türkiye'deki siyasi" not in out,
            "K12: siyasi gelişme vade metninde de yoksa yalnız vade eksiği uyarılır")
    zk4 = {**zk3, "turkiye_kayda_deger": ["kuru etkileyen Türkiye siyasi gelişmesi"], "dolar_tl_haftalik_degisim_yuzde": 0.2}
    sonuc, out = _calistir(copy.deepcopy(HB[:3]) + [TR_H], zk4, G_tr, yz_tr)
    kontrol("Türkiye'deki siyasi gelişmeyi anlatan madde yok" in out, "kur şoku yoksa Türkiye siyasi maddesi yine istenir")
    # oy günü (Ö3)
    TR_SECIM = {"konu": "Türkiye", "metin": "Seçim öncesi kur dalgalandı.", "kaynak": "ornek-ajans.com"}
    TR_KUR = {"konu": "Türkiye", "metin": "TCMB faiz kararını ay ortasında açıklayacak.", "kaynak": "ornek-ajans.com"}
    G_oyg = {**G_oy, "oy_gunu": True}
    bay = yorum.turkiye_bayraklari(dg(G_oyg, oy_gunu=True, bugun=BOS_G))
    sonuc, out = _calistir(copy.deepcopy(HB[:3]) + [TR_SECIM], {"turkiye_oy_gunu": True, **bay, "bugun": "2026-11-29"}, G_oyg)
    kontrol(bay.get(B_Y) and len(cagri) == 1 and "Türkiye" not in konular(sonuc["haberler"]) and len(sonuc["haberler"]) == 3
            and "::warning::Türkiye maddesi" not in out and "yer bulmadı (yedek" in out,
            "oy gününde seçim maddesi atılır; kayda değer gelişme yok, yedek: uyarı yok, bilgi satırı")
    sonuc, out = _calistir(copy.deepcopy(HB[:3]) + [TR_KUR], {"turkiye_oy_gunu": True, **bay, "bugun": "2026-11-29"}, G_oyg)
    kontrol(konular(sonuc["haberler"])[-1] == "Türkiye" and "::warning::Türkiye maddesi" not in out and "yer buldu (yedek" in out,
            "oy gününde TCMB takvim maddesi yedek olarak girer")
    G_oy_tr = {**G_tr, "oy_gunu": True}
    bay = yorum.turkiye_bayraklari(dg(G_oy_tr, oy_gunu=True, kur_yuzde=0.2, bugun=BOS_G))
    sonuc, out = _calistir(copy.deepcopy(HB), {"turkiye_oy_gunu": True, **bay, "bugun": "2026-11-29"}, G_oy_tr)
    kontrol(B_Z not in bay and "::warning::Türkiye maddesi" not in out, "Ö3: oy gününde Türkiye siyasi gelişmesi varken madde yoksa uyarı yok")
finally:
    yorum._cagir = eski_cagir
    if eski_anahtar is None:
        os.environ.pop("ANTHROPIC_API_KEY", None)
    else:
        os.environ["ANTHROPIC_API_KEY"] = eski_anahtar

print(f"test_pazar: {gecen} sınama geçti")
