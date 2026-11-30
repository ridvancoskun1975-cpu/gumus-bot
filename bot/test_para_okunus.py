# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Para tutarının sesli okunuşu (bot/ses.py → para_oku, okunur, _sozlu). Gemini'ye istek atmaz.

Rıdvan, 29 Kasım 2026 11:30: tutar "yetmiş bir lira kırk dört kuruş" biçiminde okunsun (o günün pazar Reels'inde
Gemini "71,44 lira"yı "yetmiş bir lira kırk dört lira" diye okudu).

  python bot/test_para_okunus.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ses  # noqa: E402
import yorum  # noqa: E402

sayac = 0


def esit(gercek, beklenen, mesaj=""):
    global sayac
    if gercek != beklenen:
        raise AssertionError(f"{mesaj}\n  beklenen: {beklenen!r}\n  gerçek:   {gercek!r}")
    sayac += 1


# Rıdvan 30 Kasım 2026 19:28 "A" (dolar da yazıyla), 23:07 ses örneği B'ye "b uygun"
assert ses.DOLAR_YAZIYLA is True, "dolar ayarı varsayılan AÇIK olmalı"

# 1) Sayılar Türkçe yazıyla ("bir yüz", "bir bin" değil; "bir milyon" ise birli)
for n, y in ((0, "sıfır"), (5, "beş"), (10, "on"), (44, "kırk dört"), (71, "yetmiş bir"), (100, "yüz"),
             (101, "yüz bir"), (110, "yüz on"), (200, "iki yüz"), (999, "dokuz yüz doksan dokuz"), (1000, "bin"),
             (1001, "bin bir"), (1100, "bin yüz"), (1234, "bin iki yüz otuz dört"), (2000, "iki bin"),
             (11000, "on bir bin"), (100000, "yüz bin"), (101000, "yüz bir bin"), (1000000, "bir milyon"),
             (1001000, "bir milyon bin"), (2500000, "iki milyon beş yüz bin"), (1000000000, "bir milyar")):
    esit(ses.sayi_yazi(n), y, f"sayi_yazi({n})")

# 2) Görevdeki örnekler (okunur: pazar ve rehber Reels'inin yolu)
for ham, beklenen in (
        ("71,44 lira", "yetmiş bir lira kırk dört kuruş"),
        ("71,44 ₺", "yetmiş bir lira kırk dört kuruş"),
        ("71,44 TL", "yetmiş bir lira kırk dört kuruş"),
        ("71,00 ₺", "yetmiş bir lira"),
        ("71,4 ₺", "yetmiş bir lira kırk kuruş"),
        ("1.234,56 ₺", "bin iki yüz otuz dört lira elli altı kuruş"),
        ("100 ₺", "yüz lira"),
        ("62,92–85,10 ₺", "altmış iki lira doksan iki kuruş ile seksen beş lira on kuruş"),
        ("Gram fiyatın en düşük–en yüksek aralığı 62,92–85,10 ₺.",
         "Gram fiyatın en düşük–en yüksek aralığı altmış iki lira doksan iki kuruş ile seksen beş lira on kuruş."),
        # uç durumlar
        ("0,05 ₺", "beş kuruş"),
        ("0,50 ₺", "elli kuruş"),
        ("1.000.000 ₺", "bir milyon lira"),
        ("1,01 ₺", "bir lira bir kuruş"),
        ("2.500,00 ₺", "iki bin beş yüz lira"),
        ("Gram 71,44 ₺, dün 70,10 ₺ idi.", "Gram yetmiş bir lira kırk dört kuruş, dün yetmiş lira on kuruş idi."),
        ("71,44 ₺.", "yetmiş bir lira kırk dört kuruş."),
        ("(71,44 ₺)", "(yetmiş bir lira kırk dört kuruş)"),
        ("71,44₺", "yetmiş bir lira kırk dört kuruş"),
        ("Dolar/TL 50,00 ₺", "dolar kuru elli lira"),
):
    esit(ses.okunur(ham), beklenen, f"okunur({ham!r})")

# 3) Para sayılmayanlar olduğu gibi kalır
for ham, beklenen in (
        ("kur 50,7870 lira", "kur 50,7870 lira"),          # ikiden çok ondalık: kur
        ("Dolar/TL 50,7870", "dolar kuru 50,7870"),
        ("31,1035 gram", "31,1035 gram"),
        ("bir haftada %6,50 yükseldi", "bir haftada yüzde 6,50 yükseldi"),  # yüzde
        ("1.000 ons (±%10)", "1.000 ons (artı eksi yüzde 10)"),            # birimsiz sayı
        ("1–4 hafta", "1 ile 4 hafta"),
        ("71,44 liradan 75 liraya", "71,44 liradan 75 liraya"),          # ekli birim: dokunulmaz
        ("7,24 ₺'ydi", "7,24 lira'ydi"),
):
    esit(ses.okunur(ham), beklenen, f"para değil: okunur({ham!r})")

