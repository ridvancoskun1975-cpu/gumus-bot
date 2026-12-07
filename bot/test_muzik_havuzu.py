# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Müzik havuzu sınamaları (#65; bot/muzik_havuzu.py, main.muzik_sec). Ağ yok; parçalar geçici sahte dosyalarla.

  python bot/test_muzik_havuzu.py           (m4a döngüsünü ffmpeg ile de dener, birkaç sn)
  HIZLI=1 python bot/test_muzik_havuzu.py   (ffmpeg olmadan)

Denetlenen: seçim tekrar üretilebilir (aynı tarih + tür hep aynı parça, uzun ya da kısa hesap aynı sonucu verir),
art arda aynı parça yok (26 hafta, geniş ve dar kapsam), her 3'lü blokta üç parça da var, kapatma anahtarı ve kapsam,
eksik dosyada düşme, künye ve açıklama uzunlukları, iş akışı adımı ve .gitignore.
"""
import contextlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bilgi  # noqa: E402
import main  # noqa: E402
import muzik_havuzu as mh  # noqa: E402

gecen = 0


def kontrol(kosul, ad):
    global gecen
    assert kosul, ad
    gecen += 1


KOK = main.KOK
BAS = main.MUZIK_HAVUZU_BASLANGIC
N = len(main.MUZIK_PARCALARI)
ADLAR = [p["ad"] for p in main.MUZIK_PARCALARI]
ESKI = {"parcalar": main.MUZIK_PARCALARI, "acik": main.MUZIK_HAVUZU, "turler": main.MUZIK_HAVUZU_TURLERI,
        "cozulur": main._muzik_cozulur}
BOZUK = set()   # çözülemez sayılacak parça dosyaları (sınamada sahte dosyalar "x" baytıdır; gerçek denetim 7. bölümde)
main._muzik_cozulur = lambda yol: Path(yol).name not in BOZUK

# --- 1) Ayarlar ----------------------------------------------------------------------------------------------
kontrol(ADLAR == ["Autumn Piano", "Daybreak", "Pearl of Wisdom"], f"havuz: {ADLAR}")
kontrol(main.MUZIK_PARCALARI[0]["kayit_yolu"] is None and main.MUZIK_PARCALARI[0]["yerel"] == KOK / "assets" / "muzik.mp3",
        "Autumn Piano depodaki şifreli müzik (assets/muzik.mp3)")
kontrol([p["kayit_yolu"] for p in main.MUZIK_PARCALARI[1:]] == ["muzik/meta-daybreak.m4a", "muzik/meta-pearl-of-wisdom.m4a"],
        "Meta parçaları özel gumus-kayit deposunda")
kontrol(set(main.MUZIK_HAVUZU_DAR) == {"hafta", "ay", "yorum", "bilgi"}, "dar kapsam: haftalık, aylık, pazar, rehber")
kontrol(set(main.MUZIK_HAVUZU_TUM) >= set(main.MUZIK_HAVUZU_DAR) | {"reels", "post", "kisa"}, "geniş kapsam")
kontrol(not {"tanitim", "kart", "yasal"} & set(main.MUZIK_HAVUZU_TUM), "tanıtım, kart ve yasal havuz dışında")
kontrol(main.MUZIK_HAVUZU is True and main.MUZIK_HAVUZU_TURLERI == main.MUZIK_HAVUZU_TUM, "varsayılan: açık, geniş kapsam")

# --- 2) Takvim sırası: art arda tekrar yok, bloklar dengeli, tekrar üretilebilir ------------------------------------
SON = BAS + timedelta(weeks=26)
for ad, turler in (("geniş", main.MUZIK_HAVUZU_TUM), ("dar", main.MUZIK_HAVUZU_DAR)):
    sira = mh.dizi(BAS, SON, turler)
    ata = mh.atamalar(sira, N)
    kontrol(len(sira) == len(ata) and len(sira) >= (8 * 3 if ad == "dar" else 8 * 12), f"{ad}: en az 8 haftalık sıra ({len(sira)})")
    kontrol(all(a != b for a, b in zip(ata, ata[1:])), f"{ad}: art arda aynı parça yok")
    kontrol(all(set(ata[i:i + N]) == set(range(N)) for i in range(0, len(ata) - N + 1, N)), f"{ad}: her 3'lü blokta üç parça")
    kontrol(mh.atamalar(sira, N) == ata, f"{ad}: aynı girdi aynı sonuç")
    kisa = mh.dizi(BAS, BAS + timedelta(weeks=9), turler)
    kontrol(mh.atamalar(kisa, N) == ata[:len(kisa)], f"{ad}: kısa hesap uzun hesabın başıyla aynı (bitiş günü sonucu değiştirmez)")
    kontrol(all(t in turler for _, t in sira), f"{ad}: yalnız kapsamdaki türler")
    kontrol(sira == sorted(sira, key=lambda x: x[0]), f"{ad}: tarih sırası")
    for i in (0, 5, len(sira) // 2, len(sira) - 12):
        g, t = sira[i]
        s = mh.ideal(g, t, turler, BAS, N)
        kontrol(s["takvimde"] and s["parca"] == ata[i] and s["onceki"] == (ata[i - 1] if i else None)
                and s["sonraki"] == ata[i + 1], f"{ad}: ideal() sıra hesabıyla aynı ({g} {t})")
    sayac = [ata.count(k) for k in range(N)]
    kontrol(max(sayac) - min(sayac) <= 1, f"{ad}: parçalar eşit sayıda ({sayac})")

# Olağan hafta (geniş): hafta içi sabah + akşam, çarşamba rehber, cumartesi haftalık, pazar yorum
gunluk = {g: [t for g2, t in mh.dizi(BAS, BAS + timedelta(days=13), main.MUZIK_HAVUZU_TUM) if g2 == g]
          for g in (date(2026, 12, 13), date(2026, 12, 16), date(2026, 12, 18), date(2026, 12, 19))}
kontrol(gunluk[date(2026, 12, 13)] == ["yorum"], "pazar: yorum")
kontrol(gunluk[date(2026, 12, 16)] == ["reels", "bilgi", "post"], f"çarşamba sırası: {gunluk[date(2026, 12, 16)]}")
kontrol(gunluk[date(2026, 12, 18)] == ["reels", "post"], "cuma: sabah + akşam")
kontrol(gunluk[date(2026, 12, 19)] == ["hafta"], "cumartesi: haftalık")
kontrol((date(2027, 1, 1), "ay") in mh.dizi(date(2026, 12, 28), date(2027, 1, 3), main.MUZIK_HAVUZU_TUM),
        "1 Ocak 2027 aylık özet günü sırada")
kontrol(mh.havuz_turu("hikaye") == "bilgi" and mh.havuz_turu("post") == "post", "hikâye türü rehberin parçası")

# Takvim dışı (elle): tarih + türden, önceki zamanlı paylaşımın parçası değil, tekrar üretilebilir
s1 = mh.ideal(date(2026, 12, 15), "hafta", main.MUZIK_HAVUZU_TUM, BAS, N)
s2 = mh.ideal(date(2026, 12, 15), "hafta", main.MUZIK_HAVUZU_TUM, BAS, N)
kontrol(not s1["takvimde"] and s1 == s2 and s1["parca"] != s1["onceki"], f"takvim dışı seçim: {s1}")

# --- 3) main.muzik_sec: sahte dosyalarla --------------------------------------------------------------------
gecici = Path(tempfile.mkdtemp(prefix="muzik-havuzu-"))


def parcalar_kur(var):
    """var: dosyası olan parça anahtarları; parça sözlükleri geçici klasöre yönlenir."""
    yeni = []
    for p in ESKI["parcalar"]:
        yerel = gecici / Path(p["yerel"]).name
        if p["anahtar"] in var:
            yerel.write_bytes(b"x")
        else:
            yerel.unlink(missing_ok=True)
        yeni.append(dict(p, yerel=yerel))
    main.MUZIK_PARCALARI = tuple(yeni)


GUNLUK = []   # muzik_sec'in günlük satırları (ekrana basılmaz, denetlenir)


def sec(tur, gun=None, konu=None):
    tampon = io.StringIO()
    with contextlib.redirect_stdout(tampon):
        main.muzik_sec(tur, konu=konu, gun=gun)
    GUNLUK.append(tampon.getvalue())
    return main._MUZIK["parca"]["ad"] if main._MUZIK["parca"] else None


def indir(tur):
    """İş akışının indirme listesi (depodaki asıl yollarla)."""
    simdiki, main.MUZIK_PARCALARI = main.MUZIK_PARCALARI, ESKI["parcalar"]
    try:
        return main.muzik_indirilecekler(tur)
    finally:
        main.MUZIK_PARCALARI = simdiki


try:
    os.environ.pop("MUZIK_PARCA", None)
    parcalar_kur({"autumn", "daybreak", "pearl"})
    tablo = mh.takvim_tablosu(BAS, BAS + timedelta(weeks=8), main.MUZIK_HAVUZU_TUM, BAS, ADLAR)
    kontrol(all(sec(t, g) == ad for g, t, ad in tablo), "muzik_sec takvim tablosuyla aynı (8 hafta, her paylaşım)")
    kontrol(all(sec(t, g) == sec(t, g) for g, t, _ in tablo[:15]), "aynı tarih + tür hep aynı parça")
    sec(tablo[0][1], tablo[0][0])
    kontrol(GUNLUK[-1].startswith(f"Müzik: {tablo[0][2]} (havuz; {tablo[0][0].isoformat()} {tablo[0][1]}, sıra 0;"),
            f"günlük satırı: {GUNLUK[-1]}")
    ad_ = sec("hafta", date(2026, 12, 19))
    kontrol(main.muzik_adi() == ad_ and main.muzik_yolu() == main._MUZIK["parca"]["yerel"]
            and main.muzik_kunyesi() == main.muzik_kunyesi(main._MUZIK["parca"]),
            "yol, ad ve künye aynı parçadan (Reels, hikâyesi, açıklama)")
    kontrol(sec("hafta", BAS - timedelta(days=1)) is None and main.muzik_yolu() == main.MUZIK_PARCALARI[0]["yerel"],
            "başlangıçtan önce: Autumn Piano (geçmiş paylaşım yeniden üretilirse bugünkü gibi)")
    for tur in ("tanitim", "kart", "yasal"):
        kontrol(sec(tur, date(2026, 12, 16)) is None and main.muzik_adi() == "Autumn Piano", f"{tur}: Autumn Piano")

    # Rehber/hikâye/arşiv bölüm no ile: bölümün takvim günü (yeniden üretim aynı parça)
    rehber = {no: date.fromisoformat(g) for g, no in bilgi.takvim().items() if date.fromisoformat(g) >= BAS}
    no, g = min(rehber.items(), key=lambda x: x[1])
    kontrol(sec("bilgi", konu=no) == sec("bilgi", gun=g) == sec("hikaye", konu=no),
            f"rehber #{no} ({g}) bölüm no ile, hikâye türüyle aynı parça")
    eski_no = max(n for n, g_ in ((n, date.fromisoformat(g_)) for g_, n in bilgi.takvim().items()) if g_ < BAS)
    kontrol(sec("bilgi", konu=eski_no) is None, f"yayımlanmış rehber #{eski_no} yeniden üretilirse Autumn Piano")
    kontrol(sec("kisa", konu=3) is None, "rehber arşivi #3 (11 Kasım) Autumn Piano")
    os.environ["ORNEK_GUN"] = "2026-12-20"
    kontrol(sec("yorum") == sec("yorum", gun=date(2026, 12, 20)), "pazar önizlemesi ORNEK_GUN'ün parçası")
    os.environ.pop("ORNEK_GUN")

    # Zorlama (yalnız yerel önizleme)
    os.environ["MUZIK_PARCA"] = "pearl"
    kontrol(sec("reels", date(2026, 12, 14)) == "Pearl of Wisdom", "MUZIK_PARCA=pearl")
    os.environ["MUZIK_PARCA"] = "Daybreak"
    kontrol(sec("tanitim", date(2026, 12, 14)) == "Daybreak", "MUZIK_PARCA adla")
    os.environ.pop("MUZIK_PARCA")

    # Kapatma anahtarı ve dar kapsam
    main.MUZIK_HAVUZU = False
    kontrol(all(sec(t, g) is None for g, t, _ in tablo[:20]) and main.muzik_adi() == "Autumn Piano",
            "MUZIK_HAVUZU = False: bütün paylaşımlar Autumn Piano (bugünkü düzen)")
    kontrol(indir("hafta") == [], "kapalıyken iş akışı hiçbir şey indirmez")
    main.MUZIK_HAVUZU = True
    main.MUZIK_HAVUZU_TURLERI = main.MUZIK_HAVUZU_DAR
    kontrol(sec("reels", date(2026, 12, 14)) is None and sec("post", date(2026, 12, 14)) is None,
            "dar kapsam: sabah ve akşam Autumn Piano")
    dar = mh.takvim_tablosu(BAS, BAS + timedelta(weeks=8), main.MUZIK_HAVUZU_DAR, BAS, ADLAR)
    kontrol(all(sec(t, g) == ad for g, t, ad in dar), "dar kapsam: haftalık, aylık, pazar, rehber havuzdan")
    kontrol(all(a != b for (_, _, a), (_, _, b) in zip(dar, dar[1:])), "dar kapsam: art arda tekrar yok")
    kontrol(indir("reels") == [] and len(indir("hafta")) == 2,
            "dar kapsam: iş akışı yalnız kapsamdaki türde indirir")
    main.MUZIK_HAVUZU_TURLERI = main.MUZIK_HAVUZU_TUM
    kontrol([y for _, y in indir("hikaye")]
            == ["assets/muzik-meta-daybreak.m4a", "assets/muzik-meta-pearl-of-wisdom.m4a"]
            and indir("tanitim") == [], "indirme listesi: assets/ altında, tanıtımda yok")

    # Eksik dosyada düşme
    for eksik in ("daybreak", "pearl", "autumn"):
        parcalar_kur({"autumn", "daybreak", "pearl"} - {eksik})
        eksik_ad = next(p["ad"] for p in ESKI["parcalar"] if p["anahtar"] == eksik)
        for g, t, ad in tablo:
            s = mh.ideal(g, t, main.MUZIK_HAVUZU_TUM, BAS, N)
            secilen = sec(t, g)
            kontrol(secilen is not None and secilen != eksik_ad, f"{eksik} yok: {g} {t} başka parça ({secilen})")
            if ad != eksik_ad:
                kontrol(secilen == ad, f"{eksik} yok: öbür paylaşımlar değişmez ({g} {t})")
            elif s["onceki"] is not None:
                kontrol(secilen != ADLAR[s["onceki"]], f"{eksik} yok: yerine gelen önceki paylaşımın parçası değil ({g} {t})")
    parcalar_kur({"autumn"})
    kontrol(all(sec(t, g) == "Autumn Piano" for g, t, _ in tablo[:20]), "Meta parçaları inmediyse: Autumn Piano")
    parcalar_kur(set())
    kontrol(sec("hafta", date(2026, 12, 19)) is None and main.muzik_adi() is None
            and main.muzik_yolu() == main.MUZIK_PARCALARI[0]["yerel"],
            "hiç dosya yok: bugünkü gibi (assets/muzik.mp3 yolu, video müziksiz)")
    # Gorilli üretim ayrı süreçte (goril_ile_uret → goril-ciz): parça o sürece de geçer (yoksa video Autumn Piano çalardı)
    import pickle
    parcalar_kur({"autumn", "daybreak", "pearl"})
    main._MUZIK["parca"] = main.MUZIK_PARCALARI[2]
    giden = {}

    class SahteSurec:
        def __init__(self, komut, **k):
            giden.update(pickle.loads(Path(komut[komut.index("--girdi") + 1]).read_bytes()))
            self.pid = 0

        def wait(self, timeout=None):
            return 1

    eski_popen, main.subprocess.Popen = main.subprocess.Popen, SahteSurec
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            main.goril_ile_uret("hafta", {}, gecici / "g.png", gecici / "g.mp4", 13)
    finally:
        main.subprocess.Popen = eski_popen
    kontrol(giden.get("muzik") == "pearl", f"goril sürecine parça gider: {giden.get('muzik')}")
    main._MUZIK["parca"] = None
    pk = gecici / "g.pkl"
    pk.write_bytes(pickle.dumps({"sablon": "yok-boyle-sablon", "veri": {}, "png": str(gecici / "g.png"),
                                 "mp4": str(gecici / "g.mp4"), "sure": 13, "muzik": "daybreak"}))
    try:
        main.goril_ciz(pk, gecici / "g.json")
    except Exception:
        pass   # sahte şablon: çizim düşer; önemli olan parçanın süreç başında kurulması
    kontrol(main._MUZIK["parca"] is not None and main._MUZIK["parca"]["anahtar"] == "daybreak",
            "goril süreci ana süreçteki parçayı kullanır")
    main._MUZIK["parca"] = None

    # Seçim hatası paylaşımı durdurmaz
    parcalar_kur({"autumn", "daybreak", "pearl"})
    eski_ideal = mh.ideal
    mh.ideal = lambda *a, **k: 1 / 0
    kontrol(sec("hafta", date(2026, 12, 19)) is None, "seçimde hata: Autumn Piano, paylaşım sürer")
    mh.ideal = eski_ideal

    # --- 4) Künye ve açıklamalar -----------------------------------------------------------------------------
    kunyeler = {p["anahtar"]: main.muzik_kunyesi(p) for p in main.MUZIK_PARCALARI}
    kontrol(kunyeler["autumn"] == (KOK / "assets" / "muzik-kunye.txt").read_text(encoding="utf-8").strip()
            == '"Autumn Piano" – leberch (Pixabay)', "Autumn Piano künyesi assets/muzik-kunye.txt")
    kontrol(kunyeler["daybreak"] == '"Daybreak" (Meta Sound Collection)', "Daybreak künyesi")
    kontrol(kunyeler["pearl"] == '"Pearl of Wisdom" (Meta Sound Collection)', "Pearl of Wisdom künyesi")
    temel = main.ornek_fiyatlar()
    v = main.veri_hazirla(dict(temel), "gunlukgumus")
    hafta_v = main.haftalik_veri_hazirla(main.ornek_haftalik(kismi=False), "gunlukgumus")
    ay_v = main.aylik_veri_hazirla(main.ornek_aylik(kismi=False), "gunlukgumus")
    for p in main.MUZIK_PARCALARI:
        main._MUZIK["parca"] = p
        k = kunyeler[p["anahtar"]]
        kontrol(main._kaynak_satirlari(v).endswith(f"\nMüzik: {k}"), f"{p['ad']}: kaynak satırlarında künye")
        kontrol("Müzik:" not in main._kaynak_satirlari(v).replace(f"\nMüzik: {main.muzik_kunyesi()}", ""),
                f"{p['ad']}: pazar açıklamasında müzik satırı yine yok (main.yorum_hazirla)")
        uzun = main.aciklama_yaz(dict(v, goril_satiri="🦍 Goril bugün sevinçli\n",
                                      gun_ici_satiri="Gün içi: en düşük 100,00 ₺ (12:35) · en yüksek 110,00 ₺ (16:35)",
                                      donem_satirlari=["Son 1 hafta: ▲ %10,0 (13 Ekim: 93,88 ₺)",
                                                       "Son 1 ay: ▲ %10,0 (13 Eylül: 93,88 ₺)"]), "post")
        kontrol(f"Müzik: {k}" in uzun and len(uzun) <= 2200, f"{p['ad']}: akşam açıklaması ({len(uzun)} ≤ 2200)")
        for tur, vv in (("reels", v), ("hafta", dict(hafta_v, goril_satiri="🦍 Goril bu hafta sevinçli\n",
                                                     pazar_hatirlatma=main.PAZAR_HATIRLATMA, buyuk_hareket={"metin": "x"})),
                        ("ay", ay_v)):
            a = main.aciklama_yaz(vv, tur)
            kontrol(f"Müzik: {k}" in a and len(a) <= 2200, f"{p['ad']}: {tur} açıklaması ({len(a)} ≤ 2200)")
        import ses
        for no in range(1, len(bilgi.BOLUMLER) + 1):
            a = bilgi.aciklama(no, reels=True, ek=[ses.ACIKLAMA_SATIRI], muzik=main.muzik_kunyesi())
            # son bölüm: sonra eklenecek " Sıradaki bölüm: <başlık>" satırına pay (test_ses.py ile aynı)
            pay = (len(" Sıradaki bölüm: ") + max(len(b_["baslik"]) for b_ in bilgi.BOLUMLER) + 10
                   if no == len(bilgi.BOLUMLER) else 0)
            kontrol(f"Müzik: {k}" in a and len(a) + pay <= 2200, f"{p['ad']}: rehber #{no} Reels açıklaması ({len(a)})")
    main._MUZIK["parca"] = None
    import vitrin
    b_ = bilgi.BOLUMLER[2]
    kontrol(f"Müzik: {kunyeler['autumn']}" in vitrin.aciklama(3, b_, True), "vitrin (deneme Reels'i) Autumn Piano künyesi")

    # --- 5) m4a girdisi ffmpeg'de -stream_loop ile (kısa sahte parça; HIZLI=1'de atlanır) -------------------------
    if os.environ.get("HIZLI") != "1":
        m4a = gecici / "deneme.m4a"
        subprocess.run([main.ffmpeg_yolu(), "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=3",
                        "-ac", "2", "-ar", "48000", "-c:a", "aac", "-b:a", "48k", str(m4a)], check=True)
        main.MUZIK_PARCALARI = (main.MUZIK_PARCALARI[0], dict(main.MUZIK_PARCALARI[1], yerel=m4a),
                                main.MUZIK_PARCALARI[2])
        main._MUZIK["parca"] = main.MUZIK_PARCALARI[1]

        def sure_ve_ses(mp4):
            r = subprocess.run([main.ffmpeg_yolu(), "-hide_banner", "-nostats", "-i", str(mp4), "-af", "volumedetect",
                                "-f", "null", "-"], capture_output=True, text=True)
            sure = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
            ort = re.search(r"mean_volume: (-?[\d.]+) dB", r.stderr)
            return int(sure[1]) * 3600 + int(sure[2]) * 60 + float(sure[3]), float(ort[1]) if ort else -999

        ses_g, ses_f = main._ses_girdisi(13)
        kontrol(str(m4a) in ses_g and "-stream_loop" in ses_g, "_ses_girdisi bu çalıştırmanın m4a parçasını döngüyle alır")
        mp4 = gecici / "hafta.mp4"
        subprocess.run([main.ffmpeg_yolu(), "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=320x568:r=30",
                        *ses_g, "-t", "13", *ses_f, "-c:v", "libx264", "-c:a", "aac", "-shortest", str(mp4)], check=True)
        sure, ort = sure_ve_ses(mp4)
        kontrol(12.8 <= sure <= 13.2 and ort > -40, f"13 sn video, 3 sn m4a döngüyle sonuna kadar çalar ({sure:.2f} sn, {ort} dB)")
        hg, hf = main._hikaye_sesi(20)
        kontrol(hg.count(str(m4a)) == 3, "rehber hikâye videosu da aynı parçayı kullanır")
        mp4 = gecici / "hikaye.mp4"
        subprocess.run([main.ffmpeg_yolu(), "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=320x568:r=30",
                        *hg, "-filter_complex", hf, "-map", "0:v", "-map", "[a]", "-t", "20", "-c:v", "libx264",
                        "-c:a", "aac", str(mp4)], check=True)
        sure, ort = sure_ve_ses(mp4)
        kontrol(19.8 <= sure <= 20.2 and ort > -40, f"hikâye sesi (acrossfade) m4a ile ({sure:.2f} sn, {ort} dB)")
        main._MUZIK["parca"] = None

    # --- 6) İş akışı ve .gitignore ----------------------------------------------------------------------------------
    yml = (KOK / ".github" / "workflows" / "paylas.yml").read_text(encoding="utf-8")
    adim = yml[yml.index("- name: Müzik havuzu"):]
    adim = adim[:adim.index("\n      - name:", 10)]
    kontrol("continue-on-error: true" in adim and "KAYIT_PAT" in adim and "main.py muzik-havuzu" in adim
            and "::warning::" in adim and "gumus-kayit/contents/" in adim, "paylas.yml: Müzik havuzu adımı")
    kontrol("if:" not in adim.split("run:")[0], "adım bütün türlerde çalışır (kapsamı main okur)")
    kontrol(yml.index("- name: Müzik havuzu") < yml.index("- name: Görseli / videoyu üret"), "üretimden önce")
    gi = (KOK / ".gitignore").read_text(encoding="utf-8")
    kontrol("assets/muzik-meta-*" in gi and "assets/muzik.mp3" in gi, ".gitignore: Meta parçaları ve açık mp3 depoya girmez")
    izli = subprocess.run(["git", "ls-files", "assets"], cwd=KOK, capture_output=True, text=True).stdout.split()
    kontrol(not [f for f in izli if f.endswith((".m4a", ".mp3"))], f"depoda açık müzik dosyası yok: {izli}")
    vitrin_yml = (KOK / ".github" / "workflows" / "vitrin.yml").read_text(encoding="utf-8")
    kontrol("muzik-havuzu" not in vitrin_yml, "vitrin.yml havuzu indirmez (deneme Reels'i Autumn Piano)")
    # --- 7) Yarım ya da bozuk indirme -----------------------------------------------------------------------------
    gercek = ESKI["cozulur"]
    bos = gecici / "bozuk.m4a"
    bos.write_bytes(b"x" * 2000)
    kontrol(gercek(bos) is False, "bozuk/yarım m4a çözülemez sayılır")
    if True:   # proje ffmpeg'i (sistemde yoksa imageio_ffmpeg), çözme denetimiyle aynı
        iyi = gecici / "iyi.m4a"
        subprocess.run([main.ffmpeg_yolu(), "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
                        "-c:a", "aac", str(iyi)], check=True)
        kontrol(gercek(iyi) is True, "sağlam m4a çözülür")
        yarim = gecici / "yarim.m4a"
        yarim.write_bytes(iyi.read_bytes()[: iyi.stat().st_size // 2])
        kontrol(gercek(yarim) is False, "yarısı inmiş m4a çözülemez sayılır")
    parcalar_kur({"autumn", "daybreak", "pearl"})
    meta = [p for p in main.MUZIK_PARCALARI if p["kayit_yolu"]]
    BOZUK.update(Path(p["yerel"]).name for p in meta)
    try:
        gunler = [g for g, t, _ in mh.takvim_tablosu(BAS, BAS + timedelta(weeks=2), main.MUZIK_HAVUZU_TUM, BAS, ADLAR)]
        kontrol(all(sec("reels", g) in (None, main.MUZIK_PARCALARI[0]["ad"]) for g in gunler[:10]),
                "Meta parçaları bozuksa yalnız Autumn Piano çalar (video düşmez)")
    finally:
        BOZUK.clear()
        main._MUZIK["parca"] = None
finally:
    main._muzik_cozulur = ESKI["cozulur"]
    main.MUZIK_PARCALARI, main.MUZIK_HAVUZU, main.MUZIK_HAVUZU_TURLERI = ESKI["parcalar"], ESKI["acik"], ESKI["turler"]
    main._MUZIK["parca"] = None
    shutil.rmtree(gecici, ignore_errors=True)

print(f"test_muzik_havuzu: {gecen} denetim geçti")
