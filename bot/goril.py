# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Goril maskotu: kurallar ve sabitler (Rıdvan, 16 Ekim 2026).

Hafta içi sabah Reels'inde (`reels`, 19 Ekim 2026'dan; Rıdvan 16 Ekim 22:25 "sabaha şimdi koy"), akşam özetinde
(`post`), cumartesi haftalık özette (`hafta`) ve aylık özette (`ay`; Rıdvan, 18 Ekim 2026) fiyatın sağında, değişime göre 5 hâlden biri çıkar. Çizimler ve hareketleri templates/goril/<hâl>.svg ve .js; şablonlar `{% if maskot %}` ile içerir.

Yüzde: görseldeki okla aynı değer (2 ondalığa yuvarlanmış mutlak değişim).
  Sabah Reels'i ve akşam özeti (önceki iş gününe göre; ikisinde aynı kural):
    özel gün (bot/baslik.py: yuvarlak eşik ilk kez aşıldı ya da en az 1 aylık en yüksek) → ozel (parti şapkalı)
    büyük hareket manşeti (%2; main.BUYUK_HAREKET_GUNLUK) → sevinen / uzulen
    %0,50 – %2 (iki yönde)  → gezinen
    %0,50'nin altı (sakin)  → istif
  Haftalık özet (önceki haftanın son değerine göre):
    manşet (%5) → sevinen / uzulen · %1,25 – %5 → gezinen · %1,25'in altı → istif
  Aylık özet (önceki ayın son değerine göre; Rıdvan, 18 Ekim 2026):
    %5 ve üstü (manşet %8'de kalır; goril daha erken sevinir) → sevinen / uzulen · %2 – %5 → gezinen · altı → istif
  Haftalık ve aylık özette özel gün (Rıdvan, 18 Ekim 2026; bot/baslik.py → donem_ozel): dönemde yuvarlak bir eşik
    kayıtlarda ilk kez aşıldı ve dönem eşiğin üstünde kapandı ya da dönem en az 1 aylık en yüksekte kapandı → ozel
    (parti şapkalı kutlama; sevinenin önüne geçer). Olumlu olay olunca goril kutlar.
Hâl manşetle aynı karardan (buyuk_hareket) türetilir; goril, rakam ve manşet hiç çelişmez.
İstifleyici yönden bağımsızdır (sakin gün); külçe dizmek fiyatın yönüne bağlanmaz.

Goril GORIL_BASLANGIC'ten itibaren her gün çıkar (Rıdvan, 16 Ekim 2026 12:3x: "daha erken başlayalım", ölçüm
"her gün goril"; gorilsiz kıyas 13–15 Ekim akşamları). Sabah Reels'i 16 Ekim'e kadar karşılaştırma grubuydu
(gorilsiz sabahlar 13–16 Ekim); Rıdvan 16 Ekim 22:25'te sabaha da istedi. Rehber, kart ve pazar
yorumunda goril yok; pazar yorumunda hiçbir zaman.
Açıklamaya sevinen hâlde 2. satır eklenir (SATIR); haftalık/aylık özette kutlarken 2. satır kutlamanın nedenini söyler
(kutlama_satiri: "🦍 Goril kutluyor: gram gümüş bu hafta 100 lirayı aştı"; Rıdvan, 18 Ekim 2026). 1. satır (arama için
fiyat satırı) değişmez. Sabah
satırında "bugün" yok (gün daha başlamadı; parite cümlesindeki kararla aynı).

Güvenlik: main.py gorilli görseli ayrı süreçte, SURE_SINIRI saniyede üretir; hata ya da süre aşımında aynı
paylaşım bugünkü gibi gorilsiz çıkar. Yerleşim denetimi goril bir yazıyla üst üste binerse paylaşımı durdurmaz:
goril kalır, günlüğe "Goril üst üste biniyor" uyarısı düşer ve gece kontrolü Rıdvan'a bildirir (Rıdvan, 16 Ekim
2026 22:43). Kapatmak için GORIL_ACIK = False.

