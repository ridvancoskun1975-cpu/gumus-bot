# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Kitap çıkış günü duyurusu sınamaları: python bot/test_kitap_duyuru.py
(Rıdvan, 9 Aralık 2026 13:37 "3A": yalnız baskı günü, yalnız akşam özeti açıklamasında tek satır.)"""
import os
import sys
from datetime import date, datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import main  # noqa: E402
import rehber_pdf  # noqa: E402

hata = 0


def kontrol(ad, kosul):
    global hata
    if not kosul:
        hata += 1
        print(f"HATA: {ad}")


GUN = date(2027, 1, 1)
METIN = main.KITAP_DUYURU[GUN]
asil = rehber_pdf.yayindaki_baski

# 1) Baskı o gün yayında → satır var
rehber_pdf.yayindaki_baski = lambda b: {"tarih": GUN, "dosya": "gumus-rehberi-2027.pdf"}
kontrol("baskı günü, baskı yayında → satır", main.kitap_duyuru_satiri(GUN) == METIN)
# 2) Başka gün → yok
kontrol("ertesi gün → satır yok", main.kitap_duyuru_satiri(GUN + timedelta(days=1)) == "")
kontrol("önceki gün → satır yok", main.kitap_duyuru_satiri(GUN - timedelta(days=1)) == "")
# 3) Baskı yayında değil (main'e girmedi) → yok
rehber_pdf.yayindaki_baski = lambda b: None
kontrol("baskı yayında değil → satır yok", main.kitap_duyuru_satiri(GUN) == "")
# 4) Yayındaki baskı eski yılınki → yok
rehber_pdf.yayindaki_baski = lambda b: {"tarih": date(2026, 1, 1), "dosya": "eski.pdf"}
kontrol("eski baskı → satır yok", main.kitap_duyuru_satiri(GUN) == "")
# 5) Hata → boş, paylaşım durmaz
def _patla(b):
    raise RuntimeError("deneme")
rehber_pdf.yayindaki_baski = _patla
kontrol("hata → satır yok", main.kitap_duyuru_satiri(GUN) == "")

# 6) Açıklamada: yalnız akşam özeti (post), site satırının hemen altında; sabah Reels'inde yok
bugun = datetime.now(main.TR_SAAT).date()
main.KITAP_DUYURU[bugun] = METIN
rehber_pdf.yayindaki_baski = lambda b: {"tarih": bugun, "dosya": "x.pdf"}
v = main.veri_hazirla(main.ornek_fiyatlar(), "@gunlukgumus")
v.update(main.GORIL_YOK)
post = main.aciklama_yaz(v, "post").split("\n")
reels = main.aciklama_yaz(v, "reels").split("\n")
kontrol("akşam özetinde satır var", METIN in post)
kontrol("satır site satırının hemen altında", METIN in post and post.index(METIN) == post.index(main.site_satiri()) + 1)
kontrol("sabah Reels'inde satır yok", METIN not in reels)
kontrol("açıklama 2.200 sınırının altında", len("\n".join(post)) <= 2200)
# 7) Bugün duyuru günü değilse açıklama değişmez
del main.KITAP_DUYURU[bugun]
kontrol("başka gün açıklama değişmez", METIN not in main.aciklama_yaz(v, "post").split("\n"))
rehber_pdf.yayindaki_baski = asil

if hata:
    print(f"{hata} hata")
    sys.exit(1)
print("Kitap duyurusu: tamam")
