# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Öneri çağrısı gönderisi, ayda iki kez (#73; Rıdvan, 16 Aralık 2026 14:53: "ayda 2 kere önerilerini bildirebileceklerini
anlatan bir post hazırla."; görseller, açıklama ve günler 16:18 "uygun").

Gün: cumartesi, haftalık özet GİTTİKTEN sonra aynı paylas.yml çalıştırmasında, ayrı ve korumalı adımda. 2 ve 30 Ocak 2027;
Şubat 2027'den itibaren ayın 1. ve 3. cumartesisi. Kitap tanıtımı gününe denk gelirse gitmez. Ayın ilkinde METINLER[0],
ikincisinde METINLER[1]. Sessiz görsel (1080×1350, templates/fikir-gonderi.html): yapay zekâ satırı ve etiketi yok.

Buradaki hiçbir hata haftalık özeti, hikâyesini ya da siteyi etkilemez (continue-on-error + süre sınırı). Günlük sınıra
SAYILIR (muafiyet yok): haftalık özet + hikâyesi 2, bu 1 → o gün 3. Sınır aşılacaksa ya da sayı okunamazsa gönderi gitmez.
Sayısı "fikir-gorunen-<deneme>-<sayı>" eserinde durur (bot/sinir.py → FIKIR_ESER_ONEKI).

Altına yazılan yorumları bot/yorum_topla.py Öneri Kutusu'na taşır (açıklamadaki gunlukgumus.com/fikir'den tanır).
Kapatma: FIKIR_POSTU = False. Metin, görsel ya da gün değişecekse önce önizleme ve onay.

Kullanım: python bot/fikir_postu.py takvim 2027-01-01 2027-12-31      → günler ve metinler
          python bot/fikir_postu.py hazirla --cikti D [--tur hafta] [--gun G]   (--gun: önizleme)
          python bot/fikir_postu.py yayinla --cikti site --url <site adresi> --gorunen <dosya>
Sınama: python bot/test_fikir_postu.py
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
FIKIR_POSTU = False   # DURDU, 23 Aralık 2026: gönderi kapalı olan fikir/ sayfasına yönlendirir; bot/sayfa.py → FIKIR_KUTUSU
TUR = "hafta"                                              # bu türün çalıştırmasında gider
OCAK = (date(2027, 1, 2), date(2027, 1, 30))               # 9, 16, 23 Ocak kitap tanıtımı
KURAL_BASLANGIC = date(2027, 2, 1)                         # buradan sonra ayın 1. ve 3. cumartesisi
SON_SAAT = saat(18, 0)
GEC_DK = 60                                                # haftalık özet hedefinden bu kadar geç bittiyse gitmez
ARA_SN = int(os.environ.get("FIKIR_ARA_SN", "20"))
YENIDEN_SN = int(os.environ.get("FIKIR_YENIDEN_SN", "120"))
OKUMA_ARA_SN = int(os.environ.get("FIKIR_OKUMA_ARA_SN", "10"))
META = "fikir-postu.json"
METINLER = (
    {"baslik": ["Günlük Gümüş'te", "ne görmek", "istersiniz?"], "cumle": "Aklınızdaki fikri yazın; her fikri tek tek okuyoruz."},
    {"baslik": ["Bu sayfayı", "birlikte", "büyütelim"], "cumle": "Eklememizi ya da değiştirmemizi istediğiniz ne varsa yazın."},
)
IMZA = "gunlukgumus.com/fikir sayfasından gönderin"        # çift paylaşım kilidi
ACIKLAMA = ("💡 Günlük Gümüş'te ne görmek istersiniz?\n\n"
            "Fikrinizi yorumlara yazın ya da " + IMZA + " (link bio'da). Her fikri tek tek okuyoruz.\n\n"
            "Yatırım sorularına yanıt veremiyoruz. Bilgi amaçlıdır, yatırım tavsiyesi değildir.\n\n"
            "#gümüş #gramgümüş #gümüşfiyatları #gümüşrehberi #külçegümüş")