# 4) Dolar: varsayılan (DOLAR_YAZIYLA açık) yazıyla, "… dolar … sent"; sent 00 ise yalnız "… dolar".
# Kapatılırsa (ses örneğinde dolar_yaziyla: false) eski okunuş: rakam Gemini'ye.
for ham, acik, kapali in (
        ("Ons 53,20 $", "Ons elli üç dolar yirmi sent", "Ons 53,20 dolar"),
        ("Ons 53,20 dolar", "Ons elli üç dolar yirmi sent", "Ons 53,20 dolar"),
        ("Ons 53,20$", "Ons elli üç dolar yirmi sent", "Ons 53,20 dolar"),
        ("Ons 43,75 $", "Ons kırk üç dolar yetmiş beş sent", "Ons 43,75 dolar"),
        ("Ons gümüş 50,00 $", "Ons gümüş elli dolar", "Ons gümüş 50,00 dolar"),
        ("53 dolar", "elli üç dolar", "53 dolar"),
        ("Ons 40,10–43,75 $", "Ons kırk dolar on sent ile kırk üç dolar yetmiş beş sent", "Ons 40,10 ile 43,75 dolar"),
        ("Ons 40,10 ile 43,75 dolar", "Ons kırk dolar on sent ile kırk üç dolar yetmiş beş sent",
         "Ons 40,10 ile 43,75 dolar"),
        ("ons 60 dolar, kur 40 lira", "ons altmış dolar, kur kırk lira", "ons 60 dolar, kur kırk lira"),
        ("0,08 $", "sekiz sent", "0,08 dolar"),
        ("Ons 1.234,56 $ oldu.", "Ons bin iki yüz otuz dört dolar elli altı sent oldu.", "Ons 1.234,56 dolar oldu."),
        ("Gram 71,44 ₺, ons 53,20 $", "Gram yetmiş bir lira kırk dört kuruş, ons elli üç dolar yirmi sent",
         "Gram yetmiş bir lira kırk dört kuruş, ons 53,20 dolar"),
):
    esit(ses.okunur(ham), acik, f"dolar varsayılan (yazıyla): {ham!r}")
    esit(ses._sozlu(ham), acik, f"_sozlu dolar varsayılan: {ham!r}")
    esit(ses.para_oku(ses.okunur(ham), dolar=True), acik, f"dolar=True: {ham!r}")
    eski = ses.DOLAR_YAZIYLA
    try:
        ses.DOLAR_YAZIYLA = False
        esit(ses.okunur(ham), kapali, f"DOLAR_YAZIYLA=False: {ham!r}")
    finally:
        ses.DOLAR_YAZIYLA = eski
    esit(ses.DOLAR_YAZIYLA, True, "ayar geri açıldı")
# dolar açıkken de para sayılmayanlar değişmez: kur (ikiden çok ondalık), yüzde, birimsiz, ekli birim, önde $
for ham, beklenen in (
        ("kur 50,7870 dolar", "kur 50,7870 dolar"),
        ("Dolar/TL 50,7870", "dolar kuru 50,7870"),
        ("bir haftada %6,50 yükseldi", "bir haftada yüzde 6,50 yükseldi"),
        ("ons 53,20 seviyesinde", "ons 53,20 seviyesinde"),
        ("53,20 dolardan 55 dolara", "53,20 dolardan 55 dolara"),
        ("53,20 dolar'dı", "53,20 dolar'dı"),
        ("$53,20", "$53,20"),             # önde simge: kod tanımaz, eskisi gibi Gemini'ye kalır
        ("53,20 USD", "53,20 USD"),
):
    esit(ses.okunur(ham), beklenen, f"dolar açık, para değil: okunur({ham!r})")
# dolar kapalıyken para_oku liradan başka hiçbir şeye dokunmaz
for ham in ("Ons 43,75 dolar", "43,75 $", "Ons 1.234,56 $ oldu.", "50 dolar ve 8 sent"):
    esit(ses.para_oku(ham, dolar=False), ham, f"dolar kapalı, bayt bayt aynı: {ham!r}")
# lira davranışı ayardan bağımsız
for d in (True, False):
    esit(ses.para_oku("71,44 lira, 53,20 dolar", dolar=d),
         "yetmiş bir lira kırk dört kuruş, " + ("elli üç dolar yirmi sent" if d else "53,20 dolar"), f"lira, dolar={d}")

# 5) _sozlu (elle yazılmamış bölümün kısa okuması) da tutarı yazıyla okur
esit(ses._sozlu("1 gram ~77,16 ₺"), "1 gram yaklaşık yetmiş yedi lira on altı kuruş", "_sozlu")
esit(ses._sozlu("500 TL"), "beş yüz lira", "_sozlu TL")
esit(ses._sozlu("%50+"), "yüzde 50'den fazla", "_sozlu yüzde değişmedi")

