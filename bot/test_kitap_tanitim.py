# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""bot/kitap_tanitim.py sınaması: takvim (tarih → sayı), ses ve müzik planı, okuma metni, önceden kayıtlı ses (canlı
seslendirme yok, yedek yol), açıklama, paylaşım sırası ve hata yolları, günlük sınır muafiyeti (sinir.KITAP_TANITIM_MUAF;
28 Aralık akşam özeti hikâyesiyle gider), iş akışı adımlarının korumaları, telif satırı.
Yayında tanıtımı (Rıdvan, 14 Aralık 2026 16:26): 1, 9, 16, 23 Ocak 2027 takvimi ve türü, Aralık planının DEĞİŞMEDİĞİ (sabit
beklenen değer), yayında planı, "yalnız 2027 baskısı yayındaysa", okuma ve açıklama kuralları, bölüm/sayfa sayısının PDF'le
uyumu, onaylı kaydın okumayla uyumu, sınır muafiyeti yalnız bu günler, şablonda taşma yok, önizleme iş akışı."""
import array
import contextlib
import re
import subprocess
import hashlib
import io
import json
import os
import sys
import tempfile
import wave
from datetime import date, datetime, timezone
from pathlib import Path

os.environ["KITAP_ARA_SN"] = "0"
os.environ["KITAP_YENIDEN_SN"] = "0"
os.environ["KITAP_OKUMA_ARA_SN"] = "0"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kitap_tanitim as kt  # noqa: E402
import main  # noqa: E402
import rapor  # noqa: E402
import rehber_pdf  # noqa: E402
import ses  # noqa: E402
import sinir  # noqa: E402
import vitrin  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
TR = kt.TR
gecen = 0


def esit(a, b, ad):
    global gecen
    assert a == b, f"{ad}: beklenen {b!r}, gelen {a!r}"
    gecen += 1


# ---------------------------------------------------------------- takvim
esit(kt.GUNLER, {date(2026, 12, 12): 20, date(2026, 12, 19): 13, date(2026, 12, 26): 6, date(2026, 12, 28): 4},
     "günler ve geri sayım")
for g, n in kt.GUNLER.items():
    esit((kt.CIKIS - g).days, n, f"{g}: sayı 1 Ocak 2027'ye kalan gün")
esit([g.weekday() for g in sorted(kt.GUNLER)], [5, 5, 5, 0], "üç cumartesi ve 28 Aralık pazartesi")
sabah = lambda g, s=9, d=20: datetime(g.year, g.month, g.day, s, d, tzinfo=TR)  # noqa: E731
esit(kt.bugun("hafta", sabah(date(2026, 12, 12))), 20, "12 Ara haftalık özet çalıştırması taşır")
esit(kt.bugun("reels", sabah(date(2026, 12, 28))), 4, "28 Ara sabah Reels'i çalıştırması taşır")
esit(kt.bugun("post", sabah(date(2026, 12, 28), 19)), None, "28 Ara akşam özeti taşımaz")
esit(kt.bugun("yorum", sabah(date(2026, 12, 13))), None, "pazar yorumu taşımaz")
esit(kt.bugun("hafta", sabah(date(2026, 12, 5))), None, "takvim dışı cumartesi")
esit(kt.bugun("reels", sabah(date(2026, 12, 14))), None, "takvim dışı pazartesi")
esit(kt.bugun("hafta", sabah(date(2027, 1, 2))), None, "çıkıştan sonra yok")
kt.KITAP_TANITIM = False
esit([kt.bugun(t, sabah(g)) for g, t in ((date(2026, 12, 12), "hafta"), (date(2026, 12, 28), "reels"))], [None, None],
     "KITAP_TANITIM = False: hiçbir gün")
kt.KITAP_TANITIM = True

# ---------------------------------------------------------------- yayında takvimi (Rıdvan, 14 Aralık 2026 16:26)
OCAK = [date(2027, 1, 1), date(2027, 1, 9), date(2027, 1, 16), date(2027, 1, 23)]
esit(kt.YAYINDA_GUNLER, {OCAK[0]: "reels", OCAK[1]: "hafta", OCAK[2]: "hafta", OCAK[3]: "hafta"},
     "yayında günleri: 1 Ocak sabah Reels'i, 9-16-23 Ocak haftalık özet")
esit([g.weekday() for g in OCAK], [4, 5, 5, 5], "1 Ocak cuma, öbürleri cumartesi")
esit(set(kt.GUNLER) & set(kt.YAYINDA_GUNLER), set(), "Aralık ve yayında takvimleri ayrı")
esit([kt.gun_turu(g) for g in (date(2026, 12, 12), OCAK[0], date(2027, 1, 2))], ["geri", kt.YAYINDA, None], "gün türü")
BASKI_2027 = {"tarih": date(2027, 1, 1), "dosya": "gumus-rehberi-2027.pdf"}
asil_baski = rehber_pdf.yayindaki_baski
rehber_pdf.yayindaki_baski = lambda g: BASKI_2027 if g >= date(2027, 1, 1) else None


def sessiz(f, *a, **k):
    """(dönüş, stdout, stderr)"""
    with contextlib.redirect_stdout(io.StringIO()) as o, contextlib.redirect_stderr(io.StringIO()) as e:
        r = f(*a, **k)
    return r, o.getvalue(), e.getvalue()


esit(sessiz(kt.bugun, "reels", sabah(OCAK[0]))[0], kt.YAYINDA, "1 Ocak sabah Reels'i çalıştırması taşır")
for g in OCAK[1:]:
    esit(sessiz(kt.bugun, "hafta", sabah(g))[0], kt.YAYINDA, f"{g} haftalık özet çalıştırması taşır")
for tur, g, ad in (("post", OCAK[0], "1 Ocak akşam özeti"), ("ay", OCAK[0], "1 Ocak aylık özet"),
                   ("hafta", date(2027, 1, 2), "2 Ocak cumartesi (takvim dışı)"), ("hafta", date(2027, 1, 30), "30 Ocak"),
                   ("reels", date(2027, 1, 4), "4 Ocak pazartesi"), ("yorum", date(2027, 1, 10), "10 Ocak pazar"),
                   ("reels", OCAK[1], "9 Ocak'ta sabah Reels'i türü"), ("hafta", OCAK[0], "1 Ocak'ta haftalık türü")):
    r, o, e = sessiz(kt.bugun, tur, sabah(g, 19 if tur == "post" else 9))
    esit((r, o, e), (None, "", ""), f"{ad}: taşımaz, uyarı yok")
esit([kt.olagan_hedef(g).strftime("%H:%M") for g in OCAK], ["09:55"] * 4, "olağan paylaşımın hedef saati 09:55")
kt.KITAP_TANITIM = False
esit([sessiz(kt.bugun, t, sabah(g))[0] for g, t in kt.YAYINDA_GUNLER.items()], [None] * 4, "KITAP_TANITIM = False: yayında da yok")
kt.KITAP_TANITIM = True
# Güvenlik: yalnız 2027 baskısı o gün gerçekten yayındaysa (Rıdvan "dur" derse baskı yayından kalkar)
for ad, sahte in (("baskı yok", lambda g: None), ("eski baskı", lambda g: {"tarih": date(2026, 1, 1), "dosya": "x.pdf"}),
                  ("okunamadı", lambda g: (_ for _ in ()).throw(RuntimeError("bozuk")))):
    rehber_pdf.yayindaki_baski = sahte
    r, o, e = sessiz(kt.bugun, "hafta", sabah(OCAK[1]))
    esit(r, None, f"yayında değil ({ad}): kitap günü sayılmaz")
    esit((o, "::warning::" in e), ("", True), f"yayında değil ({ad}): çıktı boş, uyarı stderr'de (paylas.yml stdout okur)")
rehber_pdf.yayindaki_baski = asil_baski
esit(kt.kitap_yayinda(date(2027, 1, 1)), True, "depodaki 2027 baskısı 1 Ocak'ta yayında (BASKILAR + dosya)")
esit(sessiz(kt.kitap_yayinda, date(2026, 12, 31))[0], False, "31 Aralık'ta yayında değil")
rehber_pdf.yayindaki_baski = lambda g: BASKI_2027 if g >= date(2027, 1, 1) else None

# ---------------------------------------------------------------- ses ve müzik planı (belirlenimli)
# Aralık planı DEĞİŞMEZ (19, 26, 28 Aralık'ın onaylı ses kayıtları bu planla okundu; 14 Aralık 2026'daki çıktı):
ARALIK_PLANI = {date(2026, 12, 12): {"sayi": 20, "ses": "Orus", "muzik": "daybreak"},
                date(2026, 12, 19): {"sayi": 13, "ses": "Sulafat", "muzik": "autumn"},
                date(2026, 12, 26): {"sayi": 6, "ses": "Sulafat", "muzik": "pearl"},
                date(2026, 12, 28): {"sayi": 4, "ses": "Orus", "muzik": "motivate"}}
esit(kt.aralik_plani(), ARALIK_PLANI, "Aralık planı değişmedi (sabit beklenen değer)")
esit({g: kt.plan()[g] for g in kt.GUNLER}, ARALIK_PLANI, "birleşik planda Aralık günleri aynı")
esit(kt._tohum(), int(hashlib.sha256(b"kitap-tanitim|2026-12-12,2026-12-19,2026-12-26,2026-12-28").hexdigest(), 16),
     "Aralık tohumu yalnız Aralık tarihlerinden")
_yg = dict(kt.YAYINDA_GUNLER)
kt.YAYINDA_GUNLER[date(2027, 1, 30)] = "hafta"   # yayında takvimi değişse de Aralık planı değişmez
esit(kt.aralik_plani(), ARALIK_PLANI, "yayında takvimi Aralık planını etkilemez")
kt.YAYINDA_GUNLER.clear()
kt.YAYINDA_GUNLER.update(_yg)
esit(sorted(kt.plan()), sorted(kt.GUNLER) + OCAK, "plan: Aralık + yayında günleri")
cli = subprocess.run([sys.executable, str(KOK / "bot" / "kitap_tanitim.py"), "plan", "--takvim", "aralik"],
                     capture_output=True, text=True, check=True).stdout
esit(cli, "2026-12-12\tCmt\t20\tOrus\tdaybreak\n2026-12-19\tCmt\t13\tSulafat\tautumn\n"
          "2026-12-26\tCmt\t6\tSulafat\tpearl\n2026-12-28\tPzt\t4\tOrus\tmotivate\n",
     "plan --takvim aralik çıktısı 14 Aralık'takiyle aynı (ses-ornek.yml varsayılanı)")
YAYINDA_PLANI = {OCAK[0]: {"sayi": None, "ses": "Orus", "muzik": "daybreak"},
                 OCAK[1]: {"sayi": None, "ses": "Sulafat", "muzik": "motivate"},
                 OCAK[2]: {"sayi": None, "ses": "Sulafat", "muzik": "pearl"},
                 OCAK[3]: {"sayi": None, "ses": "Orus", "muzik": "autumn"}}
esit(kt.yayinda_plani(), YAYINDA_PLANI, "yayında planı (önizlemede Rıdvan'a gösterilen)")
yp = kt.yayinda_plani()
ym = [yp[g]["muzik"] for g in OCAK]
esit((len(set(ym)), all(a != b for a, b in zip(ym, ym[1:]))), (4, True), "yayında: dört ayrı parça, art arda aynı yok")
esit(set(ym) <= set(kt.PLAN_MUZIKLER), True, "yayında: parçalar havuzdan")
esit(sorted(yp[g]["ses"] for g in OCAK), ["Orus", "Orus", "Sulafat", "Sulafat"], "yayında: iki ses de (ikişer kez)")
for g in OCAK:
    esit(yp[g]["muzik"] != kt.olagan_muzik(g), True, f"{g}: önceki olağan paylaşımla aynı parça değil")
esit(kt.olagan_muzik(OCAK[0]) is not None, True, "1 Ocak sabah Reels'inin havuz parçası okunuyor (cuma, tür reels)")
cli = subprocess.run([sys.executable, str(KOK / "bot" / "kitap_tanitim.py"), "plan", "--takvim", "yayinda"],
                     capture_output=True, text=True, check=True).stdout.splitlines()
esit([x.split("\t")[0] for x in cli], [g.isoformat() for g in OCAK], "plan --takvim yayinda: yalnız yayında günleri")
esit({x.split("\t")[2] for x in cli}, {"yayında"}, "plan --takvim yayinda: sayı sütunu 'yayında'")
pl = kt.aralik_plani()
esit(pl, kt.aralik_plani(), "plan her çağrıda aynı")
muzikler = [pl[g]["muzik"] for g in sorted(pl)]
sesler = [pl[g]["ses"] for g in sorted(pl)]
esit(all(a != b for a, b in zip(muzikler, muzikler[1:])), True, "art arda aynı müzik yok")
esit(len(set(muzikler)), 4, "dört günde dört ayrı parça")
esit(set(muzikler) <= set(kt.PLAN_MUZIKLER), True, "parçalar havuzdan")
esit(set(sesler), {"Sulafat", "Orus"}, "iki ses de en az bir kez")
for g in pl:
    esit(pl[g]["muzik"] != kt.olagan_muzik(g), True, f"{g}: önceki olağan paylaşımla aynı parça değil")
esit(kt.uslup("Orus"), ses.USLUP_ERKEK, "Orus erkek üslubu")
esit(kt.uslup("Sulafat"), ses.USLUP, "Sulafat rehber üslubu")

# ---------------------------------------------------------------- okuma metni (14:36 önlemi)
for n in kt.GUNLER.values():
    o = kt.okuma(n)
    esit(len(o), 4, f"{n}: dört sahne")
    tum = " ".join(o)
    esit(any(c.isdigit() for c in tum), False, f"{n}: okumada rakam yok (sayılar yazıyla)")
    esit(":" in tum, False, f"{n}: iki nokta üst üste yok")
    esit("." not in tum.replace(". ", " ").rstrip("."), True, f"{n}: site adı noktalı değil")
    esit("link" in tum.lower() or "pdf" in tum.lower() or ".com" in tum, False, f"{n}: link bio, PDF, .com okunmaz")
    esit(f"{ses.sayi_yazi(n)} gün kaldı" in o[0], True, f"{n}: sayı yazıyla")
esit("günlük gümüş nokta kom" in kt.okuma(20)[3], True, "site okunuşu")
esit("pi di ef" in kt.okuma(20)[1], True, "PDF okunuşu")
esit(kt.okuma(20), ["Gümüş uzmanlık kitabının iki bin yirmi yedi baskısına yirmi gün kaldı.",
                    "On üç bölüm, yetmiş altı sayfa. Ücretsiz pi di ef.",
                    "Onstan pariteye, külçeden kuyumcu fiyatına. Her rakam iki bağımsız kaynaktan doğrulandı.",
                    "Bir Ocak'ta, günlük gümüş nokta kom adresinde. Bağlantı profilde."], "Aralık okuması değişmedi")

# yayında okuması: Aralık'ın kuralları
oy = kt.okuma_yayinda()
tum = " ".join(oy)
esit(len(oy), 4, "yayında: dört sahne (SAHNE_EN_AZ ile aynı)")
esit(any(c.isdigit() for c in tum), False, "yayında: okumada rakam yok")
esit(":" in tum, False, "yayında: iki nokta üst üste yok")
esit("." not in tum.replace(". ", " ").rstrip("."), True, "yayında: site adı noktalı değil")
esit("link" in tum.lower() or "pdf" in tum.lower() or ".com" in tum or "#" in tum, False, "yayında: link bio, PDF, .com, etiket okunmaz")
esit(any(y in tum.lower() for y in kt.YASAK + ("uzman olacaksınız", "en güncel")), False, "yayında: üstünlük iddiası ve model adı yok")
esit("kaldı" in tum or "Bir Ocak" in tum, False, "yayında: geri sayım kalıntısı yok")
esit(oy[0], "Gümüş uzmanlık kitabının iki bin yirmi yedi baskısı yayında.", "yayında: 1. sahne")
esit(oy[1:3], kt.okuma(20)[1:3], "yayında: 2. ve 3. sahne Aralık'la aynı")
esit(oy[3], "Günlük gümüş nokta kom adresinden indirebilirsiniz. Bağlantı profilde.", "yayında: 4. sahne")
esit(f"{ses.sayi_yazi(kt.BOLUM).capitalize()} bölüm, {ses.sayi_yazi(kt.SAYFA)} sayfa" in oy[1], True,
     "yayında: bölüm ve sayfa BOLUM/SAYFA'dan, yazıyla")
esit(all(len(c) <= 110 for c in oy), True, "yayında: kısa cümleler")
esit([kt.gun_okumasi(g) for g in (OCAK[0], date(2026, 12, 19))], [oy, kt.okuma(13)], "günün okuması takvimden")

# bölüm ve sayfa sayısı yayımlanan PDF'le aynı (PDF değişirse bu sınama yakalar; okuma ve açıklama BOLUM/SAYFA'dan)
pdf = rehber_pdf.YAYIN / "gumus-rehberi-2027.pdf"
try:
    import pypdf
    pdf_sayfa = len(pypdf.PdfReader(str(pdf)).pages)
except ImportError:
    pdf_sayfa = len(re.findall(rb"/Type\s*/Page(?!s)", pdf.read_bytes()))
esit(pdf_sayfa, kt.SAYFA, "SAYFA = yayımlanan 2027 PDF'inin sayfa sayısı")
esit(len(rehber_pdf.baski_bolumleri(kt.CIKIS)), kt.BOLUM, "BOLUM = 2027 baskısının bölüm sayısı")
esit(f"{kt.BOLUM} bölüm, {kt.SAYFA} sayfa" in main.KITAP_DUYURU[kt.CIKIS], True, "1 Ocak duyuru satırıyla aynı sayılar")


# ---------------------------------------------------------------- açıklama
for n in kt.GUNLER.values():
    for sesli in (True, False):
        a = kt.aciklama(n, sesli, '"Daybreak" (Meta Sound Collection)')
        t = main.aciklama_telif(a)
        esit(len(t) <= 2200, True, f"{n}: açıklama ≤ 2200 ({len(t)})")
        esit(main.ACIKLAMA_TELIF in t, True, f"{n}: telif satırı")
        esit(t.rstrip().splitlines()[-1], kt.HASHTAG, f"{n}: etiketler son satırda")
        esit(any(y in a.lower() for y in kt.YASAK), False, f"{n}: yasak söz yok")
        esit(a.startswith(f"📘 {n} gün kaldı: Gümüş uzmanlık kitabının 2027 baskısı"), True, f"{n}: ilk satır")
        esit(ses.ACIKLAMA_SATIRI in a, sesli, f"{n}: yapay zekâ satırı yalnız seslide")
        esit("Bilgi amaçlıdır, yatırım tavsiyesi değildir." in a, True, f"{n}: uyarı")
        esit("Müzik: " in a, True, f"{n}: Reels'te müzik künyesi")
    g = kt.aciklama(n, True, "x", gonderi=True)
    esit(ses.ACIKLAMA_SATIRI in g or "Müzik:" in g, False, f"{n}: gönderide yapay zekâ satırı ve müzik yok")
    esit(rapor.aciklamadan_ad({"caption": kt.aciklama(n, True, "x")}), "Kitap tanıtımı", f"{n}: raporda adıyla")
    esit(main.instagram_bugun_paylasildi({"tur": "post"}, simdi=sabah(date(2026, 12, 28), 19, 30),
                                         istek=lambda *a, **k: {"data": [{"id": "1", "caption": kt.aciklama(n, True, "x"),
                                                                          "timestamp": "2026-12-28T07:05:00+0000"}]}),
         None, f"{n}: kitap içeriği akşam özetinin çift paylaşım kilidine takılmaz")
esit(kt.aciklama(20, True, '"Daybreak" (Meta Sound Collection)'),
     "📘 20 gün kaldı: Gümüş uzmanlık kitabının 2027 baskısı 1 Ocak'ta gunlukgumus.com'da (link bio'da).\n\n"
     "13 bölüm, 76 sayfa, ücretsiz PDF. Onstan pariteye, külçeden kuyumcu fiyatına; her rakam iki bağımsız kaynaktan "
     "doğrulandı.\n\n" + ses.ACIKLAMA_SATIRI + "\nBilgi amaçlıdır, yatırım tavsiyesi değildir.\n"
     'Müzik: "Daybreak" (Meta Sound Collection)\n\n' + kt.HASHTAG, "Aralık açıklaması değişmedi")

# yayında açıklaması
ILK_Y = "📘 Gümüş uzmanlık kitabının 2027 baskısı yayında: 13 bölüm, 76 sayfa, ücretsiz PDF · gunlukgumus.com (link bio'da)"
for sesli in (True, False):
    a = kt.aciklama_yayinda(sesli, '"Daybreak" (Meta Sound Collection)')
    t = main.aciklama_telif(a)
    esit(len(t) <= 2200 and main.ig_uzunluk(t) <= 2200, True, f"yayında sesli={sesli}: açıklama ≤ 2200 ({len(t)})")
    esit(main.ACIKLAMA_TELIF in t, True, f"yayında sesli={sesli}: telif satırı")
    esit(t.rstrip().splitlines()[-1], kt.HASHTAG, f"yayında sesli={sesli}: etiketler son satırda")
    esit(any(y in a.lower() for y in kt.YASAK), False, f"yayında sesli={sesli}: yasak söz yok")
    esit(a.splitlines()[0], ILK_Y, f"yayında sesli={sesli}: ilk satır")
    esit(kt.IMZA in a.lower(), True, f"yayında sesli={sesli}: imza (çift paylaşım kilidi, rapor)")
    esit(ses.ACIKLAMA_SATIRI in a, sesli, f"yayında sesli={sesli}: yapay zekâ satırı yalnız seslide")
    esit("Bilgi amaçlıdır, yatırım tavsiyesi değildir." in a, True, f"yayında sesli={sesli}: uyarı")
    esit("Müzik: " in a, True, f"yayında sesli={sesli}: Reels'te müzik künyesi")
    esit("gün kaldı" in a or "1 Ocak'ta" in a, False, f"yayında sesli={sesli}: geri sayım kalıntısı yok")
g = kt.aciklama_yayinda(True, "x", gonderi=True)
esit(ses.ACIKLAMA_SATIRI in g or "Müzik:" in g, False, "yayında gönderisinde yapay zekâ satırı ve müzik yok")
esit(kt.aciklama_yayinda(True, "x"), ILK_Y + "\n\nOnstan pariteye, külçeden kuyumcu fiyatına; her rakam iki bağımsız "
     "kaynaktan doğrulandı.\n\n" + ses.ACIKLAMA_SATIRI + "\nBilgi amaçlıdır, yatırım tavsiyesi değildir.\nMüzik: x\n\n"
     + kt.HASHTAG, "yayında açıklaması (tam)")
esit(rapor.aciklamadan_ad({"caption": kt.aciklama_yayinda(True, "x")}), "Kitap tanıtımı", "yayında: raporda adıyla")
esit([kt.gun_aciklamasi(g_, True, "x") for g_ in (OCAK[2], date(2026, 12, 26))],
     [kt.aciklama_yayinda(True, "x"), kt.aciklama(6, True, "x")], "günün açıklaması takvimden")
for tur, g_, saat_ in (("reels", OCAK[0], 9), ("post", OCAK[0], 19), ("ay", OCAK[0], 13), ("hafta", OCAK[1], 9)):
    esit(main.instagram_bugun_paylasildi({"tur": tur}, simdi=sabah(g_, saat_, 50),
                                         istek=lambda *a, **k: {"data": [{"id": "1", "caption": kt.aciklama_yayinda(True, "x"),
                                                                          "timestamp": f"{g_.isoformat()}T07:05:00+0000"}]}),
         None, f"yayında içeriği {g_} {tur} çift paylaşım kilidine takılmaz")
sablon = (KOK / "templates" / "kitap.html").read_text(encoding="utf-8").lower()
esit(any(y in sablon for y in ("en iyi", "en kapsamlı", "uzman olursunuz", "claude", "gemini")), False,
     "şablonda yasak söz yok")


# ---------------------------------------------------------------- önceden kayıtlı ses: canlı seslendirme YOK
def canli_yasak(*a, **k):
    raise AssertionError("paylaşım günü canlı seslendirme çağrıldı")


ses.seslendir = canli_yasak
ses.rehber_seslendir = canli_yasak
ses.kisa_seslendir = canli_yasak
cagri = {}


def sahte_video(tur, veri, mp4, sure=7, seslendirme=None, muzik=None, muzik_baslangic=0.0):
    cagri.update(tur=tur, sure=sure, seslendirme=seslendirme, muzik=muzik, kare_sn=veri.get("kare_sn"),
                 sayi=veri.get("sayi"), yayinda=veri.get("yayinda"), parca=main._MUZIK["parca"])
    Path(mp4).write_bytes(b"mp4")
    return True


main.hareketli_video_uret = sahte_video
gorseller = []
main.gorsel_uret = lambda tur, veri, yol: gorseller.append((tur, veri.get("yayinda"))) or Path(yol).write_bytes(b"jpg")
rozet = []
vitrin.rozet_ekle = lambda mp4, y=None: rozet.append(y) or True
kt.muzik_sec = lambda gun: None   # sınamada müzik dosyası yok


def wav_yaz(yol, sn):
    with wave.open(str(yol), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(24000)
        w.writeframes(array.array("h", [0] * int(sn * 24000)).tobytes())


def kayit_kur(klasor, gun, n, ses_adi="Orus", bozuk=False):
    ks = [5.0, 4.0, 5.5, 5.75]
    wav = Path(klasor) / f"{kt.kayit_adi(gun)}.wav"
    wav_yaz(wav, sum(ks) + 0.05)
    bilgi = {"gun": gun.isoformat(), "sayi": n, "ses": ses_adi, "kare_sn": ks, "sure": sum(ks), "metin": kt.okuma(n),
             "sha256": hashlib.sha256(wav.read_bytes()).hexdigest()}
    if bozuk:
        bilgi["sha256"] = "0" * 64
    (Path(klasor) / f"{kt.kayit_adi(gun)}.json").write_text(json.dumps(bilgi), encoding="utf-8")


G = date(2026, 12, 12)
with tempfile.TemporaryDirectory() as d:
    sesk, cik = Path(d) / "ses", Path(d) / "kitap"
    sesk.mkdir()
    with contextlib.redirect_stdout(io.StringIO()) as out:
        meta = kt.hazirla(cik, G, sesk)   # kayıt yok
    esit(meta["seslendirme"], None, "kayıt yok: sessiz")
    esit(cagri["seslendirme"], None, "kayıt yok: yalnız müzik yolu")
    esit(cagri["kare_sn"], list(kt.SESSIZ_KARE_SN), "kayıt yok: sessiz sahne süreleri")
    esit(rozet, [], "kayıt yok: rozet yok")
    esit(ses.ACIKLAMA_SATIRI in meta["aciklama"], False, "kayıt yok: açıklamada yapay zekâ satırı yok")
    esit("::warning::" in out.getvalue(), True, "kayıt yok: uyarı yazılır")
    esit(json.loads((cik / "kitap.json").read_text(encoding="utf-8"))["sayi"], 20, "kitap.json yazıldı")
    esit(sorted(meta), sorted(["tur", "gun", "sayi", "dosya", "kapak", "kapak_ms", "gonderi", "aciklama", "aciklama_gonderi",
                               "seslendirme", "muzik"]), "Aralık kitap.json alanları değişmedi")

    kayit_kur(sesk, G, 20, bozuk=True)
    with contextlib.redirect_stdout(io.StringIO()):
        meta = kt.hazirla(cik, G, sesk)
    esit((meta["seslendirme"], cagri["seslendirme"]), (None, None), "bozuk kayıt (sha): yalnız müzik")

    kayit_kur(sesk, G, 13)   # başka sayının kaydı
    with contextlib.redirect_stdout(io.StringIO()):
        meta = kt.hazirla(cik, G, sesk)
    esit(meta["seslendirme"], None, "başka sayının kaydı: yalnız müzik")

    kayit_kur(sesk, G, 20)
    with contextlib.redirect_stdout(io.StringIO()):
        meta = kt.hazirla(cik, G, sesk)
    esit(meta["seslendirme"], "Orus", "onaylı kayıt: sesli")
    esit(Path(cagri["seslendirme"]).name, "ses-2026-12-12.wav", "onaylı kayıt kullanıldı")
    esit((cagri["kare_sn"], cagri["sure"]), ([5.0, 4.0, 5.5, 5.75], 20.25), "sahneler kaydın süreleriyle")
    esit(rozet, [kt.ROZET_Y], "sesli: rozet eklendi")
    esit(ses.ACIKLAMA_SATIRI in meta["aciklama"], True, "sesli: açıklamada yapay zekâ satırı")
    esit(ses.ACIKLAMA_SATIRI in meta["aciklama_gonderi"], False, "gönderi açıklamasında yapay zekâ satırı yok")

    def kirik(*a, **k):
        if k.get("seslendirme"):
            raise RuntimeError("ffmpeg")
        return sahte_video(*a, **k)
    main.hareketli_video_uret = kirik
    rozet.clear()
    with contextlib.redirect_stdout(io.StringIO()):
        meta = kt.hazirla(cik, G, sesk)
    esit((meta["seslendirme"], rozet), (None, []), "sesli video düşerse yalnız müzik, rozet yok")
    main.hareketli_video_uret = sahte_video
    esit(main._MUZIK["parca"], None, "olağan müzik seçimi geri bırakıldı")
    esit("yayinda" in kt._veri(20), False, "Aralık şablon verisi değişmedi (yayinda anahtarı yok)")


# ---------------------------------------------------------------- yayında: üretim, onaylı kayıt, güvenlik
def kayit_kur_y(klasor, tarih, ses_adi="Sulafat", **degis):
    ks = [5.0, 4.0, 5.5, 5.75]
    wav = Path(klasor) / f"{kt.kayit_adi(tarih)}.wav"
    wav_yaz(wav, sum(ks) + 0.05)
    bilgi = {"gun": tarih.isoformat(), "sayi": None, "ses": ses_adi, "kare_sn": ks, "sure": sum(ks),
             "metin": kt.okuma_yayinda(), "icerik": kt.YAYINDA, "bolum": kt.BOLUM, "sayfa": kt.SAYFA,
             "sha256": hashlib.sha256(wav.read_bytes()).hexdigest()}
    bilgi.update(degis)
    (Path(klasor) / f"{kt.kayit_adi(tarih)}.json").write_text(json.dumps(bilgi, ensure_ascii=False), encoding="utf-8")


GY = date(2027, 1, 9)
with tempfile.TemporaryDirectory() as d:
    sesk, cik = Path(d) / "ses", Path(d) / "kitap"
    sesk.mkdir()
    rozet.clear()
    gorseller.clear()
    with contextlib.redirect_stdout(io.StringIO()) as out:
        meta = kt.hazirla(cik, GY, sesk)   # kayıt yok
    esit((meta["seslendirme"], cagri["seslendirme"], rozet), (None, None, []), "yayında, kayıt yok: yalnız müzik, rozet yok")
    esit((meta["sayi"], meta["icerik"], cagri["yayinda"], cagri["sayi"]), (None, kt.YAYINDA, True, None),
         "yayında: şablona yayında verisi gider")
    esit(gorseller, [("kitap", True), ("kitap-gonderi", True)], "yayında: kapak ve gönderi görseli yayında şablonuyla")
    esit(meta["aciklama"].splitlines()[0], ILK_Y, "yayında: Reels açıklaması")
    esit((ses.ACIKLAMA_SATIRI in meta["aciklama"], "Müzik:" in meta["aciklama_gonderi"]), (False, False),
         "yayında, kayıt yok: yapay zekâ satırı yok; gönderide künye yok")
    esit("::warning::" in out.getvalue(), True, "yayında, kayıt yok: uyarı")

    kayit_kur_y(sesk, GY)
    with contextlib.redirect_stdout(io.StringIO()):
        meta = kt.hazirla(cik, GY, sesk)
    esit((meta["seslendirme"], Path(cagri["seslendirme"]).name), ("Sulafat", "ses-2027-01-09.wav"), "yayında: onaylı kayıt sesli")
    esit((rozet, ses.ACIKLAMA_SATIRI in meta["aciklama"]), ([kt.ROZET_Y], True), "yayında sesli: rozet ve yapay zekâ satırı")
    for ad, degis in (("başka sayfa sayısı", {"sayfa": kt.SAYFA + 2}), ("başka bölüm sayısı", {"bolum": kt.BOLUM + 1}),
                      ("eski metin", {"metin": kt.okuma_yayinda()[:3] + ["Başka bir cümle."]}),
                      ("geri sayım kaydı", {"icerik": None, "sayi": 4}), ("başka gün", {"gun": "2027-01-16"})):
        kayit_kur_y(sesk, GY, **degis)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            meta = kt.hazirla(cik, GY, sesk)
        esit((meta["seslendirme"], "::warning::" in out.getvalue()), (None, True), f"yayında, {ad}: kayıt kullanılmaz")
    kayit_kur_y(sesk, date(2026, 12, 12), icerik=None, sayi=20, metin=kt.okuma(20), bolum=None, sayfa=None)
    with contextlib.redirect_stdout(io.StringIO()):
        esit(kt.ses_kaydi(sesk, date(2026, 12, 12)) is not None, True, "Aralık kaydı eski biçimiyle yine geçer")

    # yayında değilse (Rıdvan "dur" dediyse) hiçbir şey üretilmez
    rehber_pdf.yayindaki_baski = lambda g: None
    kayit_kur_y(sesk, GY)
    cagri.clear()
    gorseller.clear()
    with contextlib.redirect_stdout(io.StringIO()) as out:
        meta = kt.hazirla(cik, GY, sesk)
    esit((meta, (cik / "kitap.json").exists(), cagri, gorseller), (None, False, {}, []),
         "yayında değil: video, görsel, kitap.json yok")
    esit("::warning::" in out.getvalue(), True, "yayında değil: uyarı")
    rehber_pdf.yayindaki_baski = lambda g: BASKI_2027 if g >= date(2027, 1, 1) else None


# ---------------------------------------------------------------- paylaşım: sıra, AI etiketi, hata yolları
class Sahte:
    """Instagram sahtesi. bozuk: kap kurulamayan türler; engel: media_publish'i yapıp ErisimEngeli dönen türler (içerik
    yine de çıkar); engel_cikmaz: ErisimEngeli dönen ve çıkmayan türler; okuma_hata: me/media'nın ilk kaç okuması hata."""
    def __init__(self, bozuk=(), var=(), engel=(), engel_cikmaz=(), okuma_hata=0):
        self.olay, self.bozuk, self.var = [], set(bozuk), list(var)
        self.engel, self.engel_cikmaz, self.okuma_hata = set(engel), set(engel_cikmaz), okuma_hata
        self.yayim, self.okuma = [], 0

    def __call__(self, yontem, yol, **p):
        if yol == "me/media":
            self.okuma += 1
            if self.okuma <= self.okuma_hata:
                raise RuntimeError("okunamadı")
            return {"data": self.var}
        if yol.endswith("/media"):
            tur = "hikaye" if p.get("media_type") == "STORIES" else ("reels" if p.get("media_type") == "REELS" else "gonderi")
            if tur in self.bozuk:
                raise RuntimeError(f"{tur} bozuk")
            self.olay.append((tur, p))
            return {"id": tur}
        if yol.endswith("media_publish"):
            tur = p["creation_id"]
            self.yayim.append(tur)
            if tur in self.engel or tur in self.engel_cikmaz:
                if tur in self.engel:   # Instagram paylaştı ama hata döndü
                    self.var.append({"id": "x", "caption": META["aciklama"], "timestamp": "2026-12-12T07:06:00+0000",
                                     "media_product_type": "REELS" if tur == "reels" else "FEED",
                                     "media_type": "VIDEO" if tur == "reels" else "IMAGE"})
                    self.engel.discard(tur)
                raise main.ErisimEngeli("API access blocked")
            return {"id": "m-" + tur}
        return {}


