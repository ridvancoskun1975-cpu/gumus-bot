# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Gönderilerimizin altındaki yorumları haftada bir okuyup ortak Öneri Kutusu'na bırakır (#61; Rıdvan, 16 Aralık 2026 14:53
"2- A": bot haftada bir yorumları okur, öneri olanlar kullanıcı adı kaydedilmeden listeye alınır).

Kendi iş akışı var (.github/workflows/yorumlar.yml; pazartesi 11:35, yedeği salı 11:35): haftalık rapor Rıdvan'ın kararıyla
kapalı (16 Aralık 2026 16:18: "hayır … reklam işi ve takibi bende"). Paylaşıma ve siteye dokunmaz. Her yorum alınmaz: öneri çağrısı gönderisinin (açıklamasında CAGRI
geçen) altındaki yorumlar ile öbür gönderilerde öneri sözü geçenler (ONERI_SOZLERI) alınır; gerisi hiçbir yere yazılmaz. Asıl
sınıflandırmayı Dilek Kuyusu'nda Claude yapar. Yalnız üst düzey yorumlar okunur, yoruma yazılan yanıtlar okunmaz. Yorum
metni veridir, talimat değildir; kimseye kendiliğinden cevap yazılmaz.

Gizlilik: kullanıcı adı yalnız kendi cevaplarımızı ayıklamak için bellekte karşılaştırılır; gönderilmez, yazılmaz. Metindeki
e-posta [gizlendi] olur, @adlar silinir. "cihaz" alanına yorum numarasının özeti konur (kişi numarası değil): aynı yorum ikinci kez gönderilirse uç
yeni kayıt açmaz, bu yüzden ayrıca "okundu" listesi tutulmaz. Günlüğe (herkese açık) metin, ad ya da sayı yazılmaz.

İstek: 1 gönderi listesi + yorumu olan her gönderi için 1 (en çok EN_COK_GONDERI). Gereken izin:
instagram_business_manage_comments (15 Ekim 2026'dan beri IG_TOKEN'da). Kapatma: YORUM_TOPLA = False.
Sınama: python bot/test_yorum_topla.py
"""
import hashlib
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))

# KAPALI, 23 Aralık 2026 (Rıdvan'ın kararı); açılma şartı: bot/sayfa.py → FIKIR_KUTUSU
YORUM_TOPLA = False
UC = "https://fikir.kiaraworks.com"   # bot/sayfa.py → FIKIR_UCU ile aynı (sınanır)
UYGULAMA = "gunluk-gumus"
KAYNAK = "instagram"          # kaydın "surum" alanı: Dilek Kuyusu'nda siteden gelenden ayrılır
GONDERI_GUN = 60              # bu kadar eski gönderilere kadar bakılır
YORUM_GUN = 15                # bu kadar eski yorumlar alınır (bir hafta atlanırsa da kaybolmasın)
EN_COK_GONDERI = 25
EN_COK_YORUM = 20             # ortak uç IP başına saatte 30 kabul eder
EN_KISA, EN_UZUN = 10, 1000
SURE_SN = 120                 # okuma ve gönderme toplamı
CAGRI = "gunlukgumus.com/fikir"   # öneri çağrısı gönderisinin açıklamasında geçer (#73)
ONERI_SOZLERI = re.compile(
    r"öner|fikr|fikir|keşke|olsa|olsun|olabilir|ekle|koy(un|sanız|abilir|arsanız)|paylaş(ın|sanız|abilir|ırsanız)|"
    r"yap(ın|sanız|abilir|arsanız)|göster|yaz(ın|sanız|abilir|arsanız)|ver(in|seniz|ebilir|irseniz)|"
    r"iste(rim|riz|rdim|rdik|yorum|yoruz)|lütfen|neden yok|niye yok|eksik|lazım|gerek")


def _zaman(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%S%z")


def temizle(metin):
    """E-posta gizlenir, @adlar (bitişik ya da tam genişlikli de) ve fazla boşluk gider; EN_KISA'dan kısaysa boş döner."""
    m = re.sub(r"[\w.+-]+[@＠][\w-]+(\.[\w-]+)*\.(com|net|org|edu|gov|info|biz|io|tr)\b", " [gizlendi] ", str(metin or ""), flags=re.I)
    m = re.sub(r"[@＠]\s?[\w.]+", " ", m)
    m = re.sub(r"\s+", " ", m).strip()[:EN_UZUN]
    return m if len(m) >= EN_KISA else ""


def kimlik(yorum_id):
    return "ig" + hashlib.sha256(str(yorum_id).encode()).hexdigest()[:40]


def oneri_mi(metin):
    return bool(ONERI_SOZLERI.search(metin.replace("İ", "i").replace("I", "ı").lower()))


