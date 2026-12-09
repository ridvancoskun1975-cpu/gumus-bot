# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Kitap tanıtımı: Gümüş uzmanlık kitabının 2027 baskısı için geri sayım (Rıdvan, 9 Aralık 2026 14:23–14:46).

Rıdvan: "son 4 gün kala kitap tanıtım reklamı yapalım . post olarak ve instagram reklamı olarak"; "bu hafta ve gelecek hafta
bir beklenti postu paylaşalım"; "müziği seçelim ve sesli olsun . otomatik paylaşım olsun. ön izleme göreyim onay vereyim";
"yapmışken son haftaya da 1 tane koyalım"; 14:33 "sayılar artabilir sorun yok. reels, hikaye ve post olarak çıkacak hepsi";
14:35 "ses ve müzik kullandığımız ses ve müzikler den random seçebilirsin"; 14:36 "ama okuma saçma olmasın … önlem alalım";
14:46 "PDF pi di ef okunuyor genelde".

Her kitap gününde (GUNLER) üç içerik gider: sesli, müzikli dikey Reels (templates/kitap.html), aynı videonun hikâyesi ve akış
gönderisi (templates/kitap-gonderi.html, 1080×1350; sessiz görsel: yapay zekâ satırı ve AI etiketi yok). Sıra: o günün olağan
paylaşımı (cumartesi haftalık özet, 28 Aralık pazartesi sabah Reels'i) → kitap Reels'i → kitap hikâyesi → kitap gönderisi.
Hepsi aynı paylas.yml çalıştırmasında, olağan paylaşım GİTTİKTEN sonra, ayrı ve korumalı adımda (continue-on-error + süre
sınırı); kitap tarafındaki hiçbir hata olağan paylaşımı, hikâyesini ya da siteyi etkilemez. Yeni cron ya da dış tetik
(dis-tetik/Kod.gs) değişikliği yok. Günlük sınıra sayılmaz: bot/sinir.py → KITAP_TANITIM_MUAF.

Seslendirme ÖNCEDEN kaydedilir (14:36 önlemi; 6 Aralık'ta model "Gündem:"i "gerilim" diye okumuştu): dört günün sesi
önizlemede üretilir (`ses-uret`), Rıdvan dinleyip onaylar, onaylı dosyalar özel gumus-kayit deposuna konur
(KAYIT_KLASORU/ses-YYYY-AA-GG.wav + .json). Paylaşım günü CANLI SESLENDİRME YOK: bot yalnız o kaydı kullanır. Kayıt yoksa,
bozuksa ya da başka günün/başka sayının kaydıysa video yalnız müzikle gider (rozet, yapay zekâ satırı ve AI etiketi de
olmaz) ve ::warning:: yazılır.

Ses ve müzik (14:35): her gün için PLAN_SESLER ve PLAN_MUZIKLER'den belirlenimli seçim (plan(); tarih listesinden sha256,
rastgele sayı üreteci ya da kayıt yok): dört günde dört ayrı parça (art arda aynı parça yok), iki ses de en az bir kez.
Seçilen parça yoksa ya da çözülemiyorsa sıradaki parça, o da yoksa olağan müzik (assets/muzik.mp3), o da yoksa müziksiz.

Kapatma: KITAP_TANITIM = False (bütün günler) ya da GUNLER'den tarihi sil.

Kullanım: python bot/kitap_tanitim.py bugun --tur hafta        → bugün kitap günüyse geri sayım sayısı (yoksa boş)
          python bot/kitap_tanitim.py plan                     → günler, sayılar, ses ve müzik
          python bot/kitap_tanitim.py indirilecekler [--gun G] → gumus-kayit'ten inecek ses kaydı (yol \\t yerel)
          python bot/kitap_tanitim.py ses-uret --cikti D [--gun G]   → (önizleme) ses kayıtlarını üretir; Gemini anahtarı
          python bot/kitap_tanitim.py hazirla --cikti kitap --ses-klasor kitap-ses [--tur T --zaman-denetle] [--gun G]
          python bot/kitap_tanitim.py yayinla --cikti site --url <site adresi>
"""
import argparse
import hashlib
import itertools
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import wave
from datetime import date, datetime, time as saat, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))

TR = ZoneInfo("Europe/Istanbul")
KOK = Path(__file__).resolve().parent.parent

KITAP_TANITIM = True   # False: hiçbir gün kitap içeriği üretilmez ve paylaşılmaz
# Tarih (TR) → geri sayım ("N gün kaldı", 1 Ocak 2027'ye). Tek takvim burası; sinir.py ve testler buradan okur.
GUNLER = {
    date(2026, 12, 12): 20,   # cumartesi, haftalık özetten sonra
    date(2026, 12, 19): 13,   # cumartesi, haftalık özetten sonra
    date(2026, 12, 26): 6,    # cumartesi, haftalık özetten sonra
    date(2026, 12, 28): 4,    # pazartesi, sabah fiyat Reels'inden sonra
}
# Kitap içeriği hangi olağan çalıştırmanın arkasından gider (gün → paylas.yml türü)
OLAGAN_TUR = {5: "hafta", 0: "reels"}
CIKIS = date(2027, 1, 1)
BOLUM, SAYFA = 13, 76            # 2027 baskısı (rehber_pdf/yayin/gumus-rehberi-2027.pdf: 13 bölüm, 76 sayfa)
KAPAK = KOK / "assets" / "kitap-kapak-2027.png"   # baskının kapak sayfası (PDF'in 1. sayfası, 150 dpi)
SON_SAAT = saat(18, 0)           # bundan sonra kitap içeriği paylaşılmaz (akşam özetinin önüne geçmesin)
URETIM_PAYI_DK = 10              # olağan paylaşımın hedef saatine bundan az kaldıysa kitap üretilmez (adım sınırı 8 dk;
                                 # hedef saat hiçbir koşulda gecikmesin; denetim indirmelerden önce ve sonra)
OLAGAN_GEC_DK = 60               # olağan paylaşım hedef saatten bu kadar sonra bittiyse kitap o gün paylaşılmaz (uyarı)
URETIM_BUTCE_SN = 300            # video üretimi süre bütçesi (bot/butce.py)
ROZET_Y = 190                    # "Sesi açın" rozeti: başlık satırı (110) ile kapak (300) arasında
ARA_SN = int(os.environ.get("KITAP_ARA_SN", "20"))   # iki paylaşım arası
YENIDEN_SN = int(os.environ.get("KITAP_YENIDEN_SN", "120"))   # geçici engelde yeniden denemeden önce
OKUMA_ARA_SN = int(os.environ.get("KITAP_OKUMA_ARA_SN", "10"))   # Instagram okunamazsa iki okuma arası (×1, ×2)

KAYIT_KLASORU = "kitap-tanitim"  # özel gumus-kayit deposunda onaylı ses kayıtları
PLAN_SESLER = ("Sulafat", "Orus")                         # rehber sesi, pazar sesi
PLAN_MUZIKLER = ("motivate", "autumn", "daybreak", "pearl")   # tanıtım müziği + müzik havuzu (main.MUZIK_PARCALARI)
SAHNE_EN_AZ = (4.2, 3.6, 4.6, 4.4)                        # sn: sesli videoda her sahnenin en kısa süresi
SESSIZ_KARE_SN = (4.6, 4.0, 5.2, 5.4)                     # sn: sessiz (yalnız müzik) videonun sahneleri
SES_EN_UZUN = 40                                          # sn
IMZA = "gümüş uzmanlık kitabının 2027 baskısı"            # açıklamada; çift paylaşım kilidi ve rapor (bot/rapor.py)
HASHTAG = "#gümüş #gramgümüş #gümüşrehberi #külçegümüş"
YASAK = ("en iyi", "en kapsamlı", "tek kitap", "tek kaynak", "uzman olursunuz", "uzman olun", "claude", "anthropic",
         "gemini", "google", "openai", "yapay zekâ modeli")


# ---------------------------------------------------------------- takvim ve seçim

def gunun_sayisi(gun):
    """Kitap günüyse geri sayım sayısı, değilse None (KITAP_TANITIM kapalıysa hep None)."""
    if not KITAP_TANITIM:
        return None
    return GUNLER.get(gun)


def bugun(tur, simdi=None):
    """Bu çalıştırma (tür) bugün kitap içeriğini taşıyor mu: sayı ya da None."""
    simdi = (simdi or datetime.now(TR)).astimezone(TR)
    n = gunun_sayisi(simdi.date())
    if n is None or OLAGAN_TUR.get(simdi.weekday()) != tur:
        return None
    return n


def _tohum():
    anahtar = "kitap-tanitim|" + ",".join(g.isoformat() for g in sorted(GUNLER))
    return int(hashlib.sha256(anahtar.encode()).hexdigest(), 16)


def olagan_muzik(gun):
    """O günün olağan paylaşımının (OLAGAN_TUR) müzik havuzu parçası (anahtar) ya da None (main.muzik_sec ile aynı kural)."""
    try:
        import main
        import muzik_havuzu as mh
        tur = OLAGAN_TUR.get(gun.weekday())
        if not tur or not main.MUZIK_HAVUZU or gun < main.MUZIK_HAVUZU_BASLANGIC:
            return None
        htur = mh.havuz_turu(tur)
        if htur not in main.MUZIK_HAVUZU_TURLERI:
            return None
        i = mh.ideal(gun, htur, main.MUZIK_HAVUZU_TURLERI, main.MUZIK_HAVUZU_BASLANGIC, len(main.MUZIK_PARCALARI))["parca"]
        return main.MUZIK_PARCALARI[i]["anahtar"]
    except Exception:
        return None


def plan():
    """{gün: {"sayi", "ses", "muzik"}} — durumsuz, belirlenimli (aynı takvim hep aynı seçim). Müzik: parçaların bir
    sıralaması (art arda aynı parça yok; gün sayısı parça sayısını aşarsa sırayla döner); hemen önce giden olağan
    paylaşımın parçasıyla aynı olmayan ilk sıralama (sha256 tohumundan başlayarak). Ses: iki sesin eşit dağıldığı bir
    sıralama (iki ses de çıkar)."""
    gunler = sorted(GUNLER)
    t = _tohum()
    muzik_siralari = sorted(itertools.permutations(PLAN_MUZIKLER))
    olagan = {g: olagan_muzik(g) for g in gunler}
    m = muzik_siralari[t % len(muzik_siralari)]
    for k in range(len(muzik_siralari)):
        aday = muzik_siralari[(t + k) % len(muzik_siralari)]
        if all(aday[i % len(aday)] != olagan[g] for i, g in enumerate(gunler)):
            m = aday
            break
    yarim = (len(gunler) + 1) // 2
    ses_siralari = sorted(set(itertools.permutations(PLAN_SESLER * yarim)))
    s = ses_siralari[(t // len(muzik_siralari)) % len(ses_siralari)]
    return {g: {"sayi": GUNLER[g], "ses": s[i % len(s)], "muzik": m[i % len(m)]} for i, g in enumerate(gunler)}


def uslup(ses_adi):
    import ses
    return ses.USLUP_ERKEK if ses_adi == ses.YORUM_SES else ses.USLUP


def okuma(n):
    """Sahne başına okunan metin (14:36 önlemi): iki nokta üst üste ve etiket yok, sayılar yazıyla, site "günlük gümüş
    nokta kom", PDF "pi di ef" (14:46), "link bio" okunmaz; kısa, düz cümleler."""
    import ses
    return [f"Gümüş uzmanlık kitabının iki bin yirmi yedi baskısına {ses.sayi_yazi(n)} gün kaldı.",
            f"{ses.sayi_yazi(BOLUM).capitalize()} bölüm, {ses.sayi_yazi(SAYFA)} sayfa. Ücretsiz pi di ef.",
            "Onstan pariteye, külçeden kuyumcu fiyatına. Her rakam iki bağımsız kaynaktan doğrulandı.",
            "Bir Ocak'ta, günlük gümüş nokta kom adresinde. Bağlantı profilde."]


# ---------------------------------------------------------------- müzik

def muzik_parcasi(anahtar):
    """{"anahtar", "ad", "yerel", "kunye", "baslangic", "havuz"}."""
    import main
    if anahtar == "motivate":
        t = main.TANITIM_MUZIK
        return {"anahtar": "motivate", "ad": "Motivate", "yerel": Path(t["yerel"]), "kunye": t["kunye"],
                "baslangic": float(t["baslangic"]), "havuz": True}
    p = next(p for p in main.MUZIK_PARCALARI if p["anahtar"] == anahtar)
    return {"anahtar": anahtar, "ad": p["ad"], "yerel": Path(p["yerel"]), "kunye": main.muzik_kunyesi(p),
            "baslangic": 0.0, "havuz": bool(p["kayit_yolu"])}


def _kullanilir(p):
    import main
    if not p["yerel"].exists() or p["yerel"].stat().st_size == 0:
        return False
    return main._muzik_cozulur(p["yerel"]) if p["anahtar"] != "autumn" else True


def muzik_sec(gun):
    """Seçilen parça; yoksa sıradaki (PLAN_MUZIKLER sırasıyla); hiçbiri yoksa None (müziksiz)."""
    secilen = plan()[gun]["muzik"]
    i = PLAN_MUZIKLER.index(secilen)
    for k in range(len(PLAN_MUZIKLER)):
        try:
            p = muzik_parcasi(PLAN_MUZIKLER[(i + k) % len(PLAN_MUZIKLER)])
            if _kullanilir(p):
                if k:
                    print(f"::warning::Kitap tanıtımı: seçilen müzik ({secilen}) yok; yerine {p['ad']}.")
                return p
        except Exception as e:
            print(f"::warning::Kitap tanıtımı: müzik denetlenemedi ({type(e).__name__}: {e}).")
    print("::warning::Kitap tanıtımı: hiçbir müzik dosyası yok; video müziksiz üretilecek.")
    return None


def _muzik_kes(p, sure, klasor):
    """Parçanın başlangıcından video süresi kadarlık bölümü WAV'a keser (seslendirmenin altına; Motivate 1:47'den)."""
    import main
    hedef = Path(klasor) / f"_kitap-muzik-{p['anahtar']}.wav"
    komut = [main.ffmpeg_yolu(), "-y", "-loglevel", "error"]
    if p["baslangic"]:
        komut += ["-ss", f"{p['baslangic']:.2f}"]
    komut += ["-i", str(p["yerel"]), "-t", f"{sure + 2:.2f}", "-ac", "2", "-ar", "44100", str(hedef)]
    subprocess.run(komut, check=True, timeout=60, capture_output=True)
    if not hedef.exists() or hedef.stat().st_size < 1000:
        raise RuntimeError("müzik kesilemedi")
    return hedef


# ---------------------------------------------------------------- ses kaydı (önceden üretilir, paylaşım günü yalnız okunur)

def kayit_adi(gun):
    return f"ses-{gun.isoformat()}"


def indirilecekler(gun):
    """[(gumus-kayit yolu, yerel ad)] — o günün onaylı ses kaydı (wav + json)."""
    ad = kayit_adi(gun)
    return [(f"{KAYIT_KLASORU}/{ad}.wav", f"{ad}.wav"), (f"{KAYIT_KLASORU}/{ad}.json", f"{ad}.json")]


def _sha(yol):
    return hashlib.sha256(Path(yol).read_bytes()).hexdigest()


def ses_kaydi(klasor, gun):
    """Onaylı kaydı doğrular: {"wav", "kare_sn", "sure", "ses", ...} ya da None (sebebi ::warning:: ile). Canlı
    seslendirmeye hiçbir durumda düşmez."""
    n = GUNLER.get(gun)
    ad = kayit_adi(gun)
    wav, js = Path(klasor) / f"{ad}.wav", Path(klasor) / f"{ad}.json"
    try:
        if not wav.exists() or not js.exists():
            raise ValueError(f"kayıt yok ({KAYIT_KLASORU}/{ad}.wav / .json)")
        bilgi = json.loads(js.read_text(encoding="utf-8"))
        if bilgi.get("gun") != gun.isoformat() or bilgi.get("sayi") != n:
            raise ValueError(f"kayıt başka güne ya da sayıya ait ({bilgi.get('gun')}, {bilgi.get('sayi')})")
        if bilgi.get("sha256") != _sha(wav):
            raise ValueError("ses dosyası kayıttakiyle aynı değil (bozuk ya da değişmiş)")
        with wave.open(str(wav), "rb") as w:
            uzunluk = w.getnframes() / w.getframerate()
        ks = [float(x) for x in bilgi.get("kare_sn") or []]
        if len(ks) != 4 or abs(sum(ks) - float(bilgi.get("sure", 0))) > 0.1:
            raise ValueError("sahne süreleri eksik")
        if abs(uzunluk - float(bilgi["sure"])) > 0.5 or not 5 <= uzunluk <= SES_EN_UZUN + 1:
            raise ValueError(f"ses süresi tutarsız ({uzunluk:.1f} sn)")
        if bilgi.get("ses") not in PLAN_SESLER:
            raise ValueError(f"bilinmeyen ses ({bilgi.get('ses')})")
        return dict(bilgi, wav=wav, kare_sn=ks, sure=float(bilgi["sure"]))
    except Exception as e:
        print(f"::warning::Kitap tanıtımı: onaylı ses kaydı kullanılamıyor ({type(e).__name__}: {e}); canlı "
              "seslendirme yapılmaz, video yalnız müzikle gider (rozet ve yapay zekâ etiketi yok).")
        return None


def ses_uret(cikti, gunler=None, deneme=False):
    """(Önizleme) Her günün okumasını planındaki sesle üretir; ses-YYYY-AA-GG.wav + .json yazar. Gemini anahtarı ister.
    Onaydan sonra dosyalar gumus-kayit/KAYIT_KLASORU'na konur; paylaşım günü bunlar kullanılır."""
    import ses
    cikti = Path(cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    pl = plan()
    sonuc = {}
    for gun in sorted(gunler or GUNLER):
        p = pl[gun]
        metin = okuma(p["sayi"])
        sl = ses.rehber_seslendir(metin, cikti, kayit_adi(gun), ses=p["ses"], deneme=deneme, uslup=uslup(p["ses"]),
                                  en_az=list(SAHNE_EN_AZ), en_uzun=SES_EN_UZUN)
        wav = cikti / f"{kayit_adi(gun)}.wav"
        Path(sl["wav"]).replace(wav)
        bilgi = {"gun": gun.isoformat(), "sayi": p["sayi"], "ses": p["ses"], "model": sl["model"], "metin": metin,
                 "kare_sn": sl["kare_sn"], "sure": sl["sure"], "parca_sn": sl["parca_sn"], "hiz": ses.HIZ,
                 "sha256": _sha(wav)}
        (cikti / f"{kayit_adi(gun)}.json").write_text(json.dumps(bilgi, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"{gun.isoformat()} · {p['sayi']} gün · {p['ses']} ({sl['model']}) · {sl['sure']} sn · sahneler {sl['kare_sn']}")
        for m in metin:
            print(f"   {m}")
        sonuc[gun] = bilgi
    return sonuc


# ---------------------------------------------------------------- üretim

def aciklama(n, sesli, kunye, gonderi=False):
    """Açıklama (telif satırını paylaşım katmanı ekler: main.aciklama_telif). Gönderi sessiz görseldir: seslendirme
    satırı ve müzik künyesi yok."""
    import ses
    satirlar = [f"📘 {n} gün kaldı: Gümüş uzmanlık kitabının 2027 baskısı 1 Ocak'ta gunlukgumus.com'da (link bio'da).",
                "",
                f"{BOLUM} bölüm, {SAYFA} sayfa, ücretsiz PDF. Onstan pariteye, külçeden kuyumcu fiyatına; her rakam iki "
                "bağımsız kaynaktan doğrulandı.",
                ""]
    if sesli and not gonderi:
        satirlar.append(ses.ACIKLAMA_SATIRI)
    satirlar.append("Bilgi amaçlıdır, yatırım tavsiyesi değildir.")
    if kunye and not gonderi:
        satirlar.append(f"Müzik: {kunye}")
    satirlar += ["", HASHTAG]
    return "\n".join(satirlar)


def _veri(n):
    import bilgi
    import main
    return {"sayi": n, "bolum": BOLUM, "sayfa": SAYFA, "site": bilgi.SITE, "hesap": main.hesap_adi(),
            "kapak_yolu": os.path.relpath(KAPAK, main.SABLONLAR).replace(os.sep, "/")}


def _video(veri, mp4, kayit, muzik, klasor):
    """Hareketli video. kayit varsa onaylı ses + altında müzik; yoksa yalnız müzik. Döner: sesli mi."""
    import butce
    import main
    if kayit:
        sure = kayit["sure"]
        eski = main._MUZIK["parca"]
        try:
            if muzik:
                main._MUZIK["parca"] = {"anahtar": muzik["anahtar"], "ad": muzik["ad"], "kunye": muzik["kunye"],
                                        "kayit_yolu": None, "yerel": _muzik_kes(muzik, sure, klasor)}
            else:   # müziksiz: olmayan bir dosya ver, main yalnız seslendirmeyle üretir
                main._MUZIK["parca"] = {"anahtar": "yok", "ad": "yok", "kunye": "", "kayit_yolu": None,
                                        "yerel": Path(klasor) / "_muzik-yok.wav"}
            butce._BUTCE = butce.Butce(URETIM_BUTCE_SN, "kitap")
            if not main.hareketli_video_uret("kitap", dict(veri, kare_sn=kayit["kare_sn"]), mp4, sure=sure,
                                             seslendirme=kayit["wav"]):
                raise RuntimeError("şablonda hareket yok")
            return True
        except Exception as e:
            print(f"::warning::Kitap tanıtımı: sesli video üretilemedi ({type(e).__name__}: {str(e)[:200]}); "
                  "yalnız müzikle.")
        finally:
            main._MUZIK["parca"] = eski
    sure = round(sum(SESSIZ_KARE_SN), 2)
    butce._BUTCE = butce.Butce(URETIM_BUTCE_SN, "kitap")
    m = muzik["yerel"] if muzik else Path(klasor) / "_muzik-yok.mp3"
    if not main.hareketli_video_uret("kitap", dict(veri, kare_sn=list(SESSIZ_KARE_SN)), mp4, sure=sure, muzik=m,
                                     muzik_baslangic=muzik["baslangic"] if muzik else 0.0):
        raise RuntimeError("kitap videosu üretilemedi (şablonda hareket yok)")
    return False


def zaman_var(tur, simdi=None):
    """Olağan paylaşımın hedef saatine URETIM_PAYI_DK'dan çok varsa True (kitap üretimi olağan paylaşımı geciktirmesin)."""
    import program
    if tur not in program.HEDEF_SAATLERI:
        return True
    simdi = (simdi or datetime.now(TR)).astimezone(TR)
    s, d = program.HEDEF_SAATLERI[tur]
    kalan = (simdi.replace(hour=s, minute=d, second=0, microsecond=0) - simdi).total_seconds() / 60
    return kalan >= URETIM_PAYI_DK


def hazirla(cikti, gun, ses_klasor):
    """Reels videosu, kapağı, akış görseli ve kitap.json. Hiç üretilemezse kitap.json yazılmaz (paylaşım olmaz)."""
    import main
    n = GUNLER[gun]
    cikti = Path(cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    (cikti / "kitap.json").unlink(missing_ok=True)
    if not KAPAK.exists():
        raise RuntimeError(f"kapak görseli yok: {KAPAK}")
    p = plan()[gun]
    print(f"Kitap tanıtımı {gun.isoformat()}: {n} gün kaldı · plan: ses {p['ses']}, müzik {p['muzik']}")
    kayit = ses_kaydi(ses_klasor, gun)
    if kayit and kayit["ses"] != p["ses"]:
        print(f"Not: onaylı kayıt {kayit['ses']} sesiyle (plan {p['ses']}); onaylı kayıt kullanılıyor.")
    muzik = muzik_sec(gun)
    veri = _veri(n)
    damga = datetime.now(TR).strftime("%Y%m%d-%H%M")
    mp4 = cikti / f"kitap-{gun.isoformat()}-{damga}.mp4"
    gecici = Path(tempfile.mkdtemp(prefix="kitap-"))   # ara dosyalar yayına çıkmasın
    try:
        sesli = _video(veri, mp4, kayit, muzik, gecici)
    finally:
        shutil.rmtree(gecici, ignore_errors=True)
    if sesli:
        import vitrin
        vitrin.rozet_ekle(mp4, y=ROZET_Y)
    kapak = cikti / f"kitap-{gun.isoformat()}-{damga}-kapak.jpg"
    main.gorsel_uret("kitap", veri, kapak)
    gonderi = cikti / f"kitap-{gun.isoformat()}-{damga}-gonderi.jpg"
    try:
        main.gorsel_uret("kitap-gonderi", veri, gonderi)
    except Exception as e:
        print(f"::warning::Kitap tanıtımı: akış görseli üretilemedi ({type(e).__name__}: {str(e)[:200]}); "
              "yalnız Reels ve hikâye gider.")
        gonderi = None
    kunye = muzik["kunye"] if muzik else ""
    metin = aciklama(n, sesli, kunye)
    metin_g = aciklama(n, False, kunye, gonderi=True)
    for m in (metin, metin_g):
        if len(m) > 2200:
            raise RuntimeError(f"Açıklama Instagram sınırını aşıyor ({len(m)} > 2200)")
    meta = {"tur": "kitap", "gun": gun.isoformat(), "sayi": n, "dosya": mp4.name, "kapak": kapak.name,
            "kapak_ms": int((kayit["sure"] if sesli else sum(SESSIZ_KARE_SN)) * 1000) - 500,
            "gonderi": gonderi.name if gonderi else None, "aciklama": metin, "aciklama_gonderi": metin_g,
            "seslendirme": kayit["ses"] if sesli else None, "muzik": muzik["ad"] if muzik else None}
    (cikti / "kitap.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(metin)
    print(f"\nKitap tanıtımı hazır: {mp4.name} ({'sesli: ' + kayit['ses'] if sesli else 'yalnız müzik'}; müzik "
          f"{meta['muzik'] or 'yok'}), {kapak.name}, {meta['gonderi']}")
    return meta


# ---------------------------------------------------------------- paylaşım

def _bugun_instagramda(simdi=None, istek=None):
    """Bugün (TR) Instagram'da kitap içeriği var mı: {"reels": bool, "gonderi": bool}. 3 kez dener (main'in ikinci çift
    paylaşım kilidi gibi); yine okunamazsa None: çağıran kitap içeriğini PAYLAŞMAZ (bağımsız denetim, 9 Aralık 2026)."""
    import main
    istek = istek or main._istek
    bugun_ = (simdi or datetime.now(TR)).astimezone(TR).date()
    var = {"reels": False, "gonderi": False}
    veri = None
    for deneme in range(3):
        try:
            veri = istek("GET", "me/media", fields="id,caption,timestamp,media_type,media_product_type", limit=15)
            break
        except Exception as e:
            if deneme == 2:
                print(f"::warning::Kitap tanıtımı: bugünkü gönderiler 3 denemede okunamadı ({type(e).__name__}: "
                      f"{str(e)[:150]}); çift paylaşım olmasın diye kitap içeriği paylaşılmıyor.")
                return None
            time.sleep(OKUMA_ARA_SN * (deneme + 1))
    for m in veri.get("data", []):
        try:
            zaman = datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(TR)
        except (KeyError, ValueError):
            continue
        if zaman.date() != bugun_ or IMZA not in (m.get("caption") or "").lower():
            continue
        if m.get("media_product_type") == "REELS" or m.get("media_type") == "VIDEO":
            var["reels"] = True
        else:
            var["gonderi"] = True
    return var


def _tek(ne, is_, kilit=None, simdi=None):
    """Bir paylaşımı dener; hata yalnız uyarı. Döner: içerik Instagram'da mı (bu çalıştırmada gitti ya da çıkmış).
    Geçici engelde (ErisimEngeli) YENIDEN_SN bekler; Instagram media_publish'i yapıp hata dönebildiği için yeniden
    denemeden önce bugün o tür kitap içeriği (kilit: "reels" ya da "gonderi") Instagram'da var mı bakar: varsa
    yeniden paylaşmaz, okunamazsa da paylaşmaz. kilit None (hikâye): yeniden deneme hiç yok (main.hikaye_paylas gibi)."""
    import main
    for deneme in range(2):
        try:
            is_()
            return True
        except main.ErisimEngeli as e:
            if deneme == 1 or kilit is None:
                print(f"::warning::Kitap tanıtımı ({ne}) paylaşılamadı (geçici engel: {str(e)[:200]}).")
                return False
            print(f"::warning::Kitap tanıtımı ({ne}): Instagram geçici engel ({str(e)[:200]}); {YENIDEN_SN} sn sonra "
                  "Instagram'a bakılıp gerekirse bir kez daha denenecek.")
            time.sleep(YENIDEN_SN)
            var = _bugun_instagramda(simdi)
            if var is None:
                return False
            if var[kilit]:
                main._GORUNEN[0] += 1   # hata dönse de çıkmış: takipçi görüyor
                print(f"Kitap tanıtımı ({ne}): hata dönmesine rağmen Instagram'da çıkmış; yeniden paylaşılmadı.")
                return True
        except Exception as e:
            print(f"::warning::Kitap tanıtımı ({ne}) paylaşılamadı ({type(e).__name__}: {str(e)[:200]}).")
            return False
    return False


def olagan_hedef(gun):
    """O günün olağan paylaşımının hedef saati (TR datetime) ya da None (bot/program.py → HEDEF_SAATLERI)."""
    import program
    tur = OLAGAN_TUR.get(gun.weekday())
    if tur not in program.HEDEF_SAATLERI:
        return None
    s, d = program.HEDEF_SAATLERI[tur]
    return datetime(gun.year, gun.month, gun.day, s, d, tzinfo=TR)


def yayinla(cikti, taban_url, simdi=None):
    """Kitap Reels'i → hikâyesi → akış gönderisi; her biri ayrı korumalı. Olağan paylaşımdan SONRA çağrılır
    (paylas.yml). Döner: takipçiye gösterilen içerik sayısı."""
    import main
    meta_yolu = Path(cikti) / "kitap.json"
    if not meta_yolu.exists():
        print("Kitap tanıtımı: paylaşılacak içerik yok (kitap.json yok).")
        return 0
    meta = json.loads(meta_yolu.read_text(encoding="utf-8"))
    simdi = (simdi or datetime.now(TR)).astimezone(TR)
    gun = date.fromisoformat(meta["gun"])
    if gunun_sayisi(gun) is None or gun != simdi.date():
        print(f"::warning::Kitap tanıtımı: içerik {meta['gun']} için, bugün {simdi.date()}; paylaşılmadı.")
        return 0
    if simdi.time() > SON_SAAT:
        print(f"::warning::Kitap tanıtımı: saat {simdi:%H:%M} ({SON_SAAT:%H:%M}'den sonra); paylaşılmadı.")
        return 0
    hedef = olagan_hedef(gun)
    if hedef and simdi > hedef + timedelta(minutes=OLAGAN_GEC_DK):
        print(f"::warning::Kitap tanıtımı: olağan paylaşım geç bitti (saat {simdi:%H:%M}, hedef {hedef:%H:%M} + "
              f"{OLAGAN_GEC_DK} dk); kitap içeriği bugün paylaşılmadı. Elle göndermek için Claude'a yaz.")
        return 0
    taban = taban_url.rstrip("/")
    video_url = f"{taban}/{meta['dosya']}"
    once = main._GORUNEN[0]
    var = _bugun_instagramda(simdi)
    if var is None:
        return 0
    kid = main.hesap_bilgisi()["user_id"]

    # 1. Reels (sesliyse yapay zekâ etiketiyle; main._reels_konteyneri reddedilirse etiketsiz dener)
    reels_tamam = False
    if var["reels"]:
        print("Kitap Reels'i bugün Instagram'da zaten var; yeniden paylaşılmadı (hikâyesi de).")
    else:
        def reels():
            main._url_hazir_mi(video_url)
            k = main._reels_konteyneri(kid, video_url, meta, taban)
            sonuc = main._istek("POST", f"{kid}/media_publish", creation_id=k["id"])
            main._GORUNEN[0] += 1
            print(f"Paylaşıldı: kitap Reels'i ({meta['sayi']} gün kaldı; medya id {sonuc.get('id')})")
            main._ai_etiketi_bildir(sonuc.get("id"), meta)
        reels_tamam = _tek("Reels", reels, kilit="reels", simdi=simdi)

    # 2. Hikâye: aynı video (Reels bu çalıştırmada gittiyse)
    if reels_tamam:
        time.sleep(ARA_SN)
        def hikaye():
            k = main._istek("POST", f"{kid}/media", media_type="STORIES", video_url=video_url)
            main._hazir_olmasini_bekle(k["id"])
            sonuc = main._istek("POST", f"{kid}/media_publish", creation_id=k["id"])
            main._GORUNEN[0] += 1
            print(f"Paylaşıldı: kitap hikâyesi (medya id {sonuc.get('id')})")
        _tek("hikâye", hikaye)   # yeniden deneme yok (çift hikâye olmasın)

    # 3. Akış gönderisi (sessiz görsel: yapay zekâ satırı ve etiketi yok)
    if var["gonderi"]:
        print("Kitap gönderisi bugün Instagram'da zaten var; yeniden paylaşılmadı.")
    elif meta.get("gonderi"):
        time.sleep(ARA_SN)
        def gonderi():
            url = f"{taban}/{meta['gonderi']}"
            main._url_hazir_mi(url)
            k = main._istek("POST", f"{kid}/media", image_url=url,
                            caption=main.aciklama_telif(meta["aciklama_gonderi"]))
            main._hazir_olmasini_bekle(k["id"])
            sonuc = main._istek("POST", f"{kid}/media_publish", creation_id=k["id"])
            main._GORUNEN[0] += 1
            print(f"Paylaşıldı: kitap gönderisi (medya id {sonuc.get('id')})")
        _tek("gönderi", gonderi, kilit="gonderi", simdi=simdi)
    n = main._GORUNEN[0] - once
    print(f"Kitap tanıtımı: takipçiye gösterilen içerik {n} (günlük sınıra sayılmaz: sinir.KITAP_TANITIM_MUAF)")
    return n


# ---------------------------------------------------------------- komut satırı

def main_():
    ap = argparse.ArgumentParser()
    alt = ap.add_subparsers(dest="komut", required=True)
    b = alt.add_parser("bugun")
    b.add_argument("--tur", required=True)
    alt.add_parser("plan")
    i = alt.add_parser("indirilecekler")
    i.add_argument("--gun")
    s = alt.add_parser("ses-uret")
    s.add_argument("--cikti", required=True)
    s.add_argument("--gun", action="append")
    s.add_argument("--yedek", action="store_true", help="yalnız yedek model (ses.modeller deneme)")
    z = alt.add_parser("zaman-var", help="çıkış 0: olağan paylaşımın hedefine URETIM_PAYI_DK'dan çok var")
    z.add_argument("--tur", required=True)
    h = alt.add_parser("hazirla")
    h.add_argument("--cikti", required=True)
    h.add_argument("--ses-klasor", required=True)
    h.add_argument("--gun")
    h.add_argument("--tur")
    h.add_argument("--zaman-denetle", action="store_true")
    y = alt.add_parser("yayinla")
    y.add_argument("--cikti", required=True)
    y.add_argument("--url", required=True)
    a = ap.parse_args()
    simdi = datetime.now(TR)
    if a.komut == "bugun":
        n = bugun(a.tur, simdi)
        if n is not None:
            print(n)
    elif a.komut == "plan":
        for g, p in plan().items():
            print(g.isoformat(), ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"][g.weekday()], p["sayi"], p["ses"],
                  p["muzik"], sep="\t")
    elif a.komut == "indirilecekler":
        g = date.fromisoformat(a.gun) if a.gun else simdi.date()
        if gunun_sayisi(g) is not None:
            for yol, yerel in indirilecekler(g):
                print(f"{yol}\t{yerel}")
    elif a.komut == "zaman-var":
        if not zaman_var(a.tur, simdi):
            print(f"::warning::Kitap tanıtımı üretilmedi: olağan paylaşımın ({a.tur}) hedef saatine {URETIM_PAYI_DK} dk'dan "
                  "az kaldı; olağan paylaşım gecikmesin (Öncelik kuralı). Elle göndermek için Claude'a yaz.")
            sys.exit(1)
    elif a.komut == "ses-uret":
        ses_uret(a.cikti, [date.fromisoformat(x) for x in a.gun] if a.gun else None, deneme=a.yedek)
    elif a.komut == "hazirla":
        g = date.fromisoformat(a.gun) if a.gun else simdi.date()
        if gunun_sayisi(g) is None:
            print(f"Kitap tanıtımı günü değil ({g.isoformat()}); üretilmedi.")
            return
        if a.zaman_denetle and a.tur and not zaman_var(a.tur, simdi):
            print(f"::warning::Kitap tanıtımı üretilmedi: olağan paylaşımın ({a.tur}) hedef saatine "
                  f"{URETIM_PAYI_DK} dk'dan az kaldı; olağan paylaşım gecikmesin (Öncelik kuralı). "
                  "Elle göndermek için Claude'a yaz.")
            return
        hazirla(a.cikti, g, a.ses_klasor)
    elif a.komut == "yayinla":
        import main
        try:
            yayinla(a.cikti, a.url)
        finally:   # bu süreçte yalnız kitap içerikleri paylaşılır: sayaç kitap sayısıdır (sinir.KITAP_ESER_ONEKI)
            if os.environ.get("KITAP_GORUNEN_DOSYA"):
                Path(os.environ["KITAP_GORUNEN_DOSYA"]).write_text(str(main._GORUNEN[0]), encoding="utf-8")


if __name__ == "__main__":
    main_()