Sakin gün pozları (#74; Rıdvan, 21 Aralık 2026: "diğerleri uygun"): istif hâlinde goril hep külçe dizmesin diye
istifçi goril üç pozla sırayla döner: çay içen (cay), esneyip gerinen (esneme), gazete okuyan (gazete). Saatine bakan
poz Rıdvan'ın 21 Aralık 2026 önizleme notuyla kaldırıldı ("saat hiç olmadı. ya kaldır"). Hâl yine "istif"tir (kayıt, rapor, balon kuralları değişmez); yalnız çizim dosyası (maskot) değişir. Seçim
durumsuzdur (istif_pozu): tarihten hesaplanır, aynı paylaşım türünde art arda iki gün (iş günü; haftalıkta iki hafta,
aylıkta iki ay) aynı poz gelmez. Düşüş gününde (görselde ▼, %0,00 dahil) yalnız istif, çay ve gazete. Poz dosyası
okunamazsa olağan istif; main.goril_ciz yerleşim denetimi düşen ya da üst üste binen pozu olağan istife çevirir, o da
çizilemezse paylaşım gorilsiz gider. Sitedeki istifçi goril değişmez (bot/sayfa.py → SITE_GORIL). Kapatmak:
POZ_ACIK = False (hep olağan istif).

Yalnızca standart kütüphane. Sınama: python bot/test_goril.py
"""
import os
from datetime import date, timedelta
from pathlib import Path

GORIL_ACIK = True
GORIL_BASLANGIC = date(2026, 10, 16)           # ilk akşam 16 Ekim, ilk cumartesi 17 Ekim
TURLER = ("reels", "post", "hafta", "ay")
GUNLUK = ("reels", "post")                     # hafta içi, önceki iş gününe göre; özel gün hâli var
DONEM = ("hafta", "ay")                        # dönem özeti: özel gün hâli dönem kuralıyla (veri "donem_ozel")
SEVINME_ESIK = {"ay": 5.0}                     # %: manşetten (büyük hareket) ayrı, goril bundan itibaren sevinir/üzülür
SAKIN_ESIK = {"reels": 0.5, "post": 0.5, "hafta": 1.25, "ay": 2.0}   # %: bunun altı istifleyici
DURUMLAR = ("ozel", "sevinen", "istif", "gezinen", "uzulen")
SATIR = {"reels": "🦍 Goril bu sabah sevinçli", "post": "🦍 Goril bugün sevinçli", "hafta": "🦍 Goril bu hafta sevinçli",
         "ay": "🦍 Goril bu ay sevinçli"}
YOK = {"goril": None, "maskot": None, "maskot_js": None, "goril_satiri": "", "goril_poz": None}
ETIKET_AYRAC = " · goril: "                    # takipci.md'deki paylaşım adına eklenir (bot/kayit.py)
SURE_SINIRI = 120                              # sn: gorilli üretim bu sürede bitmezse gorilsiz üretilir

# ---------------------------------------------------------------- sakin gün pozları (#74)
POZ_ACIK = True
POZLAR = ("istif", "cay", "esneme", "gazete")           # dönüş sırası (istif = olağan istifçi goril)
POZ_DUSUS = ("istif", "cay", "gazete")                  # düşüş gününde yalnız bunlar (esneme yok)
POZ_CAPA = date(2026, 12, 21)                           # durumsuz dizinin 0. adımı (pazartesi)
POZ_KAYMA = {"hafta": 1, "ay": 3}   # haftalık ve aylık kendi dizisinde (sabah ve akşam: gunluk_dizisi)
POZ_KLASOR = Path(__file__).resolve().parent.parent / "templates" / "goril"
POZ_ADLARI = {"istif": "istifçi (külçe dizer)", "cay": "çay içiyor", "esneme": "esneyip geriniyor",
              "gazete": "gazete okuyor", "el": "el sallıyor"}
# El sallayan (#74; Rıdvan 21 Aralık 2026): yalnız özel balon günlerinde (takipçi teşekkürü, 31 Aralık, 4 Ocak) istif
# hâlinin çizimi; sakin gün dönüşümüne girmez (POZLAR'da yok). main.ozel_balon_pozu bağlar.
POZ_OZEL = "el"


def aktif_mi(gun):
    return GORIL_ACIK and gun >= GORIL_BASLANGIC


def durum(v, tur, gun):
    """Bu paylaşımın goril hâli ya da None (goril yok). v: main.veri_hazirla / haftalik_veri_hazirla çıktısı."""
    if tur not in TURLER or not aktif_mi(gun):
        return None
    if tur in GUNLUK and gun.weekday() >= 5:
        return None
    if tur in GUNLUK and v.get("ozel"):
        return "ozel"
    if tur in DONEM and v.get("donem_ozel"):
        return "ozel"
    b = v.get("buyuk_hareket")
    if b:
        return "sevinen" if b["yon"] == "artis" else "uzulen"
    yuzde = round(abs(v["gram_deg"]["yuzde"]), 2)
    if tur in SEVINME_ESIK and yuzde >= SEVINME_ESIK[tur]:
        return "sevinen" if v["gram_deg"]["yuzde"] > 0 else "uzulen"
    return "gezinen" if yuzde >= SAKIN_ESIK[tur] else "istif"


def _zorlanan(v, tur, ornek):
    """Önizleme için hâl: GORIL_ZORLA (yalnız --ornek ile) ya da GORIL_DENEME (iş akışının paylaşmayan elle deneme
    çalıştırması verir). Tarih sınırını aşar. Özel gün hâli yalnız gerçekten özel gün verisi varken zorlanır."""
    z = (os.environ.get("GORIL_ZORLA", "").strip() if ornek else "") or os.environ.get("GORIL_DENEME", "").strip()
    if tur not in TURLER or z not in DURUMLAR:
        return None
    if z == "ozel" and not ((tur in GUNLUK and v.get("ozel")) or (tur in DONEM and v.get("donem_ozel"))):
        return None
    return z


def _adim(gun, tur):
    """Bu paylaşımın dizideki adımı: hafta içi paylaşımda iş günü sayısı, haftalıkta hafta, aylıkta ay (çapadan beri).
    Çapadan önce ya da hafta sonu günlük paylaşımda None."""
    if tur in GUNLUK:
        if gun.weekday() >= 5 or gun < POZ_CAPA:
            return None
        gunler = (gun - POZ_CAPA).days
        return gunler // 7 * 5 + gun.weekday() - POZ_CAPA.weekday()
    if tur == "hafta":
        return (gun - POZ_CAPA).days // 7 if gun >= POZ_CAPA else None
    if tur == "ay":
        n = (gun.year - POZ_CAPA.year) * 12 + gun.month - POZ_CAPA.month
        return n if n >= 0 else None
    return None


def poz_dizisi(n, kayma=0):
    """n. adımın (olağan gün pozu, düşüş günü pozu). Durumsuz ama zincirli: her adımda bir önceki adımın iki olası pozu
    (olağan ya da düşüş) yasaktır; böylece dün hangi yönde kapanmış olursa olsun bugün aynı poz gelmez."""
    yasak = set()
    olagan = dusus = "istif"
    for i in range(n + 1):
        bas = (3 * i + 3 * (i // 5) + kayma) % len(POZLAR)   # adım 3 (4 pozla aralarında asal), haftada 3 kayar: dengeli
        olagan = next(p for j in range(len(POZLAR)) if (p := POZLAR[(bas + j) % len(POZLAR)]) not in yasak)
        bas = (i + kayma) % len(POZ_DUSUS)
        dusus = next(p for j in range(len(POZ_DUSUS)) if (p := POZ_DUSUS[(bas + j) % len(POZ_DUSUS)]) not in yasak)
        yasak = {olagan, dusus}
    return olagan, dusus


def gunluk_dizisi(n):
    """n. adımın (olağan, düşüş) pozu (gunluk_liste'nin son öğesi)."""
    return gunluk_liste(n)[-1]


def gunluk_liste(n):
    """Hafta içi sabah Reels'i ve akşam özetinin ortak zaman sırası (#74 denetim düzeltmesi): adım n = 2 × iş günü +
    (akşam 1, sabah 0). n. adımın (olağan, düşüş) pozu. Durumsuz, zincirli: bir önceki adımın (aynı günün sabahı ya da
    önceki iş gününün akşamı, cuma akşamı → pazartesi sabahı dahil) iki olası pozu kesin yasak; iki önceki adımın (aynı
    türün önceki iş günü) pozları da mümkünse yasak. Düşüş pozu, olağan poz düşüş listesindeyse onunla aynıdır."""
    onceki = []
    for i in range(n + 1):
        kesin = set(onceki[-1]) if onceki else set()
        yumusak = kesin | (set(onceki[-2]) if len(onceki) > 1 else set())
        bas = (3 * i + 3 * (i // 10)) % len(POZLAR)   # adım 3 (4 pozla aralarında asal), haftada 3 kayar
        aday = [POZLAR[(bas + j) % len(POZLAR)] for j in range(len(POZLAR))]
        olagan = next((p for p in aday if p not in yumusak), None) or next(p for p in aday if p not in kesin)
        if olagan in POZ_DUSUS:
            dusus = olagan
        else:
            aday = [POZ_DUSUS[(i + j) % len(POZ_DUSUS)] for j in range(len(POZ_DUSUS))]
            dusus = next((p for p in aday if p not in yumusak), None) or next(p for p in aday if p not in kesin)
        onceki.append((olagan, dusus))
    return onceki


def dusus_mu(v):
    """Görselde ▼ olan gün (%0,00 dahil; bot/insan.py'deki balon kuralıyla aynı)."""
    g = v.get("gram_deg") or {}
    return g.get("yon") == "dusus" or (g.get("yuzde") or 0) < 0


def poz_okunur_mu(poz):
    try:
        return all((POZ_KLASOR / f"{poz}.{u}").read_text(encoding="utf-8").strip() for u in ("svg", "js"))
    except Exception:
        return False


def istif_pozu(v, tur, gun, ornek=False):
    """İstif hâlinin çizimi (#74): POZLAR'dan biri. Kapalıysa, çapadan önceyse ya da her hatada "istif".
    Önizleme: GORIL_POZ (yalnız --ornek ile) pozu zorlar; düşüş kuralını aşmaz."""
    try:
        z = os.environ.get("GORIL_POZ", "").strip() if ornek else ""
        if z in POZLAR + (POZ_OZEL,):
            poz = z if (z in POZ_DUSUS or not dusus_mu(v)) else "istif"
        else:
            if not POZ_ACIK:
                return "istif"
            n = _adim(gun, tur)
            if n is None:
                return "istif"
            if tur in GUNLUK:   # sabah ve akşam tek zaman sırasında
                olagan, dusus = gunluk_dizisi(2 * n + (1 if tur == "post" else 0))
            else:
                olagan, dusus = poz_dizisi(n, POZ_KAYMA.get(tur, 0))
            poz = dusus if dusus_mu(v) else olagan
        return poz if poz == "istif" or poz_okunur_mu(poz) else "istif"
    except Exception:
        return "istif"


def el_alanlari():
    """Özel balon gününün çizimi: el sallayan; dosyası okunamazsa olağan istif (dönüşümlü poz kullanılmaz)."""
    return poz_alanlari(POZ_OZEL if POZ_ACIK and poz_okunur_mu(POZ_OZEL) else "istif")


def poz_alanlari(poz):
    return {"goril_poz": poz, "maskot": f"goril/{poz}.svg", "maskot_js": f"goril/{poz}.js"}


def poz_takvimi(bas, son, tur="post"):
    """#74 önizleme ve onay için: bas–son arasındaki her günün (olağan, düşüş) pozu."""
    satirlar, gun = [], bas
    while gun <= son:
        n = _adim(gun, tur)
        if n is not None and tur in GUNLUK:
            (so, sd), (ao, ad) = gunluk_dizisi(2 * n), gunluk_dizisi(2 * n + 1)
            satirlar.append(f"{gun.isoformat()} {('Pzt', 'Sal', 'Çar', 'Per', 'Cum')[gun.weekday()]}  sabah olağan={so:7s} "
                            f"düşüş={sd:7s} · akşam olağan={ao:7s} düşüş={ad}")
        elif n is not None:
            o, d = poz_dizisi(n, POZ_KAYMA.get(tur, 0))
            satirlar.append(f"{gun.isoformat()} {('Pzt', 'Sal', 'Çar', 'Per', 'Cum')[gun.weekday()] if gun.weekday() < 5 else ''}"
                            f"  olağan={o:7s} düşüş={d}")
        gun += timedelta(days=1)
    return satirlar


def kutlama_satiri(o, tur, v=None):
    """Haftalık/aylık özette goril kutlarken açıklamanın 2. satırı: nedenini söyler (Rıdvan, 18 Ekim 2026: kutlamanın
    nedeni görünsün). o: v["donem_ozel"] (bot/baslik.py → donem_ozel). Aylık özet ertesi ay paylaşıldığı için
    "bu ay" değil ayın adı ("ekimde", "ekim sonunda") yazılır. Bilinmeyen biçimde boş satır."""
    v = v or {}
    ay = (v.get("ay_adi") or "").split(" ")[0].lower()
    if o.get("tur") == "esik" and o.get("kisa"):
        zaman = "bu hafta" if tur == "hafta" else (v.get("ay_de") or "bu ay")
        return f"🦍 Goril kutluyor: gram gümüş {zaman} {o['kisa']}"
    if o.get("tur") == "zirve" and o.get("ad"):
        if tur == "hafta":
            return f"🦍 Goril kutluyor: gram gümüş haftayı son {o['ad']} en yükseğinde kapattı"
        return f"🦍 Goril kutluyor: gram gümüş {ay + ' sonunda' if ay else 'ay sonunda'} son {o['ad']} en yükseğinde"
    return ""


def sablon_verisi(v, tur, gun, ornek=False):
    """Şablona ve açıklamaya giden alanlar (goril, maskot, maskot_js, goril_satiri)."""
    d = _zorlanan(v, tur, ornek) or durum(v, tur, gun)
    if not d:
        return dict(YOK)
    satir = ""
    if d == "sevinen":
        satir = SATIR[tur]
    elif d == "ozel" and tur in DONEM and v.get("donem_ozel"):
        satir = kutlama_satiri(v["donem_ozel"], tur, v)
    alanlar = {"goril": d, "maskot": f"goril/{d}.svg", "maskot_js": f"goril/{d}.js",
               "goril_satiri": (satir + "\n") if satir else "", "goril_poz": None}
    if d == "istif":
        alanlar.update(poz_alanlari(istif_pozu(v, tur, gun, ornek)))
    return alanlar


def etiket_ekle(etiket, durum_):
    return f"{etiket}{ETIKET_AYRAC}{durum_}" if durum_ in DURUMLAR else etiket


def etiket_ayir(etiket):
    """'Günlük özet · goril: istif (deneme)' → ('Günlük özet (deneme)', 'istif'); goril yoksa (etiket, None)."""
    if ETIKET_AYRAC not in etiket:
        return etiket, None
    bas, son = etiket.split(ETIKET_AYRAC, 1)
    d, _, kalan = son.partition(" ")
    return (bas + (" " + kalan if kalan else "")), (d if d in DURUMLAR else None)


if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 4 and sys.argv[1] == "poz-takvim":
        print("\n".join(poz_takvimi(date.fromisoformat(sys.argv[2]), date.fromisoformat(sys.argv[3]),
                                     sys.argv[4] if len(sys.argv) > 4 else "post")))
    else:
        print("Kullanım: python bot/goril.py poz-takvim 2026-12-21 2027-01-15 [post|reels|hafta|ay]")