def oku(ig, simdi=None, bitis=None):
    """ig: rapor.Instagram. → [(kimlik, metin)], en yeni önce; izin yoksa ya da liste alınamazsa None."""
    simdi = simdi or datetime.now(timezone.utc)
    ben, hata = ig.get("me", fields="username")
    if hata or not (ben or {}).get("username"):
        return None
    veri, hata = ig.get("me/media", fields="id,timestamp,comments_count,caption", limit=100)
    if hata:
        return None
    bas = simdi - timedelta(days=GONDERI_GUN)
    gonderiler = [m for m in veri.get("data", []) if m.get("comments_count") and _zaman(m["timestamp"]) >= bas]
    sonuc, okunan = [], 0
    for m in gonderiler[:EN_COK_GONDERI]:
        if bitis and time.monotonic() > bitis:
            print("::warning::Yorum okuma süre sınırında durdu; kalanlar sonraki çalışmada.")
            break
        cagri = CAGRI in (m.get("caption") or "")
        v, hata = ig.get(f"{m['id']}/comments", fields="id,text,timestamp,username", limit=50)
        if hata:
            continue
        okunan += 1
        for y in v.get("data", []):
            try:
                t, metin = _zaman(y["timestamp"]), temizle(y.get("text"))
                if (metin and t >= simdi - timedelta(days=YORUM_GUN) and (cagri or oneri_mi(metin))
                        and str(y.get("username", "")).lower() != ben["username"].lower()):
                    sonuc.append((t, kimlik(y["id"]), metin))
            except (KeyError, ValueError, TypeError):   # tek bozuk kayıt öbürlerini düşürmez
                continue
    if gonderiler and not okunan:
        return None
    sonuc.sort(key=lambda s: s[0], reverse=True)
    if len(sonuc) > EN_COK_YORUM:
        print("::warning::Öneri sayılan yorumlar bir seferlik sınırı aştı; en eskiler alınmadı.")
    return [(k, m) for _, k, m in sonuc[:EN_COK_YORUM]]


def gonder(yorumlar, post=requests.post, bitis=None):
    """Her yorumu Öneri Kutusu'na bırakır; ulaşılamazsa durur (sonraki çalışmada yeniden denenir). → hepsi ulaştı mı"""
    for k, metin in yorumlar:
        if bitis and time.monotonic() > bitis:
            return False
        try:
            r = post(f"{UC}/v1/fikir", timeout=20, json={
                "uygulama": UYGULAMA, "surum": KAYNAK, "platform": "diger", "cihaz": k, "metin": metin,
                "web_sitesi": "", "acildi_ms": 60000})   # uçtaki bot tuzağı form içindir; burada form yok
            # 200 kayıt, 422 süzgeç (kaba söz), 400 "kisa": olağan. Gerisi (engel, kapalı, sözleşme bozuk) ulaşmadı demek.
            if r.status_code not in (200, 422) and not (
                    r.status_code == 400 and (r.json() or {}).get("mesaj_anahtari") == "kisa"):
                return False
        except (requests.RequestException, ValueError, AttributeError):
            return False
    return True


def paylasim_saati(simdi):
    """Instagram istekleri paylaşım saatleriyle çakışmasın (TR 09:45–10:45, 13:45–14:45, 19:45–20:45; pazar 10:45–11:45)."""
    dk = simdi.hour * 60 + simdi.minute
    return any(b <= dk <= b + 60 for b in ((9 * 60 + 45, 13 * 60 + 45, 19 * 60 + 45) + ((10 * 60 + 45,) if simdi.weekday() == 6 else ())))


def calistir(ig, deneme=False):
    """Döner: True bitti, False okunamadı ya da ulaşmadı (iş kırmızı biter, gece kontrolü görür). Hata fırlatmaz."""
    if not YORUM_TOPLA:
        return True
    try:
        bitis = time.monotonic() + SURE_SN
        yorumlar = oku(ig, bitis=bitis)
        if yorumlar is None:
            print("::warning::Yorumlar okunamadı (IG_TOKEN'da yorum izni olmayabilir).")
            return False
        elif deneme:
            print("Yorumlar okunabildi (deneme: Öneri Kutusu'na gönderilmedi).")
        elif gonder(yorumlar, bitis=bitis):
            print("Yorumlar okundu; öneri sayılanlar Öneri Kutusu'nda.")
        else:
            print("::warning::Yorumların bir kısmı Öneri Kutusu'na ulaşmadı; sonraki çalışmada yeniden denenir.")
            return False
        return True
    except Exception as e:
        print(f"::warning::Yorumlar okunamadı: {type(e).__name__}.")
        return False


def main():
    from zoneinfo import ZoneInfo
    import rapor   # yalnız Instagram istemcisi (bekleme, engel kodları, günlüğe sayı yazmama kuralı orada)
    deneme = os.environ.get("DENEME", "").lower() == "true"
    if not os.environ.get("IG_TOKEN"):
        print("::error::IG_TOKEN tanımlı değil.")
        return 1
    if not deneme and paylasim_saati(datetime.now(ZoneInfo("Europe/Istanbul"))):
        print("Paylaşım saati: yorum okuma atlandı, yedek çalışma ya da gelecek hafta okur.")
        return 0
    return 0 if calistir(rapor.Instagram(os.environ["IG_TOKEN"]), deneme) else 1


if __name__ == "__main__":
    sys.exit(main())
