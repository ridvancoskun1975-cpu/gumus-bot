# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""İnsan dokunuşu (bot/insan.py) sınaması. Ağ ve API yok. Çalıştırma: python bot/test_insan.py"""
import os
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import insan  # noqa: E402

hatalar, sayac = [], [0]


def bekle(kosul, ad):
    sayac[0] += 1
    if not kosul:
        hatalar.append(ad)
        print("HATA:", ad)


def deg(yuzde):
    return {"yuzde": yuzde, "yon": "dusus" if yuzde < 0 else "artis"}


def veri(yuzde=0.3, goril="istif", gram=100.0, **ek):
    v = {"gram_deg": deg(yuzde), "dolar_deg": deg(0.05), "goril": goril, "gram_sayi": gram,
         "buyuk_hareket": None, "gun_baslik": None, "ozel": None}
    v.update(ek)
    return v


def seri(gun, degerler):
    """degerler: bugünden geriye iş günlerinin kayıtları (en yakın gün ilk)."""
    s, d = {}, gun
    for x in degerler:
        d -= timedelta(days=1)
        while d.weekday() >= 5:
            d -= timedelta(days=1)
        s[d.isoformat()] = x
    return s


for k in ("INSAN_ZORLA", "INSAN_DENEME", "DENEME", "KONU", "ANTHROPIC_API_KEY"):
    os.environ.pop(k, None)

PZT = date(2026, 11, 23)                       # BASLANGIC'tan sonraki ilk tam hafta
SAL, CAR, PER, CUM = (PZT + timedelta(days=i) for i in (1, 2, 3, 4))
bekle(PZT.weekday() == 0 and CUM.weekday() == 4, "tarih düzeni")

# --- cümleler: onay tablosundaki 33 cümle, iki satıra sığar
bekle(sum(len(x) for x in insan.BALON.values()) == 39, "33 onaylı cümle + #74 cumaya 3'er (sakin, hareketli)")
bekle(all(len(c) <= insan.BALON_EN_UZUN for x in insan.BALON.values() for c in x), "balon cümleleri kısa")
bekle(all("  " not in c and c == c.strip() for x in insan.BALON.values() for c in x), "fazla boşluk yok")

# --- başlangıçtan önce hiçbir şey yok
erken = insan.BASLANGIC - timedelta(days=insan.BASLANGIC.weekday() - 1 if insan.BASLANGIC.weekday() > 1 else 6)
bekle(insan.sablon_verisi(veri(), {}, "post", insan.BASLANGIC - timedelta(days=7)) == insan.YOK, "başlangıç öncesi yok")

# --- 3. goril balonu
g = seri(PZT, [100.0] * 8)
bekle(insan.goril_balonu(veri(0.3, "istif"), g, "reels", PZT) in insan.BALON[("pazartesi", "istif")], "pzt sabah sakin")
bekle(insan.goril_balonu(veri(1.1, "gezinen"), g, "reels", PZT) in insan.BALON[("pazartesi", "gezinen")], "pzt sabah hareketli")
bekle(insan.goril_balonu(veri(0.3), g, "post", PZT) is None, "pzt akşam balon yok")
bekle(insan.goril_balonu(veri(0.3), g, "reels", SAL) is None, "salı sabah balon yok")
# düşüş günü: en küçük düşüşte bile yok (Rıdvan, 11 Kasım 2026 14:18)
bekle(insan.goril_balonu(veri(-0.01, "istif"), g, "reels", PZT) is None, "düşüşte balon yok (sabah)")
bekle(insan.goril_balonu(veri(-0.8, "gezinen"), g, "reels", PZT) is None, "düşüşte balon yok (gezinen)")
bekle(insan.goril_balonu(veri(-0.004, "istif"), g, "reels", PZT) is None, "görselde ▼ %0,00 de düşüş sayılır")
bekle(insan.goril_balonu(veri(0.0, "istif"), g, "reels", PZT) is not None, "değişmeyen gün balon var")
# sevinen / üzülen / manşet / başlık / özel gün: yok
bekle(insan.goril_balonu(veri(3.0, "sevinen", buyuk_hareket={"yon": "artis"}), g, "reels", PZT) is None, "manşette yok")
bekle(insan.goril_balonu(veri(0.3, "istif", gun_baslik={"metin": "x"}), g, "reels", PZT) is None, "başlıkta yok")
bekle(insan.goril_balonu(veri(0.3, "istif", ozel={"x": 1}), g, "reels", PZT) is None, "özel günde yok")
bekle(insan.goril_balonu(veri(0.3, None), g, "reels", PZT) is None, "gorilsiz balon yok")
# #67 (Rıdvan 7 Ara 2026 "a"): pazartesi sabahı yalnız "Haftaya yükselişle başladı" başlığı balonu kapatmaz
HAFTA_ART = {"metin": "Haftaya yükselişle başladı", "kural": "hafta", "yon": "artis"}
HAFTA_DUS = {"metin": "Haftaya düşüşle başladı", "kural": "hafta", "yon": "dusus"}
bekle(insan.goril_balonu(veri(0.3, "istif", gun_baslik=HAFTA_ART), g, "reels", PZT) in insan.BALON[("pazartesi", "istif")],
      "#67 pzt sabah hafta-artış başlığında balon var")
bekle(insan.goril_balonu(veri(0.7, "gezinen", gun_baslik=HAFTA_ART), g, "reels", PZT) in insan.BALON[("pazartesi", "gezinen")],
      "#67 pzt sabah hafta-artış başlığında balon var (gezinen)")
bekle(insan.goril_balonu(veri(-0.3, "istif", gun_baslik=HAFTA_DUS), g, "reels", PZT) is None, "#67 hafta-düşüş başlığında yok")
bekle(insan.goril_balonu(veri(0.3, "istif", gun_baslik=dict(HAFTA_ART, yon="dusus")), g, "reels", PZT) is None,
      "#67 hafta kuralı düşüş yönünde yok")
for kural in ("esik", "pencere", "seri", "donus"):   # baslik.py'deki öbür kurallar
    bekle(insan.goril_balonu(veri(0.3, "istif", gun_baslik=dict(HAFTA_ART, kural=kural)), g, "reels", PZT) is None,
          f"#67 öbür başlıkta ({kural}) yok")