def metin_no(gun):
    """O gün öneri postu varsa metnin sırası (0 ya da 1), yoksa None."""
    if not FIKIR_POSTU or gun.weekday() != 5:
        return None
    if gun < KURAL_BASLANGIC:
        return OCAK.index(gun) if gun in OCAK else None
    import kitap_tanitim
    if kitap_tanitim.kitap_gunu(gun) is not None:
        return None
    return {0: 0, 2: 1}.get((gun.day - 1) // 7)


def hazirla(cikti, gun):
    import bilgi
    import main
    cikti = Path(cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    (cikti / META).unlink(missing_ok=True)
    no = metin_no(gun)
    if no is None:
        return None
    gorsel = cikti / f"fikir-postu-{gun.isoformat()}.jpg"
    main.gorsel_uret("fikir-gonderi", {**METINLER[no], "site": bilgi.SITE, "hesap": main.hesap_adi()}, gorsel)
    meta = {"tur": "fikir", "gun": gun.isoformat(), "metin": no, "dosya": gorsel.name, "aciklama": ACIKLAMA}
    (cikti / META).write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Öneri postu hazır: {gorsel.name} ({' '.join(METINLER[no]['baslik'])})")
    return meta


# ---------------------------------------------------------------- paylaşım

def _bugun_var_mi(simdi):
    """Bugün (TR) bu gönderi Instagram'da var mı; 3 denemede okunamazsa None (çağıran paylaşmaz)."""
    import main
    for deneme in range(3):
        try:
            veri = main._istek("GET", "me/media", fields="id,caption,timestamp", limit=15)
            break
        except Exception as e:
            if deneme == 2:
                print(f"::warning::Öneri postu: bugünkü gönderiler okunamadı ({type(e).__name__}); çift paylaşım olmasın "
                      "diye paylaşılmadı.")
                return None
            time.sleep(OKUMA_ARA_SN * (deneme + 1))
    for m in veri.get("data", []):
        try:
            zaman = datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(TR)
        except (KeyError, ValueError):
            continue
        if zaman.date() == simdi.date() and IMZA in (m.get("caption") or ""):
            return True
    return False


def _yer_var_mi(simdi, gorunen_dosya):
    """Günlük sınırda (bot/sinir.py) bir içerik için daha yer var mı. Sayı okunamazsa False: Rıdvan'ın onayı olmadan
    sınır aşılmaz."""
    import sinir
    try:
        bu = int(Path(gorunen_dosya).read_text(encoding="utf-8").strip())
        bugun = sinir.toplam(sinir.say(simdi)) + bu
    except Exception as e:
        print(f"::warning::Öneri postu: bugünkü içerik sayısı okunamadı ({type(e).__name__}); paylaşılmadı.")
        return False
    if bugun + 1 > sinir.bugunun_siniri(simdi.date()):
        print("::warning::Öneri postu: günlük sınır dolu; paylaşılmadı.")
        return False
    return True


def yayinla(cikti, taban_url, gorunen_dosya, simdi=None):
    """Haftalık özetten SONRA çağrılır. Döner: takipçiye gösterilen içerik sayısı (0 ya da 1)."""
    import main
    import program
    yol = Path(cikti) / META
    if not yol.exists():
        print("Öneri postu: paylaşılacak içerik yok.")
        return 0
    meta = json.loads(yol.read_text(encoding="utf-8"))
    simdi = (simdi or datetime.now(TR)).astimezone(TR)
    gun = date.fromisoformat(meta["gun"])
    if metin_no(gun) is None or gun != simdi.date():
        print(f"::warning::Öneri postu: içerik {meta['gun']} için, bugün {simdi.date()}; paylaşılmadı.")
        return 0
    s, d = program.HEDEF_SAATLERI[TUR]
    atildi = False   # yayın isteği Instagram'a gitti: sonuç okunamazsa çıkmış sayılır (günlük sayı eksik kalmasın)
    if simdi.time() > SON_SAAT or simdi > simdi.replace(hour=s, minute=d, second=0, microsecond=0) + timedelta(minutes=GEC_DK):
        print(f"::warning::Öneri postu: haftalık özet geç bitti (saat {simdi:%H:%M}); bugün paylaşılmadı.")
        return 0
    if not _yer_var_mi(simdi, gorunen_dosya):
        return 0
    url = f"{taban_url.rstrip('/')}/{meta['dosya']}"
    time.sleep(ARA_SN)
    for deneme in range(2):
        var = _bugun_var_mi(simdi)   # her denemeden önce: Instagram hata dönüp yine de yayımlamış olabilir
        if var is None:
            return 1 if atildi else 0
        if var:
            print("Öneri postu bugün Instagram'da var; yeniden paylaşılmadı.")
            return 1 if deneme else 0
        try:
            main._url_hazir_mi(url, sure_sn=120)   # haftalık özet aynı yayından dosyasını az önce aldı
            kid = main.hesap_bilgisi()["user_id"]
            k = main._istek("POST", f"{kid}/media", image_url=url, caption=main.aciklama_telif(meta["aciklama"]))
            main._hazir_olmasini_bekle(k["id"])
            atildi = True
            sonuc = main._istek("POST", f"{kid}/media_publish", creation_id=k["id"])
            print(f"Paylaşıldı: öneri postu (medya id {sonuc.get('id')})")
            return 1
        # Hata metni yazılmaz: bağlantı hatasının metninde erişim anahtarı geçebilir, günlük herkese açık
        except main.ErisimEngeli:
            print("::warning::Öneri postu: Instagram geçici engel verdi.")
            if deneme == 0:
                time.sleep(YENIDEN_SN)
        except Exception as e:
            print(f"::warning::Öneri postu paylaşılamadı ({type(e).__name__}).")
            break
    if not atildi:
        return 0
    return 0 if _bugun_var_mi(simdi) is False else 1


def main_():
    ap = argparse.ArgumentParser()
    alt = ap.add_subparsers(dest="komut", required=True)
    t = alt.add_parser("takvim")
    t.add_argument("bas", type=date.fromisoformat)
    t.add_argument("son", type=date.fromisoformat)
    h = alt.add_parser("hazirla")
    h.add_argument("--cikti", required=True)
    h.add_argument("--tur", default=TUR)
    h.add_argument("--gun", type=date.fromisoformat)
    y = alt.add_parser("yayinla")
    y.add_argument("--cikti", required=True)
    y.add_argument("--url", required=True)
    y.add_argument("--gorunen", required=True)
    a = ap.parse_args()
    if a.komut == "takvim":
        g = a.bas
        while g <= a.son:
            if metin_no(g) is not None:
                print(g.isoformat(), " ".join(METINLER[metin_no(g)]["baslik"]), sep="\t")
            g += timedelta(days=1)
    elif a.komut == "hazirla":
        import kitap_tanitim
        if a.gun:
            hazirla(a.cikti, a.gun)
        elif a.tur == TUR and metin_no(datetime.now(TR).date()) is not None:
            if kitap_tanitim.zaman_var(TUR):   # özetin hedef saatine 10 dk'dan az kaldıysa özet görseli beklemesin
                hazirla(a.cikti, datetime.now(TR).date())
            else:
                print("::warning::Öneri postu üretilmedi: haftalık özetin saatine az kaldı, özet gecikmesin.")
    else:
        n = yayinla(a.cikti, a.url, a.gorunen)
        if n and os.environ.get("FIKIR_GORUNEN_DOSYA"):
            Path(os.environ["FIKIR_GORUNEN_DOSYA"]).write_text(str(n), encoding="utf-8")


if __name__ == "__main__":
    main_()
