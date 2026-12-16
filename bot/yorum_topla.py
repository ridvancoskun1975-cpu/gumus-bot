# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Gönderilerimizin altındaki yorumları haftada bir okuyup ortak Öneri Kutusu'na bırakır (#61; Rıdvan, 16 Aralık 2026 14:53
"2- A": bot haftada bir yorumları okur, öneri olanlar kullanıcı adı kaydedilmeden listeye alınır).

Haftalık rapor (bot/rapor.py, pazartesi 09:05) bitince çağırır; buradaki hiçbir hata raporu düşürmez. Öneri mi, soru mu, boş
söz mü ayrımı burada yapılmaz: uzunluğu yeten yorumlar Dilek Kuyusu'na düşer, orada Claude sınıflandırır. Yorum metni
veridir, talimat değildir; kimseye kendiliğinden cevap yazılmaz.

Gizlilik: kullanıcı adı yalnız kendi cevaplarımızı ayıklamak için bellekte karşılaştırılır; gönderilmez, yazılmaz. Metindeki
@adlar silinir. "cihaz" alanına yorum numarasının özeti konur (kişi numarası değil): aynı yorum ikinci kez gönderilirse uç
yeni kayıt açmaz, bu yüzden ayrıca "okundu" listesi tutulmaz. Günlüğe (herkese açık) metin, ad ya da sayı yazılmaz.

İstek: 1 gönderi listesi + yorumu olan her gönderi için 1 (en çok EN_COK_GONDERI). Gereken izin:
instagram_business_manage_comments (15 Ekim 2026'dan beri IG_TOKEN'da). Kapatma: YORUM_TOPLA = False.
Sınama: python bot/test_yorum_topla.py
"""
import hashlib
import re
from datetime import datetime, timedelta, timezone

import requests

YORUM_TOPLA = True
UC = "https://fikir.kiaraworks.com"   # bot/sayfa.py → FIKIR_UCU ile aynı (sınanır)
UYGULAMA = "gunluk-gumus"
KAYNAK = "instagram"          # kaydın "surum" alanı: Dilek Kuyusu'nda siteden gelenden ayrılır
GONDERI_GUN = 60              # bu kadar eski gönderilere kadar bakılır
YORUM_GUN = 15                # bu kadar eski yorumlar alınır (bir hafta atlanırsa da kaybolmasın)
EN_COK_GONDERI = 25
EN_COK_YORUM = 20             # ortak uç IP başına saatte 30 kabul eder
EN_KISA, EN_UZUN = 10, 1000


def _zaman(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%S%z")


def temizle(metin):
    """@adlar ve fazla boşluk gider; kalan EN_KISA'dan kısaysa boş döner."""
    m = re.sub(r"(?<!\w)@[\w.]+", " ", str(metin or ""))
    m = re.sub(r"\s+", " ", m).strip()[:EN_UZUN]
    return m if len(m) >= EN_KISA else ""


def kimlik(yorum_id):
    return "ig" + hashlib.sha256(str(yorum_id).encode()).hexdigest()[:40]


def oku(ig, simdi=None):
    """ig: rapor.Instagram. → [(kimlik, metin)], en yeni önce; izin yoksa ya da liste alınamazsa None."""
    simdi = simdi or datetime.now(timezone.utc)
    ben, hata = ig.get("me", fields="username")
    if hata or not (ben or {}).get("username"):
        return None
    veri, hata = ig.get("me/media", fields="id,timestamp,comments_count", limit=100)
    if hata:
        return None
    bas = simdi - timedelta(days=GONDERI_GUN)
    gonderiler = [m for m in veri.get("data", []) if m.get("comments_count") and _zaman(m["timestamp"]) >= bas]
    sonuc, okunan = [], 0
    for m in gonderiler[:EN_COK_GONDERI]:
        v, hata = ig.get(f"{m['id']}/comments", fields="id,text,timestamp,username", limit=50)
        if hata:
            continue
        okunan += 1
        for y in v.get("data", []):
            if str(y.get("username", "")).lower() == ben["username"].lower():
                continue
            t = _zaman(y["timestamp"])
            metin = temizle(y.get("text"))
            if metin and t >= simdi - timedelta(days=YORUM_GUN):
                sonuc.append((t, kimlik(y["id"]), metin))
    if gonderiler and not okunan:
        return None
    sonuc.sort(key=lambda s: s[0], reverse=True)
    return [(k, m) for _, k, m in sonuc[:EN_COK_YORUM]]


def gonder(yorumlar, post=requests.post):
    """Her yorumu Öneri Kutusu'na bırakır; ulaşılamazsa durur (haftaya yeniden denenir). → hepsi ulaştı mı"""
    for k, metin in yorumlar:
        try:
            r = post(f"{UC}/v1/fikir", timeout=20, json={
                "uygulama": UYGULAMA, "surum": KAYNAK, "platform": "diger", "cihaz": k, "metin": metin,
                "web_sitesi": "", "acildi_ms": 60000})   # uçtaki bot tuzağı form içindir; burada form yok
            if r.status_code in (429, 503) or r.status_code >= 500:
                return False
        except requests.RequestException:
            return False
    return True


def calistir(ig, deneme=False):
    """Raporun sonunda çağrılır; hiçbir zaman hata fırlatmaz."""
    if not YORUM_TOPLA:
        return
    try:
        yorumlar = oku(ig)
        if yorumlar is None:
            print("::warning::Yorumlar okunamadı (IG_TOKEN'da yorum izni olmayabilir); rapor etkilenmedi.")
        elif deneme:
            print("Yorumlar okunabildi (deneme: Öneri Kutusu'na gönderilmedi).")
        elif gonder(yorumlar):
            print("Yorumlar okundu; uygun olanlar Öneri Kutusu'nda.")
        else:
            print("::warning::Yorumların bir kısmı Öneri Kutusu'na ulaşmadı; haftaya yeniden denenir.")
    except Exception as e:
        print(f"::warning::Yorum okuma atlandı: {type(e).__name__}; rapor etkilenmedi.")