bekle(insan.goril_balonu(veri(0.3, "istif", gun_baslik={"metin": "x"}), g, "reels", PZT) is None, "#67 kuralsız başlıkta yok")
bekle(insan.goril_balonu(veri(-0.01, "istif", gun_baslik=HAFTA_ART), g, "reels", PZT) is None,
      "#67 başlık artış ama görselde ▼: balon yok")
bekle(insan.goril_balonu(veri(0.3, "istif", gun_baslik="Haftaya yükselişle başladı"), g, "reels", PZT) is None,
      "#67 başlık sözlük değilse balon yok, hata yok")
bekle(insan.goril_balonu(veri(0.3, "istif", gun_baslik=HAFTA_ART), g, "post", PZT) is None, "#67 pzt akşam yok")
bekle(insan.goril_balonu(veri(0.3, "istif", gun_baslik=HAFTA_ART), g, "reels", SAL) is None, "#67 salı yok")
bekle(insan.goril_balonu(veri(0.3, "istif", gun_baslik=HAFTA_ART, ozel={"x": 1}), g, "reels", PZT) is None, "#67 özel günde yok")
bekle(insan.goril_balonu(veri(3.0, "sevinen", gun_baslik=HAFTA_ART, buyuk_hareket={"yon": "artis"}), g, "reels", PZT) is None,
      "#67 manşette yok")
s67 = insan.sablon_verisi(veri(0.3, "istif", gun_baslik=HAFTA_ART), g, "reels", PZT)
bekle(s67["goril_balon"] and s67["balon_baslik_yerine"] is True, "#67 şablon: balon başlığın yerine")
s67 = insan.sablon_verisi(veri(0.3, "istif"), g, "reels", PZT)
bekle(s67["goril_balon"] and s67["balon_baslik_yerine"] is False, "#67 şablon: başlıksız pazartesi bayrak yok")
s67 = insan.sablon_verisi(veri(-0.3, "istif", gun_baslik=HAFTA_DUS), g, "reels", PZT)
bekle(s67["goril_balon"] is None and s67["balon_baslik_yerine"] is False, "#67 şablon: düşüşte bayrak yok")
s67 = insan.sablon_verisi(veri(0.7, "sevinen", gun_baslik=HAFTA_ART), g, "reels", PZT)
bekle(s67["goril_balon"] is None and s67["balon_baslik_yerine"] is False, "#67 şablon: sevinen gorilde balon yok, başlık kalır")
bekle(insan.YOK["balon_baslik_yerine"] is False, "#67 YOK bayrağı kapalı")
# cuma: gün ve hafta artıda olmalı
hafta_arti = seri(CUM, [100.0, 100.0, 100.0, 100.0, 98.0, 98.0])      # geçen cuma 98 → bugün 100
hafta_eksi = seri(CUM, [100.0, 100.0, 100.0, 100.0, 103.0, 103.0])    # geçen cuma 103 → bugün 100
bekle(insan.goril_balonu(veri(0.2, "istif"), hafta_arti, "post", CUM) in insan.BALON[("cuma", "istif")], "cuma akşam sakin")
bekle(insan.goril_balonu(veri(0.2, "istif"), hafta_eksi, "post", CUM) is None, "cuma: hafta düşüşte balon yok")
bekle(insan.goril_balonu(veri(0.2, "istif"), {}, "post", CUM) is None, "cuma: haftalık kayıt yoksa balon yok")
bekle(insan.goril_balonu(veri(-0.2, "istif"), hafta_arti, "post", CUM) is None, "cuma: gün düşüşte balon yok")
bekle(insan.goril_balonu(veri(0.2), hafta_arti, "reels", CUM) is None, "cuma sabah balon yok")
# dönüş: art arda haftalarda farklı cümle, aynı hafta içinde sabit
c1 = insan.balon_cumlesi("pazartesi", "istif", PZT)
c2 = insan.balon_cumlesi("pazartesi", "istif", PZT + timedelta(days=7))
bekle(c1 != c2, "haftaya göre dönüyor")
tum = {insan.balon_cumlesi("cuma", "istif", insan.CUMA_SIRA_BASLANGIC + timedelta(days=7 * i)) for i in range(10)}
bekle(len(tum) == 10, "10 haftada 10 farklı sakin cuma cümlesi")
tum = {insan.balon_cumlesi("cuma", "gezinen", insan.CUMA_SIRA_BASLANGIC + timedelta(days=7 * i)) for i in range(11)}
bekle(len(tum) == 11, "11 haftada 11 farklı hareketli cuma cümlesi")
# #74 (7): cumaya eklenen üç cümle iki grupta da, birebir; pazartesi grupları değişmedi
YENI_CUMA = ["İyi hafta sonları, pazartesi görüşürüz.", "Keyifli bir hafta sonu dilerim.",
             "Cumartesi haftalık özette buluşalım."]
bekle(insan.BALON[("cuma", "istif")][-3:] == YENI_CUMA and insan.BALON[("cuma", "gezinen")][-3:] == YENI_CUMA,
      "#74 cuma: üç yeni cümle sakin ve hareketli grupta")
bekle(len(insan.BALON[("pazartesi", "istif")]) == 9 and len(insan.BALON[("pazartesi", "gezinen")]) == 9, "#74 pazartesi aynı")
# B (Rıdvan 21 Ara "uygun"): yeni üç cümle 25 Aralık 2026'dan başlayan ilk üç cumada, sonra eskiler kendi sırasıyla
C0 = insan.CUMA_SIRA_BASLANGIC
bekle(C0 == date(2026, 12, 25) and C0.weekday() == 4, "#74 cuma sırası 25 Ara 2026 cumasından")
for hal_ in ("istif", "gezinen"):
    eski_ = insan.BALON[("cuma", hal_)][:-3]
    gelen_ = [insan.goril_balonu(veri(0.2, hal_), seri(C0 + timedelta(days=7 * i), [100.0, 100.0, 100.0, 100.0, 98.0, 98.0]),
                                 "post", C0 + timedelta(days=7 * i)) for i in range(len(eski_) + 3 + 3)]
    bekle(gelen_[:3] == YENI_CUMA and gelen_[3:3 + len(eski_)] == eski_ and gelen_[3 + len(eski_):] == YENI_CUMA,
          f"#74 B {hal_}: ilk üç cuma yeni cümleler, sonra eskiler sırasıyla, sonra başa döner: {gelen_[:5]}")
    bekle(all(gelen_[i] != gelen_[i + 1] for i in range(len(gelen_) - 1)), f"#74 B {hal_}: art arda aynı cümle yok")
