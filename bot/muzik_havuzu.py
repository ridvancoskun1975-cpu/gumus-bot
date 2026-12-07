# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Müzik havuzu (#65; Rıdvan, 6 Aralık 2026 09:10: "müzikler autumn piano ek olarak ekteki müzikler de dönüşümlü
olarak paylaşımlarda random kullanılsın"): hangi paylaşımda hangi parça çalar.

Kural (durumsuz ve tekrar üretilebilir; CLAUDE.md → "Geçmiş paylaşımlar"):
1. Paylaşım sırası: MUZIK_HAVUZU_BASLANGIC'tan başlayarak takvimdeki zamanlı paylaşımlar, saat sırasıyla
   (paylas.yml cron'ları, bot/program.py → cronlar; hafta içi ~14:00 dilimi rehber / aylık özet / rehber arşivi,
   bot/bilgi.py ve bot/aylik.py). Yalnız havuzu kullanan türler sayılır (main.MUZIK_HAVUZU_TURLERI).
2. Sıra parça sayısı kadarlık bloklara bölünür (3 parça → 3'lü blok). Her blokta parçalar karışık sırayla birer kez
   çalar; karışım bloğun ilk paylaşımının tarih ve türünden (sha256) seçilir. Bir bloğun ilk parçası önceki bloğun son
   parçası olamaz: art arda aynı parça hiç gelmez, her parça her 3 paylaşımda bir çalar (dengeli dağılım).
3. Aynı tarih + tür her zaman aynı parçayı verir (rastgele sayı üreteci, kayıt ya da önbellek yok). Aynı çalıştırmadaki
   Reels, hikâyesi ve rehber hikâye videosunun parçaları aynı parçayı kullanır (main.muzik_sec çalıştırma başında bir
   kez seçer).
4. Takvimde olmayan paylaşım (elle başka gün, kart): tarih + türden seçilir, önceki zamanlı paylaşımın parçası
   olmaz.
5. Parçanın dosyası yoksa (indirilemedi) havuzdan düşer: önceki ve sonraki paylaşımın parçası olmayan, o da yoksa
   önceki paylaşımınki olmayan bir parça seçilir; hiçbir dosya yoksa main bugünkü gibi Autumn Piano yolunu kullanır.

Ayarlar bot/main.py'de (MUZIK_HAVUZU, MUZIK_HAVUZU_TURLERI, MUZIK_HAVUZU_BASLANGIC, MUZIK_PARCALARI); bu modül yalnız
hesaplar. Takvim tablosu: python bot/muzik_havuzu.py takvim 2026-12-13 2027-01-10
"""
import hashlib
import itertools
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aylik  # noqa: E402
import bilgi  # noqa: E402
import program  # noqa: E402

# Hafta içi ~14:00 dilimi (paylas.yml "Türü belirle"): rehber günü bilgi, değilse aylık özet günü ay, değilse rehber
# arşivi günü kisa; hiçbiri değilse o gün bu dilimde paylaşım yok.
ORTA_DILIM_TURU = "bilgi"
# Hikâye türü (Run workflow → tür: hikaye) rehber bölümünün hikâye videosudur: rehber günüyle aynı parça.
TUR_ESLEME = {"hikaye": "bilgi"}
SONRAKI_GUN = 9   # sonraki paylaşımı bulmak için en çok bu kadar gün ileri bakılır (dar kapsamda da haftada 2 paylaşım var)


def havuz_turu(tur):
    return TUR_ESLEME.get(tur, tur)


def _tohum(metin, n):
    """0..n-1 — metinden sabit seçim (sha256; Python sürümüne ve makineye bağlı değil)."""
    return int(hashlib.sha256(metin.encode("utf-8")).hexdigest(), 16) % n


def gunun_paylasimlari(gun, cron_turleri, takvimler=None):
    """[tür] — o gün zamanlı giden paylaşımlar, saat sırasıyla."""
    rehber, arsiv = takvimler or (bilgi.takvim(), bilgi.arsiv_takvim())
    liste = []
    for cron, tur in cron_turleri:
        saat, gunler = program.cron_coz(cron)
        if gun.weekday() not in gunler:
            continue
        if tur == ORTA_DILIM_TURU:
            iso = gun.isoformat()
            if iso in rehber:
                tur = "bilgi"
            elif aylik.bugun_mu(gun):
                tur = "ay"
            elif iso in arsiv:
                tur = "kisa"
            else:
                continue
        liste.append((saat, tur))
    return [t for _, t in sorted(liste)]


def dizi(baslangic, bitis, turler, cron_turleri=None):
    """[(gün, tür)] — baslangic ile bitis (dahil) arasında havuzu kullanan zamanlı paylaşımlar, sırayla."""
    cron_turleri = cron_turleri if cron_turleri is not None else program.cronlar()
    takvimler = (bilgi.takvim(), bilgi.arsiv_takvim())
    sonuc = []
    gun = baslangic
    while gun <= bitis:
        sonuc += [(gun, t) for t in gunun_paylasimlari(gun, cron_turleri, takvimler) if t in turler]
        gun += timedelta(days=1)
    return sonuc


def atamalar(sira, parca_sayisi):
    """[parça sırası] — sıradaki her paylaşımın parçası (kural 2)."""
    if parca_sayisi <= 1:
        return [0] * len(sira)
    sonuc, son = [], None
    for i in range(0, len(sira), parca_sayisi):
        blok = sira[i:i + parca_sayisi]
        adaylar = [p for p in itertools.permutations(range(parca_sayisi)) if son is None or p[0] != son]
        gun, tur = blok[0]
        p = adaylar[_tohum(f"muzik-havuzu|{gun.isoformat()}|{tur}", len(adaylar))]
        sonuc += p[:len(blok)]
        son = p[len(blok) - 1]
    return sonuc


def ideal(gun, tur, turler, baslangic, parca_sayisi, cron_turleri=None):
    """(önceki, bu, sonraki) — dosya durumuna bakmadan parça sıraları (önceki/sonraki yoksa None) ve takvimde mi.
    Dönüş: {"onceki", "parca", "sonraki", "takvimde", "sira"}."""
    sira = dizi(baslangic, gun + timedelta(days=SONRAKI_GUN), turler, cron_turleri)
    ata = atamalar(sira, parca_sayisi)
    if (gun, tur) in sira:
        i = sira.index((gun, tur))
        return {"onceki": ata[i - 1] if i else None, "parca": ata[i],
                "sonraki": ata[i + 1] if i + 1 < len(ata) else None, "takvimde": True, "sira": i}
    # kural 4: takvimde yok (elle başka gün ya da takvimde olmayan tür)
    onceki = [a for (g, _), a in zip(sira, ata) if g < gun]
    onceki = onceki[-1] if onceki else None
    adaylar = [i for i in range(parca_sayisi) if i != onceki] or list(range(parca_sayisi))
    return {"onceki": onceki, "parca": adaylar[_tohum(f"muzik-elle|{gun.isoformat()}|{tur}", len(adaylar))],
            "sonraki": None, "takvimde": False, "sira": None}


def uygula(secim, mevcut, tohum):
    """Dosyası olan parçalardan (mevcut: parça sıraları) kural 5'e göre seçer; hiçbiri yoksa None."""
    mevcut = sorted(mevcut)
    if secim["parca"] in mevcut:
        return secim["parca"]
    adaylar = ([i for i in mevcut if i not in (secim["onceki"], secim["sonraki"])]
               or [i for i in mevcut if i != secim["onceki"]] or mevcut)
    return adaylar[_tohum(f"muzik-dusme|{tohum}", len(adaylar))] if adaylar else None


def takvim_tablosu(baslangic, bitis, turler, havuz_baslangic, adlar, cron_turleri=None):
    """[(gün, tür, parça adı)] — bitis'e kadar takvimdeki havuz paylaşımları (bütün parçalar varken)."""
    sira = dizi(havuz_baslangic, bitis, turler, cron_turleri)
    ata = atamalar(sira, len(adlar))
    return [(g, t, adlar[a]) for (g, t), a in zip(sira, ata) if g >= baslangic]


if __name__ == "__main__":
    import main
    komut = sys.argv[1] if len(sys.argv) > 1 else "takvim"
    if komut == "takvim":
        bas = date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else main.MUZIK_HAVUZU_BASLANGIC
        son = date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else bas + timedelta(days=27)
        turler = main.MUZIK_HAVUZU_TURLERI
        if len(sys.argv) > 4:
            turler = {"tum": main.MUZIK_HAVUZU_TUM, "dar": main.MUZIK_HAVUZU_DAR}[sys.argv[4]]
        adlar = [p["ad"] for p in main.MUZIK_PARCALARI]
        for g, t, ad in takvim_tablosu(bas, son, turler, main.MUZIK_HAVUZU_BASLANGIC, adlar):
            print(f"{g.isoformat()} {bilgi.GUNLER[g.weekday()]}  {t:<6} {ad}")
    else:
        sys.exit(f"Bilinmeyen komut: {komut} (takvim)")