main.hesap_bilgisi = lambda: {"user_id": "u"}
main._url_hazir_mi = lambda *a, **k: None
main._hazir_olmasini_bekle = lambda *a, **k: None
main._ai_etiketi_bildir = lambda *a, **k: None


def paylas(meta, istek, simdi):
    main._istek = istek
    main._GORUNEN[0] = 0
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "kitap.json").write_text(json.dumps(meta), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            return kt.yayinla(d, "https://site.example", simdi=simdi)


META = {"tur": "kitap", "gun": "2026-12-12", "sayi": 20, "dosya": "k.mp4", "kapak": "k.jpg", "kapak_ms": 1000,
        "gonderi": "g.jpg", "aciklama": kt.aciklama(20, True, "x"), "aciklama_gonderi": kt.aciklama(20, False, "x", True),
        "seslendirme": "Orus", "muzik": "Daybreak"}
SAAT = datetime(2026, 12, 12, 10, 8, tzinfo=TR)
s = Sahte()
esit(paylas(META, s, SAAT), 3, "Reels + hikâye + gönderi = 3")
esit([o[0] for o in s.olay], ["reels", "hikaye", "gonderi"], "sıra: Reels → hikâye → gönderi")
esit(s.olay[0][1].get("is_ai_generated"), "true", "sesli Reels yapay zekâ etiketiyle")
esit("is_ai_generated" in s.olay[2][1], False, "gönderide AI etiketi yok")
esit(ses.ACIKLAMA_SATIRI in s.olay[2][1]["caption"], False, "gönderi açıklamasında yapay zekâ satırı yok")
esit(main.ACIKLAMA_TELIF in s.olay[0][1]["caption"] and main.ACIKLAMA_TELIF in s.olay[2][1]["caption"], True,
     "Reels ve gönderide telif satırı")
s = Sahte()
paylas(dict(META, seslendirme=None), s, SAAT)
esit("is_ai_generated" in s.olay[0][1], False, "yalnız müzikli Reels'te AI etiketi yok")
s = Sahte(bozuk={"reels"})
esit(paylas(META, s, SAAT), 1, "Reels düşerse hikâye gitmez, gönderi gider")
esit([o[0] for o in s.olay], ["gonderi"], "Reels hatası gönderiyi durdurmaz")
s = Sahte(bozuk={"hikaye"})
esit(paylas(META, s, SAAT), 2, "hikâye düşerse Reels ve gönderi kalır")
s = Sahte(var=[{"id": "9", "caption": META["aciklama"], "timestamp": "2026-12-12T07:06:00+0000",
                "media_product_type": "REELS", "media_type": "VIDEO"}])
esit((paylas(META, s, SAAT), [o[0] for o in s.olay]), (1, ["gonderi"]), "bugün Reels varsa yeniden gitmez (hikâye de)")
s = Sahte()
esit((paylas(META, s, datetime(2026, 12, 13, 10, 0, tzinfo=TR)), s.olay), (0, []), "başka gün paylaşılmaz")
esit((paylas(META, s, datetime(2026, 12, 12, 18, 30, tzinfo=TR)), s.olay), (0, []), "18:00'den sonra paylaşılmaz")
esit(kt.yayinla("/olmayan-klasor", "https://x"), 0, "kitap.json yoksa hiçbir şey yapmaz")
# Bağımsız denetim (9 Aralık 2026): geçici engelde çift paylaşım olmasın
s = Sahte(engel={"reels", "gonderi"})
esit(paylas(META, s, SAAT), 3, "publish hata döndü ama çıktı: sayılır, hikâye gider")
esit(s.yayim, ["reels", "hikaye", "gonderi"], "hata dönüp çıkan Reels ve gönderi ikinci kez yayımlanmadı")
s = Sahte(engel_cikmaz={"reels"})
esit(paylas(META, s, SAAT), 1, "Reels iki kez engel, çıkmadı: hikâye yok, gönderi gider")
esit(s.yayim, ["reels", "reels", "gonderi"], "Reels çıkmadığı görülünce yalnız bir kez daha denendi")
s = Sahte(engel_cikmaz={"hikaye"})
esit((paylas(META, s, SAAT), s.yayim.count("hikaye")), (2, 1), "hikâye engelde yeniden denenmez")
s = Sahte(okuma_hata=3)
esit((paylas(META, s, SAAT), s.olay, s.okuma), (0, [], 3), "bugünkü gönderiler 3 denemede okunamazsa kitap paylaşılmaz")
s = Sahte(okuma_hata=2)
esit(paylas(META, s, SAAT), 3, "2 okuma hatası sonra okununca paylaşılır")
s = Sahte(engel_cikmaz={"gonderi"})
esit(paylas(META, s, SAAT), 2, "gönderi iki kez engel: Reels + hikâye kalır")
s = Sahte()
esit((paylas(META, s, datetime(2026, 12, 12, 10, 56, tzinfo=TR)), s.olay), (0, []),
     "olağan paylaşım hedeften 60 dk sonra bittiyse kitap gitmez")
esit(paylas(META, Sahte(), datetime(2026, 12, 12, 10, 54, tzinfo=TR)), 3, "hedeften 59 dk sonra gider")
esit(kt.zaman_var("hafta", datetime(2026, 12, 12, 9, 44, tzinfo=TR)), True, "09:44: hedefe 11 dk, üretilir")
esit(kt.zaman_var("hafta", datetime(2026, 12, 12, 9, 46, tzinfo=TR)), False, "09:46: hedefe 9 dk, üretilmez")
esit(kt.URETIM_PAYI_DK > 8, True, "üretim payı adım sınırından (8 dk) büyük")
esit(kt.zaman_var("hafta", datetime(2026, 12, 12, 9, 15, tzinfo=TR)), True, "09:15: üretime vakit var")
esit(kt.zaman_var("hafta", datetime(2026, 12, 12, 9, 52, tzinfo=TR)), False, "09:52: olağan paylaşım öne")

# yayında paylaşımı: aynı sıra ve korumalar
META_Y = dict(META, gun="2027-01-09", sayi=None, icerik=kt.YAYINDA, aciklama=kt.aciklama_yayinda(True, "x"),
              aciklama_gonderi=kt.aciklama_yayinda(False, "x", True))
SAAT_Y = datetime(2027, 1, 9, 10, 8, tzinfo=TR)
s = Sahte()
esit(paylas(META_Y, s, SAAT_Y), 3, "yayında: Reels + hikâye + gönderi = 3")
esit([o[0] for o in s.olay], ["reels", "hikaye", "gonderi"], "yayında: sıra Reels → hikâye → gönderi")
esit(s.olay[0][1].get("is_ai_generated"), "true", "yayında sesli Reels yapay zekâ etiketiyle")
esit(s.olay[0][1]["caption"].startswith(ILK_Y) and main.ACIKLAMA_TELIF in s.olay[2][1]["caption"], True,
     "yayında: açıklama ve telif satırı")
s = Sahte(var=[{"id": "9", "caption": META_Y["aciklama"], "timestamp": "2027-01-09T07:06:00+0000",
                "media_product_type": "REELS", "media_type": "VIDEO"}])
esit((paylas(META_Y, s, SAAT_Y), [o[0] for o in s.olay]), (1, ["gonderi"]), "yayında: bugün Reels varsa yeniden gitmez")
s = Sahte()
esit((paylas(dict(META_Y, gun="2027-01-02"), s, datetime(2027, 1, 2, 10, 8, tzinfo=TR)), s.olay), (0, []),
     "takvim dışı gün (2 Ocak) paylaşılmaz")
esit((paylas(META_Y, s, datetime(2027, 1, 10, 10, 8, tzinfo=TR)), s.olay), (0, []), "yayında: başka gün paylaşılmaz")
esit((paylas(META_Y, s, datetime(2027, 1, 9, 10, 56, tzinfo=TR)), s.olay), (0, []), "yayında: hedeften 60 dk sonra gitmez")
esit(paylas(dict(META_Y, gun="2027-01-01"), Sahte(), datetime(2027, 1, 1, 10, 20, tzinfo=TR)), 3,
     "1 Ocak sabah Reels'inden sonra gider")
rehber_pdf.yayindaki_baski = lambda g: None   # üretimden sonra "dur" denirse paylaşım da durur
s = Sahte()
esit((paylas(META_Y, s, SAAT_Y), s.olay, s.okuma), (0, [], 0), "yayında değil: paylaşım yok, Instagram'a istek yok")
rehber_pdf.yayindaki_baski = lambda g: BASKI_2027 if g >= date(2027, 1, 1) else None
kt.KITAP_TANITIM = False
esit(paylas(META_Y, Sahte(), SAAT_Y), 0, "KITAP_TANITIM = False: yayında da paylaşılmaz")
kt.KITAP_TANITIM = True


# ---------------------------------------------------------------- günlük sınır muafiyeti (KITAP_TANITIM_MUAF)
def calisma(i, zaman, adlar):
    return {"id": i}, [{"name": "yayinla", "status": "completed", "conclusion": "success", "completed_at": zaman}], adlar


def say_kur(kayitlar, simdi):
    cal = [c for c, _, _ in kayitlar]
    isler = {c["id"]: j for c, j, _ in kayitlar}
    eserler = {c["id"]: a for c, _, a in kayitlar}
    return lambda simdi_=None, **kw: sinir.paylasim_sayisi(cal, isler, simdi_ or simdi, 999, eserler)


def karar(tur, simdi, sayici):
    sinir.say = sayici
    with tempfile.NamedTemporaryFile("w+", delete=False) as f:
        yol = f.name
    os.environ["GITHUB_OUTPUT"] = yol
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            kod = sinir.kontrol(True, False, tur, "", simdi=simdi)
        cikti = dict(x.split("=", 1) for x in open(yol, encoding="utf-8").read().split())
    finally:
        os.environ.pop("GITHUB_OUTPUT", None)
        os.unlink(yol)
    return kod, cikti.get("hikaye")


AKSAM = datetime(2026, 12, 28, 16, 20, tzinfo=timezone.utc)   # 19:20 TR
sabah_28 = [calisma(1, "2026-12-28T07:12:00Z", ["onizleme-reels", "gorunen-1-2", "kitap-gorunen-1-3"])]
say = say_kur(sabah_28, AKSAM)
esit(sinir.toplam(say(AKSAM)), 2, "28 Ara: kitap içerikleri sayılmaz (sabah Reels + hikâye = 2)")
esit(karar("post", AKSAM, say), (0, "tam"), "28 Ara akşam özeti hikâyesiyle gider (hiçbir olağan içerik düşmez)")
sinir.KITAP_TANITIM_MUAF = False
esit(sinir.toplam(say(AKSAM)), 5, "muafiyet kapalıyken sayılırdı (2 + 3)")
esit(karar("post", AKSAM, say)[0], 1, "muafiyet kapalıyken akşam özeti onaysız dururdu")
sinir.KITAP_TANITIM_MUAF = True
diger = datetime(2026, 12, 14, 16, 20, tzinfo=timezone.utc)
say_d = say_kur([calisma(1, "2026-12-14T07:12:00Z", ["onizleme-reels", "gorunen-1-2", "kitap-gorunen-1-3"])], diger)
esit(sinir.toplam(say_d(diger)), 5, "kitap günü olmayan gün kitap içeriği sayılır (muafiyet yalnız 4 gün)")
cmt = datetime(2026, 12, 12, 8, 0, tzinfo=timezone.utc)
say_c = say_kur([calisma(1, "2026-12-12T07:15:00Z", ["onizleme-hafta", "gorunen-1-2", "kitap-gorunen-1-3"])], cmt)
esit(sinir.toplam(say_c(cmt)), 2, "12 Ara: haftalık özet 2, kitap sayılmaz")
esit(sinir._eserden(["gorunen-1-2", "kitap-gorunen-1-3"])[0], 2, "kitap eseri olağan sayıya karışmaz")
esit(sinir.GUNLUK_SINIR, 4, "genel sınır değişmedi")
# yayında günleri de muaf (Rıdvan, 14 Aralık 2026 16:26); yalnız bu günler
esit([sinir.kitap_muaf(g) for g in sorted(kt.GUNLER) + OCAK], [True] * 8, "muafiyet: 4 Aralık + 4 Ocak günü")
esit([sinir.kitap_muaf(g) for g in (date(2027, 1, 2), date(2027, 1, 30), date(2026, 12, 29), date(2027, 1, 8))],
     [False] * 4, "muafiyet başka günlerde yok")
ock = datetime(2027, 1, 1, 16, 20, tzinfo=timezone.utc)   # 1 Ocak 19:20 TR
say_o = say_kur([calisma(1, "2027-01-01T07:12:00Z", ["onizleme-reels", "gorunen-1-2", "kitap-gorunen-1-3"])], ock)
esit(sinir.toplam(say_o(ock)), 2, "1 Ocak: kitap içerikleri sayılmaz (sabah Reels + hikâye = 2)")
esit(karar("post", ock, say_o), (0, "tam"), "1 Ocak akşam özeti hikâyesiyle gider")
for g in OCAK[1:]:
    z = datetime(g.year, g.month, g.day, 8, 0, tzinfo=timezone.utc)
    say_h = say_kur([calisma(1, f"{g.isoformat()}T07:15:00Z", ["onizleme-hafta", "gorunen-1-2", "kitap-gorunen-1-3"])], z)
    esit(sinir.toplam(say_h(z)), 2, f"{g}: haftalık özet 2, kitap sayılmaz")
z = datetime(2027, 1, 2, 8, 0, tzinfo=timezone.utc)
say_h = say_kur([calisma(1, "2027-01-02T07:15:00Z", ["onizleme-hafta", "gorunen-1-2", "kitap-gorunen-1-3"])], z)
esit(sinir.toplam(say_h(z)), 5, "2 Ocak (takvim dışı): kitap içeriği sayılır")


# ---------------------------------------------------------------- iş akışı: korumalar ve sıra
import yaml  # noqa: E402
akis = yaml.safe_load((KOK / ".github" / "workflows" / "paylas.yml").read_text(encoding="utf-8"))
uret = [a.get("name") for a in akis["jobs"]["uret"]["steps"]]
yay = [a.get("name") for a in akis["jobs"]["yayinla"]["steps"]]
kitap_adim = [a for j in ("uret", "yayinla") for a in akis["jobs"][j]["steps"] if "Kitap" in (a.get("name") or "")]
esit(len(kitap_adim), 6, "altı kitap adımı")
for a in kitap_adim:
    esit(a.get("continue-on-error"), True, f"{a['name']}: hata olağan paylaşımı durdurmaz")
    esit("timeout-minutes" in a, True, f"{a['name']}: süre sınırı")
esit(uret.index("Kitap tanıtımı · üret") < uret.index("Hedef saate kadar bekle"), True,
     "kitap üretimi hedef saati beklerken (olağan paylaşımı geciktirmez)")
esit(uret.index("Kitap tanıtımı · siteye koy") < uret.index("Önizleme olarak sakla"), True, "kitap dosyaları sitede")
esit(yay.index("Kitap tanıtımı · paylaş (Reels, hikâye, gönderi)") > yay.index("Görünen içerik sayısını sakla"), True,
     "kitap olağan paylaşımdan ve sayısından sonra")
paylas_adim = next(a for a in akis["jobs"]["yayinla"]["steps"] if a.get("name", "").startswith("Kitap tanıtımı · paylaş"))
esit("steps.paylas.outcome == 'success'" in paylas_adim["if"], True, "olağan paylaşım gitmediyse kitap da gitmez")
esit("onay" in json.dumps(kitap_adim), False, "kitap adımları onay işaretini kullanmaz")
uret_adim = next(a for a in akis["jobs"]["uret"]["steps"] if a.get("name") == "Kitap tanıtımı · üret")
esit(0 <= uret_adim["run"].find("zaman-var") < uret_adim["run"].find("indirilecekler"), True,
     "zaman denetimi indirmeden önce")
esit(uret_adim["timeout-minutes"] < kt.URETIM_PAYI_DK, True, "üret adımının sınırı üretim payından kısa")
esit(any("kitap" in (c.get("cron") or "") for c in akis[True]["schedule"]), False, "yeni cron yok")
bugun_adim = next(a for a in akis["jobs"]["uret"]["steps"] if a.get("name") == "Kitap tanıtımı · bugün mü")
esit(("exec 3>&1" in bugun_adim["run"], "bugun --tur \"$TUR\" 2>&3)" in bugun_adim["run"]), (True, True),
     "bugün mü: çıktı yalnız stdout, uyarı günlüğe")
esit("yayinda)" in bugun_adim["run"], True, "bugün mü: yayında günü günlükte adıyla")
ses_akis = yaml.safe_load((KOK / ".github" / "workflows" / "ses-ornek.yml").read_text(encoding="utf-8"))
girdi = ses_akis[True]["workflow_dispatch"]["inputs"]["kitap_takvim"]
esit((girdi["options"], girdi["default"]), (["aralik", "yayinda"], "aralik"), "ses-ornek: takvim girdisi, varsayılan Aralık")
kitap_is = {a.get("name"): a for a in ses_akis["jobs"]["kitap"]["steps"]}
esit('--takvim "$TAKVIM"' in kitap_is["Sesler (dört gün)"]["run"]
     and 'plan --takvim "$TAKVIM"' in kitap_is["Önizleme videoları ve görseller"]["run"], True,
     "ses-ornek: ses ve önizleme seçilen takvimden")
esit(kitap_is["Sesler (dört gün)"]["env"]["TAKVIM"], "${{ inputs.kitap_takvim || 'aralik' }}", "ses-ornek: boşsa Aralık")
cli = subprocess.run([sys.executable, str(KOK / "bot" / "kitap_tanitim.py"), "ses-uret", "--help"], capture_output=True,
                     text=True, check=True).stdout
esit("default" in cli.lower() or "varsayılan" in cli, True, "ses-uret --takvim yardımı")

# ---------------------------------------------------------------- yayında şablonu: taşma ve üst üste binme yok
# (Reels 1080×1920 ve gönderi 1080×1350; son hâl ve hareketin birkaç anı; küçülme yok: yazı boyları sabit)
from jinja2 import Environment, FileSystemLoader  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

OLC = """(t) => { if (t !== null) window.kare(t); const r = id => { const b = document.getElementById(id).getBoundingClientRect();
  return [b.left, b.top, b.right, b.bottom]; };
  const k = document.querySelector('.kitap').getBoundingClientRect();
  const say = [...document.getElementById('sayac').children].map(e => { const b = e.getBoundingClientRect();
    return [b.left, b.top, b.right, b.bottom, e.scrollWidth - e.clientWidth]; });
  return {w: k.width, h: k.height, kapak: r('kapak'), sayac: r('sayac'), baslik: r('baslik'), cagri: r('cagri'),
          cagri_ic: (b => [b.left, b.top, b.right, b.bottom])(document.querySelector('.cagri').getBoundingClientRect()),
          say, yazi: document.getElementById('sayac').innerText, kaldi: document.body.innerText.includes('gün kaldı')}; }"""
env = Environment(loader=FileSystemLoader(str(main.SABLONLAR)), autoescape=True)
veri_y = dict(kt._veri(None, yayinda=True), kare_sn=[5.0, 4.0, 5.5, 5.75])
gecici = main.SABLONLAR / "_cikti_kitap-sinama.html"
try:
    with sync_playwright() as pw:
        tarayici = pw.chromium.launch()
        for tur, (gen, boy), kenar in (("kitap", (1080, 1920), 96), ("kitap-gonderi", (1080, 1350), 80)):
            gecici.write_text(env.get_template(f"{tur}.html").render(**veri_y), encoding="utf-8")
            sy = tarayici.new_page(viewport={"width": gen, "height": boy})
            sy.goto(gecici.as_uri())
            sy.evaluate("document.fonts.ready")
            sy.wait_for_timeout(200)
            for t in (None, 0.6, 1.0, 1.3, 2.5, 6.0, 12.0, 19.0, 20.2):
                o = sy.evaluate(OLC, t)
                ad = f"{tur} t={t}"
                if t is None:
                    esit((o["w"], o["h"]), (gen, boy), f"{ad}: boyut")
                    esit(("Artık" in o["yazi"], "Yayında" in o["yazi"], "Ücretsiz indir" in o["yazi"], o["kaldi"]),
                         (True, True, True, False), f"{ad}: Artık / Yayında / Ücretsiz indir, geri sayım yok")
                esit(all(x[2] <= gen - kenar + 1 and x[0] >= o["kapak"][2] and x[4] <= 0 for x in o["say"]), True,
                     f"{ad}: sayaç kenar boşluğunda, kapağın sağında, kırpılmıyor")
                esit(o["sayac"][1] >= o["kapak"][1] - 1 and o["sayac"][3] <= o["kapak"][3] + 1, True,
                     f"{ad}: sayaç kapak boyunda")
                esit(o["sayac"][3] < o["baslik"][1], True, f"{ad}: sayaç başlığa binmez")
                esit(o["cagri_ic"][2] <= gen - kenar + 1, True, f"{ad}: çağrı satırı taşmaz")
            sy.close()
        tarayici.close()
finally:
    gecici.unlink(missing_ok=True)

# ---------------------------------------------------------------- telif
for yol in ("bot/kitap_tanitim.py", "bot/test_kitap_tanitim.py", "templates/kitap.html", "templates/kitap-gonderi.html"):
    esit("Tüm hakları saklıdır" in (KOK / yol).read_text(encoding="utf-8").splitlines()[0], True, f"{yol}: telif satırı")
esit(kt.KAPAK.exists(), True, "kapak görseli depoda")
print(f"test_kitap_tanitim: {gecen} sınama geçti")