# geçmiş cumalar değişmez: eski liste (yeni üç cümle hariç), eski formül; main'deki yayımlanan cümlelerle aynı
for d_, sakin_, hareketli_ in ((date(2026, 12, 4), "Sakin bir cuma.", "Hafta hareketli bitti, şimdi dinlenme vakti."),
                               (date(2026, 12, 11), "Haftayı sakin kapattık. İyi hafta sonları!", "Cuma akşamı ama gümüş hâlâ hareketli."),
                               (date(2026, 12, 18), "Yarın haftalık özette görüşürüz!", "Hareketli bir cuma. İyi hafta sonları!")):
    bekle(insan.balon_cumlesi("cuma", "istif", d_) == sakin_ and insan.balon_cumlesi("cuma", "gezinen", d_) == hareketli_,
          f"#74 B: geçmiş cuma {d_} main'deki cümleyle aynı")
bekle(all(insan.balon_cumlesi("cuma", h_, date(2026, 10, 2) + timedelta(days=7 * i)) not in YENI_CUMA
          for i in range(12) for h_ in ("istif", "gezinen")), "#74 B: başlangıçtan önce yeni cümle hiç çıkmaz")
bekle(insan.balon_cumlesi("pazartesi", "istif", date(2026, 12, 28)) == insan.BALON[("pazartesi", "istif")][(date(2026, 12, 28).toordinal() // 7) % 9],
      "#74 B: pazartesi sırası değişmedi")
bekle(insan.goril_balonu(veri(-0.2, "istif"), seri(C0, [100.0, 100.0, 100.0, 100.0, 98.0, 98.0]), "post", C0) is None,
      "#74 B: düşüş cumasında yine balon yok")
print("#74 cuma takvimi:\n  " + "\n  ".join(f"{g} sakin: {a} · hareketli: {b}" for g, a, b in insan.cuma_takvimi(C0)))
bekle(insan.goril_balonu(veri(-0.2, "istif"), hafta_arti, "post", CUM + timedelta(days=7 * 7)) is None,
      "#74 yeni cümlelerin haftasında da düşüşte balon yok")

# --- 1. hesap kartı
bos = seri(SAL, [100.0])
k = insan.hesap_karti(veri(gram=103.79), bos, "post", SAL)
bekle(k and k["metin"] == "1.000 ₺ ile bugün 9,63 gram gümüş alınır", f"hesap metni: {k and k['metin']}")
bekle(k and k["alt"] == insan.HESAP_NOTU and "işçilik ve makas hariç" in k["aciklama"], "hesap notu")
bekle(insan.hesap_karti(veri(), bos, "post", CAR) is None, "çarşamba hesap yok")
bekle(insan.hesap_karti(veri(), bos, "reels", SAL) is None, "sabah hesap yok")
bekle(insan.hesap_karti(veri(ozel={"x": 1}), bos, "post", SAL) is None, "özel günde hesap yok")
# haftada en çok 2 kart: salı hesap + çarşamba %2+ (neden) → perşembe hesap yok
iki = seri(PER, [103.0, 100.5, 100.4, 100.0])         # çar 103 (salıya göre +%2,49), sal 100.5
bekle(insan.buyuk_gunler(iki, PER) == [CAR], f"büyük gün: {insan.buyuk_gunler(iki, PER)}")
bekle(insan.onceki_kart_sayisi(iki, PER) == 2, f"kart sayısı: {insan.onceki_kart_sayisi(iki, PER)}")
bekle(insan.hesap_karti(veri(), iki, "post", PER) is None, "haftalık 2 kart sınırı")
tek = seri(PER, [100.0, 100.4, 100.5, 100.0])          # yalnız salı hesap
bekle(insan.hesap_karti(veri(), tek, "post", PER) is None, "perşembe hesap yok (#38: geçmiş kartı)")
bekle(insan.gecmis_karti(veri(), tek, "post", PER) is not None, "perşembe geçmiş kartı (1 kart sonrası)")
bekle(insan.gecmis_karti(veri(), iki, "post", PER) is None, "geçmiş kartı da haftalık 2 kart sınırında")
# başlangıçtan önceki günler kart sayılmaz (sınama BASLANGIC'ı bir salıya koyar, sonra geri alır)
_eski = insan.BASLANGIC
insan.BASLANGIC = date(2026, 11, 17)                             # salı
once = {"2026-11-13": 100.0, "2026-11-16": 103.0,              # 16 Kas pazartesi +%3 (başlangıçtan önce)
        "2026-11-17": 103.1}                                     # 17 Kas salı (hesap)
bekle(insan.onceki_kart_sayisi(once, date(2026, 11, 19)) == 1, f"başlangıç öncesi sayılmaz: {insan.onceki_kart_sayisi(once, date(2026, 11, 19))}")
insan.BASLANGIC = _eski
# canlı başlangıç: 12 Kas perşembe; aynı hafta pazartesi–çarşamba %2+ olsa da kart sayılmaz, perşembe hesap kartı çıkar
bekle(insan.BASLANGIC == date(2026, 11, 12), "başlangıç 12 Kasım (Rıdvan: ilk paylaşımda başla)")
ilk = {"2026-11-06": 80.0, "2026-11-09": 82.0, "2026-11-10": 79.0, "2026-11-11": 84.05}
bekle(insan.onceki_kart_sayisi(ilk, date(2026, 11, 12)) == 0, "ilk hafta: başlangıç öncesi günler sayılmaz")
bekle(insan.hesap_karti(veri(), ilk, "post", date(2026, 11, 12)) is None, "12 Kas perşembe hesap kartı yok (#38)")
k = insan.sablon_verisi(veri(gram=84.05), ilk, "post", date(2026, 11, 12), ons=52.05)["gunun_notu"]
bekle(k and k["tur"] == "gecmis" and k["etiket"] == "5 YIL ÖNCE", f"12 Kas perşembe akşamı 5 yıl önce: {k}")
bekle(k and k["metin"] == "2021'de 1 gram gümüş ortalama 7,24 ₺'ydi. Bugün 84,05 ₺.", f"geçmiş metni: {k and k['metin']}")
bekle(k and k["alt"] == "Ons gümüş 25,23 $ idi, bugün 52,05 $ (USGS).", f"geçmiş alt satırı: {k and k['alt']}")
bekle(all(len(insan.gecmis_karti(veri(gram=g), {}, "post", insan.GECMIS_ILK + timedelta(days=7 * i), ons=o)["alt"]) <= 46
          for i in range(4) for g, o in ((84.05, 52.05), (150.0, 99.99))), "alt satır tek satıra sığar")
bekle(k and "USGS ons × ECB dolar/TL" in k["aciklama"] and k["aciklama"].endswith(")."), f"geçmiş açıklaması: {k and k['aciklama']}")
bekle(insan.goril_balonu(veri(0.3, "istif"), ilk, "reels", date(2026, 11, 12)) is None, "perşembe sabahı balon yok")
# geçmiş kartı (#38): dönem haftadan haftaya döner, bulunma eki, rakamı olmayan yıl atlanır, ons yoksa kaynakla yetinir
bekle([insan.gecmis_donemi(date(2026, 11, 12) + timedelta(days=7 * i))[0] for i in range(5)] == [5, 10, 15, 1, 5],
      "dönemler 5, 10, 15, 1")
bekle([insan.yil_eki(y) for y in (2011, 2016, 2021, 2025, 2010, 2020, 2009, 2013)]
      == ["2011'de", "2016'da", "2021'de", "2025'te", "2010'da", "2020'de", "2009'da", "2013'te"], "yıl ekleri")
bekle(insan.gecmis_donemi(date(2027, 1, 28))[:2] == (5, 2022), f"rakamı olmayan 2026 atlanır: {insan.gecmis_donemi(date(2027, 1, 28))}")
k = insan.gecmis_karti(veri(gram=84.05), bos, "post", PER)
bekle(k and k["alt"] == "Yıllık ortalama; kaynak USGS, ECB." and "(2021" not in k["aciklama"][:10], f"ons yok: {k}")
bekle(insan.gecmis_karti(veri(), bos, "post", SAL) is None, "salı geçmiş kartı yok")
bekle(insan.gecmis_karti(veri(), bos, "reels", PER) is None, "sabah geçmiş kartı yok")
bekle(insan.gecmis_karti(veri(ozel={"x": 1}), bos, "post", PER) is None, "özel günde geçmiş kartı yok")
bekle(insan.gecmis_karti(veri(-1.2), bos, "post", PER) is not None, "düşüş gününde de geçmiş kartı (kural balon için)")
bekle(insan.sablon_verisi(veri(gram=84.05), bos, "post", SAL)["gunun_notu"]["tur"] == "hesap", "salı hesap kartı kalır")
bekle(insan.gecmis_karti(veri(), bos, "post", CAR, zorla="gecmis") is not None, "zorla geçmiş")
# zorla: gün sınırını aşar
bekle(insan.hesap_karti(veri(), bos, "post", CAR, zorla="hesap") is not None, "zorla hesap")

# --- 2. neden kartı: denetim
iyi = "ABD’de faiz indirimi beklentisi güçlendi, dolar zayıfladı; ons gümüş yükseldi."
bekle(insan.neden_denetle(iyi, ["bloomberght.com"]) == [], f"iyi cümle: {insan.neden_denetle(iyi, ['x.com'])}")
bekle(insan.neden_denetle("Fed'in faiz kesintisi beklentisi doları zayıflattı.", ["a.com"]) == [], "faiz kesintisi serbest")
bekle("kaynak yok" in insan.neden_denetle(iyi, []), "kaynaksız")
bekle(insan.neden_denetle("YOK", ["a.com"]) == ["neden yok"], "YOK")
bekle("rakam" in insan.neden_denetle("Fed faizi 25 baz puan indirdi, dolar zayıfladı.", ["a.com"]), "rakam")
bekle("gelecek zaman" in insan.neden_denetle("Dolar zayıfladı, gümüş yükselmeye devam edecek gibi.", ["a.com"]), "gelecek")
bekle("olasılık" in insan.neden_denetle("Dolar zayıfladı; bu durum gümüşü destekleyebilir.", ["a.com"]), "olasılık")
bekle("al/sat/tut" in insan.neden_denetle("Yatırımcılar gümüş al çağrısıyla harekete geçti, talep arttı.", ["a.com"]), "al")
bekle("kişi/parti adı" in insan.neden_denetle("Trump'ın gümrük vergisi açıklaması doları zayıflattı.", ["a.com"]), "ad")
bekle(any("uzunluk" in s for s in insan.neden_denetle("Dolar düştü.", ["a.com"])), "çok kısa")
# neden kartı: örnek veriyle (API yok), büyük hareket günü
v_b = veri(3.2, "sevinen", buyuk_hareket={"yon": "artis", "metin": "Gümüş bugün %3,2 yükseldi"})
k = insan.neden_karti(v_b, "post", SAL, ornek=True)
bekle(k and k["etiket"] == "BUGÜN NEDEN YÜKSELDİ?" and k["kaynaklar"], "neden örnek kartı")
bekle(k and "kaynak: bloomberght.com" in k["aciklama"], "neden açıklama satırı")
v_d = veri(-3.2, "uzulen", buyuk_hareket={"yon": "dusus", "metin": "Gümüş bugün %3,2 düştü"})
bekle(insan.neden_karti(v_d, "post", SAL, ornek=True)["etiket"] == "BUGÜN NEDEN DÜŞTÜ?", "düşüş etiketi")
bekle(insan.neden_karti(veri(1.0), "post", SAL, ornek=True) is None, "küçük harekette neden yok")
bekle(insan.neden_karti(v_b, "reels", SAL, ornek=True) is None, "sabah neden yok")
bekle(insan.neden_karti(v_b, "post", SAL) is None, "anahtar yoksa neden yok (API'ye gitmez)")
bekle(insan.neden_karti(v_b, "post", SAL, kalan_sn=60, anahtar="x") is None, "bütçe azsa arama yok")
# neden kartı varken aynı gün hesap kartı yok (salı + büyük hareket)
os.environ["INSAN_ZORLA"] = ""
s = insan.sablon_verisi(v_b, bos, "post", SAL, ornek=True)
bekle(s["gunun_notu"] and s["gunun_notu"]["tur"] == "neden", "salı büyük hareket: neden kartı öncelikli")
s = insan.sablon_verisi(veri(0.4), bos, "post", SAL)
bekle(s["gunun_notu"] and s["gunun_notu"]["tur"] == "hesap" and s["goril_balon"] is None, "olağan salı: yalnız hesap")
bekle(insan.sablon_verisi(veri(0.4), bos, "post", SAL + timedelta(days=4)) == insan.YOK, "cumartesi hiçbir şey yok")

# --- zorlama: yalnız --ornek ile INSAN_ZORLA; denemede konu "insan:x"
os.environ["INSAN_ZORLA"] = "balon"
bekle(insan.zorlanan(ornek=False) is None and insan.zorlanan(ornek=True) == "balon", "INSAN_ZORLA yalnız örnekte")
os.environ.pop("INSAN_ZORLA")
os.environ.update({"DENEME": "true", "KONU": "insan:hesap"})
bekle(insan.zorlanan() == "hesap", "deneme konusu")
os.environ["DENEME"] = "false"
bekle(insan.zorlanan() is None, "paylaşan çalışmada zorlama yok")
os.environ.pop("DENEME"); os.environ.pop("KONU")
# zorlanan balon da düşüş kuralını aşmaz
bekle(insan.goril_balonu(veri(-0.5, "gezinen"), g, "reels", CAR, zorla="balon") is None, "zorla balon düşüşte de yok")

# --- #74 (6) özel an balonları: 31 Aralık akşamı kartın yerine, 4 Ocak sabahı başlığın yerine; yalnız bu iki tarih
YIL_SON, YENI_YIL = date(2026, 12, 31), date(2027, 1, 4)
bekle(YIL_SON.weekday() == 3 and YENI_YIL.weekday() == 0, "#74 31 Ara perşembe, 4 Oca pazartesi")
bekle(insan.OZEL_ANLAR == {(YIL_SON, "post"): "Yılın son özeti. İyi seneler!",
                           (YENI_YIL, "reels"): "Yeni yılın ilk haftası, hayırlı olsun!"}, "#74 özel an cümleleri birebir")
gy = seri(YIL_SON, [100.0] * 8)                     # haftada kart yok: perşembe geçmiş kartı çıkar
s = insan.sablon_verisi(veri(0.3, "istif", gram=84.05), gy, "post", YIL_SON, ons=52.0)
bekle(s["goril_balon"] == "Yılın son özeti. İyi seneler!" and s["gunun_notu"] and s["gunun_notu"]["tur"] == "gecmis"
      and s["balon_kart_yerine"] is True and s["balon_baslik_yerine"] is False,
      f"#74 31 Ara akşamı balon kartın yerine (kart veride kalır, şablon gizler): {s}")
s = insan.sablon_verisi(veri(0.9, "gezinen", gram=84.05), gy, "post", YIL_SON)
bekle(s["goril_balon"] == "Yılın son özeti. İyi seneler!", "#74 31 Ara hareketli günde de")
for ad, vv in (("düşüş", veri(-0.2, "istif")), ("▼ %0,00", veri(-0.004, "istif")),
               ("manşet", veri(3.1, "sevinen", buyuk_hareket={"yon": "artis", "metin": "x"})),
               ("özel gün", veri(0.3, "istif", ozel={"x": 1})), ("başlık", veri(0.3, "istif", gun_baslik={"metin": "x"})),
               ("gorilsiz", veri(0.3, None))):
    s = insan.sablon_verisi(vv, gy, "post", YIL_SON)
    bekle(s["goril_balon"] is None and s["balon_kart_yerine"] is False, f"#74 31 Ara {ad}: balon yok")
s = insan.sablon_verisi(veri(-0.2, "istif", gram=84.05), gy, "post", YIL_SON)
bekle(s["gunun_notu"] and s["gunun_notu"]["tur"] == "gecmis", "#74 31 Ara düşüşte kart çıkar")
bekle(insan.sablon_verisi(veri(0.3, "istif"), gy, "reels", YIL_SON)["goril_balon"] is None, "#74 31 Ara sabahı yok")
g4 = seri(YENI_YIL, [100.0] * 8)
s = insan.sablon_verisi(veri(0.3, "istif"), g4, "reels", YENI_YIL)
bekle(s["goril_balon"] == "Yeni yılın ilk haftası, hayırlı olsun!" and s["balon_baslik_yerine"] is False,
      "#74 4 Oca sabahı (başlıksız): özel cümle, olağan pazartesi cümlesinin yerine")
for b_ in (HAFTA_ART, {"metin": "80 lirayı aştı", "kural": "esik", "yon": "artis"}):
    s = insan.sablon_verisi(veri(0.3, "istif", gun_baslik=b_), g4, "reels", YENI_YIL)
    bekle(s["goril_balon"] == "Yeni yılın ilk haftası, hayırlı olsun!" and s["balon_baslik_yerine"] is True,
          f"#74 4 Oca başlıklı gün: balon başlığın yerine ({b_['kural']})")
for ad, vv in (("düşüş", veri(-0.3, "istif", gun_baslik=HAFTA_DUS)), ("▼", veri(-0.004, "istif")),
               ("manşet", veri(2.5, "sevinen", buyuk_hareket={"yon": "artis", "metin": "x"}, gun_baslik=HAFTA_ART))):
    s = insan.sablon_verisi(vv, g4, "reels", YENI_YIL)
    bekle(s["goril_balon"] is None and s["balon_baslik_yerine"] is False, f"#74 4 Oca {ad}: balon yok, başlık kalır")
bekle(insan.sablon_verisi(veri(0.3, "istif"), g4, "post", YENI_YIL)["goril_balon"] in (None,), "#74 4 Oca akşamı özel an yok")
for d_ in (date(2027, 12, 31), date(2026, 12, 30), date(2027, 1, 11), date(2026, 1, 5)):
    for tur_ in ("post", "reels"):
        b_ = insan.sablon_verisi(veri(0.3, "istif"), seri(d_, [100.0] * 8), tur_, d_)["goril_balon"]
        bekle(b_ not in insan.OZEL_ANLAR.values(), f"#74 yalnız iki tarih ({d_} {tur_})")
_eski = insan.OZEL_AN_ACIK
insan.OZEL_AN_ACIK = False
s = insan.sablon_verisi(veri(0.3, "istif", gram=84.05), gy, "post", YIL_SON)
bekle(s["goril_balon"] is None and s["balon_kart_yerine"] is False and s["gunun_notu"], "#74 özel an kapatma bayrağı")
insan.OZEL_AN_ACIK = _eski

# --- #74 (4) takipçi teşekkürü
bekle(insan.TESEKKUR == {1500: "1.500 kişi olduk, teşekkürler!", 2000: "2.000 kişiyiz. İyi ki varsınız!",
                         2500: "2.500! Birlikte büyüyoruz.", 3000: "3.000 kişi olduk. Çok teşekkürler!"},
      "#74 teşekkür cümleleri birebir")
MD = "\n".join(["| Tarih | Saat | Paylaşım | Takipçi | Değişim |", "|---|---|---|---|---|",
                 "| 2026-12-21 | 09:55 | Reels | 1602 | +4 |", "| 2026-12-14 | 19:55 | Günlük özet | 1506 | +12 |",
                 "| 2026-12-14 | 09:55 | Reels | 1494 | +2 |"])
d0 = insan.tesekkur_hesapla(MD, "", date(2026, 12, 21))
bekle(d0 == {"tarih": "2026-12-21", "sayi": 1602, "ilk_asim": {"1500": "2026-12-14"}, "gosterilen": {}},
      f"#74 takipci.md'den sayı ve ilk aşım: {d0}")
bekle(insan.tesekkur_esigi(d0, date(2026, 12, 21)) is None, "#74 varsayılan: başlangıçtan önce aşılmış 1.500 gösterilmez")
_g = insan.TESEKKUR_GECIKMELI
insan.TESEKKUR_GECIKMELI = frozenset({1500})
bekle(insan.tesekkur_esigi(d0, date(2026, 12, 23)) == 1500, "#74 seçenek: 1.500 geç teşekkür açılırsa gösterilir")
insan.TESEKKUR_GECIKMELI = _g
d2 = {"tarih": "2027-01-11", "sayi": 2003, "ilk_asim": {"1500": "2026-12-14", "2000": "2027-01-09"}, "gosterilen": {}}
bekle(insan.tesekkur_esigi(d2, date(2027, 1, 11)) == 2000, "#74 2.000 aşıldı: gösterilir")
bekle(insan.tesekkur_esigi(dict(d2, gosterilen={"2000": "2027-01-11"}), date(2027, 1, 13)) is None, "#74 bir kez")
bekle(insan.tesekkur_esigi(dict(d2, sayi=1998), date(2027, 1, 11)) is None, "#74 sayı geri düştüyse beklenir")
bekle(insan.tesekkur_esigi(dict(d2, sayi=2600, ilk_asim={"2000": "2027-01-09", "2500": "2027-01-30"}), date(2027, 2, 1))
      == 2500, "#74 iki eşik birden: büyüğü")
bekle(insan.tesekkur_esigi(dict(d2, gosterilen={"2500": "x"}), date(2027, 1, 11)) is None, "#74 büyüğü gösterildiyse küçüğü yok")
bekle(insan.tesekkur_esigi(None, date(2027, 1, 11)) is None, "#74 bilgi yoksa yok")
yeni = insan.tesekkur_isle('{"gosterilen": {"1500": "2026-12-20"}}', 2500, date(2027, 2, 1))
import json as _json
bekle(_json.loads(yeni)["gosterilen"] == {"1500": "2026-12-20", "2000": "2027-02-01", "2500": "2027-02-01"},
      "#74 kayıt: gösterilen ve altındakiler")
bekle(_json.loads(insan.tesekkur_isle("bozuk", 2000, date(2027, 1, 11)))["gosterilen"] == {"1500": "2027-01-11", "2000": "2027-01-11"},
      "#74 kayıt bozuksa baştan")
# gün ve engeller: pzt / çar / cuma akşamı; salı, perşembe, sabah, hafta sonu yok
PZ2 = date(2027, 1, 11)
for i, beklenen in enumerate((True, False, True, False, True)):
    gun_ = PZ2 + timedelta(days=i)
    c_, e_ = insan.tesekkur_balonu(veri(0.3, "istif"), "post", gun_, durum=dict(d2, tarih=gun_.isoformat()),
                                   gecmis_gram=seri(gun_, [100.0, 100.0, 100.0, 100.0, 98.0, 98.0]))
    bekle((c_ == insan.TESEKKUR[2000]) == beklenen, f"#74 teşekkür günü {gun_:%a}: {c_}")
bekle(insan.tesekkur_balonu(veri(0.3, "istif"), "reels", PZ2, durum=d2) == (None, None), "#74 sabah yok")
for ad, vv in (("düşüş", veri(-0.2, "istif")), ("▼ %0,00", veri(-0.004, "gezinen")),
               ("manşet", veri(2.4, "sevinen", buyuk_hareket={"yon": "artis", "metin": "x"})),
               ("başlık", veri(0.3, "istif", gun_baslik={"metin": "x"})), ("özel gün", veri(0.3, "istif", ozel={"x": 1})),
               ("üzülen", veri(-2.4, "uzulen")), ("gorilsiz", veri(0.3, None))):
    bekle(insan.tesekkur_balonu(vv, "post", PZ2, durum=d2) == (None, None), f"#74 teşekkür {ad}: yok (sonraki uygun akşama kayar)")
bekle(insan.tesekkur_balonu(veri(0.8, "gezinen"), "post", PZ2, durum=d2)[0] == insan.TESEKKUR[2000], "#74 gezinende var")
# dosyadan okuma: bugünün değilse yok sayılır
import tempfile as _tf
with _tf.TemporaryDirectory() as _d:
    _f = Path(_d) / "t.json"
    _f.write_text(_json.dumps(d2), encoding="utf-8")
    bekle(insan.tesekkur_durumu(_f, date(2027, 1, 11)) == d2 and insan.tesekkur_durumu(_f, date(2027, 1, 13)) is None,
          "#74 bilgi yalnız indirildiği gün geçerli")
    _f.write_text("{bozuk", encoding="utf-8")
    bekle(insan.tesekkur_durumu(_f, date(2027, 1, 11)) is None, "#74 bozuk dosya: yok")
bekle(insan.tesekkur_durumu(Path("/olmayan/yol.json")) is None, "#74 dosya yoksa: yok")
# sablon_verisi: cuma teşekkürü olağan cuma cümlesinin yerine; aynı gün tek balon; kart yok
_eski_d = insan.tesekkur_durumu
CUM2 = date(2027, 1, 15)
insan.tesekkur_durumu = lambda dosya=None, gun=None: dict(d2, tarih=(gun or CUM2).isoformat())
try:
    s = insan.sablon_verisi(veri(0.2, "istif"), seri(CUM2, [100.0] * 8), "post", CUM2)
    bekle(s["goril_balon"] == insan.TESEKKUR[2000] and s["tesekkur"] == 2000 and s["gunun_notu"] is None,
          f"#74 cuma: teşekkür olağan cümlenin yerine: {s}")
    s = insan.sablon_verisi(veri(0.2, "istif"), seri(CUM2, [100.0, 100.0, 100.0, 100.0, 103.0, 103.0]), "post", CUM2)
    bekle(s["goril_balon"] is None and s["tesekkur"] is None,
          "#74 cuma: hafta düşüşteyse (gün artıda olsa da) teşekkür yok (#33 cuma kuralı)")
    s = insan.sablon_verisi(veri(0.2, "istif"), {}, "post", CUM2)
    bekle(s["goril_balon"] is None and s["tesekkur"] is None, "#74 cuma: haftalık değişim hesaplanamıyorsa teşekkür yok")
    PZ3 = CUM2 + timedelta(days=3)
    s = insan.sablon_verisi(veri(0.2, "istif"), seri(PZ3, [100.0, 103.0, 103.0, 103.0, 103.0, 103.0]), "post", PZ3)
    bekle(s["goril_balon"] == insan.TESEKKUR[2000], "#74 haftalık düşüş kuralı yalnız cuma: pazartesi teşekkür çıkar")
    s = insan.sablon_verisi(veri(-0.2, "istif"), seri(CUM2, [100.0] * 8), "post", CUM2)
    bekle(s["goril_balon"] is None and s["tesekkur"] is None, "#74 cuma düşüşte teşekkür yok")
    s = insan.sablon_verisi(veri(0.3, "istif"), gy, "post", YIL_SON)
    bekle(s["goril_balon"] == "Yılın son özeti. İyi seneler!" and s["tesekkur"] is None, "#74 özel an teşekkürden önce")
    insan.TESEKKUR_ACIK = False
    s = insan.sablon_verisi(veri(0.2, "istif"), seri(CUM2, [100.0] * 8), "post", CUM2)
    bekle(s["goril_balon"] in insan.BALON[("cuma", "istif")] and s["tesekkur"] is None, "#74 teşekkür kapatma bayrağı")
    insan.TESEKKUR_ACIK = True
    insan.tesekkur_durumu = lambda dosya=None, gun=None: (_ for _ in ()).throw(RuntimeError("x"))
    s = insan.sablon_verisi(veri(0.2, "istif"), seri(CUM2, [100.0] * 8), "post", CUM2)
    bekle(s["goril_balon"] in insan.BALON[("cuma", "istif")] and s["tesekkur"] is None, "#74 teşekkür hatası: olağan balon")
finally:
    insan.tesekkur_durumu = _eski_d
    insan.TESEKKUR_ACIK = True
os.environ["INSAN_ZORLA"] = "tesekkur"
s = insan.sablon_verisi(veri(0.3, "istif"), {}, "post", SAL, ornek=True)
bekle(s["goril_balon"] == insan.TESEKKUR[insan.ORNEK_TESEKKUR], "#74 önizleme zorlaması (2.000)")
bekle(insan.sablon_verisi(veri(-0.3, "istif"), {}, "post", SAL, ornek=True)["goril_balon"] is None, "#74 zorlama düşüşü aşmaz")
os.environ.pop("INSAN_ZORLA")
# kayit.py "bir kez" yazımı: yalnız akşam özeti meta'sında eşik varsa ve deneme değilse; ağ yok (sahte GitHub)
import kayit  # noqa: E402
_al, _yaz = kayit.dosyayi_al, kayit.dosyayi_yaz
yazilan = []
kayit.dosyayi_al = lambda yol=kayit.DOSYA: ('{"gosterilen": {}}', "sha1")
kayit.dosyayi_yaz = lambda metin, sha, mesaj, yol=kayit.DOSYA: yazilan.append((yol, _json.loads(metin), sha)) or True
try:
    with _tf.TemporaryDirectory() as _d:
        _m = Path(_d) / "meta.json"
        _m.write_text(_json.dumps({"tur": "post", "insan": {"tesekkur": 2000}}), encoding="utf-8")
        from datetime import datetime as _dtm
        _simdi = _dtm(2027, 1, 13, 20, 5, tzinfo=kayit.TR_SAAT)
        bekle(kayit.tesekkur_kaydet(False, _m, _simdi) is True and yazilan[-1][0] == insan.TESEKKUR_KAYIT
              and yazilan[-1][1]["gosterilen"] == {"1500": "2027-01-13", "2000": "2027-01-13"}, f"#74 kayıt yazılır: {yazilan}")
        n = len(yazilan)
        bekle(kayit.tesekkur_kaydet(True, _m, _simdi) is False and len(yazilan) == n, "#74 denemede yazılmaz")
        _m.write_text(_json.dumps({"tur": "post", "insan": {"tesekkur": None}}), encoding="utf-8")
        bekle(kayit.tesekkur_kaydet(False, _m, _simdi) is False and len(yazilan) == n, "#74 eşik yoksa yazılmaz")
        _m.write_text(_json.dumps({"tur": "reels", "insan": {"tesekkur": 2000}}), encoding="utf-8")
        bekle(kayit.tesekkur_kaydet(False, _m, _simdi) is False, "#74 akşam özeti dışında yazılmaz")
        bekle(kayit.tesekkur_kaydet(False, Path(_d) / "yok.json", _simdi) is False, "#74 meta yoksa yazılmaz")
    # paylaşımdan sonraki adım (paylas.yml → yayinla → "Takipçi teşekkürü kaydı"): kayit.py --tesekkur
    with _tf.TemporaryDirectory() as _d:
        _m = Path(_d) / "meta.json"
        _m.write_text(_json.dumps({"tur": "post", "insan": {"tesekkur": 2500}}), encoding="utf-8")
        _pat = os.environ.pop("KAYIT_PAT", None)
        n = len(yazilan)
        kayit.tesekkur_main(str(_m))
        bekle(len(yazilan) == n, "#74 --tesekkur: KAYIT_PAT yoksa yazmaz, hata vermez")
        os.environ["KAYIT_PAT"] = "sahte"
        kayit.tesekkur_main(str(_m))
        bekle(len(yazilan) == n + 1 and "2500" in yazilan[-1][1]["gosterilen"], "#74 --tesekkur: paylaşımdan sonra yazar")
        kayit.dosyayi_al = lambda yol=kayit.DOSYA: (_ for _ in ()).throw(kayit.KayitHatasi("ağ yok"))
        kayit.tesekkur_main(str(_m))
        bekle(True, "#74 --tesekkur: her hata yalnız uyarı")
        if _pat is None:
            os.environ.pop("KAYIT_PAT", None)
        else:
            os.environ["KAYIT_PAT"] = _pat
    import inspect as _insp
    bekle("tesekkur_kaydet" not in _insp.getsource(kayit.main), "#74 takipçi kaydı (üretim işi) teşekkürü yazmaz")
finally:
    kayit.dosyayi_al, kayit.dosyayi_yaz = _al, _yaz

# 3.000'den sonra her 500'ün katı (Rıdvan 21 Ara: "daha sonra her 500 ve katları"); 1.500 atlanır (A)
bekle(insan.TESEKKUR_GECIKMELI == frozenset(), "#74 A: 1.500 geç teşekkür kapalı")
bekle(insan.esikler(4100) == [1500, 2000, 2500, 3000, 3500, 4000] and insan.esikler(1499) == [], "#74 eşik dizisi")
bekle([insan.tesekkur_cumlesi(e) for e in (2000, 2500, 3000)] == [insan.TESEKKUR[2000], insan.TESEKKUR[2500], insan.TESEKKUR[3000]],
      "#74 2.000–3.000 onaylı cümleler aynen")
bekle([insan.tesekkur_cumlesi(e) for e in (3500, 4000, 4500, 5000, 5500)] ==
      ["3.500 kişi olduk, teşekkürler!", "4.000 kişiyiz. İyi ki varsınız!", "4.500! Birlikte büyüyoruz.",
       "5.000 kişi olduk. Çok teşekkürler!", "5.500 kişi olduk, teşekkürler!"], "#74 3.000 sonrası onaylı kalıplar sırayla")
bekle(all(len(insan.tesekkur_cumlesi(e)) <= insan.BALON_EN_UZUN for e in insan.esikler(10000)),
      "#74 10.000'e kadar her teşekkür balona sığar")
bekle(insan.tesekkur_cumlesi(10000) == "10.000 kişi olduk, teşekkürler!" or insan.tesekkur_cumlesi(10000).startswith("10.000"),
      "#74 10.000 binlik noktalı")
d4 = {"tarih": "2027-06-02", "sayi": 3620, "ilk_asim": {"2000": "2027-01-09", "2500": "2027-02-20", "3000": "2027-04-01",
                                                          "3500": "2027-06-01"}, "gosterilen": {"2000": "x", "2500": "x", "3000": "x"}}
bekle(insan.tesekkur_esigi(d4, date(2027, 6, 2)) == 3500, "#74 3.500 aşıldı: gösterilir")
bekle(insan.tesekkur_esigi(dict(d4, gosterilen={"2000": "x"}), date(2027, 6, 2)) == 3500, "#74 birden çok eşik: yalnız en büyüğü")
_dd = insan.tesekkur_hesapla("| 2027-06-01 | 09:55 | Reels | 3620 | +4 |\n| 2027-01-09 | 19:55 | Günlük özet | 2003 | +4 |",
                             "", date(2027, 6, 2))
bekle(_dd["ilk_asim"] == {"1500": "2027-01-09", "2000": "2027-01-09", "2500": "2027-06-01", "3000": "2027-06-01", "3500": "2027-06-01"},
      f"#74 ilk aşım 3.000 sonrasını da kapsar: {_dd['ilk_asim']}")
bekle(sorted(_json.loads(insan.tesekkur_isle("", 4000, date(2027, 7, 1)))["gosterilen"]) == ["1500", "2000", "2500", "3000", "3500", "4000"],
      "#74 kayıt: gösterilen ve altındaki bütün eşikler")
# özel balon bayrağı (main.ozel_balon_pozu el sallayan goril için)
insan.tesekkur_durumu, _eski_d2 = (lambda dosya=None, gun=None: dict(d2, tarih=(gun or CUM2).isoformat())), insan.tesekkur_durumu
try:
    bekle(insan.sablon_verisi(veri(0.2, "istif"), seri(CUM2, [100.0] * 8), "post", CUM2)["ozel_balon"] is True, "#74 teşekkür: özel balon")
finally:
    insan.tesekkur_durumu = _eski_d2
bekle(insan.sablon_verisi(veri(0.3, "istif", gram=84.05), gy, "post", YIL_SON)["ozel_balon"] is True, "#74 31 Ara: özel balon")
bekle(insan.sablon_verisi(veri(0.3, "istif"), g4, "reels", YENI_YIL)["ozel_balon"] is True, "#74 4 Oca: özel balon")
bekle(insan.sablon_verisi(veri(0.2, "istif"), hafta_arti, "post", CUM)["ozel_balon"] is False, "#74 olağan cuma: özel balon değil")
bekle(insan.sablon_verisi(veri(-0.3, "istif", gram=84.05), gy, "post", YIL_SON)["ozel_balon"] is False, "#74 düşüş: özel balon yok")
bekle(insan.YOK["ozel_balon"] is False, "#74 YOK bayrağı kapalı")

# bütün yeni cümleler balona sığar
YENILER = YENI_CUMA + list(insan.TESEKKUR.values()) + list(insan.OZEL_ANLAR.values())
bekle(all(len(c) <= insan.BALON_EN_UZUN and c == c.strip() and "  " not in c for c in YENILER), "#74 yeni cümleler balona sığar")

print(f"\n{'TAMAM' if not hatalar else f'{len(hatalar)} HATA'}: test_insan ({sayac[0]} denetim)")
sys.exit(1 if hatalar else 0)
