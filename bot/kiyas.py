# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Yıl sonu kıyas Reels'i: "2026'da 10.000 ₺ ne oldu?" (#79; Rıdvan, 28 Aralık 2026: görünüm "Hepsi uygun", büyütülen yazı
"uygun", "Reels'in altına yazılacak metni onaylıyorum").

Yılbaşında 10.000 ₺ ile alınan doların, altının ve gümüşün yıl sonu değeri; kendi kayıtlarımızdan. Gün: GUNLER (2 Ocak 2027
cumartesi), haftalık özet GİTTİKTEN sonra aynı paylas.yml çalıştırmasında, ayrı ve korumalı adımlarda; hikâyesi yok.

Veri (özel gumus-kayit deposundan iner, bu depoda durmaz): yıl başı arsiv/metalcharts-gunluk.json, yıl sonu
yedek/gecmis.json (31 Aralık'ın son kaydı). Kayıtlardan biri yoksa ya da oran akla uygun değilse Reels hiç üretilmez.

Buradaki hiçbir hata haftalık özeti, hikâyesini ya da siteyi etkilemez (continue-on-error + süre sınırı). Günlük sınıra
SAYILIR: haftalık özet + hikâyesi 2, bu 1 → o gün 3. Sayısı "fikir-gorunen-<deneme>-<sayı>" eserinde durur
(bot/sinir.py → FIKIR_ESER_ONEKI; öneri postuyla aynı gün çalışmaz).
Kapatma: KIYAS = False. Metin, görünüm ya da gün değişecekse önce önizleme ve onay.

Kullanım: python bot/kiyas.py bugun-mu                       → günü ve zamanı uygunsa çıkış kodu 0
          python bot/kiyas.py indirilecekler                 → gumus-kayit yolu<TAB>yerel ad
          python bot/kiyas.py hazirla --cikti D --veri V [--gun G] [--son YYYY-AA-GG]   (--gun, --son: önizleme)
          python bot/kiyas.py yayinla --cikti site --url <site adresi> --gorunen <dosya>
Sınama: python bot/test_kiyas.py
"""
import argparse
import json
import os
import sys
import time
from datetime import date, datetime, time as saat, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))

TR = ZoneInfo("Europe/Istanbul")
KIYAS = True
TUR = "hafta"                                  # bu türün çalıştırmasında gider
GUNLER = {date(2027, 1, 2): 2026}              # paylaşım günü → anlatılan yıl
TUTAR = 10_000
SURE_SN = 12
SON_SAAT = saat(18, 0)
GEC_DK = 60                                    # haftalık özet hedefinden bu kadar geç bittiyse gitmez
ARA_SN = int(os.environ.get("KIYAS_ARA_SN", "20"))
YENIDEN_SN = int(os.environ.get("KIYAS_YENIDEN_SN", "240"))   # hazırlık düşerse ikinci denemeden önce
YAYIN_SINIR_SN = 20 * 60                       # bundan geç yayın isteği gönderilmez (adımın sınırı 25 dk)
YENIDEN_SINIR_SN = 7 * 60                      # ilk deneme bundan uzun sürdüyse ikincisi yok (adımın sınırı 25 dk)
OKUMA_ARA_SN = int(os.environ.get("KIYAS_OKUMA_ARA_SN", "10"))
META = "kiyas.json"
DOSYALAR = (("arsiv/metalcharts-gunluk.json", "arsiv.json"), ("yedek/gecmis.json", "gecmis.json"))
ORAN_ARALIGI = (0.2, 5.0)                      # yıl içi değişim bunun dışındaysa kayıt bozuk sayılır
MUZIK_SIRASI = ("pearl", "daybreak", "autumn")   # o günkü haftalık özetin ve ertesi paylaşımın parçası atlanır (#65)
ETIKETLER = "#gümüş #gramgümüş #gümüşfiyatları #külçegümüş #silver"
BULUNMA = ["ta", "ta", "ta", "da", "ta", "da", "da", "ta", "de", "de", "da", "ta"]   # Ocak'ta … Aralık'ta


def baslik(yil):
    """Açıklamanın ilk satırı; çift paylaşım kilidi de bundan tanır."""
    return f"{yil}'da 10.000 ₺ ne oldu?" if str(yil)[-1] in "69" else f"{yil} yılında 10.000 ₺ ne oldu?"


# ---------------------------------------------------------------- hesap

def _kayit(kayitlar, gun):
    k = (kayitlar or {}).get(gun)
    try:
        d = {a: float(k[a]) for a in ("gumus", "altin", "dolar")}
    except (TypeError, KeyError, ValueError):
        return None
    return {**d, "kur_tarihi": k.get("kur_tarihi") or gun} if all(v > 0 for v in d.values()) else None


def hesapla(arsiv, gecmis, yil, son=None):
    """Yıl başı ve yıl sonu kayıtlarından 10.000 ₺'nin değerleri; veri eksik ya da şüpheliyse None (nedeni günlüğe)."""
    bas_gun, son_gun = f"{yil - 1}-12-31", son or f"{yil}-12-31"
    b = _kayit(arsiv, bas_gun) or _kayit(gecmis, bas_gun)
    s = _kayit(gecmis, son_gun) or _kayit(arsiv, son_gun)
    if not b or not s:
        print(f"::warning::Kıyas Reels'i üretilmedi: {bas_gun if not b else son_gun} kaydı yok ya da eksik.")
        return None
    tl = {"dolar": lambda k: k["dolar"], "altin": lambda k: k["altin"] * k["dolar"], "gumus": lambda k: k["gumus"] * k["dolar"]}
    oran = {a: f(s) / f(b) for a, f in tl.items()}
    if not all(ORAN_ARALIGI[0] < o < ORAN_ARALIGI[1] for o in oran.values()):
        print("::warning::Kıyas Reels'i üretilmedi: yıllık değişim akla uygun değil, kayıtlara bakılmalı.")
        return None
    # Yılın en yüksek gümüş günü (günlük kayıtlar)
    zirve = max(((tl["gumus"](k) / tl["gumus"](b), g) for kay in (arsiv, gecmis) for g in (kay or {})
                 if g.startswith(f"{yil}-") and g <= son_gun and (k := _kayit(kay, g))), default=None)
    return {"yil": yil, "bas": bas_gun, "son": son_gun, "deger": {a: TUTAR * o for a, o in oran.items()},
            "zirve": {"gun": zirve[1], "deger": TUTAR * zirve[0]} if zirve and zirve[0] <= ORAN_ARALIGI[1] else None,
            "kur": [b["kur_tarihi"], s["kur_tarihi"]]}


def _tarih(iso, yilli=True):
    import main
    g = date.fromisoformat(iso)
    return f"{g.day} {main.AYLAR[g.month - 1]}" + (f" {g.year}" if yilli else "")


def sablon_verisi(h):
    import main
    en = max(TUTAR, *h["deger"].values())
    satirlar = []
    for ad, a in (("Dolar", "dolar"), ("Altın", "altin"), ("Gümüş", "gumus")):
        v = h["deger"][a]
        yuzde = 100 * v / TUTAR - 100
        satirlar.append({"ad": ad, "deger": round(v), "metin": main.tr_sayi(v, 0), "oran": round(100 * v / en, 2), "notu": None,
                         "deg": {"yon": "artis" if yuzde >= 0 else "dusus", "metin": "%" + main.tr_sayi(abs(yuzde), 1)}})
    z = h["zirve"]
    if z and z["deger"] > 1.02 * max(TUTAR, h["deger"]["gumus"]):   # yalnız anlamlı bir zirve varsa
        ay = date.fromisoformat(z["gun"]).month
        satirlar[-1]["notu"] = f"{_tarih(z['gun'], False)}'{BULUNMA[ay - 1]} {main.tr_sayi(z['deger'], 0)} ₺ değerindeydi"
    return {"yil": h["yil"], "satirlar": satirlar, "esik": round(100 * TUTAR / en, 2),
            "donem": f"{_tarih(h['bas'])} – {_tarih(h['son'])}", "hesap": main.hesap_adi()}


def aciklama(h, kunye):
    """Rıdvan'ın 28 Aralık 2026'da onayladığı metin + kaynaklar; telif satırını paylaşım katmanı ekler."""
    import main
    d = {a: main.tr_sayi(v, 0) for a, v in h["deger"].items()}
    kur = " ve ".join(date.fromisoformat(k).strftime("%d.%m.%Y") for k in h["kur"])
    satirlar = [baslik(h["yil"]), "",
                f"Yılbaşında 10.000 ₺ ile alınsaydı, yıl sonundaki değeri: dolar {d['dolar']} ₺, altın {d['altin']} ₺, "
                f"gümüş {d['gumus']} ₺.", "", "Bir tanıdığınıza gönderin.", "",
                "Alış-satış farkı, vergi ve enflasyon hesapta yok. Bilgi amaçlıdır, yatırım tavsiyesi değildir.", "",
                "Metal fiyatları: MetalCharts (metalcharts.org)",
                f"Dolar/TL: ECB referans kurlarından EUR çaprazıyla hesaplandı, {main.KUR_ARACI[0]} ({kur} kurları)"]
    if kunye:
        satirlar.append(f"Müzik: {kunye}")
    return "\n".join(satirlar + ["", ETIKETLER])


# ---------------------------------------------------------------- üretim

def _muzik(gun):
    """Haftalık özetin ve ondan sonraki paylaşımın parçasından farklı, dosyası olan ilk parça (art arda aynı parça
    çalmasın); öylesi yoksa haftalık özetinkinden farklı olan, o da yoksa None (olağan müzik)."""
    import main
    import muzik_havuzu as mh
    try:
        secim = mh.ideal(gun, TUR, main.MUZIK_HAVUZU_TURLERI, main.MUZIK_HAVUZU_BASLANGIC, len(main.MUZIK_PARCALARI))
        haftalik, sonraki = (None if i is None else main.MUZIK_PARCALARI[i]["anahtar"] for i in (secim["parca"], secim["sonraki"]))
    except Exception:
        haftalik = sonraki = None
    parcalar = {p["anahtar"]: p for p in main.MUZIK_PARCALARI}
    for a in sorted(MUZIK_SIRASI, key=lambda a: 2 * (a == haftalik) + (a == sonraki)):   # sıralama kararlı
        p = parcalar.get(a)
        if p and Path(p["yerel"]).exists() and (not p["kayit_yolu"] or main._muzik_cozulur(p["yerel"])):
            return p
    return None


def hazirla(cikti, gun, veri_klasoru, son=None):
    import main
    cikti = Path(cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    (cikti / META).unlink(missing_ok=True)
    if not KIYAS or gun not in GUNLER:
        return None
    kay = []
    for _, yerel in DOSYALAR:
        try:
            kay.append(json.loads((Path(veri_klasoru) / yerel).read_text(encoding="utf-8")))
        except (OSError, ValueError):
            print(f"::warning::Kıyas Reels'i üretilmedi: {yerel} okunamadı.")
            return None
    h = hesapla(*kay, GUNLER[gun], son)
    if h is None:
        return None
    veri = sablon_verisi(h)
    p = _muzik(gun)
    ad = f"kiyas-{h['yil']}"
    main.gorsel_uret("kiyas", veri, cikti / f"{ad}-kapak.jpg")
    if not main.hareketli_video_uret("kiyas", veri, cikti / f"{ad}.mp4", sure=SURE_SN, muzik=p and p["yerel"]):
        print("::warning::Kıyas Reels'i üretilmedi: hareketli video çıkmadı.")
        return None
    # Parça dosyası yoksa olağan müzik çalar: künyesi yine yazılır (lisans); hiç müzik yoksa satır da yok
    muzik = p["ad"] if p else main.muzik_adi()
    kunye = main.muzik_kunyesi(p) if muzik else ""
    meta = {"tur": "kiyas", "gun": gun.isoformat(), "yil": h["yil"], "dosya": f"{ad}.mp4", "kapak": f"{ad}-kapak.jpg",
            "kapak_ms": (SURE_SN - 1) * 1000, "muzik": muzik, "aciklama": aciklama(h, kunye)}
    (cikti / META).write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Kıyas Reels'i hazır: {meta['dosya']} (müzik: {meta['muzik'] or 'yok'})")
    return meta


# ---------------------------------------------------------------- paylaşım

def _bugun_var_mi(simdi, imza):
    """Bu Reels bugün (TR) Instagram'da var mı; 3 denemede okunamazsa None (çağıran paylaşmaz)."""
    import main
    for deneme in range(3):
        try:
            veri = main._istek("GET", "me/media", fields="id,caption,timestamp", limit=15)
            break
        except Exception as e:
            if deneme == 2:
                print(f"::warning::Kıyas Reels'i: bugünkü gönderiler okunamadı ({type(e).__name__}); çift paylaşım olmasın "
                      "diye paylaşılmadı.")
                return None
            time.sleep(OKUMA_ARA_SN * (deneme + 1))
    for m in veri.get("data", []):
        try:
            zaman = datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(TR)
        except (KeyError, ValueError):
            continue
        if zaman.date() == simdi.date() and (m.get("caption") or "").startswith(imza):
            return True
    return False


def _yer_var_mi(simdi, gorunen_dosya):
    """Günlük sınırda bir içerik için daha yer var mı; sayı okunamazsa False (sınır Rıdvan'ın onayı olmadan aşılmaz)."""
    import sinir
    try:
        bugun = sinir.toplam(sinir.say(simdi)) + int(Path(gorunen_dosya).read_text(encoding="utf-8").strip())
    except Exception as e:
        print(f"::warning::Kıyas Reels'i: bugünkü içerik sayısı okunamadı ({type(e).__name__}); paylaşılmadı.")
        return False
    if bugun + 1 > sinir.bugunun_siniri(simdi.date()):
        print("::warning::Kıyas Reels'i: günlük sınır dolu; paylaşılmadı.")
        return False
    return True


def yayinla(cikti, taban_url, gorunen_dosya, simdi=None):
    """Haftalık özetten SONRA çağrılır; en çok iki kez dener. Döner: takipçiye gösterilen içerik sayısı (0 ya da 1)."""
    import main
    import program
    yol = Path(cikti) / META
    if not yol.exists():
        print("Kıyas Reels'i: paylaşılacak içerik yok.")
        return 0
    meta = json.loads(yol.read_text(encoding="utf-8"))
    simdi = (simdi or datetime.now(TR)).astimezone(TR)
    gun = date.fromisoformat(meta["gun"])
    if not KIYAS or gun not in GUNLER or gun != simdi.date():
        print(f"::warning::Kıyas Reels'i: içerik {meta['gun']} için, bugün {simdi.date()}; paylaşılmadı.")
        return 0
    s, d = program.HEDEF_SAATLERI[TUR]
    if simdi.time() > SON_SAAT or simdi > simdi.replace(hour=s, minute=d, second=0, microsecond=0) + timedelta(minutes=GEC_DK):
        print(f"::warning::Kıyas Reels'i: haftalık özet geç bitti (saat {simdi:%H:%M}); bugün paylaşılmadı.")
        return 0
    if not _yer_var_mi(simdi, gorunen_dosya):
        return 0
    imza = baslik(meta["yil"])
    bas = time.monotonic()
    time.sleep(ARA_SN)
    atildi = False   # yayın isteği gitti: sonuç okunamazsa çıkmış sayılır (günlük sayı eksik kalmasın)
    for deneme in range(2):   # ikinci deneme yalnız yayın isteği hiç gitmediyse (çift Reels olmasın)
        var = _bugun_var_mi(simdi, imza)
        if var is None:
            return 1 if atildi else 0
        if var:
            print("Kıyas Reels'i bugün Instagram'da var; yeniden paylaşılmadı.")
            return 1 if deneme else 0
        try:
            taban = taban_url.rstrip("/")
            url = f"{taban}/{meta['dosya']}"
            main._url_hazir_mi(url, sure_sn=120)
            kid = main.hesap_bilgisi()["user_id"]
            k = main._reels_konteyneri(kid, url, meta, taban)
            if time.monotonic() - bas > YAYIN_SINIR_SN:   # adım yayın isteği sırasında kesilmesin
                print("::warning::Kıyas Reels'i: Instagram çok yavaş; paylaşılmadı.")
                return 0
            atildi = True
            sonuc = main._istek("POST", f"{kid}/media_publish", creation_id=k["id"])
            print(f"Paylaşıldı: kıyas Reels'i (medya id {sonuc.get('id')})")
            return 1
        except Exception as e:
            # Hata metni yazılmaz: bağlantı hatasının metninde erişim anahtarı geçebilir, günlük herkese açık
            print(f"::warning::Kıyas Reels'i paylaşılamadı ({type(e).__name__}).")
            if deneme or atildi or time.monotonic() - bas > YENIDEN_SINIR_SN:
                break
            time.sleep(YENIDEN_SN)
    if not atildi:
        return 0
    time.sleep(2 * ARA_SN)   # çıkmış Reels listede birkaç saniye geç görünebilir
    return 0 if _bugun_var_mi(simdi, imza) is False else 1


def main_():
    ap = argparse.ArgumentParser()
    alt = ap.add_subparsers(dest="komut", required=True)
    alt.add_parser("bugun-mu")
    alt.add_parser("indirilecekler")
    h = alt.add_parser("hazirla")
    h.add_argument("--cikti", required=True)
    h.add_argument("--veri", required=True)
    h.add_argument("--gun", type=date.fromisoformat)
    h.add_argument("--son")
    y = alt.add_parser("yayinla")
    y.add_argument("--cikti", required=True)
    y.add_argument("--url", required=True)
    y.add_argument("--gorunen", required=True)
    a = ap.parse_args()
    if a.komut == "bugun-mu":
        import kitap_tanitim
        if not KIYAS or datetime.now(TR).date() not in GUNLER:
            sys.exit(1)
        if not kitap_tanitim.zaman_var(TUR):   # özetin hedef saatine 10 dk'dan az kaldıysa özet beklemesin
            print("::warning::Kıyas Reels'i üretilmedi: haftalık özetin saatine az kaldı, özet gecikmesin.")
            sys.exit(1)
    elif a.komut == "indirilecekler":
        for yol, yerel in DOSYALAR:
            print(yol, yerel, sep="\t")
    elif a.komut == "hazirla":
        hazirla(a.cikti, a.gun or datetime.now(TR).date(), a.veri, a.son)
    else:
        n = yayinla(a.cikti, a.url, a.gorunen)
        if n and os.environ.get("KIYAS_GORUNEN_DOSYA"):
            Path(os.environ["KIYAS_GORUNEN_DOSYA"]).write_text(str(n), encoding="utf-8")


if __name__ == "__main__":
    main_()