# 6) Pazar Reels'inin kapak cümlesi: yorum.seslendirme_parcalari + ses.okunur + ses._cumle (main.yorum_seslendirmesi)
vadeler = [{**v, "not": "", "yorum": yorum.ORNEK_YORUM[v["anahtar"]], "onceki": None,
            "hucreler": [{"ad": "Gram gümüş", "deg": None}]} for v in yorum.VADELER]
v = {"tarih": "29 Kasım 2026", "gram": "71,44", "gram_deg": {"isaret": "▲", "metin": "%6,50", "yon": "artis"},
     "veri_ani": "29 Kasım Pazar kapanışı", "vadeler": vadeler}
sahneler = yorum.seslendirme_parcalari(v)
fiyat = dict(sahneler[0])["fiyat"]
esit(fiyat, "Gram gümüş 71,44 lira; bir haftada %6,50 yükseldi.", "kapak cümlesi (ham)")
esit(ses._cumle(ses.okunur(fiyat)),
     "Gram gümüş yetmiş bir lira kırk dört kuruş; bir haftada yüzde 6,50 yükseldi.", "kapak cümlesi (okunan)")
kapak = ses._cumle(ses.okunur(" ".join(m for _, m in sahneler[0])))
esit("yetmiş bir lira kırk dört kuruş; bir haftada yüzde 6,50 yükseldi." in kapak, True, f"kapak sahnesi: {kapak}")
esit("lira kırk dört lira" in kapak or "71,44" in kapak, False, "kapakta rakam ya da çift 'lira' kalmadı")

# 7) "Ses örneği" iş akışının metin girdisi (ses.py ornek --metin / --dolar-yaziyla): verilen metin pazar Reels'indeki
# yoldan (_cumle(okunur(…))) geçip yedek modelle, erkek üslubuyla okunur; metin yokken eski davranış (ORNEK_METIN).
import tempfile  # noqa: E402

giden = []


def sahte_seslendir(metin, ses=None, uslup=None, anahtar_=None, model=None, **k):
    giden.append((metin, ses, uslup, model))
    raise ses_hatasi("sınama: istek atılmaz")


ses_hatasi = ses.SesHatasi
gercek_seslendir = ses.seslendir
ses.seslendir = sahte_seslendir
try:
    with tempfile.TemporaryDirectory() as d:
        ses.ornek_sesler(["Orus"], d, metin="Gram 71,44 ₺, ons 53,20 $", anahtar_="x", metin_verildi=True)
        esit(giden[-1], ("Gram yetmiş bir lira kırk dört kuruş, ons elli üç dolar yirmi sent.", "Orus",
                         ses.USLUP_ERKEK, ses.YEDEK_MODEL), "örnek metni pazar yolundan")
        esit((Path(d) / "metin.txt").read_text(encoding="utf-8"),
             "Gram yetmiş bir lira kırk dört kuruş, ons elli üç dolar yirmi sent.\n", "metin.txt")
    with tempfile.TemporaryDirectory() as d:
        ses.ornek_sesler(["Charon"], d, anahtar_="x")
        esit(giden[-1][0], ses.okunur(ses.ORNEK_METIN), "metin yokken eski örnek metni")
        esit(list(Path(d).iterdir()), [], "metin yokken metin.txt yazılmaz")
    # komut satırı: --metin verilip --sesler boşsa YORUM_SES; --dolar-yaziyla boşsa (ya da true) varsayılan açık,
    # "false" yalnız o çalıştırmada kapatır (iş akışı dolar_yaziyla: false)
    import os  # noqa: E402
    eski_argv, eski_dolar, eski_anahtar = sys.argv, ses.DOLAR_YAZIYLA, os.environ.get("GEMINI_API_KEY")
    os.environ["GEMINI_API_KEY"] = "x"
    try:
        for ek, beklenen, ayar in (([], "Ons elli üç dolar yirmi sent.", True),
                                   (["--dolar-yaziyla"], "Ons elli üç dolar yirmi sent.", True),
                                   (["--dolar-yaziyla", "true"], "Ons elli üç dolar yirmi sent.", True),
                                   (["--dolar-yaziyla", "false"], "Ons 53,20 dolar.", False)):
            ses.DOLAR_YAZIYLA = True
            with tempfile.TemporaryDirectory() as d:
                sys.argv = ["ses.py", "ornek", "--metin", "Ons 53,20 $", *ek, "--cikti", d]
                try:
                    ses.main()
                except SystemExit:
                    pass   # sahte seslendirme hiçbir ses üretmez
                esit(giden[-1][:2], (beklenen, ses.YORUM_SES), f"--metin {ek}")
                esit(ses.DOLAR_YAZIYLA, ayar, f"ayar {ek}")
    finally:
        sys.argv, ses.DOLAR_YAZIYLA = eski_argv, eski_dolar
        if eski_anahtar is None:
            os.environ.pop("GEMINI_API_KEY", None)
        else:
            os.environ["GEMINI_API_KEY"] = eski_anahtar
finally:
    ses.seslendir = gercek_seslendir

print(f"Tamam: {sayac} sınama geçti.")
