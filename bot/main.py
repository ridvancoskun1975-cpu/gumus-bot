# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Gümüş fiyat botu.

Komutlar:
  python bot/main.py hazirla --tur reels|post|hafta|ay|yasal|bilgi|kisa|yorum --cikti site [--ornek] [--konu no]
  python bot/main.py yayinla --cikti site --url https://kullanici.github.io/repo/
  python bot/main.py token-yenile
  python bot/main.py gun-ici      (paylaşımsız gün içi fiyat kaydı; .github/workflows/kaydet.yml)

Veri kaynakları (ikisi de kaynak gösterilerek herkese açık yayımlanmaya izin veriyor):
  - Ons gümüş ve ons altın (USD): MetalCharts API, ücretsiz plan.
    Şartlar: https://metalcharts.org/api-terms — ücretsiz planda veri herkese açık
    gösterildiğinde metalcharts.org kaynağı görünür olmalı.
  - Dolar/TL: Avrupa Merkez Bankası (ECB) euro referans kurları, Frankfurter API üzerinden
    (USD/TRY, EUR çaprazından hesaplanır). Şartlar: ECB verisi ücretsiz yeniden kullanılabilir,
    ticari kullanım dahil; ECB kaynak olarak gösterilmeli ve verinin değiştirildiği (çapraz
    hesaplandığı) belirtilmeli. https://www.ecb.europa.eu/services/disclaimer/html/index.en.html
    (TCMB kuru Ekim 2026'ya kadar kullanıldı; ticari kullanımı yazılı izne bağlı olduğu için bırakıldı.)

MetalCharts'ın ücretsiz planında geçmiş veri olmadığı için her hafta içi paylaşımda o
günün değerleri veri/gecmis.json dosyasına yazılır (iş akışı bu dosyayı GitHub önbelleğinde
saklar). "Önceki gün" karşılaştırması ve haftalık özet bu kayıtlardan hesaplanır.
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

import butce   # üretimin süre bütçesi: takılan ffmpeg/seslendirme öldürülür, yedek yola geçilir (bot/butce.py)


def ffmpeg_yolu():
    """Sistemde ffmpeg varsa onu, yoksa pip paketiyle gelen hazır ffmpeg'i kullanır."""
    import shutil
    yol = shutil.which("ffmpeg")
    if yol:
        return yol
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()

KOK = Path(__file__).resolve().parent.parent
SABLONLAR = KOK / "templates"
ONS_GRAM = 31.1034768
TR_SAAT = ZoneInfo("Europe/Istanbul")
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
         "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]

API_HOST = os.environ.get("IG_API_HOST", "https://graph.instagram.com").rstrip("/")
API_SURUM = os.environ.get("IG_API_VERSION", "v23.0")
API = f"{API_HOST}/{API_SURUM}"

METALCHARTS_URL = "https://api.metalcharts.org/v1/prices"
# ECB kurları her iş günü ~16:00 CET (≈17:00 TR) yayımlanır; günde bir değer.
KUR_URL = "https://api.frankfurter.dev/v2/providers/ecb/rates"
# Yedek kur kaynağı (4 Kasım 2026: Frankfurter 522 verdi, akşam özeti kursuz kalabilirdi): ECB'nin kendi son 90 gün
# dosyası (EUR bazlı; USD/TRY = TRY ÷ USD, Frankfurter'ın yaptığı EUR çaprazının aynısı). O da olmazsa botun kendi
# kayıtlarındaki son iki ECB kuru (tarihiyle; görselde "ECB kuru · <tarih>" yine doğru tarihi gösterir).
ECB_XML_URL = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist-90d.xml"
# Pazar yorumunun kur geçmişi (ecb_gecmisi, ~400 gün) için aynı dosyanın tam hâli (1999'dan bugüne, birkaç MB):
# Frankfurter yanıt vermezse yorum durmasın (gözden geçirme, 4 Kasım 2026).
ECB_XML_TAM_URL = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.xml"
KUR_ARACI = ["Frankfurter (frankfurter.dev) üzerinden"]   # açıklamadaki kaynak satırı; yedek yolda değişir
TARAYICI = "gumus-bot/1.0 (+https://github.com/ridvancoskun1975-cpu/gumus-bot)"
GECMIS_DOSYASI = KOK / "veri" / "gecmis.json"
MUZIK_KUNYE = KOK / "assets" / "muzik-kunye.txt"

# Görselde ve açıklamada görünen kaynak satırları (kaynak göstermek iki kaynağın da şartı)
KAYNAK_METAL = "MetalCharts · metalcharts.org"
KAYNAK_KUR = "ECB referans kuru"


class VeriYok(Exception):
    """Paylaşım için gereken veri (anahtar ya da kayıt) henüz yok; paylaşım atlanır."""


# ---------------------------------------------------------------- fiyatlar

def _bekle(deneme):
    time.sleep(5 * (deneme + 1))


# MetalCharts kotası (ücretsiz plan: ayda 200 "weight"). Her yanıttaki X-RateLimit-* başlıkları günlüğe
# yazılır ve son okunan kalan hak gün içi kayıt dosyasında saklanır: gün içi kayıt (paylaşım yapmayan iş)
# kalan hak KOTA_YEDEK'in altına inince durur, paylaşımlara yetecek hak hep kalır (Rıdvan, 16 Ekim 2026).
SON_KOTA = {}
KOTA_YEDEK = 40


def _kota_oku(basliklar):
    """Yanıt başlıklarından X-RateLimit-* değerlerini SON_KOTA'ya alır ve günlüğe yazar (sayılar gizli değil)."""
    kota = {k.lower(): v for k, v in basliklar.items() if k.lower().startswith("x-ratelimit")}
    if not kota:
        print("MetalCharts kota başlığı yok (X-RateLimit-*).")
        return
    SON_KOTA.clear()
    SON_KOTA.update(kota)
    SON_KOTA["_zaman"] = datetime.now(TR_SAAT).isoformat(timespec="minutes")
    print("MetalCharts kota: " + ", ".join(f"{k}={v}" for k, v in sorted(kota.items())))


def kota_kalan(kota):
    """Kota sözlüğünden aylık kalan hakkı (sayı) çıkarır; bulunamazsa None.
    Dakikalık sınırın (10/dk) başlığı ayrıysa onu değil aylığı seçmeye çalışır."""
    def sayi(v):
        try:
            return int(float(str(v).split(",")[0].split(";")[0].strip()))
        except (TypeError, ValueError):
            return None

    adaylar = []
    for k, v in kota.items():
        if k.startswith("_") or "remaining" not in k or sayi(v) is None:
            continue
        sinir = sayi(kota.get(k.replace("remaining", "limit")))
        # Aylık hak: eşi olan "limit" başlığı aylık ölçekte (≥ 100; ücretsiz plan 200) ya da adında ay geçiyor.
        # Dakikalık sınır (10/dk) aylık sanılırsa gün içi kayıt hep durur; emin değilsek None.
        if (sinir is not None and sinir >= 100) or "month" in k:
            adaylar.append(sayi(v))
    return min(adaylar) if adaylar else None


def son_kayitli_fiyat():
    """Botun en son kaydettiği ons gümüş ve ons altın: günlük kayıtlar (gecmis.json) ile gün içi noktaların
    (gun_ici.json) en yenisi. Yoksa None. Deneme çalıştırmaları MetalCharts yerine bunu kullanır."""
    adaylar = []
    for gun, k in gecmis_oku().items():
        if isinstance(k, dict) and k.get("gumus") and k.get("altin"):
            adaylar.append((gun, k.get("saat", "00:00"), k))
    for gun, noktalar in gun_ici_oku().get("gunler", {}).items():
        for k in noktalar if isinstance(noktalar, list) else []:
            if isinstance(k, dict) and k.get("gumus") and k.get("altin"):
                adaylar.append((gun, k.get("saat", "00:00"), k))
    if not adaylar:
        return None
    gun, saat, k = max(adaylar, key=lambda a: (a[0], a[1]))
    return {"gumus": float(k["gumus"]), "altin": float(k["altin"]), "etiket": f"{gun} {saat}"}


def metal_fiyatlari():
    """MetalCharts'tan ons gümüş (XAG) ve ons altın (XAU) spot fiyatı, USD.

    Deneme çalıştırması (DENEME=true; paylas.yml'de elle "deneme" işaretli) MetalCharts'a istek atmaz, aylık
    hak harcamaz: fiyat botun son kaydından alınır (Rıdvan, 16 Ekim 2026: aylık hak yalnızca zamanlı işlere).
    Hiç kayıt yoksa (önbellek silinmişse) uyarıyla MetalCharts'a gidilir."""
    if _deneme_mi():
        kayit = son_kayitli_fiyat()
        if kayit:
            print(f"Deneme: MetalCharts'a istek atılmadı (hak harcanmadı); fiyat botun son kaydından: {kayit['etiket']}.")
            return {s: {"fiyat": kayit[a], "yuzde24": 0.0, "eski": False, "zaman": kayit["etiket"]}
                    for s, a in (("XAG", "gumus"), ("XAU", "altin"))}
        print("::warning::Deneme: kayıtlı fiyat yok; MetalCharts'tan alınıyor (1 hak harcanır).")
    anahtar = os.environ.get("METALCHARTS_KEY", "").strip()
    if not anahtar:
        raise VeriYok("METALCHARTS_KEY tanımlı değil (GitHub → Settings → Secrets and variables → Actions).")

    son_hata = None
    for deneme in range(3):
        try:
            r = requests.get(METALCHARTS_URL, timeout=30, headers={
                "Authorization": f"Bearer {anahtar}", "Accept": "application/json", "User-Agent": TARAYICI})
        except requests.RequestException as e:
            son_hata = e
            _bekle(deneme)
            continue
        if r.status_code in (401, 403):
            raise RuntimeError(f"MetalCharts anahtarı geçersiz ya da yetkisiz (HTTP {r.status_code}).")
        if r.status_code == 429:
            bekleme = int(r.headers.get("Retry-After", "60") or 60)
            if bekleme > 120:
                raise RuntimeError("MetalCharts aylık kullanım hakkı dolmuş (HTTP 429); ayın 1'inde sıfırlanır.")
            son_hata = RuntimeError("HTTP 429")
            time.sleep(bekleme)
            continue
        if r.status_code >= 400:
            son_hata = RuntimeError(f"HTTP {r.status_code}: {r.text[:200]}")
            _bekle(deneme)
            continue
        _kota_oku(r.headers)
        try:
            veri = r.json()["data"]
            sonuc = {}
            for sembol in ("XAG", "XAU"):
                q = veri[sembol]
                sonuc[sembol] = {
                    "fiyat": float(q["price"]),
                    "yuzde24": float(q.get("changePercent24h") or 0.0),   # yüzde cinsinden
                    "eski": bool(q.get("stale")),
                    "zaman": q.get("timestamp"),
                }
        except (ValueError, KeyError, TypeError) as e:
            son_hata = RuntimeError(f"Beklenmeyen yanıt: {e}")
            _bekle(deneme)
            continue
        gumus, altin = sonuc["XAG"]["fiyat"], sonuc["XAU"]["fiyat"]
        # Saçma bir değerle paylaşım yapılmasın diye kaba bir akıl sağlığı kontrolü
        if not (math.isfinite(gumus) and math.isfinite(altin) and 2 < gumus < 1000
                and 200 < altin < 50000 and 10 < altin / gumus < 300):
            raise RuntimeError(f"MetalCharts'tan geçersiz fiyat geldi: gümüş {gumus}, altın {altin}")
        for sembol, q in sonuc.items():
            if q["eski"]:
                print(f"Uyarı: {sembol} fiyatı güncel değil (piyasa kapalı olabilir), zaman: {q['zaman']}",
                      file=sys.stderr)
        return sonuc
    raise RuntimeError(f"Metal fiyatları alınamadı: {son_hata}")


def kurlar():
    """ECB'nin son yayımlanan iki USD/TRY referans kuru: ((tarih, kur), (önceki tarih, kur)).

    ECB her iş günü ~17:00 (TR) yayımlar; o saatten önce son kur bir önceki iş gününündür.
    """
    baslangic = (datetime.now(TR_SAAT).date() - timedelta(days=14)).isoformat()
    son_hata = None
    for deneme in range(3):
        try:
            r = requests.get(KUR_URL, timeout=30, headers={"User-Agent": TARAYICI, "Accept": "application/json"},
                             params={"base": "USD", "quotes": "TRY", "from": baslangic})
            r.raise_for_status()
            satirlar = sorted((date.fromisoformat(x["date"]), float(x["rate"]))
                              for x in r.json() if x.get("quote") == "TRY")
            if len(satirlar) < 2:
                raise ValueError(f"yeterli kur yok ({len(satirlar)})")
            for _, kur in satirlar[-2:]:
                if not (math.isfinite(kur) and 1 < kur < 1000):
                    raise ValueError(f"geçersiz kur {kur}")
            return satirlar[-1], satirlar[-2]
        except (requests.RequestException, ValueError, KeyError, TypeError) as e:
            son_hata = e
            _bekle(deneme)
    print(f"::warning::Dolar/TL kuru Frankfurter'dan alınamadı ({son_hata}); ECB'nin kendi dosyası deneniyor.")
    try:
        sonuc = ecb_xml_kurlari()
        KUR_ARACI[0] = "doğrudan ECB'nin sitesinden"   # Rıdvan, 4 Kasım 2026: "Doğrudan ECB'den"
        print(f"Dolar/TL kuru ECB dosyasından alındı: {sonuc[0][0]} {sonuc[0][1]:.4f}.")
        return sonuc
    except Exception as e:  # noqa: BLE001 — son yedek: kendi kayıtlarımız
        print(f"::warning::ECB dosyası da okunamadı ({type(e).__name__}: {e}); botun kayıtlarındaki son kur deneniyor.")
    sonuc = kayitli_kurlar(gecmis_oku(), gun_ici_oku())
    if sonuc:
        KUR_ARACI[0] = "botun son ECB kaydından"
        print(f"::warning::Dolar/TL kuru botun kaydından: {sonuc[0][0]} {sonuc[0][1]:.4f} (önceki {sonuc[1][0]}).")
        return sonuc
    raise RuntimeError(f"Dolar/TL kuru alınamadı (ECB / Frankfurter, ECB dosyası, kayıtlar): {son_hata}")


def _ecb_xml_satirlari(icerik):
    """ECB kur dosyasındaki (90 gün ya da tam geçmiş; aynı biçim) bütün USD/TRY kurları, tarih sırasıyla:
    [(tarih, kur)]. USD/TRY = (EUR/TRY) ÷ (EUR/USD); TRY'nin olmadığı eski günler atlanır."""
    import xml.etree.ElementTree as ET
    satirlar = []
    for kup in ET.fromstring(icerik).iter():
        if not kup.tag.endswith("Cube") or "time" not in kup.attrib:
            continue
        oranlar = {c.attrib.get("currency"): c.attrib.get("rate") for c in kup}
        if oranlar.get("USD") and oranlar.get("TRY"):
            kur = float(oranlar["TRY"]) / float(oranlar["USD"])
            satirlar.append((date.fromisoformat(kup.attrib["time"]), round(kur, 5)))
    return sorted(satirlar)


def ecb_xml_kurlari(icerik=None):
    """ECB'nin son 90 gün dosyasından son iki USD/TRY kuru: ((tarih, kur), (önceki tarih, kur)).
    USD/TRY = (EUR/TRY) ÷ (EUR/USD). icerik verilirse (sınama) istek atılmaz."""
    if icerik is None:
        r = requests.get(ECB_XML_URL, timeout=30, headers={"User-Agent": TARAYICI})
        r.raise_for_status()
        icerik = r.content
    satirlar = _ecb_xml_satirlari(icerik)
    if len(satirlar) < 2:
        raise ValueError(f"ECB dosyasında yeterli kur yok ({len(satirlar)})")
    for _, kur in satirlar[-2:]:
        if not (math.isfinite(kur) and 1 < kur < 1000):
            raise ValueError(f"geçersiz kur {kur}")
    if (datetime.now(TR_SAAT).date() - satirlar[-1][0]).days > 7:
        raise ValueError(f"ECB dosyasındaki son kur eski ({satirlar[-1][0]})")
    return satirlar[-1], satirlar[-2]


def kayitli_kurlar(gecmis, gun_ici=None):
    """Botun kayıtlarındaki son iki farklı ECB tarihinin kuru: ((tarih, kur), (önceki tarih, kur)) ya da None.
    Son kur 7 günden eskiyse None (eski kur sessizce kullanılmasın)."""
    kurlar_ = {}
    for k in list((gecmis or {}).values()) + [n for gun in (gun_ici or {}).get("gunler", {}).values() for n in gun]:
        try:
            t, d = date.fromisoformat(k["kur_tarihi"]), float(k["dolar"])
        except (KeyError, TypeError, ValueError):
            continue
        if math.isfinite(d) and 1 < d < 1000:
            kurlar_[t] = d
    if len(kurlar_) < 2:
        return None
    son = sorted(kurlar_.items())[-2:]
    if (datetime.now(TR_SAAT).date() - son[-1][0]).days > 7:
        return None
    return son[-1], son[-2]


def ecb_gecmisi(gun_sayisi=400):
    """Son ~13 ayın ECB USD/TRY referans kurları: {tarih: kur}. Tek istek, anahtarsız."""
    baslangic = (datetime.now(TR_SAAT).date() - timedelta(days=gun_sayisi)).isoformat()
    son_hata = None
    for deneme in range(3):
        try:
            r = requests.get(KUR_URL, timeout=60, headers={"User-Agent": TARAYICI, "Accept": "application/json"},
                             params={"base": "USD", "quotes": "TRY", "from": baslangic})
            r.raise_for_status()
            kurlar_ = {date.fromisoformat(x["date"]): float(x["rate"]) for x in r.json() if x.get("quote") == "TRY"}
            if len(kurlar_) < 100 or not all(1 < k < 1000 for k in kurlar_.values()):
                raise ValueError(f"beklenmeyen kur serisi ({len(kurlar_)} gün)")
            return kurlar_
        except (requests.RequestException, ValueError, KeyError, TypeError) as e:
            son_hata = e
            _bekle(deneme)
    print(f"::warning::Dolar/TL kur geçmişi Frankfurter'dan alınamadı ({son_hata}); ECB'nin kendi dosyası deneniyor.")
    try:
        return ecb_xml_gecmisi(baslangic)
    except Exception as e:  # noqa: BLE001 — iki kaynak da yoksa eski hata mesajıyla durur
        raise RuntimeError(f"Dolar/TL kur geçmişi alınamadı (ECB / Frankfurter: {son_hata}; "
                           f"ECB dosyası: {type(e).__name__}: {e})") from e


def ecb_xml_gecmisi(baslangic, icerik=None):
    """ecb_gecmisi'nin yedeği: ECB'nin tam geçmiş dosyasından baslangic (ISO tarih) ve sonrası USD/TRY: {tarih: kur}.
    Frankfurter'ın ECB serisiyle aynı kaynak ve aynı EUR çaprazı. icerik verilirse (sınama) istek atılmaz."""
    if icerik is None:
        r = requests.get(ECB_XML_TAM_URL, timeout=90, headers={"User-Agent": TARAYICI})
        r.raise_for_status()
        icerik = r.content
    alt = date.fromisoformat(baslangic)
    kurlar_ = {t: k for t, k in _ecb_xml_satirlari(icerik) if t >= alt}
    if len(kurlar_) < 100 or not all(1 < k < 1000 for k in kurlar_.values()):
        raise ValueError(f"beklenmeyen kur serisi ({len(kurlar_)} gün)")
    if (datetime.now(TR_SAAT).date() - max(kurlar_)).days > 7:
        raise ValueError(f"ECB dosyasındaki son kur eski ({max(kurlar_)})")
    print(f"Dolar/TL kur geçmişi ECB dosyasından alındı: {len(kurlar_)} gün, {min(kurlar_)} – {max(kurlar_)}.")
    return kurlar_


def metal_gecmisi():
    """MetalCharts günlük geçmişi (1 yıl). Yalnızca ücretli planlarda var; ücretsiz planda 403 döner
    (MetalCharts'a göre reddedilen istekler aylık hakka sayılmaz) ve None döndürülür.
    Denemede de istenir (17 Ekim 2026): pazar yorumu önizlemesi yarınki gerçek yorumla aynı veriyi göstersin. Starter
    planında ayda 10.000 hak var, iptalden sonra 403 hakka sayılmaz; geçmiş hiçbir yere yazılmaz."""
    anahtar = os.environ.get("METALCHARTS_KEY", "").strip()
    if not anahtar:
        return None
    sonuc = {}
    for sembol in ("XAG", "XAU"):
        try:
            r = requests.get(f"https://api.metalcharts.org/v1/history/{sembol}", timeout=60,
                             params={"range": "1Y", "interval": "1d"},
                             headers={"Authorization": f"Bearer {anahtar}", "Accept": "application/json",
                                      "User-Agent": TARAYICI})
        except requests.RequestException as e:
            print(f"Uyarı: MetalCharts geçmişi alınamadı ({e}); botun kendi kayıtları kullanılacak", file=sys.stderr)
            return None
        if r.status_code == 403:
            print("Bilgi: MetalCharts planında geçmiş veri yok; botun kendi günlük kayıtları kullanılacak.")
            return None
        if r.status_code >= 400:
            print(f"Uyarı: MetalCharts geçmişi alınamadı (HTTP {r.status_code}); kendi kayıtlar kullanılacak",
                  file=sys.stderr)
            return None
        try:
            sonuc[sembol] = {date.fromisoformat(x["timestamp"][:10]): float(x["close"]) for x in r.json()["data"]}
        except (ValueError, KeyError, TypeError) as e:
            print(f"Uyarı: MetalCharts geçmişi okunamadı ({e}); kendi kayıtlar kullanılacak", file=sys.stderr)
            return None
    return sonuc


def gecmis_oku():
    try:
        return json.loads(GECMIS_DOSYASI.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except ValueError as e:
        print(f"Uyarı: günlük kayıt dosyası okunamadı ({e}); boş başlanıyor", file=sys.stderr)
        return {}


def gecmis_yaz(gecmis, gun, kayit):
    gecmis = dict(gecmis)
    gecmis[gun.isoformat()] = kayit
    # Pazar yorumu ve aylık/yıllık özetler için kayıtlar ~2 yıl tutulur (dosya yine de birkaç yüz KB'yi geçmez).
    sinir = (gun - timedelta(days=800)).isoformat()
    gecmis = {k: gecmis[k] for k in sorted(gecmis) if k >= sinir}
    GECMIS_DOSYASI.parent.mkdir(parents=True, exist_ok=True)
    GECMIS_DOSYASI.write_text(json.dumps(gecmis, ensure_ascii=False, indent=1), encoding="utf-8")


# ---------------------------------------------------------------- gün içi kayıtlar
# Akşam özetinde "Gün içi: en düşük … · en yüksek …" satırı için hafta içi fiyat gün boyunca, paylaşım
# yapılmadan kaydedilir (Rıdvan, 16 Ekim 2026: sabah "şu an fiyat ne", akşam "bugün ne oldu").
# Noktalar: ~10:00 Reels, çarşamba/cuma ~12:00 kart, ~12:35 / 14:35 / 16:35 / 18:35 gün içi kayıt
# (.github/workflows/kaydet.yml) ve ~20:00 özet. Ayrı dosya ve ayrı önbellek: günlük kayıtlara
# (gecmis.json; önceki gün, haftalık, pazar yorumu) dokunmaz, pazar yorumuna da girmez.
GUN_ICI_DOSYASI = KOK / "veri" / "gun_ici.json"
GUN_ICI_DEGISTI = KOK / "veri" / "gun_ici_degisti.txt"   # iş akışı yalnızca bu varsa önbelleğe yazar
GUN_ICI_TUT = 10          # gün; dosyada en çok bu kadar günün noktaları durur
# Rıdvan, 4 Kasım 2026 ("Akşam özeti bilgi olmadan çıkmaması gerekiyor. En kötü ihtimalle akşam fiyatı çıkar.",
# seçenek 1): satır her akşam çıkar. En az 2 noktada en düşük / en yüksek (önce 3'tü); tek nokta (yalnız akşam)
# varsa "Gün içi: <fiyat> ₺ (<saat>)". 00:00–05:00 arası noktalar sayılmaz (GUN_ICI_GECE_SONU): o saatte giden
# önceki günün gecikmiş işidir, gün içi aralığını abartır (4 Kasım'da 00:44 kaydı en düşük göründü).
GUN_ICI_EN_AZ = 2         # en düşük / en yüksek için en az nokta (akşamki dahil); görsel de buna bağlı
GUN_ICI_GECE_SONU = "05:00"   # bu saatten önceki noktalar o günün gün içine girmez (bot/sinir.py → GECE_SONU)
GUN_ICI_YAKIN_DK = 60     # gün içi kayıt: son noktadan bu kadar dakika geçmediyse istek harcanmaz (kart günü)
GUN_ICI_PENCERE = ("11:00", "19:30")   # gün içi kayıt işi yalnızca bu saatler arasında çalışır (TR)


def gun_ici_oku():
    try:
        veri = json.loads(GUN_ICI_DOSYASI.read_text(encoding="utf-8"))
        return veri if isinstance(veri, dict) else {}
    except FileNotFoundError:
        return {}
    except ValueError as e:
        print(f"Uyarı: gün içi kayıt dosyası okunamadı ({e}); boş başlanıyor", file=sys.stderr)
        return {}


def gun_ici_ekle(simdi, nokta):
    """Bugünün noktalarına bir nokta ekler; eski günleri atar; kota bilgisini saklar. Hata paylaşımı durdurmaz."""
    try:
        veri = gun_ici_oku()
        gunler = veri.get("gunler", {})
        bugun = simdi.date().isoformat()
        gunler.setdefault(bugun, []).append({"saat": simdi.strftime("%H:%M"), **nokta})
        sinir = (simdi.date() - timedelta(days=GUN_ICI_TUT)).isoformat()
        veri["gunler"] = {k: gunler[k] for k in sorted(gunler) if k >= sinir}
        if SON_KOTA:
            veri["kota"] = dict(SON_KOTA)
        GUN_ICI_DOSYASI.parent.mkdir(parents=True, exist_ok=True)
        GUN_ICI_DOSYASI.write_text(json.dumps(veri, ensure_ascii=False, indent=1), encoding="utf-8")
        GUN_ICI_DEGISTI.write_text(simdi.isoformat(), encoding="utf-8")
    except Exception as e:
        print(f"::warning::Gün içi nokta yazılamadı: {type(e).__name__}: {e}")


def _deneme_mi():
    return os.environ.get("DENEME", "").strip().lower() == "true"


def gun_ici_noktalari(gun, gecmis_kaydi=None, simdiki=None):
    """O günün gün içi noktaları [(saat, gram)], saate göre sıralı. Sabahki kayıt (gecmis.json'daki günün
    kaydı) ve şimdiki değer de eklenir; aynı saat bir kez sayılır."""
    noktalar = {}
    for n in gun_ici_oku().get("gunler", {}).get(gun.isoformat(), []):
        if isinstance(n, dict) and n.get("saat") and isinstance(n.get("gram"), (int, float)):
            noktalar[n["saat"]] = float(n["gram"])
    if gecmis_kaydi and gecmis_kaydi.get("saat") and gecmis_kaydi.get("gram"):
        noktalar.setdefault(gecmis_kaydi["saat"], float(gecmis_kaydi["gram"]))
    if simdiki:
        noktalar[simdiki[0]] = float(simdiki[1])
    return sorted((s, g) for s, g in noktalar.items() if s >= GUN_ICI_GECE_SONU)


def gun_ici_uclari(noktalar):
    """((saat, en düşük), (saat, en yüksek)), 2 ondalığa yuvarlanmış; en az GUN_ICI_EN_AZ nokta yoksa None.
    Eşit değerlerde ilk saat."""
    if len(noktalar) < GUN_ICI_EN_AZ:
        return None
    yuvarli = [(s, round(g, 2)) for s, g in noktalar]
    en_az = min(yuvarli, key=lambda x: (x[1], x[0]))
    en_cok = max(yuvarli, key=lambda x: (x[1], [-int(p) for p in x[0].split(":")]))   # eşitse ilk saat
    return en_az, en_cok


def gun_ici_gorsel(noktalar):
    """Akşam özeti görseli (Rıdvan, 21 Ekim 2026: reklam kartı "~20:00 gün içi en düşük ve en yüksek" diyor,
    "açıklamayı okumayan için problem var"): fiyatın altında "Gün içi en düşük / en yüksek" iki değer.
    Açıklamadaki satırla aynı noktalar ve aynı yuvarlama; en az GUN_ICI_EN_AZ nokta yoksa None (görsel eskisi gibi)."""
    uclar = gun_ici_uclari(noktalar)
    if not uclar:
        return None
    en_az, en_cok = uclar
    return {"dusuk": tr_sayi(en_az[1], 2), "yuksek": tr_sayi(en_cok[1], 2), "esit": en_az[1] == en_cok[1]}


def gun_ici_satiri(noktalar):
    """Akşam özeti açıklaması: 'Gün içi: en düşük 90,92 ₺ (12:35) · en yüksek 92,10 ₺ (16:35)'.
    Görselde yazan 2 ondalıklı değerlerle. Tek nokta (yalnız akşam fiyatı) varsa 'Gün içi: 92,10 ₺ (19:55)';
    hiç nokta yoksa None."""
    uclar = gun_ici_uclari(noktalar)
    if not uclar:
        if len(noktalar) == 1:
            saat, gram = noktalar[0]
            return f"Gün içi: {tr_sayi(round(gram, 2), 2)} ₺ ({saat})"
        return None
    en_az, en_cok = uclar
    if en_az[1] == en_cok[1]:
        return f"Gün içi: {tr_sayi(en_az[1], 2)} ₺, gün boyunca değişmedi"
    return (f"Gün içi: en düşük {tr_sayi(en_az[1], 2)} ₺ ({en_az[0]}) · "
            f"en yüksek {tr_sayi(en_cok[1], 2)} ₺ ({en_cok[0]})")


def gun_ici_kaydet(simdi=None):
    """Paylaşım yapmayan gün içi kayıt (kaydet.yml): fiyatı alır, gun_ici.json'a ekler.
    Atlar: hafta sonu, saat penceresi dışı, son nokta çok yakınsa, MetalCharts kalan hakkı azsa.
    Döner: "kaydedildi" ya da atlama nedeni (sınamalar için)."""
    simdi = simdi or datetime.now(TR_SAAT)
    saat = simdi.strftime("%H:%M")
    if simdi.weekday() >= 5:
        print("Hafta sonu: gün içi kayıt yok.")
        return "hafta-sonu"
    if not (GUN_ICI_PENCERE[0] <= saat <= GUN_ICI_PENCERE[1]):
        # GitHub zamanlı işi çok gecikirse akşam özetiyle çakışmasın (önbellek sırası); kayıt atlanır.
        print(f"::warning::Gün içi kayıt atlandı: saat {saat}, pencere {GUN_ICI_PENCERE[0]}–{GUN_ICI_PENCERE[1]}.")
        return "pencere-disi"
    veri = gun_ici_oku()
    bugunku = veri.get("gunler", {}).get(simdi.date().isoformat(), [])
    if bugunku:
        son = datetime.combine(simdi.date(), datetime.strptime(bugunku[-1]["saat"], "%H:%M").time(), TR_SAAT)
        if (simdi - son) < timedelta(minutes=GUN_ICI_YAKIN_DK):
            print(f"Son nokta {bugunku[-1]['saat']}: {GUN_ICI_YAKIN_DK} dk geçmedi, istek harcanmadı.")
            return "yakin"
    kota = veri.get("kota") or {}
    kalan = kota_kalan(kota)
    if kalan is not None and kota.get("_zaman", "")[:7] == simdi.isoformat()[:7] and kalan < KOTA_YEDEK:
        print(f"::warning::Gün içi kayıt durduruldu: MetalCharts'ta bu ay kalan hak {kalan} "
              f"(< {KOTA_YEDEK}); kalan hak paylaşımlara ayrıldı.")
        return "kota"
    metal = metal_fiyatlari()
    (kur_tarihi, dolar), _ = kurlar()
    gumus, altin = metal["XAG"]["fiyat"], metal["XAU"]["fiyat"]
    gram = gumus * dolar / ONS_GRAM
    gun_ici_ekle(simdi, {"gumus": gumus, "altin": altin, "dolar": dolar,
                         "kur_tarihi": kur_tarihi.isoformat(), "gram": gram, "kaynak": "kayit"})
    print(f"Gün içi nokta kaydedildi: {saat} · gram {tr_sayi(gram, 2)} ₺ "
          f"({len(bugunku) + 1}. nokta; kayıt işinde)")
    return "kaydedildi"


def fiyatlari_al(kaydet=True, kaynak=None):
    metal = metal_fiyatlari()
    (kur_tarihi, dolar), (_, dolar_once) = kurlar()
    gumus, altin = metal["XAG"]["fiyat"], metal["XAU"]["fiyat"]
    gram = gumus * dolar / ONS_GRAM

    simdi = datetime.now(TR_SAAT)
    bugun = simdi.date()
    gecmis = gecmis_oku()
    bugun_kaydi = gecmis.get(bugun.isoformat())       # sabahki Reels'in kaydı (akşam gün içi aralığı için)
    # Gün içi nokta: yalnızca gerçek (deneme olmayan) hafta içi fiyat paylaşımlarında
    if kaynak and bugun.weekday() < 5 and not _deneme_mi():
        gun_ici_ekle(simdi, {"gumus": gumus, "altin": altin, "dolar": dolar,
                             "kur_tarihi": kur_tarihi.isoformat(), "gram": gram, "kaynak": kaynak})
    alt_sinir = (bugun - timedelta(days=6)).isoformat()
    onceki_gunler = [k for k in gecmis if alt_sinir <= k < bugun.isoformat()]
    if onceki_gunler:
        # Önceki iş gününün son kaydı (normalde 20:00 paylaşımı)
        o = gecmis[max(onceki_gunler)]
        gram_once, parite_once = o["gram"], o["altin"] / o["gumus"]
    else:
        # İlk günlerde kayıt yok: MetalCharts'ın 24 saatlik değişiminden geri hesapla
        gumus_once = gumus / (1 + metal["XAG"]["yuzde24"] / 100)
        altin_once = altin / (1 + metal["XAU"]["yuzde24"] / 100)
        gram_once = gumus_once * dolar_once / ONS_GRAM
        parite_once = altin_once / gumus_once

    # Deneme günlük kaydı yazmaz: fiyatı zaten kayıttan geliyor ve günün gerçek kaydını bozmasın
    # (eskiden 20:00'den sonra main'de deneme yapmak ertesi günün "önceki gün" değerini değiştiriyordu).
    if kaydet and bugun.weekday() < 5 and not _deneme_mi():
        gecmis_yaz(gecmis, bugun, {"saat": simdi.strftime("%H:%M"), "gumus": gumus, "altin": altin,
                                    "dolar": dolar, "kur_tarihi": kur_tarihi.isoformat(), "gram": gram})
    return {
        "gram": gram, "gram_once": gram_once,
        "parite": altin / gumus, "parite_once": parite_once,
        "dolar": dolar, "dolar_once": dolar_once,
        "kur_tarihi": kur_tarihi.isoformat(),
        # Günlük başlık ve özel gün kuralları (bot/baslik.py) için önceki günlerin gram değerleri
        "gecmis_gram": {k: v["gram"] for k, v in gecmis.items() if k < bugun.isoformat()},
        # Altın–gümüş kartı (bot/kart.py) için önceki günlerin paritesi
        "gecmis_parite": {k: v["altin"] / v["gumus"] for k, v in gecmis.items()
                          if k < bugun.isoformat() and v.get("gumus")},
        # Akşam özetinin gün içi aralığı: [(saat, gram)]
        "gun_ici": gun_ici_noktalari(bugun, bugun_kaydi, (simdi.strftime("%H:%M"), gram)),
    }


def _yuvarla_degisim(simdi, once, basamak=1):
    """degisim() gibi, ama iki değer önce görselde yazan 2 ondalığa yuvarlanır; metin 1 ondalık."""
    d = degisim(round(simdi, 2), round(once, 2))
    yuzde = round(d["yuzde"], basamak)
    if yuzde == 0:
        return {"isaret": "▬", "metin": "%" + tr_sayi(0, basamak)}
    return {"isaret": "▼" if yuzde < 0 else "▲", "metin": "%" + tr_sayi(abs(yuzde), basamak)}


def _ay_once(gun):
    """Bir ay önceki aynı gün (ay sonuna kısaltılır: 31 Mart → 28/29 Şubat)."""
    import calendar
    yil, ay = (gun.year, gun.month - 1) if gun.month > 1 else (gun.year - 1, 12)
    return date(yil, ay, min(gun.day, calendar.monthrange(yil, ay)[1]))


# "Son 1 hafta / Son 1 ay" satırları (akşam özeti; Rıdvan, 16 Ekim 2026): karşılaştırma günü bir hafta / bir ay
# önceki gün ya da (o gün kayıt yoksa: tatil, hata) ondan önceki en yakın kayıt; en çok bu kadar gün geriye.
DONEM_TOLERANS = {"hafta": 3, "ay": 4}


def donem_satirlari(gecmis_gram, gun, gram):
    """['Son 1 hafta: ▼ %2,2 (13 Ekim: 93,88 ₺)', 'Son 1 ay: …'] — kaydı olanlar; kayıt yoksa satır yok."""
    satirlar = []
    seri = {date.fromisoformat(k): v for k, v in gecmis_gram.items()}
    for ad, hedef in (("Son 1 hafta", gun - timedelta(days=7)), ("Son 1 ay", _ay_once(gun))):
        tolerans = DONEM_TOLERANS["hafta" if ad.endswith("hafta") else "ay"]
        adaylar = [d for d in seri if hedef - timedelta(days=tolerans) <= d <= hedef]
        if not adaylar:
            continue
        baz = max(adaylar)
        d = _yuvarla_degisim(gram, seri[baz])
        satirlar.append(f"{ad}: {d['isaret']} {d['metin']} ({baz.day} {AYLAR[baz.month - 1]}: "
                        f"{tr_sayi(seri[baz], 2)} ₺)")
    return satirlar


def kaynak_satiri(f, donem):
    """Haftalık/aylık özet: 'Haftanın kaynağı: ons gümüş ▼ %2,3 · dolar/TL ▲ %0,1' (gram = ons × kur;
    iki parçanın değişimi). Ons verisi yoksa None (Rıdvan, 16 Ekim 2026: yeri günlük değil haftalık/aylık)."""
    if not (f.get("ons") and f.get("ons_once") and f.get("dolar") and f.get("dolar_once")):
        return None
    o = degisim(f["ons"], f["ons_once"])
    k = degisim(f["dolar"], f["dolar_once"])

    def yaz(d):
        y = round(d["yuzde"], 1)
        return "▬ %0,0" if y == 0 else f"{'▼' if y < 0 else '▲'} %{tr_sayi(abs(y), 1)}"
    return f"{donem} kaynağı: ons gümüş {yaz(o)} · dolar/TL {yaz(k)}"


def _hafta_ayir(tarihler, bugun=None):
    """Son tamamlanan haftanın kayıtlı iş günlerini ve karşılaştırma gününü döndürür: (günler, önceki_gün).

    Hafta sonu çalışınca biten haftayı, hafta içi (elle) çalışınca yarım kalan bu
    haftayı değil bir önceki tam haftayı alır.
    Önceki haftaya ait kayıt yoksa (kayıtlar bu hafta başladı, 13 Ekim 2026) özet atlanmaz: önceki_gün None
    döner ve değişim haftanın ilk kaydına göre hesaplanır (kısmi hafta; aylık özetteki kuralın aynısı).
    Rıdvan, 14 Ekim 2026: ilk haftadan eksik olamaz; ücretsiz ve zahmetsiz olsun (dış geçmiş verisi yok).
    """
    bugun = bugun or datetime.now(TR_SAAT).date()
    if bugun.weekday() < 5:
        sinir = bugun - timedelta(days=bugun.weekday())       # bu haftanın pazartesi
    else:
        sinir = bugun + timedelta(days=7 - bugun.weekday())   # gelecek pazartesi
    pazartesi = sinir - timedelta(days=7)
    bu_hafta = sorted(d for d in tarihler if pazartesi <= d < sinir and d.weekday() < 5)
    onceki = sorted(d for d in tarihler if pazartesi - timedelta(days=7) <= d < pazartesi)
    if len(bu_hafta) < 2:
        raise VeriYok(f"{pazartesi:%d.%m.%Y} haftası için yeterli günlük kayıt yok ({len(bu_hafta)} gün).")
    if not onceki:
        if any(d < pazartesi for d in tarihler):
            raise VeriYok("Önceki haftaya ait kayıt yok; haftalık değişim hesaplanamıyor.")
        print(f"Kayıtlar {bu_hafta[0]:%d.%m.%Y}'de başladı: haftalık değişim haftanın ilk kaydına göre (kısmi hafta).")
        return bu_hafta, None
    return bu_hafta, onceki[-1]


def haftalik_fiyatlari_al():
    gecmis = {date.fromisoformat(k): v for k, v in gecmis_oku().items()}
    gunler, onceki_gun = _hafta_ayir(gecmis)
    kismi = onceki_gun is None
    baz_gun = gunler[0] if kismi else onceki_gun
    son, once = gecmis[gunler[-1]], gecmis[baz_gun]
    return {
        "gram": son["gram"], "gram_once": once["gram"],
        "parite": son["altin"] / son["gumus"], "parite_once": once["altin"] / once["gumus"],
        "dolar": son["dolar"], "dolar_once": once["dolar"],
        "ons": son.get("gumus"), "ons_once": once.get("gumus"),    # "Haftanın kaynağı" satırı
        "kur_tarihi": son["kur_tarihi"],
        "son_saat": son["saat"],
        "kismi": kismi, "baz_tarih": baz_gun.isoformat(),
        "gunluk": [{"tarih": g.isoformat(), "gram": gecmis[g]["gram"]} for g in gunler],
        "donem_kayit": _donem_kayit(gecmis, gunler[-1]),
    }


def _donem_kayit(gecmis, son_gun):
    """Dönem özetinin goril kutlaması için (bot/baslik.py → donem_ozel) dönem sonuna kadarki bütün kayıtlar.
    Anahtar bilerek "gecmis_gram" değil: o, günlük başlık ve özel gün görselini (gun_durumu) açar."""
    return {g.isoformat(): v["gram"] for g, v in gecmis.items() if g <= son_gun}


def donem_ozel_al(f, gunler):
    """Haftalık/aylık özette gorilin kutlaması; kayıt yoksa ya da hata olursa None (paylaşım etkilenmez)."""
    if not f.get("donem_kayit"):
        return None
    try:
        import baslik
        seri = {date.fromisoformat(k): v for k, v in f["donem_kayit"].items()}
        return baslik.donem_ozel(seri, gunler)
    except Exception as e:
        print(f"::warning::Dönem özel günü hesaplanamadı, kutlamasız devam ediliyor: {type(e).__name__}: {e}")
        return None


def _ay_ayir(tarihler, bugun=None):
    """Önceki takvim ayının kayıtlı iş günleri ve karşılaştırma günü.

    Karşılaştırma, önceki ayın son kaydıdır; o ay hiç kayıt yoksa (ör. kayıtların başladığı
    Ekim 2026) ayın ilk kaydına göre hesaplanır ve özet "kısmi" işaretlenir.
    """
    bugun = bugun or datetime.now(TR_SAAT).date()
    ay_son = bugun.replace(day=1) - timedelta(days=1)
    ay_bas = ay_son.replace(day=1)
    bu_ay = sorted(d for d in tarihler if ay_bas <= d <= ay_son and d.weekday() < 5)
    if len(bu_ay) < 5:
        raise VeriYok(f"{AYLAR[ay_bas.month - 1]} {ay_bas.year} için yeterli günlük kayıt yok ({len(bu_ay)} gün).")
    onceki = sorted(d for d in tarihler if d < ay_bas)
    return bu_ay, (onceki[-1] if onceki else None), ay_bas


# "Son 1 yıl" satırı (aylık özet; Rıdvan, 1 Kasım 2026: Ekim 2026'nın sert düşüşünün yanında uzun vade bağlamı,
# "3 Uygun bence"). Karşılaştırma ayın son kaydının bir yıl önceki günüyle (o gün kayıt/kapanış yoksa en çok
# YIL_TOLERANS gün önceki en yakın günle) yapılır. Önce botun kendi kayıtları (13 Ekim 2026'da başladı, Ekim 2027'den
# itibaren yeter); yoksa MetalCharts günlük kapanışı (yalnız ücretli planda; 403'te None) × o günün ECB kuru. İkisi de
# yoksa satır çıkmaz; hiçbir hata paylaşımı durdurmaz. Geçmiş hiçbir yere yazılmaz (MetalCharts lisansı).
YIL_TOLERANS = 4


def _yil_once(gun):
    try:
        return gun.replace(year=gun.year - 1)
    except ValueError:                       # 29 Şubat
        return gun.replace(year=gun.year - 1, day=28)


def yillik_baz(gecmis, son_gun, metal=None, kur=None):
    """Bir yıl önceki karşılaştırma: {"tarih", "gram", "kaynak": "kayit"|"metalcharts"} ya da None.
    metal/kur verilmezse gerektiğinde metal_gecmisi() ve ecb_gecmisi() çağrılır (sınamalarda verilir)."""
    hedef = _yil_once(son_gun)
    alt = hedef - timedelta(days=YIL_TOLERANS)
    kendi = [d for d in gecmis if alt <= d <= hedef and (gecmis[d] or {}).get("gram")]
    if kendi:
        d = max(kendi)
        return {"tarih": d.isoformat(), "gram": gecmis[d]["gram"], "kaynak": "kayit"}
    try:
        metal = metal if metal is not None else metal_gecmisi()
        xag = (metal or {}).get("XAG") or {}
        gunler = sorted((d for d in xag if alt <= d <= hedef), reverse=True)
        if not gunler:
            return None
        kur = kur if kur is not None else ecb_gecmisi()
        for d in gunler:
            kur_gunleri = [k for k in kur if d - timedelta(days=YIL_TOLERANS) <= k <= d]
            if kur_gunleri and xag[d] > 0:
                k = max(kur_gunleri)
                return {"tarih": d.isoformat(), "gram": xag[d] * kur[k] / ONS_GRAM, "kaynak": "metalcharts",
                        "kur_tarihi": k.isoformat()}
    except Exception as e:  # noqa: BLE001 — satır çıkmaz, paylaşım sürer
        print(f"::warning::Son 1 yıl satırı için geçmiş alınamadı ({type(e).__name__}: {e}); satır yazılmayacak.")
    return None


def aylik_fiyatlari_al(bugun=None):
    gecmis = {date.fromisoformat(k): v for k, v in gecmis_oku().items()}
    gunler, onceki_gun, ay_bas = _ay_ayir(gecmis, bugun)
    kismi = onceki_gun is None
    baz_gun = gunler[0] if kismi else onceki_gun
    son, once = gecmis[gunler[-1]], gecmis[baz_gun]
    return {
        "gram": son["gram"], "gram_once": once["gram"],
        "parite": son["altin"] / son["gumus"], "parite_once": once["altin"] / once["gumus"],
        "dolar": son["dolar"], "dolar_once": once["dolar"],
        "ons": son.get("gumus"), "ons_once": once.get("gumus"),    # "Ayın kaynağı" satırı
        "kur_tarihi": son["kur_tarihi"],
        "son_saat": son["saat"],
        "ay": ay_bas.isoformat(), "kismi": kismi, "baz_tarih": baz_gun.isoformat(),
        "gunluk": [{"tarih": g.isoformat(), "gram": gecmis[g]["gram"]} for g in gunler],
        "donem_kayit": _donem_kayit(gecmis, gunler[-1]),
        "yil": yillik_baz(gecmis, gunler[-1]),      # "Son 1 yıl" satırı (None olabilir)
    }


def ornek_aylik(kismi=False):
    import math
    f = ornek_fiyatlar()
    gunluk, gun, i = [], date(2026, 10, 1), 0
    while gun.month == 10:
        if gun.weekday() < 5 and (not kismi or gun.day >= 13):
            gunluk.append({"tarih": gun.isoformat(), "gram": round(98.4 + 0.22 * i + 1.7 * math.sin(i / 2.6), 2)})
            i += 1
        gun += timedelta(days=1)
    f["gram"] = gunluk[-1]["gram"]
    f["gram_once"] = gunluk[0]["gram"] if kismi else 97.62
    # Örnek kayıtlar: ay içinde 100 ₺ ilk kez aşılır → goril kutlar (bot/baslik.py → donem_ozel)
    f["donem_kayit"] = {**({} if kismi else {"2026-09-30": 97.62}), **{g["tarih"]: g["gram"] for g in gunluk}}
    f.update({"son_saat": "20:00", "ay": "2026-10-01", "kismi": kismi,
              "baz_tarih": gunluk[0]["tarih"] if kismi else "2026-09-30", "gunluk": gunluk})
    if os.environ.get("ORNEK_YIL", "1") != "0":          # "Son 1 yıl" satırı (örnek değer); ORNEK_YIL=0 → yok
        f["yil"] = {"tarih": "2025-10-31", "gram": 65.12, "kaynak": "metalcharts", "kur_tarihi": "2025-10-31"}
    return f


# Haftalık özet örnekleri (ORNEK_HAFTA=<ad>, goril önizlemeleri için): (günlük değerler, önceki haftanın son değeri)
ORNEK_HAFTALAR = {
    "sevinen": ([100.62, 101.94, 101.18, 102.49, 103.79], 98.0),        # +%5,91
    "uzulen": ([103.1, 101.9, 100.4, 99.2, 97.6], 104.0),               # −%6,15
    "istif": ([100.2, 100.9, 100.4, 100.7, 100.6], 100.1),              # +%0,50
}


def ornek_haftalik(kismi=False):
    f = ornek_fiyatlar()
    f["son_saat"] = "20:00"
    degerler, once = ORNEK_HAFTALAR.get(os.environ.get("ORNEK_HAFTA", "").strip(),
                                        ([100.62, 101.94, 101.18, 102.49, 103.79], 99.85))
    f["gunluk"] = [{"tarih": t, "gram": v} for t, v in
                   zip(["2026-10-05", "2026-10-06", "2026-10-07", "2026-10-08", "2026-10-09"], degerler)]
    f["gram"] = degerler[-1]
    if kismi:                                   # kayıtlar hafta ortasında başlamış: salı–cuma, baz salı
        f["gunluk"] = f["gunluk"][1:]
    f["gram_once"] = f["gunluk"][0]["gram"] if kismi else once
    f.update({"kismi": kismi, "baz_tarih": f["gunluk"][0]["tarih"] if kismi else "2026-10-02"})
    return f


def ornek_fiyatlar():
    f = {"gram": 103.79, "gram_once": 102.49, "parite": 66.2, "parite_once": 66.77,
         "dolar": 49.25, "dolar_once": 49.21, "kur_tarihi": "2026-10-12"}
    # Altın–gümüş kartı örneği: önceki 5 haftanın cuma kapanışı (örnek değerler)
    bugun = datetime.now(TR_SAAT).date()
    cuma = bugun - timedelta(days=bugun.weekday() + 3)
    f["gecmis_parite"] = {(cuma - timedelta(weeks=i)).isoformat(): v
                          for i, v in enumerate([66.77, 67.31, 65.62, 64.95, 65.88])}
    senaryo = os.environ.get("ORNEK_SENARYO", "").strip()
    if senaryo:
        f.update(ornek_senaryo(senaryo))
    return f


# Yerel deneme için günlük başlık ve özel gün örnekleri:
#   ORNEK_SENARYO=seri python bot/main.py hazirla --tur reels --cikti <klasör> --ornek
# Değerler eskiden yeniye önceki iş günlerinin kayıtlarıdır; sonuncusu bugünkü değerdir.
_DUZ = [95.0, 95.4, 95.1, 95.3, 95.2]
ORNEK_SENARYOLAR = {
    "seri": [97.6, 97.2, 95.1, 95.6, 96.0, 96.42],                       # Üst üste 3. gün yükseliş
    "donus": [97.0, 94.2, 94.7, 95.3, 95.9, 95.48],                      # 3 günlük yükseliş sona erdi
    "yuksek": [99.0] + _DUZ * 3 + [96.04],                               # Son 3 haftanın en yükseği
    "dusuk": [90.0, 95.0, 95.4, 95.1, 95.3, 95.6, 94.71],                # Son 1 haftanın en düşüğü
    "esik-alti": [101.0, 100.6, 100.9, 100.2, 100.3, 99.58],             # 100 liranın altına indi
    "esik": [96.1, 96.9, 97.4, 96.8, 97.9, 98.6, 98.2, 99.12, 100.42],   # özel: 100 lirayı aştı
    "zirve": [99.0] + [round(v + 0.9 * math.sin(i / 2.1), 2) for i, v in enumerate(_DUZ * 5)] + [96.84],   # özel: son 1 ayın en yükseği
    # Goril önizlemeleri (GORIL_ZORLA ile): hâle uyan değişim, özel gün çıkmasın diye yakın geçmişte daha yüksek değer
    "goril-sevinen": _DUZ * 3 + [101.0, 95.2, 98.44],                    # +%3,40
    "goril-uzulen": _DUZ * 3 + [95.3, 92.35],                            # −%3,10
    "goril-gezinen": _DUZ * 3 + [97.0, 95.3, 94.54],                     # −%0,80
    "goril-istif": _DUZ * 3 + [97.0, 95.3, 95.49],                       # +%0,20
    "goril-buyuk": [x * 13 for x in _DUZ * 3 + [101.0, 95.2, 98.44]],    # +%3,40, 1.279,72 ₺: goril sığmaz, gorilsiz
}


def ornek_senaryo(ad):
    import baslik
    if ad not in ORNEK_SENARYOLAR:
        raise RuntimeError(f"ORNEK_SENARYO şunlardan biri olmalı: {', '.join(ORNEK_SENARYOLAR)}")
    *onceki, bugunku = ORNEK_SENARYOLAR[ad]
    seri, gun = {}, datetime.now(TR_SAAT).date()
    for v in reversed(onceki):
        gun = baslik.onceki_is_gunu(gun)
        seri[gun.isoformat()] = v
    return {"gram": bugunku, "gram_once": onceki[-1], "gecmis_gram": seri}


# ---------------------------------------------------------------- biçimlendirme

def tr_sayi(x, basamak=2):
    s = f"{x:,.{basamak}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


# Büyük hareket manşeti: değişim bu eşiği (yüzde, mutlak) aşınca görselde "GRAM GÜMÜŞ" başlığının
# yerine ve açıklamanın ilk satırında "Gümüş bugün %3,1 yükseldi" gibi manşet çıkar.
BUYUK_HAREKET_GUNLUK = 2.0   # günlük paylaşımlar: önceki iş gününe göre
# 9:16 fiyat videolarının içerik genişliği (sabah Reels'i; 24 Ekim 2026'dan akşam, haftalık ve aylık özet de):
# 1080 − sol 96 − sağ 170. Sağdaki 170 px telefonda Reels ekranının beğeni/yorum düğmelerine, alttaki 420 px hesap adı ve
# açıklama satırına bırakılır (Rıdvan'ın 17 Ekim 2026 ekran görüntüleriyle ölçüldü). Özetler önce 1080×1350 karttı
# (GEN_45 = 1080 − 88 − 180); videoda üstte ve altta boş bantla durdukları için dikeye alındı (Rıdvan, 24 Ekim 2026).
GEN_916 = 1080 - 96 - 170
BUYUK_HAREKET_HAFTALIK = 5.0  # haftalık özet: önceki haftanın son değerine göre
GRAFIK_HAFTA_YUK = 176        # haftalık grafiğin çizim yüksekliği (px; dikey kart, eski 150'nin ~1,17 katı)


def buyuk_hareket(d, zaman, esik):
    """d = degisim() sonucu. Eşik aşılmadıysa None.
    Görseldeki gibi 2 ondalığa yuvarlanmış değere bakar: görselde %2,00 yazıyorsa manşet de çıkar (Rıdvan,
    16 Ekim 2026; rakam, manşet ve goril hep uyumlu)."""
    if round(abs(d["yuzde"]), 2) < esik:
        return None
    fiil = "yükseldi" if d["yon"] == "artis" else "düştü"
    # zaman boşsa (sabah Reels'i) "Gümüş %3,4 yükseldi": hareket gece olmuştur, görselde altında "önceki güne göre"
    return {"yon": d["yon"], "metin": " ".join(p for p in ("Gümüş", zaman, f"%{tr_sayi(abs(d['yuzde']), 1)}", fiil) if p)}


# Parite satırı (Rıdvan, 16 Ekim 2026): görselde paritenin altında, ne anlama geldiğini söyleyen tek cümle; rakam
# zaten satırda. Gümüş yatırımcısının gözünden ama "altına karşı" (rehber #4: parite düşerse gümüş altına göre
# pahalanmış demektir). Gümüşün TL fiyatı düştüğü günde de doğru: kıyas altınla. Okun rengi bilerek standart kalır
# (düşüş kırmızı, yükseliş yeşil; Rıdvan: "herkesin gördüğü alıştığı standart bu"), cümle anlamı söyler.
def parite_cumlesi(d, zaman):
    """d = degisim() sonucu; zaman "bugün" / "bu hafta" / "bu ay" ya da "sabah". Görseldeki gibi 2 ondalığa yuvarlanır.
    Sabah (Reels ve sabahki özel gün görseli) "bugün" demez: gün daha bitmedi (Rıdvan, 16 Ekim 2026), kıyas önceki
    iş gününün akşam kaydına göre. "Güne … başladı" pazartesi de doğru (kıyas cuma akşamı)."""
    y = round(d["yuzde"], 2)
    if zaman == "sabah":
        if y == 0:
            return "Gümüş güne altına karşı değişmeden başladı"
        return f"Gümüş güne altına karşı değer {'kazanarak' if y < 0 else 'kaybederek'} başladı"
    if y == 0:
        return f"Gümüşün altına karşı değeri {zaman} değişmedi"
    return f"Gümüş {zaman} altına karşı değer {'kazandı' if y < 0 else 'kaybetti'}"


def gorsel_parite_cumlesi(veri, tur):
    """Parite cümlesi bütün fiyat görsellerinde. 16 Ekim 2026'dan 21 Ekim 2026'ya kadar sabah Reels'inde cümle yoktu
    ("bugün" bütün günü kapsar, sabah erken), tanım satırı ("1 ons altın kaç ons gümüş eder") vardı; sabah artık
    "Gümüş güne altına karşı …" der (veri_hazirla; Rıdvan, 21 Ekim 2026: "1nci öneriyi uygula", "Tamam").
    Cümle yoksa şablon tanım satırına düşer."""
    return veri.get("parite_cumle")


def degisim(simdi, once):
    yuzde = (simdi / once - 1) * 100
    yon = "dusus" if yuzde < 0 else "artis"
    return {"yon": yon, "yuzde": yuzde, "metin": "%" + tr_sayi(abs(yuzde), 2),
            "isaret": "▼" if yon == "dusus" else "▲"}


# ---------------------------------------------------------------- müzik havuzu (#65)
# Rıdvan, 6 Aralık 2026 09:10: "müzikler autumn piano ek olarak ekteki müzikler de dönüşümlü olarak paylaşımlarda random
# kullanılsın" (5 Aralık: haftalık, aylık, pazar analizi ve rehber müziği değişsin). Seçim kuralı bot/muzik_havuzu.py:
# takvim sırasına göre, art arda aynı parça yok, aynı tarih + tür hep aynı parça. Meta Sound Collection parçalarının
# lisansı yalnız Facebook/Instagram içeriğinde kullanıma izin verir, tek başına dağıtılamaz: herkese açık bu depoya
# konmaz, yalnız özel gumus-kayit deposunda durur; paylas.yml "Müzik havuzu" adımı KAYIT_PAT ile assets/ altına indirir.
# İndirilemeyen parça havuzdan düşer; hiçbiri yoksa bugünkü gibi Autumn Piano. Hiçbir hata paylaşımı durdurmaz.
MUZIK_HAVUZU = True   # False: bugünkü düzen (her video Autumn Piano)
# Sıra sabit: seçim bu sırayla hesaplanır (parça eklemek/çıkarmak bundan sonraki dağılımı değiştirir).
# kunye None → assets/muzik-kunye.txt. kayit_yolu None → depoda (şifreli; "Müziği aç" adımı).
MUZIK_PARCALARI = (
    {"anahtar": "autumn", "ad": "Autumn Piano", "yerel": KOK / "assets" / "muzik.mp3", "kunye": None,
     "kayit_yolu": None},
    {"anahtar": "daybreak", "ad": "Daybreak", "yerel": KOK / "assets" / "muzik-meta-daybreak.m4a",
     "kunye": '"Daybreak" (Meta Sound Collection)', "kayit_yolu": "muzik/meta-daybreak.m4a"},
    {"anahtar": "pearl", "ad": "Pearl of Wisdom", "yerel": KOK / "assets" / "muzik-meta-pearl-of-wisdom.m4a",
     "kunye": '"Pearl of Wisdom" (Meta Sound Collection)', "kayit_yolu": "muzik/meta-pearl-of-wisdom.m4a"},
)
# Havuzu kullanan türler (kapsam; tek ayar). TUM: bütün müzikli paylaşımlar — sabah Reels'i ve hikâyesi, akşam özeti ve
# hikâyesi, haftalık, aylık (özel gün görseli dahil: aynı türler), pazar Reels'i (sesli + müzikli kısa sürüm), rehber
# sesli Reels'i ve müzikli hikâye videosu (hikaye türü dahil), rehber arşivi Reels'i. DAR: yalnız haftalık, aylık, pazar
# ve rehber (Rıdvan'ın 5 Aralık isteği). Dışarıda kalan: tanıtım Reels'i (kendi müziği), deneme Reels'i (vitrin) ve kart:
# Autumn Piano.
MUZIK_HAVUZU_TUM = ("reels", "post", "hafta", "ay", "yorum", "bilgi", "kisa")
MUZIK_HAVUZU_DAR = ("hafta", "ay", "yorum", "bilgi")
MUZIK_HAVUZU_TURLERI = MUZIK_HAVUZU_TUM
# Havuzun ilk günü: bundan önceki paylaşımlar Autumn Piano'ydu (geçmiş yeniden üretilirse yine Autumn Piano). Sıra bu
# günden sayılır; main'e alınan günden sonraya konmalı (önceki günler zaten Autumn Piano ile gitti).
MUZIK_HAVUZU_BASLANGIC = date(2026, 12, 8)
_MUZIK = {"parca": None}   # bu çalıştırmanın parçası (muzik_sec); None = Autumn Piano


def _muzik_parcasi():
    return _MUZIK["parca"] or MUZIK_PARCALARI[0]


def muzik_yolu():
    """Bu çalıştırmanın müzik dosyası (muzik_sec seçmediyse assets/muzik.mp3)."""
    return _muzik_parcasi()["yerel"]


def muzik_kunyesi(parca=None):
    """Açıklamadaki "Müzik: …" satırının künyesi: bu çalıştırmanın parçası (ya da verilen parça)."""
    parca = parca or _muzik_parcasi()
    if parca.get("kunye"):
        return parca["kunye"]
    try:
        return MUZIK_KUNYE.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return ""


def muzik_adi():
    """meta.json'daki "muzik": çalan parçanın adı; dosyası yoksa (video müziksiz) None."""
    p = _muzik_parcasi()
    return p["ad"] if Path(p["yerel"]).exists() else None


def _muzik_gunu(tur, konu):
    """Seçimin tarihi: rehber/hikâye/arşiv bölümü verilmişse o bölümün takvim günü (geçmiş paylaşım yeniden üretilirse
    aynı parça), pazar önizlemesinde ORNEK_GUN, yoksa bugün (TR)."""
    import bilgi
    if konu and tur in ("bilgi", "hikaye"):
        gunler = {no: g for g, no in bilgi.takvim().items()}
        gunler.update({no: g for no, g in bilgi.ONCEDEN_YAYIMLANAN.items()})
        if konu in gunler:
            return date.fromisoformat(gunler[konu])
    if konu and tur == "kisa":
        gunler = {no: g for g, no in bilgi.arsiv_takvim().items()}
        if konu in gunler:
            return date.fromisoformat(gunler[konu])
    if tur == "yorum" and os.environ.get("ORNEK_GUN"):
        try:
            return date.fromisoformat(os.environ["ORNEK_GUN"].strip())
        except ValueError:
            pass
    return datetime.now(TR_SAAT).date()


def muzik_sec(tur, konu=None, gun=None):
    """Bu çalıştırmanın parçasını seçer (bot/muzik_havuzu.py) ve günlüğe yazar; parça sözlüğünü döndürür.
    Havuz kapalıysa, tür kapsam dışındaysa ya da herhangi bir hatada Autumn Piano (bugünkü düzen); paylaşım durmaz.
    MUZIK_PARCA (anahtar ya da ad; yalnız yerel önizleme): parçayı zorlar."""
    _MUZIK["parca"] = None
    try:
        import muzik_havuzu as mh
        zorla = os.environ.get("MUZIK_PARCA", "").strip().lower()
        if zorla:
            p = next((p for p in MUZIK_PARCALARI if zorla in (p["anahtar"], p["ad"].lower())), None)
            if p and Path(p["yerel"]).exists():
                _MUZIK["parca"] = p
                print(f"Müzik: {p['ad']} (MUZIK_PARCA ile zorlandı)")
                return p
            print(f"::warning::MUZIK_PARCA={zorla}: parça ya da dosyası yok; havuz kuralı uygulanıyor.")
        htur = mh.havuz_turu(tur)
        if not MUZIK_HAVUZU or htur not in MUZIK_HAVUZU_TURLERI:
            print(f"Müzik: {MUZIK_PARCALARI[0]['ad']} (havuz {'kapalı' if not MUZIK_HAVUZU else 'bu türde yok'})")
            return _muzik_parcasi()
        gun = gun or _muzik_gunu(tur, konu)
        if gun < MUZIK_HAVUZU_BASLANGIC:
            print(f"Müzik: {MUZIK_PARCALARI[0]['ad']} (havuzun ilk günü {MUZIK_HAVUZU_BASLANGIC.isoformat()}, "
                  f"bu paylaşımın günü {gun.isoformat()})")
            return _muzik_parcasi()
        secim = mh.ideal(gun, htur, MUZIK_HAVUZU_TURLERI, MUZIK_HAVUZU_BASLANGIC, len(MUZIK_PARCALARI))
        mevcut = [i for i, p in enumerate(MUZIK_PARCALARI)
                  if Path(p["yerel"]).exists() and (not p["kayit_yolu"] or _muzik_cozulur(p["yerel"]))]
        i = mh.uygula(secim, mevcut, f"{gun.isoformat()}|{htur}")
        if i is None:
            print("Müzik: havuzda dosya yok; bugünkü gibi (assets/muzik.mp3 yoksa müziksiz)")
            return _muzik_parcasi()
        if i != secim["parca"]:
            print(f"::warning::Müzik havuzu: {MUZIK_PARCALARI[secim['parca']]['ad']} dosyası yok; "
                  f"yerine {MUZIK_PARCALARI[i]['ad']} çalıyor.")
        _MUZIK["parca"] = MUZIK_PARCALARI[i]
        yer = f"sıra {secim['sira']}" if secim["takvimde"] else "takvim dışı"
        print(f"Müzik: {MUZIK_PARCALARI[i]['ad']} (havuz; {gun.isoformat()} {htur}, {yer}; "
              f"havuzda {len(mevcut)}/{len(MUZIK_PARCALARI)} parça)")
    except Exception as e:
        _MUZIK["parca"] = None
        print(f"::warning::Müzik havuzu seçimi yapılamadı ({type(e).__name__}: {str(e)[:160]}); Autumn Piano.")
    return _muzik_parcasi()


def _muzik_cozulur(yol):
    """İndirilen havuz parçası baştan sona çözülebiliyor mu (yarım ya da bozuk dosya videoyu düşürmesin). Çözülemezse
    parça o gün havuzdan düşer; ffmpeg yoksa ya da denetim yapılamazsa parça kullanılmaz (Autumn Piano güvenli yol)."""
    try:
        r = subprocess.run([ffmpeg_yolu(), "-v", "error", "-nostdin", "-i", str(yol), "-vn", "-f", "null", "-"],
                           capture_output=True, text=True, timeout=60)
        if r.returncode == 0 and not r.stderr.strip():
            return True
        print(f"::warning::Müzik havuzu: {Path(yol).name} çözülemedi (rc {r.returncode}: "
              f"{r.stderr.strip()[:160]}); bu parça bugün havuzdan düşer.")
    except Exception as e:
        print(f"::warning::Müzik havuzu: {Path(yol).name} denetlenemedi ({type(e).__name__}); bu parça bugün düşer.")
    return False


def muzik_indirilecekler(tur):
    """[(kayit_yolu, yerel)] — bu türde havuz için özel depodan indirilecek parçalar (paylas.yml "Müzik havuzu")."""
    import muzik_havuzu as mh
    if not MUZIK_HAVUZU or mh.havuz_turu(tur) not in MUZIK_HAVUZU_TURLERI:
        return []
    return [(p["kayit_yolu"], Path(p["yerel"]).relative_to(KOK).as_posix())
            for p in MUZIK_PARCALARI if p["kayit_yolu"]]


def veri_hazirla(f, hesap, tur=None):
    """tur "reels" (sabah): gün daha bitmedi, manşette "bugün" yok ve bugünü tamamlanmış gün sayan başlıklar çıkmaz
    (Rıdvan, 16 Ekim 2026 23:00). Sabahki değişim önceki iş gününün akşam kaydına göredir (gece boyunca)."""
    sabah = tur == "reels"
    simdi = datetime.now(TR_SAAT)
    kur_gunu = date.fromisoformat(f["kur_tarihi"])
    return {
        "tarih": f"{simdi.day:02d} {AYLAR[simdi.month - 1]} {simdi.year}",
        "saat": simdi.strftime("%H:%M"),
        "gram": tr_sayi(f["gram"], 2),
        "gram_sayi": round(f["gram"], 2),            # hareketli videoda sayım için (dünden bugüne)
        "gram_once_sayi": round(f["gram_once"], 2),
        "gram_deg": degisim(f["gram"], f["gram_once"]),
        "buyuk_hareket": buyuk_hareket(degisim(f["gram"], f["gram_once"]), "" if sabah else "bugün",
                                       BUYUK_HAREKET_GUNLUK),
        "parite": tr_sayi(f["parite"], 1),
        "parite_deg": degisim(f["parite"], f["parite_once"]),
        "parite_cumle": parite_cumlesi(degisim(f["parite"], f["parite_once"]), "sabah" if sabah else "bugün"),
        "dolar": tr_sayi(f["dolar"], 2),
        "dolar_deg": degisim(f["dolar"], f["dolar_once"]),
        "kur_tarihi": f"{kur_gunu.day} {AYLAR[kur_gunu.month - 1]}",
        "kur_tarihi_tam": f"{kur_gunu:%d.%m.%Y}",
        "kaynak_metal": KAYNAK_METAL,
        "kaynak_kur": KAYNAK_KUR,
        "hesap": hesap,
        **gun_durumu(f, simdi.date(), sabah),
        **ozet_ek_satirlari(f, simdi.date()),
    }


def ozet_ek_satirlari(f, gun):
    """Akşam özeti açıklamasına (yalnız post) gün içi aralık ve son 1 hafta / 1 ay satırları.
    Veri yoksa satır yok; bir hata paylaşımı durdurmaz."""
    try:
        gun_ici = gun_ici_satiri(f["gun_ici"]) if f.get("gun_ici") else None
        gorsel = gun_ici_gorsel(f["gun_ici"]) if f.get("gun_ici") else None
        donem = donem_satirlari(f["gecmis_gram"], gun, f["gram"]) if "gecmis_gram" in f else []
        return {"gun_ici_satiri": gun_ici, "gun_ici_gorsel": gorsel, "donem_satirlari": donem}
    except Exception as e:
        print(f"::warning::Gün içi / dönem satırları hesaplanamadı, satırsız devam ediliyor: {type(e).__name__}: {e}")
        return {"gun_ici_satiri": None, "gun_ici_gorsel": None, "donem_satirlari": []}


def gun_durumu(f, gun, sabah=False):
    """Günlük başlık ve özel gün (bot/baslik.py). Yalnızca hafta içi fiyat paylaşımlarında
    (f içinde önceki günlerin kayıtları varsa) hesaplanır; bir hata paylaşımı durdurmaz."""
    bos = {"ozel": None, "gun_baslik": None, "baslik_notu": None}
    if "gecmis_gram" not in f:
        return bos
    try:
        import baslik
        seri = {date.fromisoformat(k): v for k, v in f["gecmis_gram"].items()}
        d = baslik.degerlendir(seri, gun, f["gram"], sabah=sabah)
        ozel = d["ozel"]
        if ozel:
            ozel["grafik"] = ozel_grafik(ozel, min(seri))
        buyuk = buyuk_hareket(degisim(f["gram"], f["gram_once"]), "bugün", BUYUK_HAREKET_GUNLUK)
        # Öncelik: özel gün > büyük hareket manşeti > günlük başlık
        return {"ozel": ozel, "gun_baslik": None if (ozel or buyuk) else d["baslik"],
                "baslik_notu": d["not"] if (ozel or (d["baslik"] and not buyuk)) else None}
    except Exception as e:
        print(f"::warning::Günlük başlık hesaplanamadı, başlıksız devam ediliyor: {type(e).__name__}: {e}")
        return bos


def ozel_grafik(ozel, ilk_kayit):
    """Özel görseldeki grafik: son günlerin kayıtları, bugünün noktası ve kesikli karşılaştırma
    çizgisi (aşılan eşik ya da önceki en yüksek)."""
    veri = ozel["grafik"]                      # [(tarih, gram)], sonuncusu bugün
    gen, yuk, ust, alt, yan = 814, 300, 64, 52, 14
    degerler = [v for _, v in veri]
    alt_s, ust_s = min(degerler + [ozel["cizgi"]]), max(degerler + [ozel["cizgi"]])
    aralik = (ust_s - alt_s) or 1
    adim = (gen - 2 * yan) / max(len(veri) - 1, 1)

    def y(x):
        return round(ust + (ust_s - x) / aralik * (yuk - ust - alt), 1)

    noktalar = [(round(yan + i * adim, 1), y(v)) for i, v in enumerate(degerler)]
    ilk_gun = veri[0][0]
    return {"gen": gen, "yuk": yuk,
            "cizgi": " ".join(f"{x},{yy}" for x, yy in noktalar),
            "alan": f"{noktalar[0][0]},{yuk - alt} " + " ".join(f"{x},{yy}" for x, yy in noktalar)
                    + f" {noktalar[-1][0]},{yuk - alt}",
            "taban": yuk - alt,
            "ref_y": y(ozel["cizgi"]), "ref_etiket": ozel["cizgi_etiket"],
            "son": {"x": noktalar[-1][0], "y": noktalar[-1][1], "deger": tr_sayi(degerler[-1], 2)},
            "ilk_gun": f"{ilk_gun.day} {AYLAR[ilk_gun.month - 1]}",
            "kayit_notu": ("Günlük kayıtlar: iş günlerinin son paylaşımı (~20:00) · başlangıç "
                           f"{ilk_kayit.day} {AYLAR[ilk_kayit.month - 1]} {ilk_kayit.year}")}


GUN_KISA = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]


def haftalik_veri_hazirla(f, hesap):
    v = veri_hazirla(f, hesap)
    gunler = [date.fromisoformat(g["tarih"]) for g in f["gunluk"]]
    degerler = [g["gram"] for g in f["gunluk"]]
    ilk, son = gunler[0], gunler[-1]
    if ilk.month == son.month:
        v["aralik"] = f"{ilk.day:02d}–{son.day:02d} {AYLAR[son.month - 1]} {son.year}"
    else:
        v["aralik"] = f"{ilk.day:02d} {AYLAR[ilk.month - 1]} – {son.day:02d} {AYLAR[son.month - 1]} {son.year}"
    v["son_an"] = f"{GUNLER[son.weekday()]} {f.get('son_saat', '')}".strip()
    v["kismi"] = bool(f.get("kismi"))
    baz = date.fromisoformat(f["baz_tarih"]) if f.get("baz_tarih") else None
    # Kısmi haftada (kayıtlar bu hafta başladı) karşılaştırma haftanın ilk kaydına göre; görselde ve açıklamada yazılır
    v["baz_metin"] = (f"{GUNLER[baz.weekday()]} {baz.day} {AY_DEN[baz.month - 1]} bu yana" if v["kismi"]
                      else "önceki haftanın son değerine göre")
    v["baz_gorsel"] = v["baz_metin"] if v["kismi"] else "Önceki haftanın son değerine göre"
    v["buyuk_hareket"] = buyuk_hareket(v["gram_deg"], "bu hafta", BUYUK_HAREKET_HAFTALIK)
    v["donem_ozel"] = donem_ozel_al(f, gunler)     # goril kutlaması (bot/goril.py)
    v["en_yuksek"] = tr_sayi(max(degerler), 2)
    v["en_dusuk"] = tr_sayi(min(degerler), 2)
    v["kaynak_satiri"] = kaynak_satiri(f, "Haftanın")
    v["parite_cumle"] = parite_cumlesi(v["parite_deg"], "bu hafta")

    # Grafik: gram gümüşün günlük değerleri, önceki haftanın son değeri kesikli çizgi (kısmi haftada çizgi yok)
    # Yükseklik 230 → 150 (16 Ekim 2026: büyüyen yazılara yer); 24 Ekim 2026'dan dikey 9:16 kartta GRAFIK_HAFTA_YUK
    gen, yuk, kenar, yan = GEN_916, GRAFIK_HAFTA_YUK, 35, 75
    tum = degerler + ([] if v["kismi"] else [f["gram_once"]])
    alt_s, ust_s = min(tum), max(tum)
    aralik = (ust_s - alt_s) or 1
    adim = (gen - 2 * yan) / max(len(degerler) - 1, 1)

    def y(x):
        return round(kenar + (ust_s - x) / aralik * (yuk - 2 * kenar), 1)

    noktalar = [{"x": round(yan + i * adim, 1), "y": y(d), "gun": GUN_KISA[g.weekday()],
                 "deger": tr_sayi(d, 2),
                 "oran": round((i * adim) / max(gen - 2 * yan, 1), 3)}   # hareketli videoda belirme sırası
                for i, (g, d) in enumerate(zip(gunler, degerler))]
    onceki_y = None if v["kismi"] else y(f["gram_once"])
    v["grafik"] = {"gen": gen, "yuk": yuk, "noktalar": noktalar,
                   "cizgi": " ".join(f"{n['x']},{n['y']}" for n in noktalar),
                   "onceki_y": onceki_y, "yon": v["gram_deg"]["yon"],
                   # #60 (Rıdvan, 1 Aralık 2026 20:31 "Haftalık özeti de aynı şekilde düzelt"): "geçen hafta · 67,08",
                   # aylıktaki gibi çakışmayan yere. Ölçüler templates/hafta.html'deki gibi: her noktanın değeri
                   # y - 26'da, gün adları yuk + 36'da, çizim alanı viewBox -40 … yuk + 42.
                   "onceki_etiket": None if onceki_y is None else onceki_etiketi_guvenli(
                       f"geçen hafta · {tr_sayi(f['gram_once'], 2)}", onceki_y, gen, yuk,
                       [(n["x"], n["y"]) for n in noktalar],
                       [{"x": n["x"], "y": n["y"], "tx": n["x"], "ty": n["y"] - 26, "deger": n["deger"]} for n in noktalar],
                       [{"x": n["x"], "y": yuk + 36, "metin": n["gun"], "yan": "middle"} for n in noktalar],
                       ust_sinir=-40, alt_sinir=yuk + 42, etiket_punto=32, deger_punto=30)}
    return v


# Ay adlarının bulunma hâli ("ekimde"); ay adı belirli bir tarih bildirmeyince küçük harfle yazılır.
AY_DE = ["ocakta", "şubatta", "martta", "nisanda", "mayısta", "haziranda", "temmuzda",
         "ağustosta", "eylülde", "ekimde", "kasımda", "aralıkta"]
BUYUK_HAREKET_AYLIK = 8.0     # aylık özet: önceki ayın son değerine göre
AY_DEN = ["Ocak'tan", "Şubat'tan", "Mart'tan", "Nisan'dan", "Mayıs'tan", "Haziran'dan", "Temmuz'dan",
          "Ağustos'tan", "Eylül'den", "Ekim'den", "Kasım'dan", "Aralık'tan"]


# Sayının yönelme eki ("2025'e", "2026'ya", "2030'a"): okunuşun son sözcüğüne göre (birler, yoksa onlar, yoksa yüz/bin).
_EK_BIRLER = {1: "e", 2: "ye", 3: "e", 4: "e", 5: "e", 6: "ya", 7: "ye", 8: "e", 9: "a"}
_EK_ONLAR = {1: "a", 2: "ye", 3: "a", 4: "a", 5: "ye", 6: "a", 7: "e", 8: "e", 9: "a"}


def yonelme_eki(sayi):
    sayi = abs(int(sayi))
    if sayi % 10:
        return _EK_BIRLER[sayi % 10]
    if sayi % 100:
        return _EK_ONLAR[sayi % 100 // 10]
    return "a" if sayi == 0 else "e"          # sıfır'a; yüz'e, bin'e, milyon'a sayılmaz (yıl ve fiyat için yeter)


def yil_alanlari(f):
    """Aylık özetin "Son 1 yıl" alanları: görsel (yil_deg: yon/isaret/metin, yil_baz) ve açıklama (yil_satiri,
    yil_notu). Yıllık karşılaştırma yoksa ya da hesaplanamazsa boş: satır çıkmaz."""
    try:
        yil = f.get("yil")
        if not yil or not yil.get("gram"):
            return {}
        bz = date.fromisoformat(yil["tarih"])
        d = _yuvarla_degisim(f["gram"], yil["gram"])
        yon = "dusus" if d["isaret"] == "▼" else "artis"
        baz = f"{bz.day} {AYLAR[bz.month - 1]} {bz.year}"
        not_ = (f"Son 1 yıl değişimi {baz} değerine göredir (MetalCharts günlük kapanışı ve o günün ECB kuruyla)."
                if yil.get("kaynak") == "metalcharts" else f"Son 1 yıl değişimi {baz} kaydına göredir.")
        return {"yil_deg": {"yon": yon, "isaret": d["isaret"], "metin": d["metin"]},
                "yil_baz": baz,
                # #60: görselde "Son 1 yıl" satırının altındaki kendi bazı ("28 Kasım 2025'e göre")
                "yil_baz_metin": f"{baz}'{yonelme_eki(bz.year)} göre",
                "yil_satiri": f"Son 1 yıl: {d['isaret']} {d['metin']} ({baz}: {tr_sayi(yil['gram'], 2)} ₺)",
                "yil_notu": not_}
    except Exception as e:  # noqa: BLE001
        print(f"::warning::Son 1 yıl satırı hazırlanamadı ({type(e).__name__}: {e}); satır yazılmayacak.")
        return {}


# "Geçen ay sonu" etiketinin yerleşimi (#60; 1 Ara 2026 Kasım özetinde etiket sağ uçta son noktanın "70,16" değer
# etiketiyle üst üste düştü, "geçen ay sonu 70,16" gibi okunuyordu). Etiket değeriyle yazılır ve aday konumlardan
# (sağ uç / sol uç × kesikli çizginin üstü / altı; hepsi çakışırsa ortası, sonra aynıları bir satır uzakta) ilk
# çakışmasızına konur; hepsi çakışırsa en az çakışanına.
# Yazı kutuları Chromium'da ölçülen genişliklerden (Archivo 26 px: harf başına ~0,46–0,52 em; JetBrains Mono
# 0,6 em) payla tahmin edilir. Ölçüler templates/ay.html → .grafik-etiket / .grafik-deger ile aynı.
GRAFIK_ETIKET_PUNTO, GRAFIK_ETIKET_EM = 26, 0.54
GRAFIK_DEGER_PUNTO, GRAFIK_DEGER_EM = 28, 0.6
GRAFIK_NOKTA_YARICAP = 10.5 + 3           # daire + kenar çizgisinin yarısı
GRAFIK_CIZGI_KALINLIK = 6
GRAFIK_ETIKET_ARALIK = 6                  # px: etiketle kesikli çizgi arası
GRAFIK_PAY = 3                            # px: engellerin çevresine bırakılan boşluk


def _yazi_kutusu(x, y, metin, yan, punto, em, ust=0.78, alt=0.22):
    """SVG <text> kutusu (sol, üst, sağ, alt): y taban çizgisi, yan text-anchor."""
    w = len(metin) * em * punto
    x0 = x if yan == "start" else (x - w if yan == "end" else x - w / 2)
    return (x0, y - ust * punto, x0 + w, y + alt * punto)


def _kesisim(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0.0


def _kutu_dogru_kesisim(k, p, q, kalinlik):
    """Kalın doğru parçasının kutunun içinde kalan alanı (yaklaşık: 1 px'lik örneklerle)."""
    (x1, y1), (x2, y2) = p, q
    boy = max(abs(x2 - x1), abs(y2 - y1), 1)
    r = kalinlik / 2
    alan = 0.0
    for i in range(int(boy) + 1):
        t = i / boy
        x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
        if k[0] - r < x < k[2] + r and k[1] - r < y < k[3] + r:
            alan += kalinlik
    return alan


def onceki_etiketi_yerlestir(metin, onceki_y, gen, yuk, noktalar, isaretler, etiketler, taban=None, hepsi=False,
                             ust_sinir=0, alt_sinir=None, etiket_punto=GRAFIK_ETIKET_PUNTO,
                             deger_punto=GRAFIK_DEGER_PUNTO):
    """Kesikli çizginin etiketi için {"x", "y", "yan", "metin", "konum", "cakisma"} döndürür.
    noktalar: çizginin (x, y) noktaları; isaretler: {"x","y","tx","ty","deger"} (nokta + değer etiketi);
    etiketler: alttaki tarih/gün etiketleri {"x","metin","yan"[, "y"]} (taban çizgisi "y", yoksa yuk - 9; aylık).
    ust_sinir/alt_sinir: çizim alanı (aylık 0..yuk; haftalık viewBox -40..yuk + 42). cakisma 0 ise hiçbir şeye
    değmez.
    hepsi=True: bütün adaylar puanlarıyla, sırayla (sınama için)."""
    p, fs = GRAFIK_PAY, etiket_punto
    engeller = []
    for m in isaretler:
        r = GRAFIK_NOKTA_YARICAP + p
        engeller.append((m["x"] - r, m["y"] - r, m["x"] + r, m["y"] + r))
        engeller.append(_yazi_kutusu(m["tx"], m["ty"], m["deger"], "middle", deger_punto, GRAFIK_DEGER_EM))
    for e in etiketler:
        engeller.append(_yazi_kutusu(e["x"], e.get("y", yuk - 9), e["metin"], e["yan"], fs, GRAFIK_ETIKET_EM))
    if taban is not None:
        engeller.append((0, taban - 1, gen, taban + 1))
    engeller = [(a - p, b - p, c + p, d + p) for a, b, c, d in engeller]
    # Orta adaylar yalnız dört uç adayı da çakışırsa denenir (çizgi iki uçta da kesikli çizginin üstündeyse: V ya da
    # tepe biçimli ay). Hepsi çakışırsa aynı altı yer bir satır (etiket boyu kadar) uzakta denenir ("uzak"): haftalık
    # grafikte her noktanın değeri yazılı ve etiket büyük (32 px); 23–27 Kasım 2026'da çizgiye bitişik hiç boş yer yoktu.
    adaylar = []
    for ek, ara in (("", GRAFIK_ETIKET_ARALIK), (" uzak", GRAFIK_ETIKET_ARALIK + fs)):
        ust_y = round(onceki_y - ara - 0.22 * fs, 1)
        alt_y = round(onceki_y + ara + 0.78 * fs, 1)
        adaylar += [("sağ üst" + ek, gen, ust_y, "end"), ("sağ alt" + ek, gen, alt_y, "end"),
                    ("sol üst" + ek, 0, ust_y, "start"), ("sol alt" + ek, 0, alt_y, "start"),
                    ("orta üst" + ek, gen / 2, ust_y, "middle"), ("orta alt" + ek, gen / 2, alt_y, "middle")]
    en_iyi, tum = None, []
    for konum, x, y, yan in adaylar:
        k = _yazi_kutusu(x, y, metin, yan, fs, GRAFIK_ETIKET_EM)
        puan = sum(_kesisim(k, e) for e in engeller)
        puan += sum(_kutu_dogru_kesisim(k, a, b, GRAFIK_CIZGI_KALINLIK + 2 * p) for a, b in zip(noktalar, noktalar[1:]))
        puan += _kesisim(k, (0, onceki_y - 1.5, gen, onceki_y + 1.5))          # kesikli çizginin kendisi
        alan = (0, ust_sinir, gen, yuk if alt_sinir is None else alt_sinir)
        disari = (k[2] - k[0]) * (k[3] - k[1]) - _kesisim(k, alan)   # grafiğin dışına taşan
        puan += disari * 10
        aday = {"x": x, "y": y, "yan": yan, "metin": metin, "konum": konum, "cakisma": round(puan, 1)}
        tum.append(aday)
        if puan == 0 and not hepsi:
            return aday
        if en_iyi is None or puan < en_iyi["cakisma"]:
            en_iyi = aday
    return tum if hepsi else en_iyi


def onceki_etiketi_guvenli(*a, **k):
    """onceki_etiketi_yerlestir; her hatada None ve uyarı: şablon eski sabit etiketi ("geçen ay sonu" / "geçen
    hafta", sağ üst) yazar, paylaşım hiçbir zaman durmaz."""
    try:
        return onceki_etiketi_yerlestir(*a, **k)
    except Exception as e:  # noqa: BLE001
        print(f"::warning::Grafik etiketi yerleştirilemedi ({type(e).__name__}: {e}); eski sabit etiket yazılacak.")
        return None


def aylik_veri_hazirla(f, hesap):
    v = veri_hazirla(f, hesap)
    ay = date.fromisoformat(f["ay"])
    gunler = [date.fromisoformat(g["tarih"]) for g in f["gunluk"]]
    degerler = [g["gram"] for g in f["gunluk"]]
    baz = date.fromisoformat(f["baz_tarih"])
    v["ay_adi"] = f"{AYLAR[ay.month - 1]} {ay.year}"
    v["ay_de"] = AY_DE[ay.month - 1]                # goril kutlama satırı: "ekimde"
    v["kismi"] = f["kismi"]
    v["aralik"] = (f"{gunler[0].day}–{gunler[-1].day} {AYLAR[ay.month - 1]}" if f["kismi"] else "")
    v["baz_metin"] = (f"{baz.day} {AY_DEN[baz.month - 1]} bu yana" if f["kismi"]
                      else "önceki ayın son değerine göre")
    zaman = f"{baz.day} {AY_DEN[baz.month - 1]} bu yana" if f["kismi"] else AY_DE[ay.month - 1]
    v["buyuk_hareket"] = buyuk_hareket(v["gram_deg"], zaman, BUYUK_HAREKET_AYLIK)
    v["donem_ozel"] = donem_ozel_al(f, gunler)     # goril kutlaması (bot/goril.py)
    i_cok, i_az = degerler.index(max(degerler)), degerler.index(min(degerler))
    v["en_yuksek"] = tr_sayi(degerler[i_cok], 2)
    v["en_yuksek_gun"] = f"{gunler[i_cok].day} {AYLAR[gunler[i_cok].month - 1]}"
    v["en_dusuk"] = tr_sayi(degerler[i_az], 2)
    v["en_dusuk_gun"] = f"{gunler[i_az].day} {AYLAR[gunler[i_az].month - 1]}"
    v["gun_sayisi"] = len(gunler)
    v["kaynak_satiri"] = kaynak_satiri(f, "Ayın")
    v["parite_cumle"] = parite_cumlesi(v["parite_deg"], "bu ay")
    v.update(yil_alanlari(f))

    # Grafik: ayın her iş günü; önceki ayın son değeri kesikli çizgi (kısmi ayda yok)
    # Altta en düşük etiketine ve tarihlere yer. 24 Ekim 2026'dan dikey 9:16 kart: grafik tam genişlikte ve sahneye
    # sığan yükseklikte (eski 320 px'lik grafik sahneye sığmadığı için ~%70'e küçülüyor, etiketleri ~16 px kalıyordu)
    gen, yuk, ust, alt, yan = GEN_916, 226, 50, 76, 16
    tum = degerler + ([] if f["kismi"] else [f["gram_once"]])
    alt_s, ust_s = min(tum), max(tum)
    aralik = (ust_s - alt_s) or 1
    adim = (gen - 2 * yan) / max(len(degerler) - 1, 1)

    def y(x):
        return round(ust + (ust_s - x) / aralik * (yuk - ust - alt), 1)

    noktalar = [(round(yan + i * adim, 1), y(d)) for i, d in enumerate(degerler)]
    oran = lambda i: round((i * adim) / max(gen - 2 * yan, 1), 3)   # hareketli videoda belirme sırası
    isaretler = []
    for i, ad, deger in [(i_cok, "en yüksek", v["en_yuksek"]), (i_az, "en düşük", v["en_dusuk"]),
                         (len(degerler) - 1, "son", v["gram"])]:
        if any(m["i"] == i for m in isaretler):
            continue
        x, yy = noktalar[i]
        ustte = ad != "en düşük"
        isaretler.append({"i": i, "x": x, "y": yy, "deger": deger, "oran": oran(i),
                          # Ay sonuna yakın en düşük değer "31 Aralık" yazısına değiyordu (30 Aralık 2026, gerçek Aralık
                          # verisi): değer 6 px yukarıda, tarihler 4 px aşağıda (y); grafik ve yazı boyları aynı.
                          "ty": yy - 26 if ustte else yy + 38,
                          "tx": min(max(x, 82), gen - 82)})
    etiketler = [{"x": noktalar[0][0], "y": yuk - 5, "metin": f"{gunler[0].day} {AYLAR[ay.month - 1]}", "yan": "start"},
                 {"x": noktalar[-1][0], "y": yuk - 5, "metin": f"{gunler[-1].day} {AYLAR[ay.month - 1]}", "yan": "end"}]
    onceki_y = None if f["kismi"] else y(f["gram_once"])
    v["grafik"] = {"gen": gen, "yuk": yuk, "isaretler": isaretler, "etiketler": etiketler,
                   "cizgi": " ".join(f"{x},{yy}" for x, yy in noktalar),
                   "alan": f"{noktalar[0][0]},{yuk - alt} " + " ".join(f"{x},{yy}" for x, yy in noktalar)
                           + f" {noktalar[-1][0]},{yuk - alt}",
                   "taban": yuk - alt,
                   "onceki_y": onceki_y, "yon": v["gram_deg"]["yon"],
                   # #60: "geçen ay sonu · 79,07", çakışmayan yere (kısmi ayda çizgi ve etiket yok)
                   "onceki_etiket": None if onceki_y is None else onceki_etiketi_guvenli(
                       f"geçen ay sonu · {tr_sayi(f['gram_once'], 2)}", onceki_y, gen, yuk, noktalar, isaretler,
                       etiketler, taban=yuk - alt)}
    return v


def _kaynak_satirlari(v):
    satirlar = [
        # #49 (Rıdvan, 23 Kasım 2026 12:49: "açıklama gerekli şeyler dışında kısalmalı"): aynı bilgi, kısa cümle.
        # Kaynak (MetalCharts bağlantısı, ECB ve "EUR çaprazı" değişiklik notu, kur tarihi) aynen kalır.
        "Gram fiyatı = ons gümüş × dolar/TL ÷ 31,1035; kuyumcu ve banka fiyatından farklı olabilir.",
        "Metal fiyatları: MetalCharts (metalcharts.org)",
        f"Dolar/TL: ECB referans kurlarından EUR çaprazıyla hesaplandı, {KUR_ARACI[0]} ({v['kur_tarihi_tam']} kuru)",
    ]
    kunye = muzik_kunyesi()
    if kunye:
        satirlar.append(f"Müzik: {kunye}")
    return "\n".join(satirlar)


# Instagram Aralık 2025'ten beri gönderi başına en fazla 5 hashtag'e izin veriyor.
# Etiket havuzu paylaşımlara dağıtılır: her paylaşım 5 etiket alır, hepsi kullanılmış olur.
HASHTAG_REELS = "#gümüş #gramgümüş #gümüşfiyatları #külçegümüş #silver"        # hafta içi ~10:00
HASHTAG_POST = "#gümüş #gümüşrehberi #değerlimetaller #emtia #gumus"           # hafta içi ~20:00 özet
# Haftalık özet iki set arasında hafta hafta döner (ISO hafta numarası çiftse 1., tekse 2. set;
# ilk haftalık özet 17 Ekim 2026 = 42. hafta, yatırım ağırlıklı 1. setle başlar — Rıdvan 14 Ekim 2026).
HASHTAG_HAFTA = (
    "#gümüş #gramgümüş #gümüşrehberi #gümüşfiyatları #değerlimetaller",
    "#gümüş #gramgümüş #külçegümüş #gumus #silver",
)


HASHTAG_AY = "#gümüş #gramgümüş #gümüşfiyatları #gümüşrehberi #değerlimetaller"


def hashtag_sec(tur, tarih=None):
    if tur == "hafta":
        hafta_no = (tarih or datetime.now(TR_SAAT).date()).isocalendar()[1]
        return HASHTAG_HAFTA[hafta_no % 2]
    return HASHTAG_POST if tur == "post" else HASHTAG_REELS

# Sabah hikâyesi (#56; Rıdvan, 27 Kasım 2026 14:57: "Adam sabah bakıyor 71 lira. Akşamdan kalan reals 67 lira. Çünkü
# sabah reals çıkmıyor. Sanırım sabah reals çıkması gerekiyor."): hafta içi sabah Reels'i paylaşılınca aynı video
# hikâyeye de gider (akşam özetiyle aynı yol: hikaye_paylas, _hikaye_izinli); hikâyede gün boyu dünkü akşamın fiyatı
# kalmasın. Günlük sınırda 1 sayılır; gün 4'ü aşacaksa ya da günün söz verilmiş paylaşımlarına (14:00 rehber / aylık
# özet / arşiv, 20:00 akşam özeti) yer kalmayacaksa bu hikâye düşer (bot/sinir.py → SABAH_HIKAYE, sabah_rezervi; iki
# ayar aynı olmalı, bot/test_sabah_hikaye.py denetler). Sabah Reels'i yalnız müzikli: yapay zekâ etiketi gerekmez.
# False: kapalı.
SABAH_HIKAYE = True

# Bu türler Reels'in yanında hikâyeye de paylaşılır (aynı video, 9:16).
HIKAYE_TURLERI = {"post", "hafta", "ay"} | ({"reels"} if SABAH_HIKAYE else set())


# 20:00 özetinin açıklamasında güne göre dönen soru (yorum almak için). Yön tahmini, al/sat
# ya da kişisel finans sorusu yok; takipçinin deneyimini ve ne görmek istediğini sorar.
SORULAR_OZET = [
    "Gram gümüşü en çok nereden takip ediyorsunuz: kuyumcu, banka, uygulama?",
    "Rehberde hangi konuyu görmek istersiniz?",
    "Kuyumcudaki fiyatla buradaki fiyat arasındaki farkı fark ettiniz mi?",
    "Gümüşü en çok hangi birimle düşünüyorsunuz: gram, ons, kilogram?",
    "Altın/gümüş paritesini bu sayfadan önce duymuş muydunuz?",
    "Fiyatları hangi saatte görmek size daha uygun: sabah mı, akşam mı?",
    "Sizin şehrinizde gümüş en çok ne için alınır?",
    "Gümüşle ilk tanışmanız nasıl oldu: hediye, takı, merak?",
    "Bu sayfada başka hangi bilgiyi görmek istersiniz?",
    "Gümüş külçeyi hiç elinize alıp gördünüz mü?",
]
PAYLASIM_SATIRI = "Gümüşü takip eden bir tanıdığınıza gönderebilirsiniz."
# Rıdvan 19 Ekim 2026: soru (günlük, haftalık ve hikâye anketi) iptal, açılmaz; açmak için yeni karar
# gerekir. PAYLASIM_GUNLERI de kapalı. Büyük hareket günlerinde paylaşım satırı
# her zaman çıkar: o paylaşımlar takip etmeyenlere de gösterilir.
SORU_ACIK = False
PAYLASIM_GUNLERI = set()


def _cagri_satirlari(v, tur, gun=None):
    """Açıklamaya eklenecek soru ve paylaşım satırları (boş olabilir)."""
    gun = gun or datetime.now(TR_SAAT).date()
    satirlar = []
    if tur == "post" and SORU_ACIK:
        satirlar.append(f"{SORULAR_OZET[gun.toordinal() % len(SORULAR_OZET)]} Yorumlara yazın 👇")
    if v.get("buyuk_hareket") or v.get("ozel") or (tur == "post" and gun.weekday() in PAYLASIM_GUNLERI):
        satirlar.append(PAYLASIM_SATIRI)
    return ("\n" + "".join(s + "\n" for s in satirlar) + "\n") if satirlar else ""


def _ilk_satir(v, zaman):
    g = v["gram_deg"]
    if v.get("ozel"):
        return f"{v['ozel']['manset']}: {v['gram']} ₺ ({g['isaret']} {g['metin']})"
    if v.get("buyuk_hareket"):
        return f"{v['buyuk_hareket']['metin']}: gram gümüş fiyatı {v['gram']} ₺"
    if v.get("gun_baslik"):
        return f"{v['gun_baslik']['metin']}: gram gümüş fiyatı {zaman} {v['gram']} ₺ ({g['isaret']} {g['metin']})"
    return f"Gram gümüş fiyatı {zaman}: {v['gram']} ₺ ({g['isaret']} {g['metin']})"


def _ozel_satiri(v):
    """Özel günde açıklamaya eklenen ayrıntı satırı (boş olabilir)."""
    o = v.get("ozel")
    if not o:
        return ""
    parcalar = [f"Önceki iş günü: {tr_sayi(v['gram_once_sayi'], 2)} ₺"] + ([o["alt"]] if o.get("alt") else [])
    return " · ".join(parcalar) + "\n\n"


GUN_ICI_NOTU = "Gün içi aralık, gün boyunca yaklaşık 2 saatte bir alınan fiyatlara göredir."


def _gun_ici_aralik_mi(satir):
    """Gün içi satırı bir aralık mı (en düşük / en yüksek ya da değişmedi)? Tek noktalı satırda (yalnız akşam fiyatı,
    Rıdvan 4 Kasım 2026) "2 saatte bir alınan fiyatlara göre" notu yazılmaz."""
    return bool(satir) and ("en yüksek" in satir or "değişmedi" in satir)


def _ozet_ek(v):
    """Akşam özeti: başlık satırının altına gün içi aralık ve son 1 hafta / 1 ay (veri varsa)."""
    satirlar = ([v["gun_ici_satiri"]] if v.get("gun_ici_satiri") else []) + list(v.get("donem_satirlari") or [])
    return "".join(s + "\n" for s in satirlar)


def _insan_notu(v):
    """Neden kartı varsa açıklamadaki not: cümle haberlerden yapay zekâyla özetlenmiştir (model adı yazılmaz)."""
    k = v.get("gunun_notu") or {}
    if k.get("tur") != "neden":
        return ""
    import insan
    return insan.NEDEN_ACIKLAMA_NOTU


def site_satiri():
    """Sabah Reels'i, akşam özeti, haftalık ve aylık özetin açıklamasındaki site satırı. Fiyat satırının (Goril satırı
    varsa onun) hemen altında durur: "devamı"na basan kaydırmadan görür (Rıdvan, 4 Kasım 2026: "Aşağı doğru
    kaydırmadan okuması lazım", "goril den sonra gelmeli", "Onaylıyorum. Haftalık ve aylık özetlerde de uygula").
    19 Ekim 2026'dan 4 Kasım 2026'ya kadar yalnız haftalık/aylıkta, uyarının üstünde "Son 30 günün grafiği ve hesap
    makinesi" diye yazıyordu. Pazar analizine eklenmez."""
    import bilgi
    return f"📊 Grafik ve geçmiş fiyatlar: {bilgi.SITE} ({bilgi.LINK_BIO})"


# Kitap çıkış günü duyurusu (Rıdvan, 9 Aralık 2026 13:37 "3A"; sitedeki kart "Çıktığı gün Instagram'da duyuracağız."
# diyordu): yalnız baskı günü, yalnız akşam özeti açıklamasında tek satır; yeni paylaşım yok. 19 Ekim 2026'daki
# "paylaşım açıklamalarına kitap satırı eklenmez" kararının tek istisnası. Baskı o gün gerçekten yayındaysa çıkar
# (rehber_pdf.yayindaki_baski); her hata satırsız açıklamaya düşer.
KITAP_DUYURU = {
    date(2027, 1, 1): "📘 Gümüş uzmanlık kitabının 2027 baskısı çıktı: 13 bölüm, 76 sayfa, ücretsiz PDF · "
                      "gunlukgumus.com (link bio'da)",
}


def kitap_duyuru_satiri(bugun=None):
    try:
        bugun = bugun or datetime.now(TR_SAAT).date()
        metin = KITAP_DUYURU.get(bugun)
        if not metin:
            return ""
        import rehber_pdf
        b = rehber_pdf.yayindaki_baski(bugun)
        return metin if b and b["tarih"] == bugun else ""
    except Exception as e:   # duyuru paylaşımı hiçbir zaman durdurmaz
        print(f"::warning::Kitap duyurusu satırı eklenemedi: {e}")
        return ""


def aciklama_yaz(v, tur):
    # İlk satır aranan kelimeyle ("gram gümüş fiyatı") ve rakamla başlar: Instagram araması ve
    # Google ilk satıra en çok ağırlığı verir, akışta da "devamı"ndan önce yalnızca o görünür.
    if tur == "hafta":
        g, p, d = v["gram_deg"], v["parite_deg"], v["dolar_deg"]
        return (
            f"{_ilk_satir(v, 'bu hafta')}\n"
            f"{v.get('goril_satiri', '')}"
            f"{site_satiri()}\n"
            f"Haftalık gümüş özeti · {v['aralik']}\n"
            f"{v['kaynak_satiri'] + chr(10) if v.get('kaynak_satiri') else ''}\n"
            f"Haftanın en yükseği: {v['en_yuksek']} ₺ · en düşüğü: {v['en_dusuk']} ₺\n"
            f"Altın/Gümüş paritesi: {v['parite']} ({p['isaret']} {p['metin']})\n"
            f"Dolar/TL: {v['dolar']} ₺ ({d['isaret']} {d['metin']})\n\n"
            "Günlük değerler iş günlerinin ~20:00 değerleridir; "
            + (f"değişimler {v['baz_metin']}dır (kayıtlar o gün başladı).\n"
               if v["kismi"] else "değişimler önceki haftanın son değerine göredir.\n")
            # Haftalık soru kalktı (Rıdvan, 19 Ekim 2026: 'evet zaten anket iptal ettik').
            + (f"{v['pazar_hatirlatma']['kalin']} · {v['pazar_hatirlatma']['metin']}\n" if v.get("pazar_hatirlatma") else "")
            # #48 (Rıdvan, 19 Kasım 2026 20:30: "Cumartesi görsel zaten aşırı dolu. Orada ekstra yazıya yer yok."):
            # yalnız açıklamada; görsel ve Reels değişmez.
            + f"{PAZAR_SITE_SATIRI}\n"
            + f"{PAYLASIM_SATIRI + chr(10) if v.get('buyuk_hareket') else ''}\n"
            "Bilgi amaçlıdır, yatırım tavsiyesi değildir.\n\n"
            f"{_kaynak_satirlari(v)}\n\n"
            f"{hashtag_sec(tur)}"
        )
    if tur == "ay":
        g, p, d = v["gram_deg"], v["parite_deg"], v["dolar_deg"]
        ay = v["ay_adi"].split()[0]
        if v["buyuk_hareket"]:
            ilk = f"{v['buyuk_hareket']['metin']}: gram gümüş {ay.lower()} sonunda {v['gram']} ₺"
        else:
            ilk = f"Gram gümüş fiyatı {ay.lower()} sonunda: {v['gram']} ₺ ({g['isaret']} {g['metin']})"
        not_ = ("Günlük değerler iş günlerinin ~20:00 değerleridir; "
                + (f"kayıtlar {v['aralik'].split('–')[0]} {ay} tarihinde başladığı için değişimler o güne göredir."
                   if v["kismi"] else "değişimler önceki ayın son değerine göredir."))
        return (
            f"{ilk}\n"
            f"{v.get('goril_satiri', '')}"
            f"{site_satiri()}\n"
            f"Aylık gümüş özeti · {v['ay_adi']}{' (' + v['aralik'] + ')' if v['kismi'] else ''}\n"
            f"{v['kaynak_satiri'] + chr(10) if v.get('kaynak_satiri') else ''}"
            f"{v['yil_satiri'] + chr(10) if v.get('yil_satiri') else ''}\n"
            f"Ayın en yükseği: {v['en_yuksek']} ₺ ({v['en_yuksek_gun']}) · en düşüğü: {v['en_dusuk']} ₺ ({v['en_dusuk_gun']})\n"
            f"Altın/Gümüş paritesi: {v['parite']} ({p['isaret']} {p['metin']})\n"
            f"Dolar/TL: {v['dolar']} ₺ ({d['isaret']} {d['metin']})\n\n"
            f"{not_}{' ' + v['yil_notu'] if v.get('yil_notu') else ''}\n"
            f"{PAYLASIM_SATIRI + chr(10) if v.get('buyuk_hareket') else ''}\n"
            "Bilgi amaçlıdır, yatırım tavsiyesi değildir.\n\n"
            f"{_kaynak_satirlari(v)}\n\n"
            f"{HASHTAG_AY}"
        )
    baslik = "Günün gümüş özeti" if tur == "post" else "Güncel gümüş fiyatları"
    g, p, d = v["gram_deg"], v["parite_deg"], v["dolar_deg"]
    return (
        f"{_ilk_satir(v, 'bugün')}\n"
        f"{v.get('goril_satiri', '') if tur in ('post', 'reels') else ''}"
        f"{site_satiri() + chr(10) if tur in ('post', 'reels') else ''}"
        f"{(lambda k: k + chr(10) if k else '')(kitap_duyuru_satiri()) if tur == 'post' else ''}"
        f"{baslik} · {v['tarih']} · {v['saat']}\n"
        f"{_ozet_ek(v) if tur == 'post' else ''}"
        f"{v['gunun_notu']['aciklama'] + chr(10) if tur == 'post' and (v.get('gunun_notu') or {}).get('aciklama') else ''}\n"
        f"Altın/Gümüş paritesi: {v['parite']} ({p['isaret']} {p['metin']})\n"
        f"Dolar/TL: {v['dolar']} ₺ ({d['isaret']} {d['metin']})\n\n"
        f"{_ozel_satiri(v)}"
        f"Değişimler önceki iş gününe göredir."
        f"{' ' + GUN_ICI_NOTU if tur == 'post' and _gun_ici_aralik_mi(v.get('gun_ici_satiri')) else ''}"
        f"{' ' + v['baslik_notu'] if v.get('baslik_notu') else ''}"
        f"{' ' + _insan_notu(v) if tur == 'post' and _insan_notu(v) else ''}\n"
        f"{_cagri_satirlari(v, tur)}"
        "Bilgi amaçlıdır, yatırım tavsiyesi değildir.\n\n"
        f"{_kaynak_satirlari(v)}\n\n"
        f"{hashtag_sec(tur)}"
    )


# ---------------------------------------------------------------- görsel ve video

def gorsel_uret(tur, veri, png_yolu):
    from jinja2 import Environment, FileSystemLoader
    from playwright.sync_api import sync_playwright

    env = Environment(loader=FileSystemLoader(str(SABLONLAR)), autoescape=True)
    html = env.get_template(f"{tur}.html").render(**veri)
    gecici = SABLONLAR / f"_cikti_{tur}.html"   # fontlar göreli yolla yüklensin diye burada
    gecici.write_text(html, encoding="utf-8")
    boyut = {"reels": (1080, 1920), "kapak": (1080, 1920), "post": (1080, 1920), "hafta": (1080, 1920), "yasal": (1080, 1350),
             "bilgi": (1080, 1350), "yorum": (1080, 1350), "ay": (1080, 1920), "kisa": (1080, 1920), "ozel": (1080, 1920),
             "kart-gram": (1080, 1920), "kart-parite": (1080, 1920), "sayfa-og": (1200, 630),
             "yorum-reels": (1080, 1920), "site-reels": (1080, 1920),
             "kitap": (1080, 1920), "kitap-gonderi": (1080, 1350),   # kitap tanıtımı (bot/kitap_tanitim.py)
             "kiyas": (1080, 1920),                                 # yıl sonu kıyası (bot/kiyas.py)
             "fikir-gonderi": (1080, 1350)}[tur]   # öneri çağrısı (#73)
    # Instagram görsel gönderilerde yalnızca JPEG kabul ediyor; uzantı .jpg ise JPEG kaydedilir.
    jpeg = {"quality": 92} if Path(png_yolu).suffix.lower() in (".jpg", ".jpeg") else {}
    try:
        with sync_playwright() as p:
            kwargs = {}
            if os.environ.get("CHROME_YOLU"):
                kwargs["executable_path"] = os.environ["CHROME_YOLU"]
            tarayici = p.chromium.launch(**kwargs)
            sayfa = tarayici.new_page(viewport={"width": boyut[0], "height": boyut[1]})
            sayfa.goto(gecici.as_uri())
            sayfa.evaluate("document.fonts.ready")
            sayfa.wait_for_timeout(300)
            sayfa.screenshot(path=str(png_yolu), clip={"x": 0, "y": 0, "width": boyut[0], "height": boyut[1]}, **jpeg)
            kucukme_bildir(tur, sayfa)
            tarayici.close()
    finally:
        gecici.unlink(missing_ok=True)


def kucukme_bildir(tur, sayfa):
    """Kartlı akşam özeti sığmayıp bütünüyle küçüldüyse (templates/post.html → data-olcek < 1,03) günlüğe uyarı yazar.
    Rıdvan, 12 Kasım 2026 21:53: "tüm paylaşımları kontrol et. eğer küçülme varsa bildir." Paylaşım durmaz.
    Sınama: python bot/test_kucukme.py"""
    try:
        o = sayfa.evaluate("() => { const c = document.querySelector('.cerceve'); return c && c.dataset.olcek || null; }")
        if o and float(o) < 1.029:
            print(f"::warning::GÖRSEL KÜÇÜLDÜ: {tur} çerçevesi {float(o):.3f} ölçekte (normal 1,03); "
                  "kartlı akşam özeti sığmadı, paylaşım küçük gidiyor.")
    except Exception:
        pass


KAPAK_ETIKET = {"reels": "GÜNCEL FİYAT", "post": "GÜNÜN ÖZETİ", "hafta": "HAFTALIK ÖZET", "ay": "AYLIK ÖZET"}   # kart: bot/kart.py


def kapak_verisi(tur, veri):
    """Reels kapağının (templates/kapak.html) büyük satırları: tür, gün, alt satır."""
    simdi = datetime.now(TR_SAAT)
    if tur == "ay":
        gun, yil = veri["ay_adi"].split()
        alt = f"{yil} · {veri['baz_metin'] if veri['kismi'] else 'önceki aya göre'}"
    elif tur == "hafta":
        gun = veri["aralik"].rsplit(" ", 1)[0]          # "05–09 Ekim" (yıl alt satırda)
        alt = f"{veri['aralik'].rsplit(' ', 1)[1]} · " + (veri["baz_metin"] if veri["kismi"] else "önceki haftaya göre")
    else:
        gun = f"{simdi.day} {AYLAR[simdi.month - 1]}"
        alt = f"{GUNLER[simdi.weekday()]} · {veri['saat']}"
    if veri.get("kart"):
        import kart
        return {"kapak_etiket": veri["kart_etiket"], "kapak_gun": gun, "kapak_alt": alt,
                "gun_baslik": None, **kart.kapak_verisi(veri)}
    return {"kapak_etiket": KAPAK_ETIKET.get(tur, ""), "kapak_gun": gun, "kapak_alt": alt}


def kapak_uret(tur, veri, jpg_yolu):
    """Profil ızgarasında okunan Reels kapağı (JPEG). Başarısız olursa None; kapak son kareden alınır."""
    try:
        gorsel_uret("kapak", {**veri, **kapak_verisi(tur, veri)}, jpg_yolu)
        return jpg_yolu.name
    except Exception as e:
        print(f"::warning::Kapak üretilemedi, videonun son karesi kullanılacak: {e}")
        return None


ZEMIN_RENGI = "0x121418"   # templates/ortak.css içindeki --zemin ile aynı


VIDEO_FPS = 30

# Fiyat videolarının süresi (sn): sabah Reels'i 7, sabahki özel gün görseli 10, akşam özeti, haftalık ve aylık özet
# 13 (Rıdvan, 18 Ekim 2026: "Haftalık ve aylık özet ekranda 3 saniye daha uzun kalmalı"; önce 10. Akşam özeti:
# Rıdvan, 23 Ekim 2026 "günlük özet bilgi çok zaman az" → 12, aynı gece "Yeni zaman 13 sn olacak"; önce 10).
# Hareketler ilk ~2,5 sn'de biter (templates/hareket.js), goril hareketleri de durağan bir sona oturur: ek süre son
# hâlin ekranda kalmasıdır. Akşam, haftalık ve aylık özet özel gün görseline dönse de kendi süresinde kalır.
# Takip çağrısı (#79; Rıdvan, 28 Aralık 2026: "Reklam vermeden de takipçiyi arttıracak bir şeyler düşünmen lazım.";
# önizlemelere "Hepsi uygun"): fiyat videolarında "Takip edin" (makrolar.html → takip_seridi, takip_dugmesi). Özel gün
# görselinde (ozel.html) yok. Haftalık ve aylık özette kısa düğme (Rıdvan, 30 Aralık 2026: "Uygun").
# Kapatma: TAKIP_CAGRISI = False; yalnız bu iki özette kapatma: "hafta" ve "ay" TAKIP_TURLERI'nden çıkar.
TAKIP_CAGRISI = True
TAKIP_TURLERI = ("reels", "post", "hafta", "ay")
VIDEO_SURESI = {"reels": 7, "post": 13, "ozel": 10, "hafta": 13, "ay": 13}


def video_suresi(tur, sablon=None):
    if tur in ("post", "hafta", "ay"):
        return VIDEO_SURESI[tur]
    return VIDEO_SURESI["ozel"] if sablon == "ozel" else VIDEO_SURESI.get(tur, 10)


def _ses_girdisi(sure, muzik=None, baslangic=0.0):
    """Müzik girdisi. muzik/baslangic: başka bir parça ve parçanın kaçıncı saniyesinden başlanacağı (tanıtım Reels'i)."""
    muzik = Path(muzik) if muzik else muzik_yolu()   # #65: bu çalıştırmanın parçası (müzik havuzu)
    if muzik.exists():
        bas = ["-ss", f"{baslangic:.2f}"] if baslangic else []
        return ([*bas, "-stream_loop", "-1", "-i", str(muzik)],
                ["-af", f"loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=in:d=0.5,afade=t=out:st={sure - 1.5}:d=1.5,aresample=44100"])
    print("Uyarı: assets/muzik.mp3 yok, video müziksiz üretiliyor", file=sys.stderr)
    return ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"], []


def _ses_kazanci(wav):
    """Seslendirme izinin -16 LUFS'a çıkması için gereken kazanç (dB); ölçülemezse 0."""
    import re
    try:
        r = subprocess.run([ffmpeg_yolu(), "-hide_banner", "-nostats", "-i", str(wav), "-af",
                            "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True, timeout=120)
        olcum = json.loads(re.findall(r"\{[^{}]*\}", r.stderr)[-1])
        return max(-12.0, min(18.0, -16.0 - float(olcum["input_i"])))
    except Exception as e:
        print(f"Uyarı: seslendirme yüksekliği ölçülemedi ({type(e).__name__}); kazanç 0 dB", file=sys.stderr)
        return 0.0


def _seslendirme_girdisi(sure, wav):
    """Seslendirmeli video için ses girdileri ve filter_complex parçası ([a] çıkışı).

    Ses -16 LUFS'a getirilir; müzik (varsa) altında kısık çalar ve konuşma sırasında ayrıca kısılır
    (sidechain), konuşma araları müzikle dolar. Video girdisi 0. sıradadır."""
    kazanc = _ses_kazanci(wav)
    ses_zinciri = f"aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,volume={kazanc:.2f}dB"
    muzik = muzik_yolu()   # #65: bu çalıştırmanın parçası (müzik havuzu)
    son = f"alimiter=limit=0.89,afade=t=out:st={sure - 1.5}:d=1.5[a]"
    if not muzik.exists():
        print("Uyarı: assets/muzik.mp3 yok, video yalnızca seslendirmeyle üretiliyor", file=sys.stderr)
        return ["-i", str(wav)], f"[1:a]{ses_zinciri},apad,{son}"
    girdi = ["-stream_loop", "-1", "-i", str(muzik), "-i", str(wav)]
    filtre = ("[1:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,"
              f"volume={SESLI_MUZIK_SEVIYE},afade=t=in:d=0.5[m];"
              f"[2:a]{ses_zinciri},apad,asplit=2[v1][vs];"
              "[m][vs]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=450[md];"
              f"[md][v1]amix=inputs=2:duration=first:normalize=0,{son}")
    return girdi, filtre


SESLI_MUZIK_SEVIYE = 0.45   # seslendirmede müziğin payı (1 = sessiz Reels'teki yükseklik; ~-7 dB)


def _boruya_yaz(fd, veri, son_an, ne):
    """Kareyi ffmpeg'in (bloklamayan) stdin borusuna yazar; boru dolu kalırsa son_an'a kadar bekler, sonra SureAsimi.
    Bloklayan yazma, ffmpeg okumayı kesince (4 Kasım 2026 türü takılma) Python'u sonsuza dek bekletirdi."""
    import select
    gorunum = memoryview(veri)
    while gorunum:
        kalan = son_an - time.monotonic()
        if kalan <= 0:
            raise butce.SureAsimi(f"{ne}: ffmpeg kareleri okumuyor, süre bütçesi bitti")
        _, hazir, _ = select.select([], [fd], [], min(kalan, 5.0))
        if not hazir:
            continue
        try:
            n = os.write(fd, gorunum[:1 << 16])
        except BlockingIOError:
            continue
        gorunum = gorunum[n:]


def hareketli_video_uret(tur, veri, mp4_yolu, sure=7, seslendirme=None, muzik=None, muzik_baslangic=0.0):
    """Şablonda window.kare(t) varsa her kareyi tarayıcıda çizip sesli video üretir.

    Şablon hareket tanımlamıyorsa False döner; o zaman durağan video_uret() kullanılır.
    Kareler JPEG olarak doğrudan ffmpeg'e akıtılır (diske yazılmaz).
    """
    from jinja2 import Environment, FileSystemLoader
    from playwright.sync_api import sync_playwright

    # Süre bütçesi (bot/butce.py): kare çizimi ve ffmpeg bu ana kadar bitmeli; bütçe bittiyse hiç başlanmaz, bitmezse
    # ffmpeg öldürülür; SureAsimi yükselir ve çağıran yer yedek yola geçer (durağan video, müzikli pazar Reels'i).
    son_an = time.monotonic() + butce.kalan_veya_hata(f"hareketli video ({tur})")
    env = Environment(loader=FileSystemLoader(str(SABLONLAR)), autoescape=True)
    html = env.get_template(f"{tur}.html").render(**veri)
    if "window.kare" not in html:
        return False
    gecici = SABLONLAR / f"_hareket_{tur}.html"
    gecici.write_text(html, encoding="utf-8")
    goruntu = (f"scale=1080:-2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color={ZEMIN_RENGI},format=yuv420p")
    if seslendirme:
        ses, ses_filtre = _seslendirme_girdisi(sure, seslendirme)
        akis = ["-filter_complex", f"[0:v]{goruntu}[v];{ses_filtre}", "-map", "[v]", "-map", "[a]"]
    else:
        ses, ses_filtre = _ses_girdisi(sure, muzik, muzik_baslangic)
        akis = ["-vf", goruntu, *ses_filtre]
    komut = [ffmpeg_yolu(), "-y", "-loglevel", "error",
             "-f", "image2pipe", "-framerate", str(VIDEO_FPS), "-c:v", "mjpeg", "-i", "-", *ses,
             "-t", str(sure), *akis,
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", str(VIDEO_FPS),
             "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(mp4_yolu)]
    boyut = {"reels": (1080, 1920), "kisa": (1080, 1920), "ozel": (1080, 1920), "hafta": (1080, 1920), "ay": (1080, 1920), "post": (1080, 1920),
             "kart-gram": (1080, 1920), "kart-parite": (1080, 1920), "yorum-reels": (1080, 1920),
             "site-reels": (1080, 1920), "kitap": (1080, 1920), "kiyas": (1080, 1920)}.get(tur, (1080, 1350))
    try:
        with sync_playwright() as p:
            kwargs = {"executable_path": os.environ["CHROME_YOLU"]} if os.environ.get("CHROME_YOLU") else {}
            tarayici = p.chromium.launch(**kwargs)
            sayfa = tarayici.new_page(viewport={"width": boyut[0], "height": boyut[1]})
            sayfa.goto(gecici.as_uri())
            sayfa.evaluate("document.fonts.ready")
            sayfa.wait_for_timeout(300)
            if not sayfa.evaluate("typeof window.kare === 'function'"):
                tarayici.close()
                return False   # betik veri eksikliği yüzünden hareketi kapattı
            ff = subprocess.Popen(komut, stdin=subprocess.PIPE)
            try:
                boru = ff.stdin.fileno()
                os.set_blocking(boru, False)   # takılan ffmpeg okumayı kesince yazma sonsuza dek beklemesin (_boruya_yaz)
                for i in range(int(sure * VIDEO_FPS)):
                    if time.monotonic() > son_an:
                        raise butce.SureAsimi(f"hareketli video ({tur}) süre bütçesinde bitmedi (kare {i})")
                    sayfa.evaluate(f"window.kare({i / VIDEO_FPS:.4f})")
                    _boruya_yaz(boru, sayfa.screenshot(type="jpeg", quality=95,
                                                       clip={"x": 0, "y": 0, "width": boyut[0], "height": boyut[1]}),
                                son_an, f"hareketli video ({tur})")
                ff.stdin.close()
                try:
                    kod = ff.wait(timeout=max(butce.EN_AZ_SN, son_an - time.monotonic()))
                except subprocess.TimeoutExpired:
                    raise butce.SureAsimi(f"hareketli video ({tur}): ffmpeg süre bütçesinde bitmedi") from None
                if kod != 0:
                    raise RuntimeError("ffmpeg hareketli videoyu üretemedi")
            except BaseException:
                butce.surec_bitir(ff)   # hata ya da süre aşımında ffmpeg yetim kalmasın
                raise
            tarayici.close()
    finally:
        gecici.unlink(missing_ok=True)
    return True


def video_uret(png_yolu, mp4_yolu, sure=7):
    """Görselden sesli dikey video üretir. 9:16 olmayan görseller zemin rengiyle 1080x1920'ye tamamlanır.

    Müzik dosyası depoda şifreli durur (assets/muzik.mp3.enc); iş akışı MUZIK_ANAHTAR ile
    assets/muzik.mp3 olarak açar. Dosya yoksa video sessiz üretilir.
    """
    muzik = muzik_yolu()   # #65: bu çalıştırmanın parçası (müzik havuzu)
    if muzik.exists():
        ses = ["-stream_loop", "-1", "-i", str(muzik)]
        ses_filtre = ["-af", f"loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=in:d=0.5,afade=t=out:st={sure - 1.5}:d=1.5,aresample=44100"]
    else:
        print("Uyarı: assets/muzik.mp3 yok, video müziksiz üretiliyor", file=sys.stderr)
        ses = ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
        ses_filtre = []
    goruntu = (f"scale=1080:-2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color={ZEMIN_RENGI},"
               "format=yuv420p")   # kararmadan açılış yok: fiyat ilk karede görünsün
    komut = [ffmpeg_yolu(), "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-i", str(png_yolu), *ses,
             "-t", str(sure), "-vf", goruntu, *ses_filtre,
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", "30",
             "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(mp4_yolu)]
    # Son yedek yol: bütçeden bağımsız sabit pay (asıl yol bütçeyi yemiş olsa da durağan video üretilsin).
    butce.ffmpeg_calistir(komut, "durağan video", sinir_sn=butce.DURAGAN_FFMPEG_SN)


# ---------------------------------------------------------------- goril maskotu (kurallar: bot/goril.py)

GORIL_YOK = {"goril": None, "maskot": None, "maskot_js": None, "goril_satiri": "", "goril_poz": None}
# Gorilin üstüne binmemesi gereken öğeler. Metin öğelerinde kutunun değil yazının kendisi ölçülür.
# Kart (bot/insan.py): gorilin kartın kenarına hafifçe değmesi sorun değil (Rıdvan, 12 Kasım 2026 18:39: "gorili ufaltma .
# biraz karta değmesi problem değil."; 18:57 bildirim için "kapat"). Bu yüzden kartın kutusu değil yalnız yazısı korunur:
# goril kartın yazısını kapatırsa yine uyarı çıkar.
GORIL_KORUNAN_METIN = ["#fiyat", ".kahraman-birim", ".kahraman-baslik", ".kahraman > .soluk", ".alt", ".etiket",
                       ".tarih", ".ozel-manset", "h1", ".satir", ".gun-ici-oge", "#not-karti > span",
                       "#ay-baz"]
GORIL_KORUNAN_KUTU = ["#fiyat-deg", "#manset", "#gun-baslik", ".ag", ".grafik-deger"]
GORIL_DENETIM_ANLARI = tuple(i / 10 for i in range(131))   # en uzun videonun (13 sn) her 0,1 sn'si
GORIL_OGE_ADI = {"#fiyat": "fiyat", ".kahraman-birim": "₺ işareti", ".kahraman-baslik": "GRAM GÜMÜŞ başlığı",
                 ".kahraman > .soluk": "fiyatın altındaki satır", ".alt": "en alttaki satır", ".etiket": "üst etiket",
                 ".tarih": "tarih", ".ozel-manset": "özel gün manşeti", "h1": "Gümüş başlığı",
                 ".satir": "parite / dolar satırı", "#fiyat-deg": "yüzde rozeti", "#manset": "manşet",
                 "#gun-baslik": "günün başlığı", ".ag": "Ag rozeti", ".grafik-deger": "grafik değeri",
                 ".gun-ici-oge": "gün içi en düşük / en yüksek", "#not-karti": "hesap / neden kartı",
                 "#not-karti > span": "kartın yazısı", "#ay-baz": "aylık baz yazısı"}


def goril_alanlari(veri, tur, ornek=False):
    """Şablon alanları. Goril modülünde ya da kuralda herhangi bir hata "goril yok" sayılır: diğer paylaşımlar ve
    gorilsiz fiyat paylaşımı hiç etkilenmez."""
    try:
        import goril
        return goril.sablon_verisi(veri, tur, datetime.now(TR_SAAT).date(), ornek)
    except Exception as e:
        print(f"::warning::Goril hâli belirlenemedi, gorilsiz devam ediliyor: {type(e).__name__}: {e}")
        return dict(GORIL_YOK)


INSAN_YOK = {"gunun_notu": None, "goril_balon": None, "balon_baslik_yerine": False, "balon_kart_yerine": False,
             "tesekkur": None, "ozel_balon": False}


def bugunku_ons(f):
    """Bugünkü ons gümüş ($): gram ve kurdan geri hesap (gram = ons × dolar ÷ ONS_GRAM). Geçmiş kartının alt satırı."""
    f = f or {}
    return f["gram"] * ONS_GRAM / f["dolar"] if f.get("gram") and f.get("dolar") else None


def insan_alanlari(veri, fiyat, tur, ornek=False):
    """İnsan dokunuşu alanları (bot/insan.py): gunun_notu (hesap, geçmiş ya da neden kartı) ve goril_balon. Modülde ya da kuralda
    herhangi bir hata "ekleme yok" sayılır; fiyat paylaşımı hiç etkilenmez."""
    try:
        import insan
        return insan.sablon_verisi(veri, (fiyat or {}).get("gecmis_gram"), tur, datetime.now(TR_SAAT).date(),
                                   ornek=ornek, kalan_sn=butce.kalan(), ons=bugunku_ons(fiyat))
    except Exception as e:
        print(f"::warning::İnsan dokunuşu belirlenemedi, eklemesiz devam ediliyor: {type(e).__name__}: {e}")
        return dict(INSAN_YOK)


def ozel_balon_pozu(veri):
    """#74: özel balon gününde (takipçi teşekkürü, 31 Aralık, 4 Ocak) istif hâlindeki goril el sallar; dönüşümlü sakin
    gün pozu kullanılmaz. Gezinen ve öbür hâller değişmez. Her hatada çizim olduğu gibi kalır."""
    try:
        if veri.get("ozel_balon") and veri.get("goril_balon") and veri.get("goril") == "istif" and veri.get("maskot"):
            import goril
            return goril.el_alanlari()
    except Exception as e:
        print(f"::warning::El sallayan goril seçilemedi ({type(e).__name__}); çizim olduğu gibi kalıyor.")
    return {}


def kozmetik_alanlari(veri, tur):
    """Kozmetik dokunuşlar (bot/kozmetik.py: haftanın tonu, yön zemini). Her hata "kozmetik yok" sayılır."""
    try:
        import kozmetik
        return kozmetik.sablon_verisi(veri, tur, datetime.now(TR_SAAT).date())
    except Exception as e:
        print(f"::warning::Kozmetik dokunuş belirlenemedi, bugünkü görünümle devam ediliyor: {type(e).__name__}: {e}")
        return {}


def balon_kart_uzlastir(veri):
    """#74 özel an (31 Aralık akşamı): balon kartın yerine çıktıysa (balon_kart_yerine) kart açıklamadan ve kayıttan da
    düşer; balon düştüyse ya da goril yoksa kart olduğu gibi kalır (templates/post.html aynı kuralla çizer)."""
    if veri.get("balon_kart_yerine") and veri.get("maskot") and veri.get("goril_balon"):
        veri["gunun_notu"] = None
    if not (veri.get("maskot") and veri.get("goril_balon")):
        veri["tesekkur"] = None


# Goril balonunun üstüne binmemesi gereken öğeler (bot/insan.py). Binerse balon düşer, paylaşım balonsuz gider.
BALON_KORUNAN_METIN = ["#fiyat", ".kahraman-birim", ".kahraman-baslik", ".kahraman > .soluk", ".etiket", ".tarih",
                       "h1", ".satir", ".gun-ici-oge"]
BALON_KORUNAN_KUTU = ["#fiyat-deg", "#manset", "#gun-baslik", ".ag", "#not-karti"]


def balon_yerlesimi_denetle(sablon, veri):
    """Goril balonu (#goril-balon) bir yazıya ya da kutuya biniyor mu: binenlerin adları (boş liste: binmiyor).
    Balon ölçülemezse RuntimeError; çağıran yer balonu düşürür."""
    from jinja2 import Environment, FileSystemLoader
    from playwright.sync_api import sync_playwright

    html = Environment(loader=FileSystemLoader(str(SABLONLAR)), autoescape=True).get_template(f"{sablon}.html").render(**veri)
    gecici = SABLONLAR / f"_balon_denetim_{sablon}.html"
    gecici.write_text(html, encoding="utf-8")
    olc = """([metinler, kutular]) => {
      const kes = (a, b) => a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top;
      const balon = document.getElementById('goril-balon');
      if (!balon) return {hata: 'balon yok'};
      const g = balon.getBoundingClientRect();
      if (g.width === 0) return {hata: 'balon görünmüyor'};
      const carpan = [];
      metinler.forEach(s => document.querySelectorAll(s).forEach(e => {
        const r = document.createRange(); r.selectNodeContents(e); const b = r.getBoundingClientRect();
        if (b.width > 0 && b.height > 0 && kes(g, b)) carpan.push(s); }));
      kutular.forEach(s => document.querySelectorAll(s).forEach(e => {
        const b = e.getBoundingClientRect(); if (b.width > 0 && b.height > 0 && kes(g, b)) carpan.push(s); }));
      const sag = window.innerWidth - 170;   // Reels düğmeleri (sağdaki 170 px)
      if (g.right > sag) carpan.push('Reels düğmeleri');
      return {carpan};
    }"""
    try:
        with sync_playwright() as p:
            kwargs = {"executable_path": os.environ["CHROME_YOLU"]} if os.environ.get("CHROME_YOLU") else {}
            tarayici = p.chromium.launch(**kwargs)
            sayfa = tarayici.new_page(viewport={"width": 1080, "height": 1920})
            sayfa.goto(gecici.as_uri())
            sayfa.evaluate("document.fonts.ready")
            sayfa.wait_for_timeout(200)
            s = sayfa.evaluate(olc, [BALON_KORUNAN_METIN, BALON_KORUNAN_KUTU])
            tarayici.close()
    finally:
        gecici.unlink(missing_ok=True)
    if s.get("hata"):
        raise RuntimeError(f"balon denetimi: {s['hata']}")
    return sorted({GORIL_OGE_ADI.get(o, o) for o in s["carpan"]})


def goril_yerlesimi_denetle(sablon, veri, sure=None):
    """Gorilin bedeni (class="goril-beden") durağan pozda ve videonun her 0,1 sn'sinde fiyat, ₺, rozet, manşet, alt
    satırlar, Ag rozeti, uyarı satırı gibi öğelerle kesişiyor mu bakar. Kesişme varsa okunur bir özet döndürür
    ("fiyat, ₺ işareti (durağan pozda; 2,3–4,1 sn)"), yoksa None. Kesişme paylaşımı durdurmaz: goril kalır, uyarı
    çıkar ve Rıdvan'a bildirilir (Rıdvan, 16 Ekim 2026 22:43: "durmasına gerek yok ... sadece bunu bildirmen
    yeterli"). Goril hiç ölçülemezse ya da fiyat görünmüyorsa (çizim bozuk) RuntimeError verir; o zaman paylaşım
    gorilsiz üretilir. Saydam (giriş öncesi) parçalar sayılmaz."""
    from jinja2 import Environment, FileSystemLoader
    from playwright.sync_api import sync_playwright

    html = Environment(loader=FileSystemLoader(str(SABLONLAR)), autoescape=True).get_template(f"{sablon}.html").render(**veri)
    gecici = SABLONLAR / f"_goril_denetim_{sablon}.html"
    gecici.write_text(html, encoding="utf-8")
    olc = """([metinler, kutular]) => {
      const kes = (a, b) => a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top;
      const korunan = [];
      metinler.forEach(s => document.querySelectorAll(s).forEach(e => {
        if (e.closest('.maskot')) return;
        const r = document.createRange(); r.selectNodeContents(e); const b = r.getBoundingClientRect();
        if (b.width > 0 && b.height > 0) korunan.push([s, b]); }));
      kutular.forEach(s => document.querySelectorAll(s).forEach(e => {
        if (e.closest('.maskot')) return;
        const b = e.getBoundingClientRect(); if (b.width > 0 && b.height > 0) korunan.push([s, b]); }));
      const fiyat = document.getElementById('fiyat');
      if (!fiyat || fiyat.getBoundingClientRect().width === 0) return {hata: 'fiyat görünmüyor'};
      const sv = document.querySelector('.maskot svg');
      if (!sv) return {hata: 'maskot yok'};
      const kb = sv.getBoundingClientRect(), vb = sv.viewBox.baseVal;
      const olcek = Math.min(kb.width / vb.width, kb.height / vb.height);
      let g = null;
      sv.querySelectorAll('.goril-beden').forEach(grup => grup.querySelectorAll('path,ellipse,circle,rect,use,polygon').forEach(e => {
        const b = e.getBoundingClientRect(); if (b.width === 0 && b.height === 0) return;
        const cs = getComputedStyle(e);
        if (cs.visibility === 'hidden' || cs.display === 'none') return;
        let o = 1;                                  // görünmeyen (saydam) parça sayılmaz
        for (let a = e; a && a !== sv.parentNode; a = a.parentNode) o *= parseFloat(getComputedStyle(a).opacity);
        if (o < 0.05) return;
        const p = (cs.stroke && cs.stroke !== 'none') ? (parseFloat(cs.strokeWidth) || 0) / 2 * olcek : 0;
        const r = {left: b.left - p, top: b.top - p, right: b.right + p, bottom: b.bottom + p};
        g = g ? {left: Math.min(g.left, r.left), top: Math.min(g.top, r.top), right: Math.max(g.right, r.right),
                 bottom: Math.max(g.bottom, r.bottom)} : r; }));
      if (!g) return {carpan: [], goril: null};   // bu anda görünmüyor (giriş öncesi)
      const carpan = korunan.filter(([s, b]) => kes(g, b)).map(([s]) => s);
      return {carpan, goril: [Math.round(g.left), Math.round(g.top), Math.round(g.right), Math.round(g.bottom)]};
    }"""
    try:
        with sync_playwright() as p:
            kwargs = {"executable_path": os.environ["CHROME_YOLU"]} if os.environ.get("CHROME_YOLU") else {}
            tarayici = p.chromium.launch(**kwargs)
            boyut = (1080, 1920) if sablon in ("ozel", "reels", "hafta", "ay", "post") else (1080, 1350)
            sayfa = tarayici.new_page(viewport={"width": boyut[0], "height": boyut[1]})
            sayfa.goto(gecici.as_uri())
            sayfa.evaluate("document.fonts.ready")
            sayfa.wait_for_timeout(200)
            hareket = sayfa.evaluate("typeof window.kare === 'function'")
            goruldu = False
            ogeler, durgun, anlar = set(), False, []
            # önce durağan poz (görsel ve durağan video), sonra hareketin anları
            anlar_ = tuple(t for t in GORIL_DENETIM_ANLARI if sure is None or t <= sure)   # videonun süresi kadar
            for t in ((None,) + anlar_ if hareket else (None,)):
                if t is not None:
                    sayfa.evaluate(f"window.kare({t})")
                s = sayfa.evaluate(olc, [GORIL_KORUNAN_METIN, GORIL_KORUNAN_KUTU])
                if s.get("hata"):
                    raise RuntimeError(f"goril denetimi: {s['hata']}")
                if s["carpan"]:
                    ogeler.update(s["carpan"])
                    if t is None:
                        durgun = True
                    else:
                        anlar.append(t)
                goruldu = goruldu or bool(s["goril"])
            tarayici.close()
            if not goruldu:
                raise RuntimeError("goril denetimi: goril bedeni hiçbir anda ölçülemedi")
    finally:
        gecici.unlink(missing_ok=True)
    if not ogeler:
        return None
    ne = ", ".join(sorted({GORIL_OGE_ADI.get(o, o) for o in ogeler}))
    ne_zaman = (["durağan pozda"] if durgun else []) + (
        [f"{tr_sayi(min(anlar), 1)}–{tr_sayi(max(anlar), 1)} sn" if len(anlar) > 1 else f"{tr_sayi(anlar[0], 1)} sn"]
        if anlar else [])
    return f"{ne} ({'; '.join(ne_zaman)})"


def goril_ciz(girdi, sonuc):
    """Ayrı süreçte çalışır (goril_ile_uret çağırır): denetim, gorilli görsel ve video."""
    import pickle
    d = pickle.loads(Path(girdi).read_bytes())
    png, mp4 = Path(d["png"]), Path(d["mp4"])
    _MUZIK["parca"] = next((p for p in MUZIK_PARCALARI if p["anahtar"] == d.get("muzik")), None)   # #65: ana süreçteki parça
    balon_dustu = None
    if d["veri"].get("goril_balon"):
        # Balon bir yazıya binerse ya da ölçülemezse düşer; goril ve paylaşım olduğu gibi kalır (bot/insan.py).
        try:
            binen = balon_yerlesimi_denetle(d["sablon"], d["veri"])
        except Exception as e:
            binen = [f"ölçülemedi: {type(e).__name__}: {e}"]
        if binen:
            balon_dustu = ", ".join(binen)
            d["veri"]["goril_balon"] = None
    # #74: el sallayan yalnız balonla; balon düştüyse olağan istif (dönüşümlü poz kullanılmaz)
    el_dustu = None
    if not d["veri"].get("goril_balon") and d["veri"].get("goril_poz") == "el":
        d["veri"].update(_istif_alanlari())
        el_dustu = "el (balon yok)"
    # Sakin gün pozu (#74; bot/goril.py → istif_pozu): ölçülemezse ya da bir yazıya binerse olağan istife döner.
    poz, poz_dustu = d["veri"].get("goril_poz"), el_dustu
    # Olağan istif de aynı yazılara biniyorsa (ör. 3 haneli fiyatta ₺) poz kalır: istife dönmek bir şey kazandırmaz.
    if poz and poz != "istif" and d["veri"].get("goril") == "istif":
        try:
            cakisma = goril_yerlesimi_denetle(d["sablon"], d["veri"], d["sure"])
            neden = f"üst üste biniyor: {cakisma}" if cakisma else None
        except Exception as e:
            cakisma, neden = None, f"ölçülemedi: {type(e).__name__}: {str(e)[:120]}"
        if neden:
            poz_veri = dict(d["veri"])
            d["veri"].update(_istif_alanlari())
            istif_cakisma = goril_yerlesimi_denetle(d["sablon"], d["veri"], d["sure"])
            if cakisma and istif_cakisma and _cakisma_ogeleri(cakisma) <= _cakisma_ogeleri(istif_cakisma):
                d["veri"] = poz_veri          # poz istiften kötü değil: kalır, uyarı olağan çakışma uyarısı
            else:
                poz_dustu = f"{poz} ({neden})"
                cakisma = istif_cakisma
    else:
        cakisma = goril_yerlesimi_denetle(d["sablon"], d["veri"], d["sure"])
    gorsel_uret(d["sablon"], d["veri"], png)
    hareketli = hareketli_video_uret(d["sablon"], d["veri"], mp4, sure=d["sure"])
    if not hareketli:
        video_uret(png, mp4, sure=d["sure"])
    Path(sonuc).write_text(json.dumps({"hareketli": bool(hareketli), "cakisma": cakisma, "balon_dustu": balon_dustu,
                                       "poz_dustu": poz_dustu}, ensure_ascii=False), encoding="utf-8")


def _cakisma_ogeleri(ozet):
    """"fiyat, ₺ işareti (durağan pozda; 1,5–13,0 sn)" → {"fiyat", "₺ işareti"}."""
    return {x.strip() for x in str(ozet).split(" (")[0].split(",") if x.strip()}


def _istif_alanlari():
    """Olağan istifçi gorilin çizim alanları (#74 pozları düşünce)."""
    return {"goril_poz": "istif", "maskot": "goril/istif.svg", "maskot_js": "goril/istif.js"}


GORIL_PAY_SN = 45       # sn: goril süre sınırı kısılırken gorilsiz hareketli videoya bırakılan pay (bot/butce.py)
GORIL_EN_AZ_SN = 30     # sn: gorile her durumda verilen en az süre


def goril_ile_uret(sablon, veri, png, mp4, sure):
    """Gorilli üretim (_goril_ile_uret_bir). Sakin gün pozu (#74) çizilemezse (hata, takılma) bütçe yetiyorsa bir kez
    olağan istifçi gorille dener; o da olmazsa False (paylaşım gorilsiz)."""
    tamam = _goril_ile_uret_bir(sablon, veri, png, mp4, sure)
    if (not tamam and veri.get("goril") == "istif" and veri.get("goril_poz") not in (None, "istif")
            and veri.get("maskot")):
        poz = veri.get("goril_poz")
        veri.update(_istif_alanlari())
        if butce.kalan() - GORIL_PAY_SN >= GORIL_EN_AZ_SN:
            print(f"::warning::Sakin gün pozu ({poz}) çizilemedi; olağan istifçi goril deneniyor.")
            tamam = _goril_ile_uret_bir(sablon, veri, png, mp4, sure)
        else:
            print(f"::warning::Sakin gün pozu ({poz}) çizilemedi; olağan istif için süre yok, paylaşım gorilsiz.")
    return tamam


def _goril_ile_uret_bir(sablon, veri, png, mp4, sure):
    """Gorilli görsel ve videoyu ayrı süreçte, süre sınırıyla üretir. Başarılıysa True. Hata, takılma ya da süre
    aşımında False döner ve yarım dosyaları siler; o zaman hazirla() bugünkü gibi gorilsiz üretir. Goril bir yazıyla
    üst üste binerse yine True döner (goril kalır), uyarı yazar ve veri["goril_cakisma"]'ya özeti koyar.
    Goril hiçbir zaman fiyat paylaşımını durdurmaz (taahhüt: hafta içi her gün 2 kez gram fiyatı)."""
    import pickle
    import signal
    try:
        import goril
        sinir = goril.SURE_SINIRI
    except Exception:
        sinir = 120
    # Süre bütçesi (bot/butce.py): fiyat kaynakları yavaşsa (4 Kasım 2026: Frankfurter 522, ECB yedeği ~2 dk) gorile
    # kalan bütçeden en az GORIL_PAY sn gorilsiz yola bırakılarak verilir; olağan günde (goril ~20–40 sn) etkisi yok.
    sinir = min(sinir, max(GORIL_EN_AZ_SN, butce.kalan() - GORIL_PAY_SN))
    girdi, sonuc = png.with_suffix(".goril.pkl"), png.with_suffix(".goril.json")
    kod = None
    try:
        # muzik: bu çalıştırmanın parçası (#65); ayrı süreç muzik_sec'i görmez, aynı parçayı buradan alır
        girdi.write_bytes(pickle.dumps({"sablon": sablon, "veri": veri, "png": str(png), "mp4": str(mp4), "sure": sure,
                                        "muzik": _muzik_parcasi()["anahtar"]}))
        p = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "goril-ciz",
                              "--girdi", str(girdi), "--sonuc", str(sonuc)], start_new_session=True)
        try:
            kod = p.wait(timeout=sinir)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            print(f"::warning::Goril {sinir} sn içinde çizilemedi; paylaşım gorilsiz üretiliyor.")
        else:
            if kod != 0:
                print("::warning::Goril çizilemedi (yukarıdaki hata); paylaşım gorilsiz üretiliyor.")
    except Exception as e:
        print(f"::warning::Goril süreci başlatılamadı ({type(e).__name__}: {e}); paylaşım gorilsiz üretiliyor.")
    finally:
        girdi.unlink(missing_ok=True)
    tamam = kod == 0 and sonuc.exists() and png.exists() and mp4.exists()
    if tamam:
        try:
            sonuc_ = json.loads(sonuc.read_text(encoding="utf-8"))
        except Exception:
            sonuc_ = {}
        cakisma = sonuc_.get("cakisma")
        if sonuc_.get("poz_dustu"):
            print(f"::warning::Sakin gün pozu düştü ({sonuc_['poz_dustu']}); olağan istifçi goril kullanıldı.")
            veri.update(_istif_alanlari())
        if sonuc_.get("balon_dustu"):
            print(f"::warning::Goril balonu düştü ({sonuc_['balon_dustu']}); paylaşım balonsuz gidiyor.")
            veri["goril_balon"] = None
        if cakisma:
            # Paylaşım gorilli gider; gece kontrolü bu satırı günlükten okuyup Rıdvan'a bildirir.
            print(f"::warning::Goril üst üste biniyor: {cakisma}. Paylaşım gorilli gidiyor (Rıdvan'a bildirilecek).")
            veri["goril_cakisma"] = cakisma
    sonuc.unlink(missing_ok=True)
    if not tamam:
        for f in (png, mp4):
            f.unlink(missing_ok=True)
        for kalip in ("_cikti_*.html", "_hareket_*.html", "_goril_denetim_*.html"):   # öldürülen süreçten kalanlar
            for f in SABLONLAR.glob(kalip):
                f.unlink(missing_ok=True)
    return tamam

# ---------------------------------------------------------------- instagram

class DosyaYok(RuntimeError):
    """Site dosyası (GitHub Pages) beklenen sürede yayına çıkmadı (_url_hazir_mi). Hiçbir şey paylaşılmadan
    düştüyse iş akışı siteyi yeniden kurup paylaşımı bir kez daha dener (paylas.yml → "yeniden deneme")."""


class ErisimEngeli(RuntimeError):
    """Instagram'ın geçici olarak reddettiği istek: hesap/uygulama engeli ("API access blocked"), istek sınırı
    ya da Meta tarafında geçici arıza. Paylaşım (media_publish) henüz yapılmadıysa bir süre sonra yeniden
    denemek güvenlidir; yayinla() bunu yapar."""


# Meta'nın geçici hata kodları: 1 bilinmeyen hata, 2 hizmet geçici olarak kullanılamıyor,
# 4 / 17 / 32 / 613 istek sınırı (uygulama, kullanıcı, sayfa, saatlik). Kalıcı hatalar (geçersiz anahtar 190,
# izin 10, bozuk medya 36xx) bu listede değil; onlar beklemekle geçmez.
GECICI_HATA_KODLARI = {1, 2, 4, 17, 32, 613}


def _gecici_mi(durum, hata):
    if durum >= 500:
        return True
    if isinstance(hata, dict):
        if "API access blocked" in str(hata.get("message", "")):
            return True
        if hata.get("code") in GECICI_HATA_KODLARI:
            return True
    return False


def _istek(yontem, yol, **params):
    params["access_token"] = os.environ["IG_TOKEN"]
    r = requests.request(yontem, f"{API}/{yol}", data=params if yontem == "POST" else None,
                         params=params if yontem == "GET" else None, timeout=60)
    try:
        cevap = r.json()
    except ValueError:
        cevap = {"ham": r.text[:500]}
    if r.status_code >= 400 or "error" in cevap:
        hata = cevap.get("error", cevap)
        ileti = f"Instagram API hatası ({r.status_code}): {hata}"
        if _gecici_mi(r.status_code, hata):
            raise ErisimEngeli(ileti)
        raise RuntimeError(ileti)
    return cevap


def hesap_bilgisi():
    return _istek("GET", "me", fields="user_id,username")


def _hazir_olmasini_bekle(konteyner_id, sure_sn=300):
    bitis = time.time() + sure_sn
    while time.time() < bitis:
        durum = _istek("GET", konteyner_id, fields="status_code,status").get("status_code")
        if durum == "FINISHED":
            return
        if durum in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram medyayı işleyemedi: {durum}")
        time.sleep(10)
    raise RuntimeError("Instagram medyayı zamanında işleyemedi")


# Site dosyasının yayına çıkmasını en çok bu kadar bekle (6 Kasım 2026'ya kadar 180 sn). Rıdvan, 6 Kasım 2026
# 20:36: "sen yap ve diğer paylaşımlarda böyle bir sorun olmaması için gerekenleri yap"; 150 dk "çok uzun".
URL_BEKLEME_SN = 900
URL_BAKIS_ARA_SN = 10


def _url_hazir_mi(url, sure_sn=URL_BEKLEME_SN):
    """Site dosyası (GitHub Pages) yayına çıkana kadar bekler; çıktığı an döner.

    Her bakışta adrese benzersiz bir ?v=… eklenir. Sitenin önbelleği "dosya yok" (404) cevabını da saklıyor:
    dosya yayına çıkmadan bir kez bakılınca sonraki bakışlar da önbellekten 404 alıyor, dosya gelse bile
    süre doluyordu (6 Kasım 2026 akşam özeti iki kez "Dosya yayına çıkmadı" ile düştü). Instagram'a
    sorgusuz adres gider; o adrese daha önce kimse bakmadığı için önbellekte 404'ü olmaz. Bütün paylaşım
    türleri (Reels, gönderi, kaydırmalı, hikâye, pazar Reels'i, kapak) bu işlevden geçer."""
    basla = time.time()
    bitis = basla + sure_sn
    ayrac = "&" if "?" in url else "?"
    while True:
        try:
            r = requests.head(f"{url}{ayrac}v={time.time_ns()}", timeout=15, allow_redirects=True,
                              headers={"Cache-Control": "no-cache"})
            if r.status_code == 200:
                gecen = time.time() - basla
                if gecen >= 60:
                    print(f"::notice::Site dosyası {gecen:.0f} sn sonra yayına çıktı: {url}")
                return
        except requests.RequestException:
            pass
        if time.time() + URL_BAKIS_ARA_SN > bitis:
            break
        time.sleep(URL_BAKIS_ARA_SN)
    raise DosyaYok(f"Dosya yayına çıkmadı ({sure_sn // 60} dk beklendi): {url}")


def _kaydirmali_konteyner(kullanici_id, urller, aciklama):
    """Kaydırmalı (carousel) gönderi: her görsel için bir alt konteyner, sonra bunları toplayan ana konteyner."""
    cocuklar = []
    for url in urller:
        c = _istek("POST", f"{kullanici_id}/media", image_url=url, is_carousel_item="true")
        _hazir_olmasini_bekle(c["id"])
        cocuklar.append(c["id"])
    return _istek("POST", f"{kullanici_id}/media", media_type="CAROUSEL",
                  children=",".join(cocuklar), caption=aciklama_telif(aciklama))


# Meta'nın "AI info" etiketi (Instagram önlemleri #29, 9 Kasım 2026; Rıdvan 18:05 "hepsini sıra ile yapalım"): Meta,
# gerçekçi yapay zekâ sesiyle seslendirilmiş Reels için etiketi zorunlu tutuyor (Instagram Yardım örneği: "a reel narrated
# with a realistic AI-generated voiceover"; etiketsiz paylaşıma ceza olabilir). Açıklamadaki not ve ekrandaki
# "Seslendirme: yapay zekâ" satırı bunun yerine geçmez, ikisi de kalır. API'de 22 Haziran 2026'dan beri: kap oluşturulurken
# is_ai_generated=true (sonradan eklenemez). Yalnız sesli Reels (meta["seslendirme"] dolu: rehber, rehber arşivi, pazar);
# yalnız müzikli Reels, fiyat videoları ve goril (çizim) etiket gerektirmez. Instagram etiketi kabul etmezse Reels etiketsiz
# yeniden denenir, paylaşım durmaz; günlüğe uyarı düşer. False: etiket hiç gönderilmez.
AI_ETIKETI = True


def _ai_etiketli_mi(meta):
    return bool(AI_ETIKETI and meta.get("seslendirme"))


def _reels_konteyneri(kullanici_id, medya_url, meta, taban_url):
    """Reels konteyneri. Önce tasarlanmış kapakla (cover_url) dener; kapak alınamazsa ya da
    Instagram işleyemezse kapaksız yeniden dener ve videonun son karelerinden birini kullanır
    (hareketli videoda ilk kare sayımın başı olduğu için). Sesli Reels yapay zekâ etiketiyle (AI_ETIKETI) gider;
    etiketli kap kurulamazsa etiketsiz yeniden denenir (paylaşım durmasın)."""
    ortak = {"media_type": "REELS", "video_url": medya_url, "caption": aciklama_telif(meta["aciklama"]), "share_to_feed": "true"}
    if _ai_etiketli_mi(meta):
        try:
            return _reels_kabi(kullanici_id, dict(ortak, is_ai_generated="true"), meta, taban_url)
        except ErisimEngeli:
            raise   # geçici engel: etiketsiz denemek işe yaramaz, yayinla() bir süre sonra baştan dener
        except RuntimeError as e:
            print(f"::warning::Reels yapay zekâ etiketiyle (is_ai_generated) kurulamadı ({e}); etiketsiz yeniden "
                  "deneniyor. Bu Reels AI etiketi olmadan gidebilir; Claude'a bildir.")
    return _reels_kabi(kullanici_id, ortak, meta, taban_url)


def _ai_etiketi_bildir(medya_id, meta):
    """Sesli Reels paylaşıldıktan sonra etiketin gerçekten konduğunu günlüğe yazar (GET is_ai_generated). Hata vermez."""
    if not _ai_etiketli_mi(meta):
        return
    try:
        var = _istek("GET", medya_id, fields="is_ai_generated").get("is_ai_generated")
    except Exception as e:
        print(f"Uyarı: yapay zekâ etiketi okunamadı ({type(e).__name__}: {str(e)[:200]})", file=sys.stderr)
        return
    if var:
        print("Yapay zekâ etiketi (AI info): var")
    else:
        print("::warning::Yapay zekâ etiketi (AI info) bu Reels'te YOK (etiketsiz gitti); Claude'a bildir.")


def _reels_kabi(kullanici_id, ortak, meta, taban_url):
    if meta.get("kapak"):
        kapak_url = taban_url.rstrip("/") + "/" + meta["kapak"]
        try:
            _url_hazir_mi(kapak_url, sure_sn=60)
            k = _istek("POST", f"{kullanici_id}/media", cover_url=kapak_url, **ortak)
            _hazir_olmasini_bekle(k["id"])
            return k
        except ErisimEngeli:
            raise   # geçici engel: kapaksız denemek işe yaramaz, yayinla() bir süre sonra baştan dener
        except RuntimeError as e:
            print(f"::warning::Kapakla paylaşılamadı, son kareyle yeniden deneniyor: {e}")
    k = _istek("POST", f"{kullanici_id}/media", thumb_offset=str(meta.get("kapak_ms", 0)), **ortak)
    _hazir_olmasini_bekle(k["id"])
    return k


YENIDEN_DENEME_SN = int(os.environ.get("YENIDEN_DENEME_SN", "600"))   # geçici engelde iki deneme arası

# Günlük sınır (bot/sinir.py; Rıdvan, 19 Ekim 2026): takipçinin bizden gördüğü her şey sayılır — akış gönderisi,
# Reels, hikâye. yayinla bu çalıştırmada paylaşılan her şeyi sayar; iş akışı sayıyı "gorunen-…" eseri olarak saklar.
_GORUNEN = [0]


def _hikaye_izinli(ne):
    """kontrol işi günü 4'ün üstüne çıkmasın diye hikâye kopyasını düşürdüyse (HIKAYE=yok) False."""
    if os.environ.get("HIKAYE", "").strip().lower() == "yok":
        print(f"Hikâye BİLEREK paylaşılmadı ({ne}): günlük sınır — takipçinin gördüğü içerik bugün 4'ü "
              "aşacaktı, önce hikâye kopyası düşer (bot/sinir.py; Rıdvan, 19 Ekim 2026). Bu bir hata değil.")
        return False
    return True


def yayinla(cikti, taban_url, bekle_dk=0):
    """Paylaşır. Instagram geçici olarak reddederse (ErisimEngeli: "API access blocked", istek sınırı,
    sunucu hatası) bekle_dk dakika boyunca her YENIDEN_DENEME_SN saniyede bir baştan dener; süre bitince
    hata verir. Yalnızca paylaşım (media_publish) başarılı olmadan önceki hatalar yeniden denenir; sonrası
    (hikâye, bağlantı) zaten uyarıyla geçer, böylece aynı şey iki kez paylaşılmaz. 13 Ekim 2026'da
    Instagram ~1,5 saat boyunca her isteği "API access blocked" ile reddetmiş, 20:00 özeti elle yeniden
    çalıştırılmıştı; bu bekleme onun için."""
    bitis = time.time() + bekle_dk * 60
    gun = datetime.now(TR_SAAT).date()
    deneme = 0
    while True:
        deneme += 1
        try:
            return _yayinla(cikti, taban_url)
        except ErisimEngeli as e:
            kalan = bitis - time.time()
            if datetime.now(TR_SAAT) + timedelta(seconds=min(YENIDEN_DENEME_SN, max(kalan, 0))) >= \
                    datetime.combine(gun + timedelta(days=1), datetime.min.time(), TR_SAAT):
                # Dünün içeriği gece yarısından sonra gitmesin (ertesi günün aynı türünü de kilitlerdi)
                print(f"::error::Instagram geçici engel veriyor ve bir sonraki deneme gece yarısını geçecek; "
                      f"dünün içeriği yeni günde paylaşılmasın diye vazgeçildi ({deneme} deneme).")
                raise
            if kalan <= 0:
                if bekle_dk:
                    print(f"::error::Instagram {bekle_dk} dakikadır geçici engel veriyor, vazgeçildi "
                          f"({deneme} deneme). Engel kalkınca bu çalıştırmada \"Re-run failed jobs\" yeterli.")
                raise
            ara = min(YENIDEN_DENEME_SN, kalan)
            print(f"::warning::Instagram geçici olarak reddetti; {ara / 60:.0f} dk sonra yeniden denenecek "
                  f"(deneme {deneme}, en çok {kalan / 60:.0f} dk daha). Hata: {e}")
            sys.stdout.flush()
            time.sleep(ara)


# İkinci çift paylaşım kilidi: Instagram'ın kendisine bakar (Rıdvan, 3 Kasım 2026: "çift paylaşım da olmasın lütfen",
# "dikkat çift paylaşım olmasın!"). Birinci kilit (bot/sinir.py, kontrol işi) GitHub'ın çalıştırma geçmişine bakar; bu
# ise paylaşmadan hemen önce, her denemede, hesabın bugünkü gönderilerine bakar. Şunları da yakalar: Instagram
# media_publish'i yapıp hata döndürdüğü için yayinla()'nın baştan denemesi, "Re-run failed jobs", sayısını yazamadan
# biten bir çalıştırma. İmza açıklamadaki sabit satırdır (bot/rapor.py → aciklamadan_ad ile aynı ifadeler).
# Instagram'a ulaşılamazsa birinci kilit yeterli sayılır, paylaşım sürer (hafta içi 2 fiyat taahhüdü).
IG_GECE_SONU = (5, 0)   # bot/sinir.py → GECE_SONU ile aynı (test_sinir.py denetler)
IG_KILIT_IMZA = {
    "reels": r"güncel gümüş fiyatları",
    "post": r"günün gümüş özeti",
    "hafta": r"haftalık gümüş özeti",
    "ay": r"aylık gümüş özeti",
    "yorum": r"haftalık gümüş görünümü",
    "yasal": r"yasal bilgilendirme",
}


def _ig_imza(meta):
    tur = meta.get("tur")
    if tur in ("bilgi", "kisa") and meta.get("konu"):
        return rf"gümüş rehberi #{int(meta['konu'])}(?!\d)"   # #1, #14'le karışmasın
    return IG_KILIT_IMZA.get(tur)


def instagram_bugun_paylasildi(meta, simdi=None, istek=None):
    """Bu tür bugün (TR) Instagram'da zaten var mı: (medya id, TR saati) ya da None. ErisimEngeli yukarı çıkar
    (yayinla() bekleyip yeniden dener); başka hata None döndürür ve uyarı yazar (paylaşım birinci kilitle sürer)."""
    imza = _ig_imza(meta)
    if not imza:
        return None
    istek = istek or _istek
    an = (simdi or datetime.now(TR_SAAT)).astimezone(TR_SAAT)
    bugun = an.date()
    gunduz = (an.hour, an.minute) >= IG_GECE_SONU   # gecenin içindeki çalıştırma o gece gidenleri de görür
    veri = None
    for deneme in range(3):   # okunamazsa hemen vazgeçme (Rıdvan, 4 Kasım 2026: "dikkat çift paylaşım olmamalı")
        try:
            veri = istek("GET", "me/media", fields="id,caption,timestamp", limit=15)
            break
        except ErisimEngeli:
            raise
        except Exception as e:
            if deneme == 2:
                print(f"::warning::İkinci çift paylaşım kilidi: Instagram'daki bugünkü gönderiler 3 denemede "
                      f"okunamadı ({e}); birinci kilit (çalıştırma geçmişi) geçtiği için paylaşım sürüyor.")
                return None
            if simdi is None:   # sınamada beklenmez
                time.sleep(10 * (deneme + 1))
    for m in veri.get("data", []):
        try:
            zaman = datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(TR_SAAT)
        except (KeyError, ValueError):
            continue
        # Gece yarısı kuralı (4 Kasım 2026; bot/sinir.py → GECE_SONU): 00:00–05:00 arasında giden gönderi bir önceki
        # günün gecikmiş işidir, 05:00'ten sonraki asıl paylaşımı durdurmaz. Gecenin içindeki bir çalıştırma ise
        # o gece gideni görür ve durur (gunduz yanlış).
        if (zaman.date() == bugun and (not gunduz or (zaman.hour, zaman.minute) >= IG_GECE_SONU)
                and re.search(imza, (m.get("caption") or "").lower())):
            return m.get("id"), zaman.strftime("%H:%M")
    return None


def _yayinla(cikti, taban_url):
    meta = json.loads((cikti / "meta.json").read_text(encoding="utf-8"))
    if meta.get("reels_tekrar"):   # yalnız pazar Reels'i + hikâyesi (pazar_reels_tekrar)
        yorum_reelsi(hesap_bilgisi()["user_id"], meta["reels"], taban_url)
        return
    if not os.environ.get("ONAY_TEKRAR"):   # Rıdvan'ın onay: true'su ikinci paylaşıma izin verir
        var = instagram_bugun_paylasildi(meta)
        if var:
            # Birinci kilit geçtiğine göre bu gönderiyi hiçbir çalıştırma saymadı (bu çalıştırmanın Instagram hata
            # döndürüp yine de paylaştığı önceki denemesi ya da sayısını yazamadan biten bir çalıştırma): günlük
            # sınırda en az akıştaki 1 içerik olarak sayılır. Hikâye kopyası gitmiş olabilir de olmayabilir de.
            _GORUNEN[0] += 1
            print(f"::notice::İkinci çift paylaşım kilidi: {meta['tur']} bugün {var[1]} TR'de Instagram'da zaten var "
                  f"(medya id {var[0]}). Yeniden paylaşılmadı; bu bir hata değil. Günlük sayıya 1 yazıldı "
                  "(hikâye kopyası varsa sayılmadı).")
            return
    if meta["tur"] == "hikaye":
        videolar = meta.get("hikaye_videolari") or []
        if not videolar:
            # Kareler tek tek paylaşılmaz (hikâye kalabalık olmasın); video yoksa hiçbir şey gitmez.
            raise RuntimeError(f"Rehber #{meta['konu']} hikâye videosu üretilmemiş; hikâye paylaşılmadı")
        urller = [taban_url.rstrip("/") + "/" + v for v in videolar]
        kullanici_id = hesap_bilgisi()["user_id"]
        gorsel_hikayeler(kullanici_id, urller, _PAYLASILAN_HIKAYELER)
        print(f"Rehber #{meta['konu']} hikâyesi paylaşıldı ({len(urller)} video). "
              "Profilde Öne çıkanlar › Rehber'e eklemeyi unutma.")
        return
    if "dosyalar" in meta:
        urller = [taban_url.rstrip("/") + "/" + d for d in meta["dosyalar"]]
        for url in urller:
            _url_hazir_mi(url)
        kullanici_id = hesap_bilgisi()["user_id"]
        k = _kaydirmali_konteyner(kullanici_id, urller, meta["aciklama"])
        _hazir_olmasini_bekle(k["id"])
        sonuc = _istek("POST", f"{kullanici_id}/media_publish", creation_id=k["id"])
        _GORUNEN[0] += 1   # günlük sınır: takipçinin gördüğü her şey sayılır (bot/sinir.py)
        print(f"Paylaşıldı: {meta['tur']} (medya id {sonuc.get('id')})")
        try:
            print("Bağlantı:", _istek("GET", sonuc["id"], fields="permalink").get("permalink"))
        except Exception as e:
            print(f"Uyarı: bağlantı alınamadı ({e})", file=sys.stderr)
        if meta.get("reels"):
            yorum_reelsi(kullanici_id, meta["reels"], taban_url)
        _rehber_hikayesi_sonra(kullanici_id, meta, taban_url)
        return
    medya_url = taban_url.rstrip("/") + "/" + meta["dosya"]
    _url_hazir_mi(medya_url)
    kullanici_id = hesap_bilgisi()["user_id"]
    if meta["dosya"].endswith(".mp4"):
        k = _reels_konteyneri(kullanici_id, medya_url, meta, taban_url)
    else:
        k = _istek("POST", f"{kullanici_id}/media", image_url=medya_url, caption=aciklama_telif(meta["aciklama"]))
        _hazir_olmasini_bekle(k["id"])
    sonuc = _istek("POST", f"{kullanici_id}/media_publish", creation_id=k["id"])
    _GORUNEN[0] += 1   # günlük sınır: takipçinin gördüğü her şey sayılır (bot/sinir.py)
    print(f"Paylaşıldı: {meta['tur']} (medya id {sonuc.get('id')})")
    if meta["dosya"].endswith(".mp4"):
        _ai_etiketi_bildir(sonuc.get("id"), meta)
    if meta["tur"] in HIKAYE_TURLERI and meta["dosya"].endswith(".mp4") and _hikaye_izinli(meta["tur"]):
        hikaye_paylas(kullanici_id, medya_url)
    _rehber_hikayesi_sonra(kullanici_id, meta, taban_url)   # rehber Reels'inden sonra müzikli rehber hikâyesi


def _rehber_hikayesi_sonra(kullanici_id, meta, taban_url):
    if not meta.get("hikayeler"):
        return
    if not _hikaye_izinli(f"rehber #{meta['konu']}"):
        print(f"Rehber #{meta['konu']} hikâye videosu sonradan gönderilebilir (öne çıkan için): Run workflow → "
              f"tür: hikaye, konu: {meta['konu']}, deneme kapalı.")
        return
    if REHBER_HIKAYE_OTOMATIK:
        rehber_hikayeleri(kullanici_id, meta, taban_url)
    else:
        print(f"Rehber #{meta['konu']} hikâye videosu otomatik paylaşılmadı (REHBER_HIKAYE_OTOMATIK "
              f"kapalı). İstersen: Run workflow → tür: hikaye, konu: {meta['konu']}, deneme kapalı.")


# Rehber gönderisinden sonra aynı bölüm hikâyeye tek müzikli video olarak gider (14 Ekim 2026 21:23, Rıdvan:
# kapak 3 sn, her kare 6 sn; kareler tek tek gitmez, hikâye kalabalık olmasın — 05:35'teki karar). Video
# gönderiyle aynı çalıştırmada gittiği için günlük sınırda ayrıca sayılmaz. Rıdvan videoyu "Rehber" öne
# çıkanına ekler. Kapatmak için False; o zaman elle: Run workflow → tür: hikaye, konu: <no>, deneme kapalı.
REHBER_HIKAYE_OTOMATIK = True
HIKAYE_ARA_SN = int(os.environ.get("HIKAYE_ARA_SN", "20"))   # iki hikâye karesi arası (art arda istek yağmasın)
_PAYLASILAN_HIKAYELER = set()   # yeniden denemede (geçici engel) aynı kare iki kez gitmesin


def gorsel_hikayeler(kullanici_id, urller, paylasilan):
    """Görselleri ya da videoları (.mp4) sırayla hikâyeye koyar. paylasilan kümesindeki adresler atlanır,
    paylaşılan eklenir."""
    for i, url in enumerate(urller, 1):
        if url in paylasilan:
            continue
        if paylasilan:
            time.sleep(HIKAYE_ARA_SN)
        _url_hazir_mi(url)
        medya = {"video_url": url} if url.endswith(".mp4") else {"image_url": url}
        k = _istek("POST", f"{kullanici_id}/media", media_type="STORIES", **medya)
        _hazir_olmasini_bekle(k["id"])
        sonuc = _istek("POST", f"{kullanici_id}/media_publish", creation_id=k["id"])
        _GORUNEN[0] += 1   # günlük sınır: takipçinin gördüğü her şey sayılır (bot/sinir.py)
        paylasilan.add(url)
        print(f"Hikâye {i}/{len(urller)} paylaşıldı (medya id {sonuc.get('id')})")


def rehber_hikayeleri(kullanici_id, meta, taban_url):
    """Rehber gönderisinden sonra aynı bölüm hikâyeye, tek müzikli video olarak (uzun bölümde birkaç video).
    Gönderi zaten paylaşıldığı için hata yalnızca uyarı verir (yeniden deneme gönderiyi ikinci kez
    paylaşmasın). Video üretilemediyse kareler tek tek paylaşılmaz (hikâye kalabalık olmasın)."""
    videolar = meta.get("hikaye_videolari") or []
    if not videolar:
        print(f"::warning::Rehber #{meta['konu']} hikâye videosu yok; hikâye paylaşılmadı. "
              f"Sonradan: Run workflow → tür: hikaye, konu: {meta['konu']}, deneme kapalı.")
        return
    urller = [taban_url.rstrip("/") + "/" + v for v in videolar]
    paylasilan = set()
    try:
        gorsel_hikayeler(kullanici_id, urller, paylasilan)
        print(f"Rehber #{meta['konu']} hikâyeye de paylaşıldı ({len(urller)} video). "
              "Profilde Öne çıkanlar › Rehber'e eklemeyi unutma.")
    except Exception as e:
        print(f"::warning::Rehber hikâyesi yarıda kaldı: {len(paylasilan)}/{len(urller)} video paylaşıldı ({e}). "
              f"Tamamlamak için paylaşılan videoları hikâyeden silip Run workflow → tür: hikaye, "
              f"konu: {meta['konu']}, deneme kapalı.")


def yorum_reelsi(kullanici_id, reels, taban_url):
    """Pazar yorumunun Reels'i ve aynı videonun hikâyesi. Kaydırmalı gönderi zaten paylaşıldığı için HER hata
    (geçici engel dahil) yalnızca uyarı verir: yayinla() baştan denerse kaydırmalı ikinci kez gitmesin."""
    try:
        video_url = taban_url.rstrip("/") + "/" + reels["dosya"]
        _url_hazir_mi(video_url)
        k = _reels_konteyneri(kullanici_id, video_url, reels, taban_url)
        sonuc = _istek("POST", f"{kullanici_id}/media_publish", creation_id=k["id"])
        _GORUNEN[0] += 1   # günlük sınır: takipçinin gördüğü her şey sayılır (bot/sinir.py)
        print(f"Pazar Reels'i paylaşıldı (medya id {sonuc.get('id')})")
        _ai_etiketi_bildir(sonuc.get("id"), reels)
    except Exception as e:
        print(f"::warning::Pazar Reels'i paylaşılamadı ({type(e).__name__}: {e}); kaydırmalı gönderi paylaşıldı. "
              "Reels'i sonradan göndermek için Claude'a yaz.")
        return
    # Sesli Reels ~1,5 dk: hikâyeye 24 sn'lik müzikli sürüm gider (hikâye en çok 60 sn). 25 Ekim 2026'dan beri kapalı.
    if not PAZAR_HIKAYE or not _hikaye_izinli("pazar yorumu"):
        return
    hikaye = reels.get("hikaye_dosya")
    hikaye_paylas(kullanici_id, taban_url.rstrip("/") + "/" + hikaye if hikaye else video_url)


def hikaye_paylas(kullanici_id, video_url):
    """Aynı videoyu hikâyeye de koyar. Hikâye başarısız olursa asıl paylaşım etkilenmez, yalnızca uyarı verilir."""
    try:
        k = _istek("POST", f"{kullanici_id}/media", media_type="STORIES", video_url=video_url)
        _hazir_olmasini_bekle(k["id"])
        sonuc = _istek("POST", f"{kullanici_id}/media_publish", creation_id=k["id"])
        _GORUNEN[0] += 1   # günlük sınır: takipçinin gördüğü her şey sayılır (bot/sinir.py)
        print(f"Hikâyeye de paylaşıldı (medya id {sonuc.get('id')})")
    except Exception as e:
        print(f"::warning::Hikâye paylaşılamadı: {e}")


def token_yenile():
    r = requests.get(f"{API_HOST}/refresh_access_token",
                     params={"grant_type": "ig_refresh_token", "access_token": os.environ["IG_TOKEN"]},
                     timeout=60)
    cevap = r.json()
    if "access_token" not in cevap:
        raise RuntimeError(f"Token yenilenemedi: {cevap.get('error', cevap)}")
    print(cevap["access_token"])


# ---------------------------------------------------------------- giriş

# Instagram kullanıcı adı: görsellerde, kapaklarda ve bilgi sayfasında (takip düğmesi) bu yazar.
# Tek kaynak burası; ad değişirse yalnızca bu satır değişir (15 Ekim 2026: gumusagtr → gunlukgumus).
# Instagram'a kullanıcı adı sorulmaz (13 Ekim engelinden beri gereksiz istek yapılmıyor); GitHub'daki
# HESAP_ADI değişkeni artık okunmaz. HESAP_ADI ortam değişkeni yalnızca yerel denemeler içindir.
HESAP_VARSAYILAN = "gunlukgumus"


def hesap_adi():
    hesap = os.environ.get("HESAP_ADI", "").strip() or HESAP_VARSAYILAN
    return ("@" + hesap.lstrip("@")) if hesap else ""


def yasal_hazirla(cikti):
    """Profilde sabitlenecek yasal bilgilendirme: kapak + 4 sayfa, kaydırmalı görsel gönderi."""
    import yasal
    hesap = hesap_adi()
    damga = datetime.now(TR_SAAT).strftime("%Y%m%d-%H%M")
    toplam = len(yasal.SAYFALAR) + 1
    dosyalar = []
    for sayfa in range(toplam):
        jpg = cikti / f"yasal-{damga}-{sayfa + 1}.jpg"
        gorsel_uret("yasal", {"sayfa": sayfa, "toplam": toplam, "sayfalar": yasal.SAYFALAR,
                              "hesap": hesap, "guncelleme": yasal.GUNCELLEME}, jpg)
        dosyalar.append(jpg.name)
    if len(yasal.ACIKLAMA) > 2200:
        raise RuntimeError(f"Açıklama Instagram sınırını aşıyor ({len(yasal.ACIKLAMA)} > 2200 karakter)")
    (cikti / "meta.json").write_text(json.dumps({"tur": "yasal", "dosyalar": dosyalar, "aciklama": yasal.ACIKLAMA},
                                                ensure_ascii=False, indent=2), encoding="utf-8")
    (cikti / "index.html").write_text("<!doctype html><meta charset='utf-8'><title>Gümüş bot</title>"
                                      + "".join(f"<p><a href='{d}'>{d}</a></p>" for d in dosyalar), encoding="utf-8")
    print(yasal.ACIKLAMA)
    print(f"\nÜretilen dosyalar ({len(yasal.ACIKLAMA)} karakter açıklama):", *dosyalar, sep="\n")


# Rehber günü akışa giden: sesli Reels (Rıdvan, 16 Ekim 2026 23:4x: "Yerine geçsin" — salı/perşembe kaydırmalı
# gönderinin yerine kadın sesiyle seslendirilmiş Reels; hikâyeye giden rehber videosu müzikli kalır; cumartesi
# kısa Reels'i kaldırıldı). Reels üretilemezse aynı gün eski kaydırmalı gönderi gider. False: hep kaydırmalı.
REHBER_REELS = True


def bilgi_hazirla(cikti, konu=None):
    """Gümüş rehberi bölümü: sesli Reels (REHBER_REELS) ya da kapak + 3 sayfa kaydırmalı gönderi, ve aynı bölümün
    müzikli hikâye videosu. Fiyat verisi kullanmaz.

    konu verilmezse bugünün bölümü bilgi.takvim()'den seçilir; takvimde yoksa paylaşım atlanır.
    """
    import bilgi
    if not konu:
        bugun = datetime.now(TR_SAAT).date().isoformat()
        konu = bilgi.bugunun_bolumu()
        if not konu:
            print(f"::warning::Paylaşım atlandı: {bugun} için takvimde bilgi gönderisi yok")
            return
    if not 1 <= konu <= len(bilgi.BOLUMLER):
        raise RuntimeError(f"Konu 1-{len(bilgi.BOLUMLER)} arasında olmalı (verilen: {konu})")
    b = bilgi.BOLUMLER[konu - 1]
    sonraki = bilgi.BOLUMLER[konu]["baslik"] if konu < len(bilgi.BOLUMLER) else None
    hesap = hesap_adi()
    damga = datetime.now(TR_SAAT).strftime("%Y%m%d-%H%M")
    # Aynı bölümün 9:16 hikâye kareleri: hem müzikli hikâye videosu (REHBER_HIKAYE_OTOMATIK; "Rehber" öne çıkanı)
    # hem rehber günü Reels'i (REHBER_REELS; kareler kadın sesiyle okunur) bunlardan yapılır.
    plan = []
    hikaye_videolari = []
    try:
        hikayeler = rehber_hikaye_uret(cikti, konu, hesap, damga, plan=plan, reels_kapak=REHBER_REELS)
    except Exception as e:
        print(f"::warning::Rehber hikâye kareleri üretilemedi ({e}); hikâye ve Reels yok, kaydırmalı gidiyor.")
        hikayeler = []
    if hikayeler:
        try:
            hikaye_videolari = rehber_hikaye_videosu_uret(cikti, hikayeler, konu, damga)
        except Exception as e:
            print(f"::warning::Rehber hikâye videosu üretilemedi, gönderi hikâyesiz gidecek: {e}")
    reels = None
    if REHBER_REELS and hikayeler:
        try:
            reels = rehber_reels_tam_uret(cikti, konu, damga, hikayeler, plan)
        except Exception as e:
            print(f"::warning::Rehber Reels'i üretilemedi ({type(e).__name__}: {str(e)[:200]}); "
                  "bugün kaydırmalı gönderi gidiyor.")
            (cikti / f"bilgi{konu}-{damga}.mp4").unlink(missing_ok=True)
    (cikti / f"bilgi{konu}-{damga}-reels-son.jpg").unlink(missing_ok=True)   # site kartı yalnızca Reels videosuna girer
    dosyalar = []
    if reels:
        metin = bilgi.aciklama(konu, reels=True, ek=_reels_ek_satirlari(reels["seslendirme"]),
                               muzik=muzik_kunyesi())
    else:
        toplam = len(b["sayfalar"]) + 1
        for sayfa in range(toplam):
            jpg = cikti / f"bilgi{konu}-{damga}-{sayfa + 1}.jpg"
            gorsel_uret("bilgi", {"b": b, "no": konu, "sayfa": sayfa,
                                  "toplam_sayfa": toplam, "sonraki": sonraki, "seri": bilgi.SERI,
                                  "hesap": hesap}, jpg)
            dosyalar.append(jpg.name)
        metin = bilgi.aciklama(konu)
    if len(metin) > 2200:
        raise RuntimeError(f"Açıklama Instagram sınırını aşıyor ({len(metin)} > 2200 karakter)")
    meta = {"tur": "bilgi", "konu": konu, "hikayeler": hikayeler, "hikaye_videolari": hikaye_videolari,
            "aciklama": metin}
    if reels:
        sl = reels["seslendirme"]
        meta.update({"dosya": reels["dosya"], "kapak": reels["kapak"], "kapak_ms": 1000,
                     "seslendirme": sl["ses"] if sl else None, "ses_metni": sl["metin"] if sl else None})
        dosyalar = [reels["dosya"], reels["kapak"]]
    else:
        meta["dosyalar"] = dosyalar
    (cikti / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    (cikti / "index.html").write_text("<!doctype html><meta charset='utf-8'><title>Gümüş bot</title>"
                                      + "".join(f"<p><a href='{d}'>{d}</a></p>" for d in dosyalar), encoding="utf-8")
    print(metin)
    bicim = ("sesli Reels" if reels["seslendirme"] else "Reels, yalnızca müzik") if reels else "kaydırmalı"
    print(f"\nÜretilen dosyalar ({len(metin)} karakter açıklama; {bicim}):",
          *dosyalar, sep="\n")
    if hikayeler:
        print(f"Hikâye kareleri ({len(hikayeler)}):", *hikayeler, sep="\n")
    if hikaye_videolari:
        print(f"Hikâye videosu ({len(hikaye_videolari)}):", *hikaye_videolari, sep="\n")


def rehber_hikaye_uret(cikti, konu, hesap, damga, plan=None, reels_kapak=False):
    """Rehber bölümünün hikâye karelerini üretir (bot/rehber_hikaye.py); dosya adlarını döndürür."""
    import bilgi
    import rehber_hikaye
    b = bilgi.BOLUMLER[konu - 1]
    sonraki = bilgi.BOLUMLER[konu]["baslik"] if konu < len(bilgi.BOLUMLER) else None
    return rehber_hikaye.uret(b, konu, sonraki, bilgi.SERI, hesap, cikti, damga, plan=plan, reels_kapak=reels_kapak,
                              site=bilgi.SITE if reels_kapak else None)


def rehber_tam_seslendirmesi(konu, plan, cikti, site_karti=False):
    """Rehber günü Reels'i için bölümün tamamının kare kare seslendirmesi (bot/ses.py → rehber_seslendir). Kapalıysa
    ya da herhangi bir hata olursa None: Reels o gün yalnızca müzikle (hikâye videosu gibi) gider."""
    import bilgi
    import ses
    if not ses.SES_ACIK or os.environ.get("SES_KAPALI"):
        return None
    try:
        b = bilgi.BOLUMLER[konu - 1]
        sonraki = bilgi.BOLUMLER[konu]["baslik"] if konu < len(bilgi.BOLUMLER) else None
        metinler = ses.rehber_metinleri(konu, b, plan, sonraki, site_karti=site_karti)
        # Süre bütçesi (bot/butce.py): ses en geç kodlama payı kalınca biter; yetişmezse SesHatasi → yalnız müzik.
        return ses.rehber_seslendir(metinler, cikti, f"rehber{konu}",
                                    ses=os.environ.get("SES_ADI", "").strip() or ses.SES, deneme=_deneme_mi(),
                                    son_an=butce.seslendirme_son_ani())
    except Exception as e:
        print(f"::warning::Rehber seslendirmesi yapılamadı ({type(e).__name__}: {str(e)[:200]}); "
              "rehber Reels'i yalnızca müzikle gidiyor.")
        return None


def _rehber_reels_sesi(sure, wav):
    """Uzun rehber Reels'inin ses girdileri ve filtresi ([a]): müzik hikâye videosundaki gibi kendi üstüne bindirilerek
    uzatılır (döngü yerinde kesik duyulmasın), konuşmanın altında kısık çalar ve konuşurken ayrıca kısılır.
    Video girdisi 0. sırada."""
    kazanc = _ses_kazanci(wav)
    ses_zinciri = f"aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,volume={kazanc:.2f}dB"
    son = f"alimiter=limit=0.89,afade=t=out:st={sure - 1.5}:d=1.5[a]"
    muzik = muzik_yolu()   # #65: bu çalıştırmanın parçası (müzik havuzu)
    if not muzik.exists():
        print("Uyarı: assets/muzik.mp3 yok, rehber Reels'i yalnızca seslendirmeyle üretiliyor", file=sys.stderr)
        return ["-i", str(wav)], f"[1:a]{ses_zinciri},apad,{son}"
    girdi = ["-i", str(muzik), "-i", str(muzik), "-stream_loop", "-1", "-i", str(muzik), "-i", str(wav)]
    filtre = ("[1:a][2:a]acrossfade=d=2:c1=tri:c2=tri[m0];[m0][3:a]acrossfade=d=2:c1=tri:c2=tri,"
              "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,"
              f"volume={SESLI_MUZIK_SEVIYE},afade=t=in:d=0.5[m];"
              f"[4:a]{ses_zinciri},apad,asplit=2[v1][vs];"
              "[m][vs]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=450[md];"
              f"[md][v1]amix=inputs=2:duration=first:normalize=0,{son}")
    return girdi, filtre


# "Sesi açın" rozeti (Rıdvan, 17 Ekim 2026): sesli rehber Reels'inde videonun üst ortasında, kare içeriğinin üstündeki
# boşlukta (hikâye karelerinde üst 260 px yazısız) hareket eden hoparlör simgesi ve "Sesi açın". Yalnız sesliyse.
SES_ROZETI_Y = 140          # px, rozetin üst kenarı (1080×1920 karede)
SES_ROZETI_KARE = 36        # 1,2 sn'lik döngü, 30 fps
# Ortada büyük rozet (Rıdvan, 19 Ekim 2026 "onaylıyorum uygula"): üstteki rozet akışta görünmüyor (masaüstünde 4:5
# kırpmada kalıyor, telefon akışında "Orijinal ses" satırının altına biniyor). Videonun ilk saniyelerinde ekran
# kararır, rozet ortada büyük çıkar; sonra yalnız üstteki küçük rozet kalır. Video başa sarınca yine çıkar.
SES_ROZETI_ORTA_SN = 2.5    # sn, ortadaki büyük rozetin ekranda kaldığı süre
SES_ROZETI_ORTA_YAZI = 72   # px (üstteki 42)
SES_ROZETI_KARARTMA = 0.55  # ortadaki rozet varken zeminin kararması (0 = yok, 1 = siyah)
# Yapay zekâ sesi beyanı (yasal inceleme 25 Ekim 2026, 4. madde; Meta'nın gerçekçi yapay zekâ sesi etiketi, AB Yapay
# Zekâ Tüzüğü md. 50): üstteki rozetin yanında (videonun tamamı), ortadaki büyük rozetin altında (ilk saniyeler) küçük satır. Boş metin = satır yok.
SES_NOTU = "Seslendirme: yapay zekâ"


def _ses_rozeti_kareleri(klasor, yazi=42, opak=False, notu=None, yan=False):
    """Rozetin döngü karelerini saydam PNG olarak klasöre yazar; ffmpeg girdi deseni (rozet_%02d.png) döner.
    opak=True: rozetin zemini tam dolu (ortadaki büyük rozet; arkadaki yazı içinden görünmesin).
    notu: rozetin altındaki küçük satır (None = SES_NOTU); yan=True: satır rozetin sağında (üstteki küçük rozet)."""
    from jinja2 import Environment, FileSystemLoader
    from playwright.sync_api import sync_playwright
    env = Environment(loader=FileSystemLoader(str(SABLONLAR)), autoescape=True)
    gecici = SABLONLAR / "_ses_rozet.html"
    gecici.write_text(env.get_template("ses-rozet.html").render(yazi=yazi, opak=opak,
                                                                notu=SES_NOTU if notu is None else notu,
                                                                yan=yan),
                      encoding="utf-8")
    klasor = Path(klasor)
    klasor.mkdir(parents=True, exist_ok=True)
    try:
        with sync_playwright() as p:
            kwargs = {"executable_path": os.environ["CHROME_YOLU"]} if os.environ.get("CHROME_YOLU") else {}
            tarayici = p.chromium.launch(**kwargs)
            sayfa = tarayici.new_page(viewport={"width": 1080, "height": 300})
            sayfa.goto(gecici.as_uri())
            sayfa.evaluate("document.fonts.ready")
            sayfa.wait_for_timeout(200)
            kutu = sayfa.locator("#kutu").bounding_box()
            alan = {"x": kutu["x"], "y": kutu["y"], "width": math.ceil(kutu["width"] / 2) * 2,
                    "height": math.ceil(kutu["height"] / 2) * 2}
            for i in range(SES_ROZETI_KARE):
                sayfa.evaluate(f"window.kare({i / VIDEO_FPS:.4f})")
                sayfa.screenshot(path=str(klasor / f"rozet_{i:02d}.png"), clip=alan, omit_background=True)
            tarayici.close()
    finally:
        gecici.unlink(missing_ok=True)
    return str(klasor / "rozet_%02d.png")


def rehber_reels_tam_uret(cikti, konu, damga, hikayeler, plan):
    """Rehber Reels'i, rehber günü ve arşiv günü (Rıdvan, 17 Ekim 2026: "Tabii ki tamamının okunması gerekiyor"):
    ekranda hikâye videosunun büyük yazılı kareleri, kadın sesi her karenin yazısını okur, kare okuma bitince değişir; müzik altta kısık.
    Kapak, "Dokunun →" yazısı olmayan Reels kapağıdır. Ses alınamazsa kareler hikâye videosundaki sürelerle
    (kapak 3 sn, kare 6 sn) yalnızca müzikle döner. Dönüş: {"dosya", "kapak", "sure", "seslendirme"}."""
    import rehber_hikaye as rh
    cikti = Path(cikti)
    kareler = list(hikayeler)
    reels_kapak = f"bilgi{konu}-{damga}-reels-kapak.jpg"
    if (cikti / reels_kapak).exists():
        kareler[0] = reels_kapak
    # Son kare: site kartı (Rıdvan, 19 Ekim 2026: web sayfası tanıtımı). Çizilemediyse Reels onsuz gider.
    site_son = f"bilgi{konu}-{damga}-reels-son.jpg"
    site_karti = (cikti / site_son).exists()
    if site_karti:
        kareler.append(site_son)
    sl = rehber_tam_seslendirmesi(konu, plan, cikti, site_karti=site_karti)
    if sl and len(sl["kare_sn"]) != len(kareler):
        print(f"::warning::Rehber seslendirmesi kare sayısıyla uyuşmuyor ({len(sl['kare_sn'])} ≠ {len(kareler)}); "
              "rehber Reels'i yalnızca müzikle gidiyor.")
        sl = None
    mp4 = cikti / f"bilgi{konu}-{damga}.mp4"
    liste = cikti / f"_reels-{konu}-{damga}.txt"
    import tempfile
    rozet_klasoru = Path(tempfile.mkdtemp(prefix="ses-rozet-"))   # yayına çıkmasın diye çıktı klasörü dışında

    def yap(sl_):
        sureler = sl_["kare_sn"] if sl_ else [rh.kare_suresi(i) for i in range(len(kareler))]
        sure = round(sum(sureler), 2)
        satirlar = []
        for k, d in zip(kareler, sureler):
            satirlar += [f"file '{(cikti / k).resolve().as_posix()}'", f"duration {d}"]
        satirlar.append(f"file '{(cikti / kareler[-1]).resolve().as_posix()}'")   # concat: son kare yinelenir
        liste.write_text("\n".join(satirlar) + "\n", encoding="utf-8")
        ses_girdi, ses_filtre = _rehber_reels_sesi(sure, sl_["wav"]) if sl_ else _hikaye_sesi(sure)
        goruntu = f"[0:v]scale=1080:1920,fps={VIDEO_FPS},format=yuv420p[v]"
        rozet_girdi = []
        if sl_:   # sesliyse üst ortada "Sesi açın" rozeti (hareketli) + ilk saniyelerde ortada büyük rozet
            try:
                desen = _ses_rozeti_kareleri(rozet_klasoru / "ust", yan=True)
                rozet_girdi = ["-stream_loop", "-1", "-framerate", str(VIDEO_FPS), "-i", desen]
                r = 1 + ses_girdi.count("-i")
                goruntu = (f"[0:v]scale=1080:1920,fps={VIDEO_FPS}[zemin];[{r}:v]format=rgba[rozet];"
                           f"[zemin][rozet]overlay=x=(W-w)/2:y={SES_ROZETI_Y}:shortest=1")
                try:
                    orta = _ses_rozeti_kareleri(rozet_klasoru / "orta", yazi=SES_ROZETI_ORTA_YAZI, opak=True)
                    rozet_girdi += ["-stream_loop", "-1", "-framerate", str(VIDEO_FPS), "-i", orta]
                    acik = f"enable='lt(t,{SES_ROZETI_ORTA_SN})'"
                    goruntu += (f"[ust];[ust]drawbox=x=0:y=0:w=iw:h=ih:color=black@{SES_ROZETI_KARARTMA}:t=fill:{acik}"
                                f"[kara];[{r + 1}:v]format=rgba[orta];"
                                f"[kara][orta]overlay=x=(W-w)/2:y=(H-h)/2-40:{acik}:shortest=1")
                except Exception as e:
                    print(f"::warning::Ortadaki ses rozeti çizilemedi ({type(e).__name__}: {str(e)[:120]}); "
                          "yalnız üstteki rozet.")
                goruntu += ",format=yuv420p[v]"
            except Exception as e:
                rozet_girdi = []
                goruntu = f"[0:v]scale=1080:1920,fps={VIDEO_FPS},format=yuv420p[v]"
                print(f"::warning::Ses rozeti çizilemedi ({type(e).__name__}: {str(e)[:120]}); rozetsiz.")
        komut = [ffmpeg_yolu(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(liste), *ses_girdi,
                 *rozet_girdi, "-filter_complex", f"{goruntu};{ses_filtre}",
                 "-map", "[v]", "-map", "[a]", "-t", str(sure),
                 "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", str(VIDEO_FPS),
                 "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(mp4)]
        # Süre bütçesi (bot/butce.py; 4 Kasım 2026'da bu ffmpeg 15 dk takıldı, paylaşım kaçtı): sesli Reels kalan
        # bütçeyi kullanır; yalnız müzikli (yedek yol) bütçeden bağımsız sabit payını her durumda alır.
        if sl_:
            butce.ffmpeg_calistir(komut, "sesli rehber Reels'i")
        else:
            butce.ffmpeg_calistir(komut, "müzikli rehber Reels'i", sinir_sn=max(butce.kalan(), butce.YEDEK_FFMPEG_SN))
        return sure

    try:
        try:
            sure = yap(sl)
        except Exception as e:
            if not sl:
                raise
            print(f"::warning::Seslendirmeli rehber Reels'i üretilemedi ({type(e).__name__}: {str(e)[:200]}); "
                  "yalnızca müzikle gidiyor.")
            sl = None
            sure = yap(None)
    finally:
        import shutil
        liste.unlink(missing_ok=True)
        (cikti / site_son).unlink(missing_ok=True)                    # yalnızca videoya girer
        (cikti / f"_ses-rehber{konu}.wav").unlink(missing_ok=True)   # ara dosya yayına çıkmasın
        shutil.rmtree(rozet_klasoru, ignore_errors=True)
    if sl:
        print(f"Seslendirme: {sl['ses']} ({sl['model']}), {sure} sn, kareler {sl['kare_sn']}")
    return {"dosya": mp4.name, "kapak": kareler[0], "sure": sure, "seslendirme": sl}


def _hikaye_sesi(sure):
    """Rehber hikâye videosunun ses girdileri ve filtresi ([a] çıkışı). Depodaki müzik parçanın ilk 30 sn'si;
    hikâye videosu daha uzun olabildiği için parça düz döngüyle değil, kendi üstüne 2 sn bindirilerek
    uzatılır (döngü yerinde kesik duyulmasın). Müzik yoksa sessiz."""
    muzik = muzik_yolu()   # #65: bu çalıştırmanın parçası (müzik havuzu)
    if not muzik.exists():
        print("Uyarı: assets/muzik.mp3 yok, video müziksiz üretiliyor", file=sys.stderr)
        return ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"], "[1:a]aresample=44100[a]"
    girdi = ["-i", str(muzik), "-i", str(muzik), "-stream_loop", "-1", "-i", str(muzik)]
    filtre = ("[1:a][2:a]acrossfade=d=2:c1=tri:c2=tri[m];[m][3:a]acrossfade=d=2:c1=tri:c2=tri,"
              f"loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=in:d=0.5,afade=t=out:st={sure - 1.5}:d=1.5,"
              "aresample=44100[a]")
    return girdi, filtre


def rehber_hikaye_videosu_uret(cikti, hikayeler, konu, damga):
    """Rehber hikâye karelerinden müzikli 9:16 hikâye videosu üretir; dosya adlarını sırayla döndürür.

    Kapak 3 sn, diğer kareler 6 sn ekranda kalır (rehber_hikaye.KAPAK_SN / KARE_SN). Video 60 sn'yi
    aşacaksa kareler arasından eşit parçalara bölünür (rehber_hikaye.video_parcalari); müzik her
    parçada baştan başlar. Müzik yoksa (MUZIK_ANAHTAR tanımlı değil) video sessiz üretilir."""
    import rehber_hikaye as rh
    cikti = Path(cikti)
    videolar = []
    for i, parca in enumerate(rh.video_parcalari(len(hikayeler)), 1):
        sureler = [rh.kare_suresi(j) for j in parca]
        sure = sum(sureler)
        liste = cikti / f"_hikaye-video-{konu}-{i}.txt"
        satirlar = []
        for j, s in zip(parca, sureler):
            satirlar += [f"file '{(cikti / hikayeler[j]).resolve().as_posix()}'", f"duration {s}"]
        satirlar.append(f"file '{(cikti / hikayeler[parca[-1]]).resolve().as_posix()}'")   # concat: son kare yinelenir
        liste.write_text("\n".join(satirlar) + "\n", encoding="utf-8")
        mp4 = cikti / f"bilgi{konu}-{damga}-hikaye-video-{i}.mp4"
        ses, filtre = _hikaye_sesi(sure)
        komut = [ffmpeg_yolu(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(liste), *ses,
                 "-filter_complex", f"[0:v]scale=1080:1920,fps={VIDEO_FPS},format=yuv420p[v];{filtre}",
                 "-map", "[v]", "-map", "[a]", "-t", str(sure),
                 "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", str(VIDEO_FPS),
                 "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(mp4)]
        try:
            # Süre bütçesi (bot/butce.py): takılırsa SureAsimi; bilgi_hazirla hikâye videosuz devam eder.
            butce.ffmpeg_calistir(komut, f"rehber hikâye videosu {i}")
        finally:
            liste.unlink(missing_ok=True)
        videolar.append(mp4.name)
    return videolar


def hikaye_hazirla(cikti, konu):
    """Yalnızca rehber bölümünün hikâye kareleri (gönderi yok). Gönderisi önceden paylaşılmış bölümler
    için (1-2. bölüm 13 Ekim'de) ya da gönderiden sonraki hikâye paylaşımı yarıda kaldıysa."""
    import bilgi
    if not konu or not 1 <= konu <= len(bilgi.BOLUMLER):
        raise RuntimeError(f"hikaye türünde konu (bölüm no 1-{len(bilgi.BOLUMLER)}) verilmeli (verilen: {konu})")
    damga = datetime.now(TR_SAAT).strftime("%Y%m%d-%H%M")
    hikayeler = rehber_hikaye_uret(cikti, konu, hesap_adi(), damga)
    videolar = rehber_hikaye_videosu_uret(cikti, hikayeler, konu, damga)   # hikâyeye giden bunlar
    (cikti / "meta.json").write_text(json.dumps({"tur": "hikaye", "konu": konu, "hikayeler": hikayeler,
                                                 "hikaye_videolari": videolar},
                                                ensure_ascii=False, indent=2), encoding="utf-8")
    (cikti / "index.html").write_text("<!doctype html><meta charset='utf-8'><title>Gümüş bot</title>"
                                      + "".join(f"<p><a href='{d}'>{d}</a></p>" for d in videolar + hikayeler),
                                      encoding="utf-8")
    print(f"Rehber #{konu} hikâye kareleri ({len(hikayeler)}):", *hikayeler, sep="\n")
    print(f"Hikâye videosu ({len(videolar)}):", *videolar, sep="\n")


def _reels_ek_satirlari(seslendirme):
    """Rehber Reels'i açıklamasının uyarı satırından önceki ekleri: seslendirme notu."""
    import ses
    return [ses.ACIKLAMA_SATIRI] if seslendirme else []


def kisa_hazirla(cikti, konu):
    """Yalnız Reels: rehber bölümünün tamamını kare kare okuyan sesli Reels'i, kaydırmalı gönderi ve hikâye olmadan.

    Zamanlı: rehber arşivi günleri (bilgi.arsiv_takvim(); Rıdvan 17 Ekim 2026: sesli rehber Reels'inden önce yayımlanan
    #3–#5 birer kez; 19 Ekim 2026'dan beri haftalık rehber sırasında, çarşamba). Elle: Run workflow → tür: kisa, konu: <no>. Reels rehber günündekiyle aynıdır
    (rehber_reels_tam_uret; okuma kısaltılmaz); ses alınamazsa yalnızca müzikle gider. Reels hiç üretilemezse paylaşım
    atlanır: bölümün kaydırmalısı ve hikâye videosu zaten paylaşıldığı için yedek gönderi yok. (16 Ekim'e kadarki
    ~15–20 sn'lik kısa Reels biçimi kaldırıldı: Rıdvan, 17 Ekim 2026 "Tabii ki tamamının okunması gerekiyor".)"""
    import bilgi
    if not 1 <= konu <= len(bilgi.BOLUMLER):
        raise RuntimeError(f"Konu 1-{len(bilgi.BOLUMLER)} arasında olmalı (verilen: {konu})")
    cikti = Path(cikti)
    damga = datetime.now(TR_SAAT).strftime("%Y%m%d-%H%M")
    plan = []
    hikayeler = []
    try:
        hikayeler = rehber_hikaye_uret(cikti, konu, hesap_adi(), damga, plan=plan, reels_kapak=True)
        reels = rehber_reels_tam_uret(cikti, konu, damga, hikayeler, plan)
    except Exception as e:
        print(f"::warning::Paylaşım atlandı: rehber #{konu} Reels'i üretilemedi ({type(e).__name__}: {str(e)[:200]})")
        for f in hikayeler + [f"bilgi{konu}-{damga}-reels-kapak.jpg", f"bilgi{konu}-{damga}-reels-son.jpg",
                              f"bilgi{konu}-{damga}.mp4"]:
            (cikti / f).unlink(missing_ok=True)
        return
    for f in hikayeler:   # kareler yalnızca videoya girdi; hikâye bu türde paylaşılmaz
        if f != reels["kapak"]:
            (cikti / f).unlink(missing_ok=True)
    sl = reels["seslendirme"]
    metin = bilgi.aciklama(konu, reels=True, ek=_reels_ek_satirlari(sl), muzik=muzik_kunyesi())
    if len(metin) > 2200:
        raise RuntimeError(f"Açıklama Instagram sınırını aşıyor ({len(metin)} > 2200 karakter)")
    meta = {"tur": "kisa", "konu": konu, "dosya": reels["dosya"], "kapak": reels["kapak"], "kapak_ms": 1000,
            "aciklama": metin, "seslendirme": sl["ses"] if sl else None, "ses_metni": sl["metin"] if sl else None}
    (cikti / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    (cikti / "index.html").write_text("<!doctype html><meta charset='utf-8'><title>Gümüş bot</title>"
                                      + "".join(f"<p><a href='{d}'>{d}</a></p>" for d in (reels["dosya"], reels["kapak"])),
                                      encoding="utf-8")
    print(metin)
    print(f"\nÜretilen dosyalar ({len(metin)} karakter açıklama; "
          f"{'sesli Reels' if sl else 'Reels, yalnızca müzik'}, {reels['sure']} sn):", reels["dosya"], reels["kapak"],
          sep="\n")


def _zaman_coz(zaman):
    """MetalCharts zaman damgası (ISO metin ya da epoch sn/ms) → UTC datetime; çözülemezse None."""
    from datetime import timezone
    try:
        if isinstance(zaman, (int, float)) or (isinstance(zaman, str) and zaman.strip().isdigit()):
            sayi = float(zaman)
            return datetime.fromtimestamp(sayi / 1000 if sayi > 1e11 else sayi, tz=timezone.utc)
        if isinstance(zaman, str) and zaman.strip():
            z = datetime.fromisoformat(zaman.strip().replace("Z", "+00:00"))
            return z if z.tzinfo else z.replace(tzinfo=timezone.utc)
    except (ValueError, OverflowError, OSError):
        pass
    return None


def kapanis_fiyati(ecb):
    """Pazar yorumu için o anki son fiyat (1 MetalCharts isteği): (tarih, kayıt) ya da None.

    Hafta sonu piyasa kapalı olduğu için bu, haftanın kapanış fiyatıdır (cuma New York kapanışı ≈
    cumartesi 00:00 TR); cuma 20:00 kaydından sonraki saatleri de kapsar. Kayıt dosyasına yazılmaz,
    yalnızca yorumda kullanılır (günlük ve haftalık paylaşımlar 20:00 kayıtlarıyla tutarlı kalsın).
    Deneme çalıştırmasında istek atılmaz: botun son kaydı kullanılır (yorum zaten o yola düşer).
    """
    if _deneme_mi():
        print("Deneme: kapanış fiyatı için MetalCharts'a istek atılmadı; botun son kaydı kullanılacak.")
        return None
    try:
        metal = metal_fiyatlari()
    except Exception as e:
        print(f"::warning::Kapanış fiyatı alınamadı ({e}); botun son kaydı kullanılacak")
        return None
    simdi = datetime.now(TR_SAAT)
    zaman = _zaman_coz(metal["XAG"].get("zaman"))
    gun = zaman.date() if zaman else simdi.date()        # UTC tarihi: cuma 21:00 UTC kapanışı cumaya düşer
    gun = min(gun, simdi.date())
    while gun.weekday() >= 5:
        gun -= timedelta(days=1)
    if (simdi.date() - gun).days > 4:
        print(f"::warning::MetalCharts fiyatı eski ({zaman}); botun son kaydı kullanılacak")
        return None
    kur_gunu = max(d for d in ecb if d <= gun)
    gumus, altin, dolar = metal["XAG"]["fiyat"], metal["XAU"]["fiyat"], ecb[kur_gunu]
    saat = "kapanış" if simdi.weekday() >= 5 else simdi.strftime("%H:%M")
    print(f"Son fiyat alındı ({gun:%d.%m.%Y} {saat}): ons gümüş {gumus} $, ons altın {altin} $")
    return gun, {"saat": saat, "gumus": gumus, "altin": altin, "dolar": dolar,
                 "kur_tarihi": kur_gunu.isoformat(), "gram": gumus * dolar / ONS_GRAM}


_ONCEKI_YORUM_BASLIK = "Haftalık gümüş görünümü |"


def onceki_yorum(bugun):
    """Instagram'daki bir önceki pazar yorumunun yönleri: {"tarih": date, "kisa": {"yon", "guc"}, "orta": {…}}
    ya da None. Açıklamadaki vade satırlarından okunur ("Kısa vade (1–4 hafta): ▼ Düşüş ağır basıyor (orta eğilim) · …").
    SPK III-37.1 md. 78/2-c için (25 Ekim 2026 yasal denetimi): yön değişirse değişiklik, gerekçesi ve önceki yorumun
    tarihi yazılır. Bugünkü ya da daha yeni gönderi sayılmaz. Anahtar yoksa ya da istek başarısızsa None (uyarıyla)."""
    import re
    import yorum
    if not os.environ.get("IG_TOKEN"):
        return None
    try:
        cevap = _istek("GET", "me/media", fields="caption,timestamp", limit=25)
    except Exception as e:
        print(f"::warning::Önceki pazar yorumu okunamadı ({type(e).__name__}: {str(e)[:150]}); "
              "yön değişikliği satırı bu hafta yazılmayacak.")
        return None
    adlar = {v["ad"]: v["anahtar"] for v in yorum.VADELER}
    # Eski ("hafif/orta/belirgin eğilim") ve yeni ("zayıf/orta güçte/güçlü işaret", 28 Ekim 2026) etiketlerin ikisi de okunur
    guc = {"hafif": "zayıf", "orta": "orta", "belirgin": "belirgin",
           "zayıf işaret": "zayıf", "orta güçte işaret": "orta", "güçlü işaret": "belirgin"}
    desen = re.compile(r"^(\w+ vade) \([^)]*\): [▲▼] (\w+) ağır basıyor "
                       r"\((?:(hafif|orta|belirgin) eğilim|(zayıf işaret|orta güçte işaret|güçlü işaret))\)", re.M)
    adaylar = []
    for m in cevap.get("data", []):
        metin = m.get("caption") or ""
        if not metin.startswith(_ONCEKI_YORUM_BASLIK) or not m.get("timestamp"):
            continue
        gun = datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(TR_SAAT).date()
        if gun >= bugun:
            continue
        yonler = {adlar[a]: {"yon": y.lower(), "guc": guc[g1 or g2]} for a, y, g1, g2 in desen.findall(metin)
                  if a in adlar}
        if yonler:
            adaylar.append((gun, yonler))
    if not adaylar:
        print("Bilgi: Instagram'da önceki pazar yorumu bulunamadı; yön değişikliği satırı yok.")
        return None
    gun, yonler = max(adaylar, key=lambda a: a[0])
    print(f"Önceki pazar yorumu: {gun.isoformat()} · " + ", ".join(f"{k} {x['yon']}" for k, x in yonler.items()))
    return {"tarih": gun, **yonler}


def hafta_araligi(bugun):
    """Pazar yorumunun haftası, pazartesi–cuma: "26–30 Ekim" ya da ay değişiyorsa "29 Eylül – 3 Ekim"."""
    pzt = bugun - timedelta(days=bugun.weekday())
    cum = pzt + timedelta(days=4)
    if pzt.month == cum.month:
        return f"{pzt.day}–{cum.day} {AYLAR[cum.month - 1]}"
    return f"{pzt.day} {AYLAR[pzt.month - 1]} – {cum.day} {AYLAR[cum.month - 1]}"


def yorum_hazirla(cikti, ornek):
    """Pazar yapay zekâ yorumu: kapak + kısa ve orta vade (Rıdvan, 17 Ekim 2026; uzun vade kalıcı olarak yok) +
    haber taraması yapılabildiyse "Haftanın gelişmeleri" (Rıdvan, 30 Ekim 2026): kaydırmalı 4 görsel, taramasız 3.
    Ayrıntı: bot/yorum.py

    Pazar sabahı bütün verilerle şekillenir: botun günlük kayıtları, o anki (haftanın kapanış)
    fiyatı, 13 aylık dolar/TL, varsa MetalCharts geçmişi ve web aramasıyla derlenen haftanın haberleri.
    """
    import yorum
    bugun = datetime.now(TR_SAAT).date()
    kapanis = None
    if ornek:
        bugun += timedelta(days=(6 - bugun.weekday()) % 7)   # örnekte bu haftanın pazarı gibi
        if os.environ.get("ORNEK_GUN", "").strip():          # örnek önizlemede başka bir pazar
            bugun = date.fromisoformat(os.environ["ORNEK_GUN"].strip())
        kayitlar, ecb = yorum.ornek_veri(bugun)
        kayitlar[max(kayitlar)]["saat"] = "kapanış"
        kapanis = max(kayitlar)
        metal, kaynak_notu = None, "yalnızca botun kendi günlük kayıtları"
    else:
        if not os.environ.get("ANTHROPIC_API_KEY", "").strip():
            raise VeriYok("ANTHROPIC_API_KEY tanımlı değil (GitHub → Settings → Secrets and variables → Actions).")
        kayitlar = {date.fromisoformat(k): v for k, v in gecmis_oku().items()}
        son_hafta = [d for d in kayitlar if d >= bugun - timedelta(days=10)]
        if len(son_hafta) < 2:
            raise VeriYok(f"Son 10 günde yeterli günlük kayıt yok ({len(son_hafta)} gün); yorum yazılamaz.")
        ecb = ecb_gecmisi()
        son = kapanis_fiyati(ecb)
        if son:
            kapanis, kayitlar[son[0]] = son[0], son[1]
        metal = metal_gecmisi()
        kaynak_notu = ("MetalCharts 1 yıllık günlük geçmiş + botun günlük kayıtları" if metal
                       else "yalnızca botun kendi günlük kayıtları (geçmiş kısa olabilir)")
        if kapanis:
            kaynak_notu += "; son değer pazar günü alınan güncel fiyat"
    seri = yorum.seri_kur(kayitlar, ecb, metal)
    ist = yorum.vade_istatistikleri(seri, ecb)
    aktif = yorum.VADELER   # kısa ve orta vade (uzun vade 17 Ekim 2026'da kalıcı olarak kaldırıldı)
    ist = {v["anahtar"]: ist[v["anahtar"]] for v in aktif}

    if ornek:
        gelismeler, yz = yorum.ORNEK_GELISMELER, json.loads(json.dumps(yorum.ORNEK_YORUM))
        onceki = {"tarih": bugun - timedelta(days=7), **yorum.ORNEK_ONCEKI}
        hatalar = yorum.denetle(yz, gelismeler, aktif, onceki)
        haber_hatalari, yz["haberler"] = yorum.haberler_ayikla(yorum.ORNEK_HABERLER, gelismeler)
        if hatalar or haber_hatalari:
            raise RuntimeError(f"Örnek yorum denetimden geçmedi: {hatalar + haber_hatalari}")
        yz = yorum.degisim_temizle(yz, onceki, aktif)
    else:
        onceki = onceki_yorum(bugun)
        gelismeler = yorum.haftanin_gelismeleri(bugun)
        if gelismeler is None and os.environ.get("ANTHROPIC_API_KEY", "").strip():
            # 14 Ekim 2026 denemesi: tarama bir kez kaynaksız döndü, hemen ardından düzgün çalıştı. Bir kez daha dene
            # (~6 sent); yine olmazsa yorum yalnızca fiyat ve kur verileriyle yazılır (açıklamada belirtilir).
            print("Haber taraması bir kez daha deneniyor.")
            gelismeler = yorum.haftanin_gelismeleri(bugun)
        yz = yorum.yz_yorum(yorum.model_girdisi(seri, ecb, ist, bugun, kaynak_notu, gelismeler,
                                                kapanis=kapanis == max(seri), onceki=onceki),
                            gelismeler, onceki=onceki)
        if yz is None:
            raise VeriYok("ANTHROPIC_API_KEY tanımlı değil (GitHub → Settings → Secrets and variables → Actions).")
    # "Haftanın gelişmeleri" sayfası (Rıdvan, 30 Ekim 2026): haber taraması yoksa ya da maddeler denetimden geçmediyse
    # liste boş, sayfa çıkmaz. Vade sözlüğünden ayrı tutulur (açıklama, seslendirme ve Reels yalnızca vadeleri kullanır).
    haberler = yz.pop("haberler", None) or []

    son_gun = max(seri)
    son = seri[son_gun]
    _, hafta_once = yorum._deger_once(seri, son_gun - timedelta(days=7))
    if hafta_once is None:
        hafta_once = seri[min(seri)]
    ilk = min(seri)
    hesap = hesap_adi()
    saat = son.get("saat")
    veri_ani = f"{son_gun.day} {AYLAR[son_gun.month - 1]} {GUNLER[son_gun.weekday()]}"
    if saat == "kapanış":
        veri_ani += " kapanışı"
    elif saat:
        veri_ani += f" {saat}"

    def hucre(ad, yuzde):
        return {"ad": ad, "deg": None if yuzde is None else degisim(1 + yuzde / 100, 1)}

    vadeler = []
    for v in aktif:
        x = ist[v["anahtar"]]
        not_ = ""
        if not x["veri_yeterli"]:
            not_ = (f"Gram ve ons için {v['etiket'].lower()} kayıt henüz yok · kayıtlar "
                    f"{ilk.day} {AYLAR[ilk.month - 1]} {ilk.year}'de başladı")
        elif x["kisa_kayit"]:
            not_ = f"Kayıtlar {ilk.day} {AYLAR[ilk.month - 1]}'de başladığı için {x['etiket'].lower()}"
        # Yön değiştiyse önceki yorum (SPK md. 78/2-c; 25 Ekim 2026): görselde AĞIR BASAN altında, açıklamada, sesli okumada
        degisti = yorum.yon_degisti(yz, onceki, v["anahtar"]) and (yz[v["anahtar"]].get("degisim") or "").strip()
        vadeler.append({**v, "etiket": x["etiket"], "not": not_, "yorum": yz[v["anahtar"]],
                        "onceki": ({"yon": onceki[v["anahtar"]]["yon"], "guc": onceki[v["anahtar"]]["guc"],
                                    "tarih_metni": f"{onceki['tarih'].day} {AYLAR[onceki['tarih'].month - 1]}"}
                                   if degisti else None),
                        "hucreler": [hucre("Gram gümüş", x["gram"]), hucre("Ons gümüş", x["ons"]),
                                     hucre("Dolar/TL", x["dolar"])]})
    veri = {
        "tarih": f"{bugun.day} {AYLAR[bugun.month - 1]} {bugun.year}",
        "gun": GUNLER[bugun.weekday()],
        "gram": tr_sayi(son["gram"], 2),
        "gram_deg": degisim(son["gram"], hafta_once["gram"]),
        "veri_ani": veri_ani,
        "veri_tarihi": f"{son_gun:%d.%m.%Y}",
        "kur_tarihi_tam": f"{max(d for d in ecb if d <= son_gun):%d.%m.%Y}",
        "vadeler": vadeler,
        "hesap": hesap,
        "dayanak": "Fiyat ve kur verileri + haftanın haberleri" if gelismeler else "Fiyat ve kur verileri",
        # Görselde MetalCharts kaynağı (yasal inceleme 10, 28 Ekim 2026: ücretsiz planda görünür bağlantı şartı)
        "kaynak_metal": KAYNAK_METAL,
        "baslik": yorum.vade_basligi(aktif),   # "Kısa ve orta vade"
        "haberler": haberler,
        "hafta_araligi": hafta_araligi(bugun),
        "site_satiri": yorum.SITE_GORSEL,   # #48: kaydırmalının son sayfası ve sesli Reels'in kapanışı
    }
    veri["sayfa_sayisi"] = len(vadeler) + 1 + (1 if haberler else 0)

    damga = datetime.now(TR_SAAT).strftime("%Y%m%d-%H%M")
    dosyalar = []
    for sayfa in range(veri["sayfa_sayisi"]):
        jpg = cikti / f"yorum-{damga}-{sayfa + 1}.jpg"
        gorsel_uret("yorum", {**veri, "sayfa": sayfa, "toplam": veri["sayfa_sayisi"]}, jpg)
        dosyalar.append(jpg.name)
    kaynaklar = _kaynak_satirlari(veri).replace(f"\nMüzik: {muzik_kunyesi()}", "")
    metin = yorum.aciklama(veri, yz, kaynaklar, gelismeler, oy_gunu=yorum.oy_gunu_mu(bugun, gelismeler))
    reels = yorum_reels_uret(cikti, veri, metin, damga) if YORUM_REELS else None
    (cikti / "meta.json").write_text(json.dumps({"tur": "yorum", "dosyalar": dosyalar, "aciklama": metin,
                                                 "reels": reels,
                                                 "yorum": yz, "haberler": haberler, "istatistik": ist,
                                                 "gelismeler": gelismeler,
                                                 "son_veri": {"tarih": son_gun, **son},
                                                 # Sitedeki ayrıntılı pazar sayfası (bot/pazar_sayfa.py; 16 Kasım 2026)
                                                 "sayfa": {"tarih": bugun, "veri_ani": veri_ani, "gram": veri["gram"],
                                                           "gram_deg": veri["gram_deg"],
                                                           "onceki": {v["anahtar"]: v["onceki"] for v in vadeler
                                                                      if v["onceki"]}}},
                                                ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    if gelismeler:
        print("Haftanın gelişmeleri (yapay zekâ özeti, web araması):\n" + gelismeler["metin"] + "\n")
    (cikti / "index.html").write_text("<!doctype html><meta charset='utf-8'><title>Gümüş bot</title>"
                                      + "".join(f"<p><a href='{d}'>{d}</a></p>" for d in dosyalar), encoding="utf-8")
    print(metin)
    print(f"\nÜretilen dosyalar ({len(metin)} karakter açıklama):", *dosyalar,
          *([reels["dosya"], reels["kapak"]] + ([reels["hikaye_dosya"]] if reels.get("hikaye_dosya") else [])
            if reels else []), sep="\n")


# Pazar yorumunun Reels'i (Rıdvan, 15 Ekim 2026 21:25: "Reels bence şart"; 21:53: "Reels'te düzgün bir pazar
# analizi videosu olmalı. Zaten 4 sayfa. Süre biraz uzun olabilir"): kaydırmalı gönderinin sayfaları sırayla,
# 9:16 ekranı dolduran bir video (kapak → kısa → orta vade → haftanın gelişmeleri; uzun vade 17 Ekim 2026'da
# kaldırıldı, haber sayfası 9 Kasım 2026'da eklendi: Rıdvan "Sesli olan bölümde 4 sayfa olsun"). Kaydırmalıyla AYNI çalıştırmada,
# gönderiden hemen sonra paylaşılır ve aynı video hikâyeye de konur. Reels üretilemez ya da paylaşılamazsa
# kaydırmalı gönderi yine gider (yalnızca uyarı). Kapatmak için False.
YORUM_REELS = True
# Pazar hikâyesi kaldırıldı (Rıdvan, 25 Ekim 2026 11:55: "Hikayeyi kaldıralım"): pazar yorumu kaydırmalı + sesli Reels,
# günlük sınırda 2 sayılır. Hikâyenin 24 sn müzikli videosu yine üretilir (ses alınamazsa Reels o videoyla gider).
PAZAR_HIKAYE = False
# Zamanlı pazar yorumunu duraklatır (Rıdvan, 25 Ekim 2026 08:49: "pazar yorumunu duraklatalım şimdilik. Düzenlemeleri
# yaptıktan sonra pazar yorumu çıksın."; 25 Ekim yasal denetiminin pazar yorumu düzeltmeleri bitene kadar). Yalnız zamanlı
# çalıştırma atlanır; elle Run workflow → tür: yorum (onaydan sonra) normal çalışır. Düzenlemeler main'e alınınca False.
YORUM_DURAKLAT = False
# Rıdvan 21:59: "3 sn giriş 6 sn sayfalar"; 22:05: "Giriş çok kısa oldu. Hepsi 8 saniye olsun".
# Müzikli sürümde sahne sayısı vadelere göre: kapak + vade başına YORUM_REELS_SAHNELER[0] sn (kısa ve orta vade: 24 sn).
YORUM_REELS_SAHNELER = (8, 8, 8)   # sn: kapak, kısa, orta vade (toplam 24 sn)
# "Haftanın gelişmeleri" sahnesi (Rıdvan, 9 Kasım 2026: "Sesli olan bölümde 4 sayfa olsun"): kaydırmalının 4. sayfası
# Reels'e de girer ve okunur. Yalnız müzikli (yedek) sürümde 3–5 maddelik sayfa 8 sn'de okunamaz; bu sahne 12 sn.
# Haber sayfası yoksa (tarama başarısız) sahne de yok: Reels eskisi gibi 3 sayfa.
YORUM_REELS_HABER_SN = 12


# Pazar Reels'i sesli (Rıdvan, 17 Ekim 2026: "Pazar günü analiz sesli olsun"; Gemini erkek sesi, analizin TAMAMI):
# analizi Claude yazar, ses ekrandaki metnin tamamını sahne sahne okur (bot/yorum.py → seslendirme_parcalari),
# her sahne sesi kadar sürer (1,5 kat hızla ~1,5 dk) ve sonda kapanış sahnesi gelir. Ses seçilmediyse (ses.YORUM_SES None),
# kapalıysa ya da herhangi bir hatada Reels 24 sn ve yalnızca müzikle gider. Hikâyeye her zaman 24 sn'lik
# müzikli video gider (hikâye en çok 60 sn; rehberdeki gibi). Kapatmak için False.
YORUM_SESLI = True


def _yorum_zamanlari(parcalar, sl, sureler):
    """Sahne öğelerinin belirme anı (sahne süresinin oranı): her öğe kendi cümlesi okunmaya başlarken belirir.
    Konuşma süresi sahnedeki harf sayısına göre paylaştırılır (tek okuma, parça parça süre yok)."""
    import ses
    zaman = []
    for sahne, konusma, d in zip(parcalar, sl["parca_sn"], sureler):
        toplam = sum(len(m) for _, m in sahne) or 1
        bas, g = 0, {}
        for ad, m in sahne:
            g[ad] = round(max(0.0, ses.KARE_ON + konusma * bas / toplam - 0.25) / d, 4)
            bas += len(m) + 1
        zaman.append(g)
    return zaman


def yorum_seslendirmesi(veri, cikti):
    """Pazar Reels'inin erkek sesi seslendirmesi: (parçalar, sonuç) ya da None (o hafta sessiz Reels)."""
    import ses
    import yorum
    # SES_ADI: yalnız paylaşmayan elle denemede (paylas.yml → ses girdisi); ses seçilmeden önizleme için de
    ad = os.environ.get("SES_ADI", "").strip() or ses.YORUM_SES
    if not YORUM_SESLI or not ses.SES_ACIK or not ad or os.environ.get("SES_KAPALI"):
        return None
    try:
        parcalar = yorum.seslendirme_parcalari(veri)
        metinler = [ses._cumle(ses.okunur(" ".join(m for _, m in sahne))) for sahne in parcalar]
        # sahneler: kapak, vadeler, varsa haber sayfası (vade gibi en az 10 sn), kapanış
        # son_an: süre bütçesi (bot/butce.py); ses yetişmezse SesHatasi → 24 sn müzikli Reels.
        orta = len(parcalar) - 2
        sl = ses.rehber_seslendir(metinler, cikti, "yorum", ses=ad,
                                  uslup=ses.USLUP_ERKEK, en_uzun=ses.YORUM_EN_UZUN,
                                  en_az=[ses.YORUM_EN_AZ[0]] + [ses.YORUM_EN_AZ[1]] * orta + [ses.YORUM_EN_AZ[-1]],
                                  deneme=_deneme_mi(), son_an=butce.seslendirme_son_ani())
        return parcalar, sl
    except Exception as e:
        print(f"::warning::Pazar seslendirmesi yapılamadı ({type(e).__name__}: {str(e)[:200]}); "
              "pazar Reels'i yalnızca müzikle gidiyor.")
        return None


IG_SINIR = 2200
# Sığdırma hedefi biraz altında: Instagram'ın sayımı bizimkinden birkaç karakter farklı olabilir (25 Ekim 2026).
IG_HEDEF = 2180


def ig_uzunluk(metin):
    """Instagram'ın saydığı uzunluk (UTF-16 birimi; emoji 2 sayılır). Sınır 2200."""
    return len(metin.encode("utf-16-le")) // 2


def aciklama_sigdir(metin, sinir=IG_HEDEF):
    """Açıklama sınırı aşarsa "Haber kaynakları" satırındaki alan adlarını sondan azaltır ("ve N kaynak daha").
    25 Ekim 2026: pazar Reels'inin açıklaması 2213 karakterle reddedildi (kaydırmalı gönderi 2189 ile geçti)."""
    import re
    if ig_uzunluk(metin) > sinir:   # önce Reels'in uzun yönlendirme satırı kısalır
        metin = re.sub(r"Yorumun \d+ sayfası profildeki kaydırmalı gönderide de var →",
                       "Sayfalar profildeki kaydırmalı gönderide →", metin)
    desen = re.compile(r"Haber kaynakları \(web araması\): ([^\n]*)")
    while ig_uzunluk(metin) > sinir:
        m = desen.search(metin)
        if not m:
            break
        satir = m.group(1)
        ek = re.search(r" ve (\d+) kaynak daha$", satir)
        fazla = int(ek.group(1)) if ek else 0
        alanlar = (satir[:ek.start()] if ek else satir).split(", ")
        if len(alanlar) <= 1:
            break
        alanlar.pop()
        metin = metin[:m.start(1)] + ", ".join(alanlar) + f" ve {fazla + 1} kaynak daha" + metin[m.end(1):]
    return metin


# Telif satırı (Rıdvan, 5 Kasım 2026: "Herkesin görebileceği ve kaçıramayacağı her yere ekle." · önizleme "Üçü de
# uygun"): Instagram'a giden her açıklamada etiketlerin hemen üstünde. Paylaşım katmanında eklenir, böylece bütün
# türler (ve ileride eklenecekler) kendiliğinden alır. Sınıra sığmazsa önce haber kaynakları kısalır; yine sığmazsa
# satır eklenmez ve uyarı çıkar (paylaşım hiçbir zaman bu yüzden durmaz).
ACIKLAMA_TELIF = "© Günlük Gümüş · Tüm hakları saklıdır, izinsiz kullanılamaz."


def aciklama_telif(metin):
    if not metin or ACIKLAMA_TELIF in metin:
        return metin
    satirlar = metin.rstrip("\n").split("\n")
    if satirlar[-1].lstrip().startswith("#"):
        govde = "\n".join(satirlar[:-1]).rstrip()
        yeni = (f"{govde}\n\n" if govde else "") + f"{ACIKLAMA_TELIF}\n{satirlar[-1]}"
    else:
        yeni = metin.rstrip() + "\n\n" + ACIKLAMA_TELIF
    if ig_uzunluk(yeni) > IG_HEDEF:
        yeni = aciklama_sigdir(yeni)
    if ig_uzunluk(yeni) > IG_SINIR:
        print(f"::warning::Telif satırı açıklamaya sığmadı ({ig_uzunluk(yeni)} > {IG_SINIR}); satırsız paylaşılıyor.")
        return metin
    return yeni


def _yorum_sesli_metin(metin):
    """Açıklamaya seslendirme notu (uyarıdan önce). Sınır aşılırsa haber kaynakları kısaltılır; yine aşarsa not eklenmez."""
    import ses
    ek = ses.ACIKLAMA_SATIRI + "\n\n"
    yeni = metin.replace("Uyarı: ", ek + "Uyarı: ", 1) if "Uyarı: " in metin else metin + "\n\n" + ses.ACIKLAMA_SATIRI
    yeni = aciklama_sigdir(yeni)
    return yeni if ig_uzunluk(yeni) <= IG_SINIR else aciklama_sigdir(metin)


def pazar_reels_tekrar(cikti):
    """Paylaşılamayan pazar Reels'ini (ve hikâyesini) aynı videoyla yeniden gönderir; yorum yeniden yazılmaz.
    Dosyalar depodaki tekrar/ klasöründe: o günkü üretimin meta.json'u + Reels videosu, kapak, hikâye videosu
    (Claude ilgili çalıştırmanın onizleme-yorum eserinden koyar). Elle: Run workflow → tür: yorum, konu: reels-tekrar,
    deneme: false. Açıklama sınıra sığdırılır."""
    import shutil
    kaynak = KOK / "tekrar"
    meta = json.loads((kaynak / "meta.json").read_text(encoding="utf-8"))
    r = dict(meta["reels"])
    for anahtar in ("dosya", "kapak", "hikaye_dosya"):
        if r.get(anahtar):
            shutil.copy(kaynak / r[anahtar], cikti / r[anahtar])
    r["aciklama"] = _yorum_sesli_metin(aciklama_sigdir(r["aciklama"])) if r.get("seslendirme") else aciklama_sigdir(r["aciklama"])
    if ig_uzunluk(r["aciklama"]) > IG_SINIR:
        raise RuntimeError(f"Reels açıklaması sığmadı ({ig_uzunluk(r['aciklama'])} > {IG_SINIR})")
    (cikti / "meta.json").write_text(json.dumps({"tur": "yorum", "reels_tekrar": True, "reels": r},
                                                ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Pazar Reels'i yeniden gönderilecek: {r['dosya']} ({ig_uzunluk(r['aciklama'])} karakter açıklama)")
    print(r["aciklama"])


def yorum_reels_uret(cikti, veri, metin, damga):
    """Pazar Reels'inin videosu, kapağı ve açıklaması. Hata verirse None (kaydırmalı gönderi etkilenmez).
    Sesliyse Reels uzun sesli video, hikâye müzikli kısa video ("hikaye_dosya"). Sahneler kaydırmalının
    sayfalarıyla aynı: kapak, vadeler, varsa "Haftanın gelişmeleri" (9 Kasım 2026), sesli sürümde sonda kapanış."""
    haberli = bool(veri.get("haberler"))
    sahneler_ = ([YORUM_REELS_SAHNELER[0]] * (len(veri["vadeler"]) + 1)   # kapak + vadeler, 8'er sn
                 + ([YORUM_REELS_HABER_SN] if haberli else []))
    sure = sum(sahneler_)
    muzikli = {**veri, "sahne_sureleri": sahneler_}
    try:
        mp4 = cikti / f"yorum-reels-{damga}.mp4"
        if not hareketli_video_uret("yorum-reels", muzikli, mp4, sure=sure):
            raise RuntimeError("şablonda hareket yok")
        kapak = cikti / f"kapak-yorum-reels-{damga}.jpg"
        gorsel_uret("yorum-reels", muzikli, kapak)
    except Exception as e:
        print(f"::warning::Pazar Reels'i üretilemedi ({type(e).__name__}: {e}); yalnızca kaydırmalı gönderi gidecek.")
        return None
    # Açıklama kaydırmalıyla aynı (uyarılar, kaynaklar, etiketler); yalnızca "kaydırın" satırı profile yönlendirir.
    reels_metin = aciklama_sigdir(metin.replace("Ayrıntılar görsellerde, kaydırın →",
                                f"Yorumun {veri.get('sayfa_sayisi') or len(veri['vadeler']) + 1} sayfası profildeki kaydırmalı gönderide de var →"))
    # Yedek kapak anı: kapak sahnesinin bütün öğeleri görünürken (kapak sahnesinin sonundan 1 sn önce)
    sonuc = {"dosya": mp4.name, "kapak": kapak.name, "kapak_ms": int((sahneler_[0] - 1) * 1000),
             "aciklama": reels_metin, "seslendirme": None}
    sesli = yorum_seslendirmesi(veri, cikti)
    if sesli:
        parcalar, sl = sesli
        sureler = sl["kare_sn"]
        zaman = _yorum_zamanlari(parcalar, sl, sureler)
        vadeler = [{**v, "g": z} for v, z in zip(veri["vadeler"], zaman[1:])]
        # haber sahnesinin öğeleri de kendi cümlesi okunurken belirir (kapak ve vadelerden sonraki sahne)
        haber_g = zaman[len(veri["vadeler"]) + 1] if haberli else None
        mp4s = cikti / f"yorum-reels-sesli-{damga}.mp4"
        try:
            if not hareketli_video_uret("yorum-reels", {**veri, "vadeler": vadeler, "kapak_g": zaman[0],
                                                        "haber_g": haber_g,
                                                        "sahne_sureleri": sureler, "sesli": True},
                                        mp4s, sure=sl["sure"], seslendirme=sl["wav"]):
                raise RuntimeError("şablonda hareket yok")
            sonuc.update({"dosya": mp4s.name, "hikaye_dosya": mp4.name, "aciklama": _yorum_sesli_metin(reels_metin),
                          "kapak_ms": int((sureler[0] - 0.5) * 1000), "seslendirme": sl["ses"],
                          "ses_metni": sl["metin"], "sure": sl["sure"]})
            print(f"Pazar seslendirmesi: {sl['ses']} ({sl['model']}), {sl['sure']} sn, sahneler {sureler}")
        except Exception as e:
            print(f"::warning::Sesli pazar Reels'i üretilemedi ({type(e).__name__}: {str(e)[:200]}); "
                  "24 sn'lik müzikli Reels gidiyor.")
            mp4s.unlink(missing_ok=True)
        finally:
            sl["wav"].unlink(missing_ok=True)   # ara dosya yayına çıkmasın
    return sonuc


def kart_hazirla(cikti, konu, ornek):
    """Haftalık kart (bot/kart.py): çarşamba "Kaç gram eder?", cuma altın–gümüş. ~10:00 Reels ve ~20:00 özetten
    AYRI bir paylaşımdır; onlara dokunmaz. Günlük fiyat kaydı yazmaz (kayıt Reels ve özetin işi)."""
    import kart
    bugun = datetime.now(TR_SAAT).date()
    hangi = konu or kart.bugunun_karti(bugun)
    if hangi not in kart.KART_ADI:
        print(f"::warning::Paylaşım atlandı: bugün haftalık kart yok (konu: {konu or 'boş'})")
        return
    try:
        fiyat = ornek_fiyatlar() if ornek else fiyatlari_al(kaydet=False, kaynak="kart")
    except VeriYok as e:
        print(f"::warning::Paylaşım atlandı: {e}")
        return
    veri = veri_hazirla(fiyat, hesap_adi())
    # Kartta günlük başlık, manşet ve özel gün görseli yok (onlar Reels ve özette)
    veri.update({"ozel": None, "gun_baslik": None, "baslik_notu": None, "buyuk_hareket": None})
    if hangi == "gram":
        veri.update(kart.gram_karti(fiyat, tr_sayi))
    else:
        veri.update(kart.parite_karti(fiyat, tr_sayi, degisim, bugun))
    damga = datetime.now(TR_SAAT).strftime("%Y%m%d-%H%M")
    sablon = f"kart-{hangi}"
    png = cikti / f"kart-{hangi}-{damga}.png"
    gorsel_uret(sablon, veri, png)
    mp4 = cikti / f"kart-{hangi}-{damga}.mp4"
    sure = 10
    if not hareketli_video_uret(sablon, veri, mp4, sure=sure):
        video_uret(png, mp4, sure=sure)
    kapak = kapak_uret("kart", veri, cikti / f"kapak-kart-{hangi}-{damga}.jpg")
    aciklama = kart.aciklama(veri, _kaynak_satirlari(veri))
    (cikti / "meta.json").write_text(json.dumps({"tur": "kart", "kart": hangi, "dosya": mp4.name, "aciklama": aciklama,
                                                 "kapak_ms": int((sure - 0.5) * 1000), "kapak": kapak,
                                                 "fiyatlar": {k: v for k, v in fiyat.items()
                                                              if k not in ("gecmis_gram", "gecmis_parite", "donem_kayit")}},
                                                ensure_ascii=False, indent=2), encoding="utf-8")
    (cikti / "index.html").write_text("<!doctype html><meta charset='utf-8'><title>Gümüş bot</title>"
                                      f"<p>Son üretilen dosya: <a href='{mp4.name}'>{mp4.name}</a></p>", encoding="utf-8")
    print(aciklama)
    print(f"\nKart: {kart.KART_ADI[hangi]}")
    print(f"Üretilen dosya: {mp4}")


# Bilgi sayfasının bir kezlik tanıtım Reels'i (Rıdvan, 19 Ekim 2026: web sayfası tanıtımı, 2. madde "2 uygula").
# Fiyat yok: eskimez, Rıdvan profilde sabitler, ileride reklam olarak da kullanılabilir. Takvimde yok; yalnızca elle
# (Run workflow → tür: tanitim) ya da tek seferlik zamanlanmış görevle gider. Hikâyeye gitmez (sayımda 1).
# Özellikler sitenin gerçekten sunduklarıdır (ana sayfa, hesap/, gecmis/, rehber/); site değişirse burası da değişir.
# "Kaç gram, kaç lira?" satırı Rıdvan'ın isteğiyle yok (19 Ekim 2026: "kaç gram kaç lira sil").
TANITIM_SURE = 12
TANITIM_OZELLIKLER = [
    {"baslik": "Hesap makinesi", "alt": "gram ↔ TL",
     "simge": '<rect x="10" y="5" width="32" height="42" rx="5"/><path d="M17 15h18"/>'
              '<path d="M18 26h2M26 26h2M34 26h2M18 34h2M26 34h2M34 34h2M18 41h2M26 41h10"/>'},
    {"baslik": "Son 30 günün grafiği", "alt": None,
     "simge": '<path d="M6 44h40"/><path d="M8 36l10-11 8 6 9-13 9 7"/>'},
    {"baslik": "Geçmiş fiyatlar", "alt": "ay ay",
     "simge": '<rect x="7" y="10" width="38" height="34" rx="5"/><path d="M7 21h38M17 5v9M35 5v9"/>'},
    {"baslik": "Gümüş rehberi", "alt": "bütün bölümler",
     "simge": '<path d="M26 14c-5-4-12-5-19-4v30c7-1 14 0 19 4 5-4 12-5 19-4V10c-7-1-14 0-19 4z"/><path d="M26 14v30"/>'},
    # PDF Gümüş Rehberi (bot/rehber_pdf.py; Rıdvan, 19 Ekim 2026: "bunu site tanıtımına da ekleyelim. beklenti olsun.").
    # "itibaren": Reels sabitlenip reklamda da kullanılacağı için 1 Ocak'tan sonra da doğru kalır. ikinci_satir: alt
    # yazı ayrı satırda, goril maskotunun üstüne taşmasın.
    # 22:21: "Gümüş uzmanlık kitabı · ücretsiz PDF, 1 Ocak 2027'den itibaren" ("Ücretsiz PDF rehber" fazla basitti).
    {"baslik": "Gümüş uzmanlık kitabı", "alt": "Ücretsiz PDF, 1 Ocak 2027'den itibaren", "ikinci_satir": True,
     "simge": '<path d="M13 5h19l9 9v33H13z"/><path d="M32 5v9h9"/><path d="M20 26h14M20 33h14M20 40h9"/>'},
]
HASHTAG_TANITIM = "#gümüş #gramgümüş #gümüşfiyatları #gümüşrehberi #külçegümüş"
# Tanıtım Reels'inin müziği (Rıdvan, 19 Ekim 2026 23:10: "müzik harekete geçirecek bir reklam müziği olmalı"; 3 önizlemeden
# 23:14 "3"): Reklam 1'deki "Motivate", parçanın en güçlü 12 saniyesi (1:47'den). Parça Pixabay lisansı gereği yalnız özel
# gumus-kayit deposunda (muzik/); paylas.yml "Tanıtım müziği" adımı KAYIT_PAT ile assets/muzik-tanitim.mp3'e indirir.
# İndirilemezse Reels her zamanki müzikle (assets/muzik.mp3) gider; paylaşım durmaz.
TANITIM_MUZIK = {"yerel": KOK / "assets" / "muzik-tanitim.mp3", "baslangic": 107.0,
                 "kunye": '"Motivate" – NastelBom (Pixabay)',
                 "kayit_yolu": "muzik/nastelbom-motivate-motivate-music-606732.mp3"}


def tanitim_aciklamasi(muzik=None):
    """Tanıtım Reels'inin açıklaması (fiyatsız; model ya da şirket adı yok)."""
    import bilgi
    satirlar = [
        f"Gram gümüşün adresi: {bilgi.SITE} ({bilgi.LINK_BIO})",
        "",
        "Sitemizde neler var?",
        "· Hesap makinesi: gram ↔ TL, Türkçe sayı yazımıyla (1.250,5)",
        "· Son 30 günün grafiği ve son günlerin fiyatları",
        "· Ay ay geçmiş fiyatlar",
        "· Gümüş rehberinin bütün bölümleri",
        "· Gümüş uzmanlık kitabı: ücretsiz PDF, 1 Ocak 2027'den itibaren sitede (her yıl yeni baskı)",
        "",
        "Sayfa her paylaşımla kendiliğinden güncellenir; çerez kullanmaz.",
        "Hafta içi ~10:00 ve ~20:00 gram gümüş fiyatı, cumartesi haftalık özet, pazar üst düzey yapay zekâ analizi: "
        "hepsi burada, Instagram'da.",
        "",
        "Bilgi amaçlıdır, yatırım tavsiyesi değildir.",
    ]
    if muzik:
        satirlar += ["", f"Müzik: {muzik}"]
    satirlar += ["", HASHTAG_TANITIM]
    return "\n".join(satirlar)


def tanitim_hazirla(cikti):
    """Bilgi sayfasının tanıtım Reels'i: 12 sn müzikli hareketli video + kapak (videonun son hâli)."""
    import bilgi
    cikti = Path(cikti)
    damga = datetime.now(TR_SAAT).strftime("%Y%m%d-%H%M")
    veri = {"site": bilgi.SITE, "hesap": hesap_adi(), "ozellikler": TANITIM_OZELLIKLER,
            "maskot": "goril/istif.svg", "maskot_js": "goril/istif.js"}
    kapak = cikti / f"tanitim-{damga}-kapak.jpg"
    gorsel_uret("site-reels", veri, kapak)                       # kare çağrılmadan: son hâl
    mp4 = cikti / f"tanitim-{damga}.mp4"
    ozel = TANITIM_MUZIK["yerel"].exists()
    if not ozel:
        print("::warning::Tanıtım müziği yok (assets/muzik-tanitim.mp3); Reels her zamanki müzikle üretiliyor.")
    if not hareketli_video_uret("site-reels", veri, mp4, sure=TANITIM_SURE,
                                muzik=TANITIM_MUZIK["yerel"] if ozel else None,
                                muzik_baslangic=TANITIM_MUZIK["baslangic"] if ozel else 0.0):
        raise RuntimeError("tanıtım Reels'i hareketli üretilemedi")
    aciklama = tanitim_aciklamasi(TANITIM_MUZIK["kunye"] if ozel else muzik_kunyesi())
    if len(aciklama) > 2200:
        raise RuntimeError(f"Açıklama Instagram sınırını aşıyor ({len(aciklama)} > 2200 karakter)")
    (cikti / "meta.json").write_text(json.dumps({"tur": "tanitim", "dosya": mp4.name, "aciklama": aciklama,
                                                 "kapak": kapak.name, "kapak_ms": int((TANITIM_SURE - 0.5) * 1000)},
                                                ensure_ascii=False, indent=2), encoding="utf-8")
    (cikti / "index.html").write_text("<!doctype html><meta charset='utf-8'><title>Gümüş bot</title>"
                                      f"<p><a href='{mp4.name}'>{mp4.name}</a></p><p><a href='{kapak.name}'>{kapak.name}</a></p>",
                                      encoding="utf-8")
    print(aciklama)
    print(f"\nÜretilen dosyalar ({len(aciklama)} karakter açıklama): {mp4.name}, {kapak.name}")


def _baslik_ozeti(veri):
    """meta.json ve iş akışı günlüğü için: o gün hangi başlık kuralı tuttu."""
    if veri.get("ozel"):
        return {"tur": "ozel-" + veri["ozel"]["tur"], "metin": veri["ozel"]["manset"]}
    if veri.get("buyuk_hareket"):
        return {"tur": "buyuk-hareket", "metin": veri["buyuk_hareket"]["metin"]}
    if veri.get("gun_baslik"):
        return {"tur": "gunluk-" + veri["gun_baslik"]["kural"], "metin": veri["gun_baslik"]["metin"]}
    return None


# Cumartesi haftalık özetinde ertesi günün pazar yorumu hatırlatması (Rıdvan, 15 Ekim 2026 21:28: "Cumartesi
# için pazar derin analizi kaçırmayın benzeri bir hatırlatma"). Görselde (Reels ve hikâyesi) ve açıklamada.
# KURAL (Rıdvan, 15 Ekim 2026 23:22: "bu kural olmalı. her cumartesi bu yazı çıkmalı."): her cumartesi çıkar;
# takvime ya da kayıtlara bakılmaz, hata yüzünden düşmez. Pazar yorumu her pazar zamanlı olduğu için söz boş
# kalmaz; bot/test_pazar.py ikisini birlikte denetler (pazar yorumu takvimden çıkarsa sınama kırılır).
PAZAR_HATIRLATMA = {"kalin": "Yarın ~11:00", "metin": "Pazar derin analizi: kısa ve orta vade. Kaçırmayın."}
# Cumartesi haftalık özet açıklamasında geçen pazarın ayrıntılı analizine yönlendirme (#48; Rıdvan, 19 Kasım 2026).
PAZAR_SITE_SATIRI = "📊 Geçen haftanın daha ayrıntılı analizi sitemizde: gunlukgumus.com/pazar (link bio'da)"


def pazar_yorumu_yarin(bugun=None):
    """Haftalık özette pazar hatırlatması çıkacak mı: KURAL, her cumartesi evet (TR saatine göre).
    Başka gün elle çalıştırılan haftalık özette "Yarın ~11:00" yanlış olacağı için çıkmaz."""
    bugun = bugun or datetime.now(TR_SAAT).date()
    return bugun.weekday() == 5


def hazirla(tur, cikti, ornek, konu=None):
    butce.baslat(tur)   # süre bütçesi: takılan üretim adım sınırını beklemez, yedek yola geçer (bot/butce.py)
    cikti.mkdir(parents=True, exist_ok=True)
    (cikti / "meta.json").unlink(missing_ok=True)   # eski bir paylaşım yanlışlıkla tekrar gitmesin
    # Müzik havuzu (#65): parça çalıştırma başında bir kez seçilir; Reels, hikâyesi ve rehber hikâye videosu aynı parça.
    muzik_sec(tur, konu)
    _hazirla(tur, cikti, ornek, konu)
    if tur not in ("yasal", "tanitim"):   # tanıtım kendi müziğiyle; yasal müziksiz
        try:
            meta_yolu = cikti / "meta.json"
            meta = json.loads(meta_yolu.read_text(encoding="utf-8")) if meta_yolu.exists() else None
            if meta is not None and not meta.get("reels_tekrar"):   # yeniden gönderilen pazar Reels'i eski videodur
                meta["muzik"] = muzik_adi()
                meta_yolu.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception as e:
            print(f"::warning::meta.json'a müzik adı yazılamadı ({type(e).__name__}: {e}); paylaşım etkilenmez.")


def _hazirla(tur, cikti, ornek, konu=None):
    if tur == "yasal":
        yasal_hazirla(cikti)
        return
    if tur == "bilgi":
        bilgi_hazirla(cikti, konu)
        return
    if tur == "hikaye":
        hikaye_hazirla(cikti, konu)
        return
    if tur == "kisa":
        import bilgi
        konu = konu or bilgi.bugunun_arsiv_bolumu()
        if not konu:
            print("::warning::Paylaşım atlandı: bugün rehber arşivi Reels'i günü değil")
            return
        kisa_hazirla(cikti, konu)
        return
    if tur == "kart":
        kart_hazirla(cikti, konu, ornek)
        return
    if tur == "tanitim":
        tanitim_hazirla(cikti)
        return
    if tur == "yorum":
        if os.environ.get("KONU", "").strip() == "reels-tekrar":
            pazar_reels_tekrar(cikti)
            return
        # Dış tetik (dilim girdisi; dis-tetik/Kod.gs) zamanlı çalışma sayılır: paylas.yml ZAMANLI=true verir.
        if YORUM_DURAKLAT and (os.environ.get("GITHUB_EVENT_NAME") == "schedule"
                               or os.environ.get("ZAMANLI") == "true"):
            print("::warning::Paylaşım atlandı: zamanlı pazar yorumu duraklatıldı (main.YORUM_DURAKLAT; Rıdvan, "
                  "25 Ekim 2026). Elle Run workflow → tür: yorum yine çalışır.")
            return
        try:
            yorum_hazirla(cikti, ornek)
        except VeriYok as e:
            print(f"::warning::Paylaşım atlandı: {e}")
        return
    try:
        if tur == "hafta":
            fiyat = ornek_haftalik(kismi=os.environ.get("ORNEK_KISMI") == "1") if ornek else haftalik_fiyatlari_al()
        elif tur == "ay":
            fiyat = ornek_aylik(kismi=os.environ.get("ORNEK_KISMI") == "1") if ornek else aylik_fiyatlari_al()
        else:
            fiyat = ornek_fiyatlar() if ornek else fiyatlari_al(kaydet=True, kaynak=tur)
    except VeriYok as e:
        # Hata değil: paylaşım bu sefer atlanır, iş akışı sonraki adımları çalıştırmaz.
        print(f"::warning::Paylaşım atlandı: {e}")
        return
    hesap = hesap_adi()
    hazirlayici = {"hafta": haftalik_veri_hazirla, "ay": aylik_veri_hazirla}.get(tur)
    veri = hazirlayici(fiyat, hesap) if hazirlayici else veri_hazirla(fiyat, hesap, tur)
    if tur == "hafta":
        veri["pazar_hatirlatma"] = PAZAR_HATIRLATMA if (ornek or pazar_yorumu_yarin()) else None

    veri["parite_cumle"] = gorsel_parite_cumlesi(veri, tur)
    veri.update(goril_alanlari(veri, tur, ornek))
    # İnsan dokunuşu (#33; bot/insan.py): hesap / neden kartı ve goril balonu. Her hatada eklemesiz devam.
    veri.update(insan_alanlari(veri, fiyat, tur, ornek))
    veri.update(ozel_balon_pozu(veri))          # #74: özel balon gününde el sallayan goril
    veri.update(kozmetik_alanlari(veri, tur))   # bot/kozmetik.py; ayarlar kapalıyken hiçbir şey eklemez
    veri["takip"] = TAKIP_CAGRISI and tur in TAKIP_TURLERI
    damga = datetime.now(TR_SAAT).strftime("%Y%m%d-%H%M")
    # Özel günde (eşik aşıldı / en az bir aylık en yüksek) aynı paylaşım özel görselle gider.
    # Özel görsel üretilemezse paylaşım olağan görselle yapılır.
    sablon = "ozel" if veri.get("ozel") else tur
    png = cikti / f"{tur}-{damga}.png"
    # Her paylaşım sesli video (Reels) olarak gider; özetler okunabilsin diye biraz daha uzun.
    # Haftalık ve aylık özet 3 sn daha uzun ekranda kalır (Rıdvan, 18 Ekim 2026; özel gün görseline dönse de).
    mp4 = cikti / f"{tur}-{damga}.mp4"
    sure = video_suresi(tur, sablon)
    # Goril: ayrı süreçte, süre sınırı ve yerleşim denetimiyle. Olmazsa aşağıdaki bugünkü yol gorilsiz çalışır.
    gorilli = bool(veri.get("maskot")) and goril_ile_uret(sablon, veri, png, mp4, sure)
    if not gorilli:
        veri.update(GORIL_YOK)
        veri["goril_balon"] = None          # balon gorille gelir (bot/insan.py)
        veri["tesekkur"] = None
        try:
            gorsel_uret(sablon, veri, png)
        except Exception as e:
            if sablon != "ozel":
                raise
            print(f"::warning::Özel gün görseli üretilemedi, olağan görselle devam ediliyor: {type(e).__name__}: {e}")
            veri["ozel"], veri["baslik_notu"], sablon = None, None, tur
            gorsel_uret(sablon, veri, png)
        sure = video_suresi(tur, sablon)
        try:
            hareketli = hareketli_video_uret(sablon, veri, mp4, sure=sure)
        except butce.SureAsimi as e:
            # Süre bütçesi bitti (bot/butce.py): fiyat paylaşımı durmaz, durağan video gider (taahhüt: günde 2 fiyat).
            print(f"::warning::{e}; durağan video kullanılıyor.")
            hareketli = False
        except Exception as e:
            if sablon != "ozel":
                raise
            print(f"::warning::Özel gün videosu hareketli üretilemedi, durağan video kullanılıyor: {type(e).__name__}: {e}")
            hareketli = False
        if not hareketli:
            video_uret(png, mp4, sure=sure)
    dosya = mp4.name
    balon_kart_uzlastir(veri)
    kapak = kapak_uret(tur, veri, cikti / f"kapak-{tur}-{damga}.jpg")

    aciklama = aciklama_yaz(veri, tur)
    (cikti / "meta.json").write_text(json.dumps({"tur": tur, "dosya": dosya, "aciklama": aciklama,
                                                 "kapak_ms": int((sure - 0.5) * 1000),
                                                 "kapak": kapak,
                                                 "baslik": _baslik_ozeti(veri),
                                                 "goril": veri.get("goril"),
                                                 "goril_poz": veri.get("goril_poz"),
                                                 "goril_cakisma": veri.get("goril_cakisma"),
                                                 "insan": {"kart": (veri.get("gunun_notu") or {}).get("tur"),
                                                           "balon": veri.get("goril_balon"),
                                                           "tesekkur": veri.get("tesekkur") if veri.get("goril_balon") else None},
                                                 "fiyatlar": {k: v for k, v in fiyat.items()
                                                              if k not in ("gecmis_gram", "gecmis_parite", "donem_kayit")}},
                                                ensure_ascii=False, indent=2),
                                     encoding="utf-8")
    (cikti / "index.html").write_text("<!doctype html><meta charset='utf-8'><title>Gümüş bot</title>"
                                      f"<p>Son üretilen dosya: <a href='{dosya}'>{dosya}</a></p>"
                                      "<p>Metal fiyatları: <a href='https://metalcharts.org'>MetalCharts</a>"
                                      " · Dolar/TL: ECB referans kurları (<a href='https://frankfurter.dev'>Frankfurter</a>)</p>", encoding="utf-8")
    print(aciklama)
    ozet = _baslik_ozeti(veri)
    print(f"\nBaşlık: {ozet['metin']} ({ozet['tur']})" if ozet else "\nBaşlık: yok (olağan gün)")
    print(f"Üretilen dosya: {cikti / dosya}")


def _takilma_dokumu():
    """Adım süre sınırından ~1 dk önce bütün iş parçacıklarının yığınını günlüğe yazar (gözden geçirme, 4 Kasım 2026:
    rehber üretimi 15 dk hiç çıktı vermeden takıldı, nerede takıldığı görülemedi). Yalnız yazar; çalışmayı durdurmaz.
    Süre iş akışındaki TAKILMA_DOKUM_SN'den (saniye); yoksa kapalı."""
    try:
        sn = int(os.environ.get("TAKILMA_DOKUM_SN", "0") or 0)
    except ValueError:
        return
    if sn > 0:
        import faulthandler
        faulthandler.dump_traceback_later(sn, repeat=False, file=sys.stderr, exit=False)


def main():
    _takilma_dokumu()
    ap = argparse.ArgumentParser()
    alt = ap.add_subparsers(dest="komut", required=True)
    h = alt.add_parser("hazirla")
    h.add_argument("--tur", choices=["reels", "post", "hafta", "ay", "yasal", "bilgi", "kisa", "yorum", "hikaye", "kart",
                                     "tanitim"],
                   required=True)
    h.add_argument("--cikti", default="site")
    h.add_argument("--ornek", action="store_true", help="Gerçek fiyat yerine örnek veri kullan")
    h.add_argument("--konu", default=None,
                   help="bilgi/kisa/hikaye türünde bölüm numarası (boşsa bilgi için bugünün rehber, kisa için bugünün "
                        "arşiv Reels'i bölümü); "
                        "kart türünde gram ya da parite (boşsa günün kartı)")
    y = alt.add_parser("yayinla")
    y.add_argument("--cikti", default="site")
    y.add_argument("--url", required=True)
    y.add_argument("--bekle-dk", type=int, default=0,
                   help="Instagram geçici engel verirse en çok bu kadar dakika bekleyip yeniden dene (0: deneme)")
    alt.add_parser("token-yenile")
    alt.add_parser("gun-ici", help="paylaşımsız gün içi fiyat kaydı (kaydet.yml)")
    alt.add_parser("gecmis-kontrol", help="MetalCharts 1 yıllık geçmişi geliyor mu (gecmis-kontrol.yml; paylaşım yok)")
    gc = alt.add_parser("goril-ciz", help="iç kullanım: gorilli görseli ayrı süreçte üretir (goril_ile_uret)")
    gc.add_argument("--girdi", required=True)
    gc.add_argument("--sonuc", required=True)
    mh = alt.add_parser("muzik-havuzu", help="bu türde özel depodan indirilecek havuz parçaları (paylas.yml \"Müzik havuzu\")")
    mh.add_argument("--tur", required=True)
    a = ap.parse_args()

    if a.komut == "hazirla":
        if a.konu is not None and a.tur != "kart":
            a.konu = int(a.konu)
        hazirla(a.tur, KOK / a.cikti if not os.path.isabs(a.cikti) else Path(a.cikti), a.ornek, a.konu)
    elif a.komut == "yayinla":
        try:
            yayinla(KOK / a.cikti if not os.path.isabs(a.cikti) else Path(a.cikti), a.url, a.bekle_dk)
        except DosyaYok:
            # Takipçiye hiçbir şey gitmediyse iş akışına "siteyi yeniden kur, bir kez daha dene" işareti bırak
            # (paylas.yml; Rıdvan, 6 Kasım 2026: "1 saat içerisinde mutlaka post çıkmalı. en geç!").
            if _GORUNEN[0] == 0 and os.environ.get("DOSYA_YOK_ISARETI"):
                Path(os.environ["DOSYA_YOK_ISARETI"]).write_text("1", encoding="utf-8")
            raise
        finally:
            # Günlük sınır için gerçek sayı (bot/sinir.py): iş akışı bunu "gorunen-…" eseri olarak saklar
            print(f"Bu çalıştırmada takipçiye gösterilen içerik (akış + Reels + hikâye): {_GORUNEN[0]}")
            if os.environ.get("GORUNEN_DOSYA"):
                Path(os.environ["GORUNEN_DOSYA"]).write_text(str(_GORUNEN[0]), encoding="utf-8")
    elif a.komut == "goril-ciz":
        goril_ciz(a.girdi, a.sonuc)
    elif a.komut == "muzik-havuzu":
        # satır başına "<gumus-kayit'teki yol>\t<assets/ altındaki yerel yol>"; kapsam dışı türde boş
        for kayit_yolu, yerel in muzik_indirilecekler(a.tur):
            print(f"{kayit_yolu}\t{yerel}")
    elif a.komut == "gecmis-kontrol":
        # MetalCharts planında 1 yıllık geçmiş var mı (Starter, 17 Ekim 2026; Ocak 2027'de iptal edilince 403 beklenir)
        g = metal_gecmisi()
        if not g:
            print("::warning::MetalCharts geçmişi gelmedi (ücretsiz plan ya da hata); pazar yorumu kendi kayıtlarla yazılır.")
        for sembol, gunler in (g or {}).items():
            print(f"{sembol}: {len(gunler)} gün, {min(gunler)} – {max(gunler)}")
        if g:
            # Pazar yorumunun vadeleri bu geçmişle doluyor mu (yalnız MetalCharts + ECB; kendi kayıtlar katılmaz)
            import yorum
            ecb = ecb_gecmisi()
            ist = yorum.vade_istatistikleri(yorum.seri_kur({}, ecb, g), ecb)
            yz = lambda x: "—" if x is None else f"%{x:+.2f}"
            for v in yorum.VADELER:
                s = ist[v["anahtar"]]
                print(f"{v['anahtar']}: veri {'tam' if s['veri_yeterli'] and not s['kisa_kayit'] else 'EKSİK'}, "
                      f"başlangıç {s['baslangic']}, gram {yz(s['gram'])}, ons {yz(s['ons'])}, dolar/TL {yz(s['dolar'])}")
    elif a.komut == "gun-ici":
        try:
            gun_ici_kaydet()
        except Exception as e:          # paylaşım değil: iş kırmızı bitmesin, hata maili gelmesin
            print(f"::warning::Gün içi kayıt yapılamadı: {type(e).__name__}: {e}")
    else:
        token_yenile()


if __name__ == "__main__":
    main()
