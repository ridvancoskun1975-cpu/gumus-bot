# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Rehber kısa Reels'inin kadın sesiyle seslendirmesi (Rıdvan, 16 Ekim 2026: "rehber reelsler sesli olmalı. bayan sesi").

Ses Google'ın Gemini metinden konuşma servisinden gelir (ücretsiz kota; Google üretilen sesin sahipliğini
iddia etmez, ticari kullanım serbest). Resmî olmayan yollar (Edge sesi, Google Çeviri sesi) kullanılmaz.

Anahtar: ortam değişkeni GEMINI_API_KEY (iş akışı aynı adlı GitHub sırrından verir); yoksa özel gumus-kayit deposundaki ANAHTAR_DOSYASI
(iş akışı KAYIT_PAT ile okur; anahtar bu herkese açık depoya ve günlüklere hiç yazılmaz).

Her parça (soru, cevap, cümle, çağrı) ayrı istenir; böylece her sesin süresi bilinir ve görseldeki
öğe tam o anda gelir. Herhangi bir hata SesHatasi verir; bot o zaman Reels'i bugünkü gibi yalnızca
müzikle üretir (yedek yol kaldırılmaz).

Yerelde örnek:  GEMINI_API_KEY=... python bot/ses.py dene --konu 3 --ses Kore --cikti <klasör>
                (denemeler yedek modelle; ana modelle tam önizleme için --ana-model, kotayı yer)
Sesleri listele: GEMINI_API_KEY=... python bot/ses.py sesler
"""
import argparse
import array
import base64
import io
import json
import math
import os
import sys
import time
import wave
from pathlib import Path

import requests

SES_ACIK = True                       # False: kısa Reels yalnızca müzikle (bugünkü gibi)
MODEL = "gemini-3.8-flash-tts"
YEDEK_MODEL = "gemini-3.8-flash-lite-tts"   # ana model kota/servis hatası verirse
SES = "Sulafat"                       # Rıdvan seçti (16 Ekim 2026, 3 önizlemeden "Ses 2"; sıcak ton)
USLUP = ("Warm, trustworthy female narrator. Natural Istanbul Turkish, calm medium pace, "
         "clear articulation, like a friendly finance explainer on Instagram. No exaggeration.")
URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
SESLER_URL = "https://generativelanguage.googleapis.com/v1beta/voices"
KAYIT_DEPO = "ridvancoskun1975-cpu/gumus-kayit"
ANAHTAR_DOSYASI = "anahtarlar/gemini.txt"
ORNEKLEME = 24000                     # Gemini tek parça yanıtı: 24 kHz, mono, 16 bit WAV
ACIKLAMA_SATIRI = "🎙 Seslendirme yapay zekâ ile üretilmiştir."

CAGRI = "Rehberin tamamı profilde. Kaydedin, lazım olunca bakarsınız."

# Pazar analizinin erkek sesi (Rıdvan, 17 Ekim 2026: "Gemini erkek sesi seçelim"; analizin tamamı okunur).
# Rıdvan 17 Ekim 2026 10:29'da 3 örnekten "Ses 2"yi seçti: Orus. None yapılırsa pazar Reels'i sessiz (yalnızca
# müzik) gider. Başka aday dinlemek: `python bot/ses.py ornek` / "Ses örneği" iş akışı.
YORUM_SES = "Orus"
YORUM_EN_AZ = (6.0, 10.0, 10.0, 5.0)    # sn: kapak, kısa ve orta vade, kapanış
YORUM_EN_UZUN = 300                            # analizin tamamı ~2–3 dk; 5 dk'yı aşarsa sessiz Reels'e düşer
USLUP_ERKEK = ("Calm, trustworthy male narrator. Natural Istanbul Turkish, measured medium pace, clear articulation, "
               "like a professional weekly markets bulletin. Neutral and sober, no hype, no exaggeration.")
# Örnek okuma: pazar analizinin bir vade sayfası, seslendirmede okunacak biçimiyle (bot/yorum.py → ORNEK_YORUM).
ORNEK_METIN = ("Kısa vade, bir ile dört hafta. Yükseliş ağır basıyor, orta eğilim. Cuma toparlanması, kur desteği. "
               "Hafta başında gerileyen ons cuma günü toparlandı; gram fiyattaki artışa dolar kuru da katkı verdi. "
               "Ons toparlanmayı sürdürürse gram fiyat desteklenebilir; enflasyon verisi faiz beklentilerini "
               "sertleştirirse dalgalanma artabilir. İzlenecekler: ABD enflasyon verisi, TCMB kararı ve ons.")

# Kısa Reels'te okunacak metin: (soru, kısa cevap, cümle). Ekrandaki yazıyla aynı bilgiyi verir; rakamlar
# yanlış okunmasın diye yazıyla yazılır. Yeni bölüm eklenince buraya da satır eklenir; eklenmezse
# okuma_metni() bölümden kendisi üretir (sınama uyarır: python bot/test_ses.py).
OKUMA = {
    1: ("Ons nedir?",
        "Kısa cevap: bir troy ons, otuz bir virgül bin otuz beş gram.",
        "Altın, gümüş ve platin gibi değerli metaller, dünyada troy ons ile fiyatlanır."),
    2: ("Gram gümüş nasıl hesaplanır?",
        "Kısa cevap: otuz bir virgül bin otuz beşe bölün. Bu sayı, bir onstaki gram.",
        "Formül şu: ons gümüş, çarpı dolar kuru, bölü otuz bir virgül bin otuz beş."),
    3: ("Külçede dokuz yüz doksan dokuz ne demek?",
        "Kısa cevap: binde dokuz yüz doksan dokuz saf gümüş.",
        "Gümüşün saflığı binde, yani milyem olarak yazılır."),
    4: ("Altın gümüş paritesi ne anlatır?",
        "Kısa cevap: bir ons altının kaç ons gümüş ettiğini.",
        "Formül basit: ons altın, bölü ons gümüş."),
    5: ("Gümüş fiyatını ne hareket ettirir?",
        "Kısa cevap: gümüş talebinin yüzde ellisinden fazlası sanayiden gelir.",
        "Örneğin elektronik, güneş paneli ve otomotiv."),
    6: ("Kuyumcudaki fiyat neden farklı?",
        "Kısa cevap: farkı dört kalem açar. Makas, işçilik, vergi ve kur.",
        "Gösterge fiyat tek bir orta değerdir; alış ya da satış fiyatı değildir."),
    7: ("Gümüş nerede kullanılır?",
        "Kısa cevap: elektriği ve ısıyı en iyi ileten metal, gümüştür.",
        "Anahtar, devre kartı ve bağlantı noktalarında kullanılır."),
    8: ("Gümüş nereden gelir?",
        "Kısa cevap: dünyanın en büyük gümüş üreticisi Meksika.",
        "Gümüşün büyük kısmı kurşun çinko, bakır ve altın madenlerinden yan ürün olarak çıkar."),
    9: ("Gümüş fiyatı nerede belirlenir?",
        "Kısa cevap: tek bir borsa yok. Gümüş, hafta içi neredeyse yirmi dört saat alınıp satılır.",
        "Ekranlarda görülen ons fiyatı, bu işlemlerden oluşan anlık fiyattır."),
    10: ("Gümüş neden kararır?",
         "Kısa cevap: kükürt. Kararmanın asıl sebebi bu.",
         "Gümüş havadaki kükürtlü gazlarla tepkimeye girer; yüzeyde ince bir gümüş sülfür tabakası oluşur."),
    11: ("Külçe gümüş hangi boylarda olur?",
         "Kısa cevap: uluslararası piyasanın standart külçesi yaklaşık otuz bir kilo, yani bin ons kadar.",
         "Bireysel alımlarda genelde bir ons ile bir kilo arası boylar görülür."),
    12: ("Parite seksen iken, aynı değerdeki gümüş ne kadar yer kaplar?",
         "Kısa cevap: altının yüz kırk yedi katı hacim.",
         "Aynı değer için gümüş, altından parite kadar kat ağırdır."),
    13: ("Akçeden kuruşa, gümüş para.",
         "Kısa cevap: akçe, Osmanlı'nın gümüş sikkesiydi.",
         "İlk akçeler Orhan Gazi döneminde basıldı."),
    14: ("Gerçek gümüş nasıl anlaşılır?",
         "Kısa cevap: damga ilk ipucudur, ama kesin kanıt değildir.",
         "Gerçek gümüş ürünlerde genelde dokuz yüz yirmi beş ya da dokuz yüz doksan dokuz gibi bir saflık damgası bulunur."),
    15: ("Gümüşün simgesi neden A ve G harfleri?",
         "Kısa cevap: çünkü gümüşün Latince adı argentum.",
         "Bu ad, parlamak ve beyaz anlamına gelen çok eski bir köke dayanır."),
    16: ("Gümüş neden değerli metal sayılır?",
         "Kısa cevap: nadirdir. Bir ton yer kabuğunda ortalama yalnızca sıfır virgül sıfır yetmiş beş gram kadar gümüş vardır.",
         "Doğada bulunan, nadir ve ekonomik değeri yüksek metallere değerli metal denir."),
    17: ("Gümüş neden en parlak metaldir?",
         "Kısa cevap: taze ve temiz bir gümüş yüzey, görünür ışığın yüzde doksan beş ile yüzde doksan dokuzunu yansıtır.",
         "Serbest elektronlar ışığı geri yollar; gümüşün ışığı soğurduğu bölge ise morötesinde kalır."),
    18: ("Gümüş hangi birimlerle tartılır?",
         "Kısa cevap: gram ve kilogram. Türkiye'de gümüş gramla tartılır; Şanghay ve Hindistan borsalarında kilogram başına fiyatlanır.",
         "Türkiye'de metre sistemi, bin dokuz yüz otuz bir tarihli Ölçüler Kanunu ile zorunlu oldu."),
    19: ("Cevherden külçeye, gümüş nasıl üretilir?",
         "Kısa cevap: kabaca dört adımda. Çıkarma, zenginleştirme, ayrıştırma ve döküm.",
         "İki bin yirmi beşte madenden çıkan gümüşün yaklaşık dörtte üçü, kurşun çinko, bakır ve altın madenlerinden yan ürün olarak geldi."),
    20: ("Gümüş nasıl saflaştırılır?",
         "Kısa cevap: genelde elektrolizle. Bu yolla binde dokuz yüz doksan dokuz virgül dokuz ve üstü saflığa ulaşılabilir.",
         "Ham gümüş, gümüş nitrat çözeltisinde akımla çözülür; saf gümüş karşı levhada kristal hâlinde birikir."),
    21: ("Külçe sikke nedir?",
         "Kısa cevap: değeri büyük ölçüde içindeki değerli metalden gelen, resmî darphanelerin bastığı sikke.",
         "Üzerinde bir nominal değer yazar, ama değerini içindeki gümüşün ağırlığı ve saflığı belirler."),
    22: ("Koleksiyon değeri ile metal değeri farkı nedir?",
         "Kısa cevap: metal değeri sikkenin içindeki saf gümüşten gelir; koleksiyon değerini ise nadirlik, kondisyon, talep ve tarihî önem belirler.",
         "Kondisyon, Sheldon ölçeğiyle birden yetmişe kadar puanlanabilir."),
    23: ("Gümüş tıpta neden kullanılır?",
         "Kısa cevap: gümüş iyonu, mikropların proteinlerine bağlanıp onları bozar.",
         "Bu yüzden bazı yara örtülerinde ve kateter kaplamalarında bulunur; ağızdan alınan gümüş ise deride genellikle kalıcı bir renk değişikliği yapabilir."),
    24: ("Fotoğraf filmi gümüşle nasıl çalışır?",
         "Kısa cevap: ışığa duyarlı gümüş tuzlarıyla. Işık bu tuzlarda gizli bir görüntü bırakır; banyo onu siyah metal gümüşe çevirir.",
         "Bin sekiz yüz otuz dokuzda duyurulan dagerotipte görüntü, gümüş kaplı bir bakır levhada oluşurdu."),
    25: ("Güneş paneli ve elektrikli araç neden gümüş ister?",
         "Kısa cevap: iletkenlik. Bir otomobilde yüz elli ile iki yüz elli elektrik kontağı olabilir, çoğu gümüşlüdür.",
         "Güneş hücresinde de elektriği toplayan ince çizgiler, gümüşlü macunla basılır."),
    26: ("Gümüşhane adını nereden alır?",
         "Kısa cevap: yakınındaki gümüş madenlerinden. Gümüşhane, kabaca gümüş yeri demektir.",
         "Türk kaynaklarındaki eski adı Canca; Yunanca kökenli Argyropolis adı da gümüş şehri anlamına gelir."),
    27: ("Türkiye'de gümüş nereden çıkar?",
         "Kısa cevap: asıl gümüş yatağı Kütahya'daki Gümüşköy; gerisi kurşun, çinko ve altın madenlerinden yan ürün olarak gelir.",
         "İki bin on yedide Türkiye yaklaşık yüz elli ton gümüş üretti; bu, dünya maden üretiminin yüzde birinden azdı."),
    28: ("Tarihin ünlü gümüş madenleri hangileri?",
         "Kısa cevap: Atina'nın Laurion'u, İspanya'daki Roma madenleri, Orta Avrupa'nın madenleri ve Bolivya'daki Potosí.",
         "Potosí'de gümüş bin beş yüz kırk beşte bulundu; Amerika gümüşü Manila kalyonlarıyla Çin'e kadar ulaştı."),
    29: ("Para neden artık gümüş değil?",
         "Kısa cevap: bin sekiz yüz yetmişlerde birçok ülke parasını altına bağladı; Amerika bin sekiz yüz yetmiş üçte standart gümüş dolar basımını durdurdu.",
         "Yirminci yüzyılda gümüş pahalanınca, bozuk paralarda da yerini ucuz metallere bıraktı."),
    30: ("Merkez bankaları neden gümüş tutmaz?",
         "Kısa cevap: Uluslararası Para Fonu'nun kurallarına göre gümüş külçe rezerv sayılmaz; rezerv sayılan tek değerli metal altındır.",
         "Gümüş eskiden büyük devlet stoklarında dururdu; bu stoklar zamanla satıldı ya da kullanıldı."),
    31: ("Ons fiyatı neden dolarla verilir?",
         "Kısa cevap: dolar, uluslararası ticaretin ortak parası; gümüşün dünya fiyatı da ons başına dolarla verilir.",
         "Londra'da bin sekiz yüz doksan yedide başlayan gümüş fiyatı, ilk yıllarında ons başına peniyle veriliyordu."),
    32: ("Spot fiyat ve vadeli fiyat ne demek?",
         "Kısa cevap: spot, hemen teslimin fiyatıdır; Londra'da bu, iki iş günü sonra teslim demektir.",
         "Vadeli fiyat ise ileri bir tarihteki teslimin fiyatıdır; aradaki farkı çoğunlukla taşıma maliyeti açar."),
    33: ("Fiziki ve fiziki olmayan gümüş farkı nedir?",
         "Kısa cevap: fark dört soruda. Neye sahipsiniz, gümüş nerede durur, karşı taraf kim, elinize alabilir misiniz?",
         "Külçe elinizdeyse gümüşün kendisine sahipsiniz; hesapta, fonda ve sertifikada çoğu zaman bir alacağa ya da paya."),
    34: ("Dünyadaki gümüş nerede duruyor?",
         "Kısa cevap: bir kısmı Londra, New York ve Şanghay'daki kasa ve depolarda; çok daha fazlası evlerde, takıda ve eşyada.",
         "Londra kasalarında iki bin yirmi altı Eylül sonunda yaklaşık yirmi dokuz bin ton gümüş vardı; bu rakam her ay değişir."),
    35: ("Gümüş verileri nereden gelir?",
         "Kısa cevap: arz ve talep rakamlarını Silver Institute, ülke üretimini ABD Jeoloji Araştırmaları Kurumu, Londra fiyatını ve kasa verisini LBMA yayımlar.",
         "Okurken dört şeye bakın: kim yayımladı, hangi tarihe ait, ölçüm mü tahmin mi, birimi ne."),
    36: ("Bin dokuz yüz seksende gümüş piyasasında ne oldu?",
         "Kısa cevap: Hunt kardeşler gümüş biriktirirken ons elli dolara yaklaştı; kurallar sıkılaşınca sert düştü.",
         "Yirmi yedi Mart bin dokuz yüz seksende ons, New York'ta on dolar seksen sente indi; bu güne Gümüş Perşembe denir."),
    37: ("Gümüş haberlerini okurken nelere dikkat etmeli?",
         "Kısa cevap: beş soru sorun. Kim söyledi, hangi birim, hangi fiyat, neye göre, ölçüm mü tahmin mi?",
         "Birimi yazmayan bir gümüş fiyatı eksiktir: önce ons mu gram mı, dolar mı lira mı, ona bakın."),
    38: ("Gümüş sözlüğü: hangi terim ne demek?",
         "Kısa cevap: troy ons, milyem, parite, makas, prim ve spot gibi terimlerin kısa tanımları; her birinin yanında ayrıntılı anlatıldığı bölümün numarası var.",
         "Örneğin makas, alış ile satış fiyatı arasındaki farktır."),
}


class SesHatasi(Exception):
    pass


# ---------------------------------------------------------------- metin

# ---------------------------------------------------------------- para tutarı okunuşu
# Rıdvan, 29 Kasım 2026 11:30: para tutarı "yetmiş bir lira kırk dört kuruş" biçiminde okunsun. O günün pazar
# Reels'inde Gemini (Orus) "Gram gümüş 71,44 lira" cümlesini "yetmiş bir lira kırk dört lira" diye okudu: rakamı
# kendisi "yetmiş bir lira kırk dört" diye açıp metindeki "lira"yı da okudu. Bu yüzden lira tutarları Gemini'ye
# rakamla gitmez, burada yazıya çevrilir. Yalnız en çok iki ondalıklı tutarlar para sayılır; "50,7870" gibi kur ya
# da "31,1035" gibi sayılar, yüzdeler ve birimsiz sayılar Gemini'ye eskisi gibi rakamla kalır.

# Dolar tutarı da yazıyla okunur ("43,75 $" → "kırk üç dolar yetmiş beş sent"; "50,00 $" → "elli dolar"). Rıdvan
# 30 Kasım 2026 19:28 "A" (dolar da yazıyla), 23:07 ses örneği B'ye "b uygun". False: dolar eskisi gibi rakamla
# Gemini'ye gider ("43,75 dolar"); "Ses örneği" iş akışında dolar_yaziyla: false yalnız o çalıştırmada kapatır.
DOLAR_YAZIYLA = True

_BIRLER = ("", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz")
_ONLAR = ("", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan")
_BUYUK = ("", "bin", "milyon", "milyar", "trilyon")


def _yuzler(n):
    """0–999 → kelimeler listesi ("yüz", "bir yüz" değil)."""
    y, o, b = n // 100, n // 10 % 10, n % 10
    k = []
    if y:
        k += ([] if y == 1 else [_BIRLER[y]]) + ["yüz"]
    if o:
        k.append(_ONLAR[o])
    if b:
        k.append(_BIRLER[b])
    return k


def sayi_yazi(n):
    """Tam sayıyı Türkçe yazıya çevirir: 71 → "yetmiş bir", 100 → "yüz", 1000 → "bin", 1234 → "bin iki yüz otuz
    dört", 1000000 → "bir milyon"."""
    n = int(n)
    if n == 0:
        return "sıfır"
    if n < 0:
        return "eksi " + sayi_yazi(-n)
    k, i = [], 0
    while n:
        grup = n % 1000
        if grup:
            if i >= len(_BUYUK):
                raise ValueError("sayı çok büyük")
            # "bin" tek başına ("bir bin" değil); "bir milyon", "bir milyar" ise "bir"li
            parca = ([] if (i == 1 and grup == 1) else _yuzler(grup)) + ([_BUYUK[i]] if i else [])
            k = parca + k
        n //= 1000
        i += 1
    return " ".join(k)


# Tutar: binlik noktalı (1.234 / 1.000.000) ya da düz tam sayı, isteğe bağlı en çok iki ondalık. Önünde rakam,
# nokta ya da virgül olmamalı; ardından rakam ya da üçüncü ondalık gelmemeli (50,7870 dışarıda kalır).
_TUTAR = r"(?<![\d.,])(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d{1,2}))?(?![\d])(?!,\d)"
# Birim tek başına durmalı: "liraya", "lirayı", "₺'ydi", "TL'den" gibi ekli biçimler dokunulmadan kalır (ek
# "kuruş"a uyumla taşınmalı, ör. "kuruştan"; şimdilik Gemini'ye eskisi gibi kalır).
_EKSIZ = r"(?![\w'’])"


def _tutar_yazi(tam, ondalik, birim, alt_birim):
    lira = int(tam.replace(".", ""))
    kurus = int((ondalik or "0").ljust(2, "0"))
    if lira and kurus:
        return f"{sayi_yazi(lira)} {birim} {sayi_yazi(kurus)} {alt_birim}"
    if kurus:
        return f"{sayi_yazi(kurus)} {alt_birim}"
    return f"{sayi_yazi(lira)} {birim}"


def para_oku(metin, dolar=None):
    """Metindeki lira (ve dolar ayarı açıksa dolar) tutarlarını yazıya çevirir.
    "71,44 lira" / "71,44 ₺" / "71,44 TL" → "yetmiş bir lira kırk dört kuruş"; "71,00 ₺" → "yetmiş bir lira";
    "1.234,56 ₺" → "bin iki yüz otuz dört lira elli altı kuruş"; "0,05 ₺" → "beş kuruş"; aralık "62,92 ile 85,10 lira"
    ya da "62,92–85,10 ₺" → iki tutar da yazıyla, araya "ile". "53,20 $" / "53,20 dolar" → "elli üç dolar yirmi sent".
    dolar=None: DOLAR_YAZIYLA (varsayılan açık)."""
    import re
    dolar = DOLAR_YAZIYLA if dolar is None else dolar
    birimler = [(r"(?:₺|TL" + _EKSIZ + r"|lira" + _EKSIZ + r")", "lira", "kuruş")]
    if dolar:
        birimler.append((r"(?:\$|dolar" + _EKSIZ + r")", "dolar", "sent"))
    for birim_re, birim, alt in birimler:
        # önce aralık (ilk tutarın birimi yok): "62,92 ile 85,10 lira", "62,92–85,10 ₺"
        metin = re.sub(_TUTAR + r"\s*(?:–|-|\s+ile\s+)\s*" + _TUTAR + r"\s*" + birim_re,
                       lambda m: (f"{_tutar_yazi(m[1], m[2], birim, alt)} ile "
                                  f"{_tutar_yazi(m[3], m[4], birim, alt)}"), metin)
        metin = re.sub(_TUTAR + r"\s*" + birim_re, lambda m: _tutar_yazi(m[1], m[2], birim, alt), metin)
    return metin


def _sozlu(metin):
    """Elle yazılmamış bölüm için kaba sözlü biçim: simgeleri kelimeye çevirir. Lira tutarları yazıya çevrilir
    (para_oku; Rıdvan 29 Kasım 2026 11:30); öbür rakamlar Gemini'ye kalır."""
    import re
    m = metin.strip()
    m = re.sub(r"%\s*(\d[\d.,]*)\+", r"yüzde \1'den fazla", m)
    m = re.sub(r"%\s*(\d[\d.,]*)", r"yüzde \1", m)
    m = re.sub(r"(\d[\d.,]*)×", r"\1 kat", m)
    m = re.sub(r"(\d)\s*kg\b", r"\1 kilogram", m)
    m = re.sub(r"(\d)\s*g\b", r"\1 gram", m)
    for a, b in (("~", "yaklaşık "), ("÷", " bölü "), ("×", " çarpı "), ("=", " eşittir "), ("→", ", "),
                 ("₺", " lira"), ("/", " "), ("·", ","), ("#", "")):
        m = m.replace(a, b)
    return para_oku(re.sub(r"\s+", " ", m).strip())


def okuma_metni(konu, bolum):
    """Kısa Reels'in dört okuma parçası: soru, cevap, cümle, çağrı."""
    if konu in OKUMA:
        soru, cevap, cumle = OKUMA[konu]
    else:
        ilk = bolum["sayfalar"][0]
        soru = _sozlu(bolum["baslik"])
        cevap = f"Kısa cevap: {_sozlu(bolum['buyuk'])}, {_sozlu(bolum['buyuk_alt'])}."
        cumle = _sozlu((ilk.get("maddeler") or [bolum["alt"]])[0])
    return {"soru": soru, "cevap": cevap, "cumle": cumle, "cagri": CAGRI}


# ---------------------------------------------------------------- anahtar

def anahtar():
    a = os.environ.get("GEMINI_API_KEY", "").strip()
    if a:
        return a
    pat = os.environ.get("KAYIT_PAT", "").strip()
    if not pat:
        raise SesHatasi("GEMINI_API_KEY ya da KAYIT_PAT tanımlı değil")
    try:
        r = requests.get(f"https://api.github.com/repos/{KAYIT_DEPO}/contents/{ANAHTAR_DOSYASI}",
                         headers={"Authorization": f"Bearer {pat}", "Accept": "application/vnd.github.raw"},
                         timeout=30)
    except requests.RequestException as e:
        raise SesHatasi(f"anahtar dosyasına ulaşılamadı ({type(e).__name__})")
    if r.status_code == 404:
        raise SesHatasi(f"{KAYIT_DEPO} içinde {ANAHTAR_DOSYASI} yok")
    if r.status_code != 200:
        raise SesHatasi(f"anahtar dosyası okunamadı ({r.status_code})")
    a = r.text.strip()
    if not a:
        raise SesHatasi("anahtar dosyası boş")
    return a


# ---------------------------------------------------------------- Gemini

ISTEK_SN = 120   # sn: tek Gemini isteğinin en uzun süresi (bağlanma ve okuma)


def _istek(metin, ses, uslup, model, anahtar_, zaman_asimi=ISTEK_SN):
    govde = {
        "model": model,
        "input": [{"type": "user_input",
                   "content": [{"type": "text", "text": metin,
                                "annotations": [{"type": "speech_metadata", "style": uslup}]}]}],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": ses}]},
    }
    try:
        r = requests.post(URL, json=govde, timeout=zaman_asimi,
                          headers={"x-goog-api-key": anahtar_, "Content-Type": "application/json"})
    except requests.RequestException as e:
        return None, f"bağlantı hatası ({type(e).__name__})", True
    if r.status_code != 200:
        try:
            mesaj = r.json().get("error", {}).get("message", "")[:200]
        except ValueError:
            mesaj = r.text[:200]
        gunluk = r.status_code == 429 and "per day" in mesaj   # günlük kota: beklemek işe yaramaz
        return None, f"{r.status_code} {mesaj}", r.status_code in (429, 500, 502, 503, 504) and not gunluk
    try:
        veri = r.json()
        sesler = [c for s in veri.get("steps", []) if s.get("type") == "model_output"
                  for c in s.get("content", []) if c.get("type") == "audio" and c.get("data")]
        if not sesler:
            return None, "yanıtta ses yok", False
        return base64.b64decode(sesler[-1]["data"]), None, False
    except (ValueError, KeyError, TypeError) as e:
        return None, f"yanıt çözülemedi ({type(e).__name__})", False


SON_AN_PAYI = 5.0   # sn: son ana bundan az kalmışsa yeni istek atılmaz


def _son_ana_kalan(son_an):
    """Süre bütçesine (bot/butce.py → seslendirme_son_ani) kalan saniye; son_an yoksa None (sınırsız)."""
    return None if son_an is None else son_an - time.monotonic()


def seslendir(metin, ses=SES, uslup=USLUP, anahtar_=None, model=MODEL, son_an=None):
    """Metni tek modelle sese çevirir; 24 kHz mono 16 bit PCM örneklerini (array('h')) döndürür.
    Geçici hatada (meşgul, dakikalık sınır) iki kez daha dener; günlük kota dolduysa beklemez.

    son_an (time.monotonic): üretimin süre bütçesi (bot/butce.py). Bu andan sonra istek atılmaz, bekleme yapılmaz;
    istek süresi de kalanla sınırlanır. Yetişmeyen seslendirme SesHatasi verir, Reels yalnız müzikle gider
    (4 Kasım 2026: takılan üretim adım sınırına kadar bekleyip paylaşımı kaçırdı)."""
    anahtar_ = anahtar_ or anahtar()
    son_hata = None
    for deneme in range(4):
        kalan = _son_ana_kalan(son_an)
        if kalan is not None and kalan < SON_AN_PAYI:
            raise SesHatasi(f"{son_hata + '; ' if son_hata else ''}seslendirme için süre bütçesi bitti")
        ham, hata, gecici = _istek(metin, ses, uslup, model, anahtar_,
                                   zaman_asimi=ISTEK_SN if kalan is None else min(ISTEK_SN, kalan))
        if ham is not None:
            return _pcm(ham)
        son_hata = f"{model}: {hata}"
        print(f"Uyarı: seslendirme denemesi başarısız ({son_hata})", file=sys.stderr)
        if not gecici or deneme == 3:
            break
        # dakikalık sınırda (429) Gemini kaç saniye beklenmesini söylüyorsa o kadar (en çok 65 sn)
        import re
        m = re.search(r"retry in (\d+(?:\.\d+)?)s", hata or "")
        bekle = min(65.0, float(m.group(1)) + 1) if m else 5 * (deneme + 1)
        kalan = _son_ana_kalan(son_an)
        if kalan is not None and bekle > kalan - SON_AN_PAYI:
            raise SesHatasi(f"{son_hata}; yeniden deneme için süre bütçesi yok")
        time.sleep(bekle)
    raise SesHatasi(son_hata or "bilinmeyen hata")


def _pcm(ham):
    """WAV (RIFF) ya da başlıksız 16 bit PCM'i örnek dizisine çevirir."""
    if ham[:4] == b"RIFF":
        with wave.open(io.BytesIO(ham)) as w:
            if w.getsampwidth() != 2 or w.getnchannels() != 1:
                raise SesHatasi(f"beklenmeyen ses biçimi ({w.getnchannels()} kanal, {w.getsampwidth() * 8} bit)")
            if w.getframerate() != ORNEKLEME:
                raise SesHatasi(f"beklenmeyen örnekleme hızı ({w.getframerate()})")
            ham = w.readframes(w.getnframes())
    ornek = array.array("h")
    ornek.frombytes(ham[: len(ham) // 2 * 2])
    if sys.byteorder == "big":
        ornek.byteswap()
    if len(ornek) < ORNEKLEME // 4:
        raise SesHatasi("ses çok kısa")
    return ornek


def kirp(ornek, esik=500, pay=0.05):
    """Baştaki ve sondaki sessizliği atar (pay kadar bırakır)."""
    p = int(pay * ORNEKLEME)
    ilk = next((i for i, x in enumerate(ornek) if abs(x) > esik), 0)
    son = next((i for i in range(len(ornek) - 1, -1, -1) if abs(ornek[i]) > esik), len(ornek) - 1)
    return ornek[max(0, ilk - p): min(len(ornek), son + p)]


# Okuma hızı (Rıdvan, 17 Ekim 2026: "Sesleri 1,5 hızlandır hepsini"): Gemini'nin okuması perdesi değişmeden
# (ffmpeg atempo) bu kat hızlandırılır; rehber, arşiv ve pazar Reels'i ile ses örneklerinin hepsinde. 1.0: kapalı.
HIZ = 1.5
HIZLANDIRMA_SN = 60   # sn: hızlandırmanın ffmpeg'i en çok bu kadar (≤ 5 dk ses için birkaç sn sürer; bot/butce.py)


def hizlandir(ornek, oran=None):
    """PCM örneklerini perdeyi koruyarak oran kat hızlandırır (ffmpeg atempo). ffmpeg yoksa ya da hata olursa
    SesHatasi (seslendirme yapılamadı sayılır; Reels yalnızca müzikle gider)."""
    import shutil
    import subprocess
    oran = HIZ if oran is None else oran
    if not ornek or abs(oran - 1.0) < 1e-6:
        return ornek
    try:
        ffmpeg = shutil.which("ffmpeg") or __import__("imageio_ffmpeg").get_ffmpeg_exe()
    except Exception as e:
        raise SesHatasi(f"hızlandırma için ffmpeg yok ({type(e).__name__})")
    ham = array.array("h", ornek)
    if sys.byteorder == "big":
        ham.byteswap()
    try:
        # Süre sınırı (bot/butce.py): takılan ffmpeg öldürülür, seslendirme yapılamadı sayılır (Reels müzikle gider).
        r = subprocess.run([ffmpeg, "-loglevel", "error", "-f", "s16le", "-ar", str(ORNEKLEME), "-ac", "1", "-i", "-",
                            "-filter:a", f"atempo={oran}", "-f", "s16le", "-ar", str(ORNEKLEME), "-ac", "1", "-"],
                           input=ham.tobytes(), capture_output=True, timeout=HIZLANDIRMA_SN)
    except subprocess.TimeoutExpired:
        raise SesHatasi(f"hızlandırma {HIZLANDIRMA_SN} sn içinde bitmedi; ffmpeg öldürüldü") from None
    if r.returncode != 0 or not r.stdout:
        raise SesHatasi(f"hızlandırma yapılamadı ({r.stderr.decode(errors='replace')[:120]})")
    cikti = array.array("h")
    cikti.frombytes(r.stdout[: len(r.stdout) // 2 * 2])
    if sys.byteorder == "big":
        cikti.byteswap()
    return cikti


def sure(ornek):
    return len(ornek) / ORNEKLEME


def iz_yaz(parcalar, toplam_sn, yol):
    """[(başlangıç_sn, örnekler)] parçalarını sessiz bir iz üstüne yerleştirip mono WAV yazar."""
    iz = array.array("h", bytes(2 * int(toplam_sn * ORNEKLEME)))
    for bas, ornek in parcalar:
        i = int(bas * ORNEKLEME)
        if i + len(ornek) > len(iz):
            raise SesHatasi("ses parçası videonun sonunu aşıyor")
        iz[i:i + len(ornek)] = ornek
    if sys.byteorder == "big":
        iz.byteswap()
    with wave.open(str(yol), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(ORNEKLEME)
        w.writeframes(iz.tobytes())


# ---------------------------------------------------------------- kısa Reels zamanlaması

VARSAYILAN_ZAMAN = {"cevap": 1.6, "aciklama": 3.6, "cagri": 8.0, "isik": 6.2}   # sessiz Reels (bugünkü)
VARSAYILAN_SURE = 12


def zamanla(sureler):
    """Ses parçalarının sürelerinden görsel geliş anlarını, ses başlangıçlarını ve video süresini hesaplar.

    Görsel öğe sesiyle birlikte gelir; ses kısaysa bugünkü anlar korunur (öğeler daha erken gelmez).
    """
    bas = {"soru": 0.4}
    z = {}
    z["cevap"] = round(max(VARSAYILAN_ZAMAN["cevap"], bas["soru"] + sureler["soru"] + 0.35), 2)
    bas["cevap"] = z["cevap"] + 0.15
    z["aciklama"] = round(max(VARSAYILAN_ZAMAN["aciklama"], bas["cevap"] + sureler["cevap"] + 0.45), 2)
    bas["cumle"] = z["aciklama"] + 0.2
    z["cagri"] = round(max(VARSAYILAN_ZAMAN["cagri"] - 2.0, bas["cumle"] + sureler["cumle"] + 0.5), 2)
    bas["cagri"] = z["cagri"] + 0.1
    z["isik"] = round(z["aciklama"] + (z["cagri"] - z["aciklama"]) * 0.6, 2)
    toplam = max(VARSAYILAN_SURE, bas["cagri"] + sureler["cagri"] + 1.6)
    return z, bas, math.ceil(round(toplam, 3) * 10) / 10


def modeller(deneme=False):
    """Denemede (paylaşmayan çalıştırma, yerel örnek) yalnızca yedek model: ana modelin günlük kotası cumartesi
    paylaşımına kalsın (Rıdvan, 16 Ekim 2026: "google ses denemeleri yedek model ile yapılmalı")."""
    return (YEDEK_MODEL,) if deneme else (MODEL, YEDEK_MODEL)


def _butce_bitti(son_an):
    kalan = _son_ana_kalan(son_an)
    return kalan is not None and kalan < SON_AN_PAYI


def _son_an_arg(son_an):
    """seslendir'e son_an yalnız verilmişse geçer (sınamalardaki eski sahte seslendir'ler parametreyi tanımaz)."""
    return {"son_an": son_an} if son_an is not None else {}


def kisa_seslendir(konu, bolum, klasor, ses=SES, anahtar_=None, deneme=False, son_an=None):
    """Kısa Reels için ses izi üretir. {"zaman", "sure", "wav", "ses", "metin", "model"} ya da SesHatasi.
    son_an: süre bütçesi (seslendir)."""
    metin = okuma_metni(konu, bolum)
    anahtar_ = anahtar_ or anahtar()
    # Bir Reels'in bütün parçaları aynı modelden: ana model yarıda kalırsa (ör. günlük kota) hepsi yedek
    # modelle baştan okunur, ses tonu parça parça değişmesin. Ücretsiz kota ~10 istek/gün/model; Reels 4 ister.
    hata, ornekler = None, None
    for model in modeller(deneme):
        if hata is not None and _butce_bitti(son_an):   # yedek modele geçmeye süre kalmadı
            break
        try:
            ornekler = {ad: hizlandir(kirp(seslendir(metin[ad], ses=ses, anahtar_=anahtar_, model=model,
                                                     **_son_an_arg(son_an))))
                        for ad in ("soru", "cevap", "cumle", "cagri")}
            break
        except SesHatasi as e:
            hata = e
    if ornekler is None:
        raise hata
    sureler = {ad: sure(o) for ad, o in ornekler.items()}
    if sum(sureler.values()) > 40:
        raise SesHatasi(f"seslendirme çok uzun ({sum(sureler.values()):.1f} sn)")
    zaman, bas, toplam = zamanla(sureler)
    wav = Path(klasor) / f"_ses-kisa{konu}.wav"
    iz_yaz([(bas[ad], ornekler[ad]) for ad in ornekler], toplam, wav)
    return {"zaman": zaman, "sure": toplam, "wav": wav, "ses": ses, "metin": metin, "model": model,
            "parca_sn": {ad: round(s, 2) for ad, s in sureler.items()}}


# ---------------------------------------------------------------- rehber günü: bölümün tamamı (kare kare)
# Rıdvan, 17 Ekim 2026: "Tabii ki tamamının okunması gerekiyor." Rehber günü Reels'inde ekranda hikâye videosunun
# büyük yazılı kareleri döner; her karenin yazısı okunur, kare okuma bitince değişir.

KARE_ON, KARE_ARD = 0.35, 0.6          # sn: karenin başında sessizlik, okumadan sonra bekleme
KARE_EN_AZ = {"kapak": 3.0, "kare": 4.0}
SON_EK = 1.2                           # son karede müzik kararırken
REHBER_EN_UZUN = 240                   # sn: bundan uzun seslendirme olmaz (yedek yol: müzikli)


def okunur(metin):
    """Ekrandaki yazıyı okunacak hâle getirir: simgeler kelimeye, birimler açık yazıya.

    Para tutarları yazıya çevrilir (para_oku): "71,44 lira" / "71,44 ₺" → "yetmiş bir lira kırk dört kuruş",
    aralık "62,92–85,10 ₺" → "altmış iki lira doksan iki kuruş ile seksen beş lira on kuruş". Neden: 29 Kasım 2026
    pazar Reels'inde Gemini "71,44 lira"yı "yetmiş bir lira kırk dört lira" diye okudu; Rıdvan 29 Kasım 2026 11:30:
    tutar "yetmiş bir lira kırk dört kuruş" biçiminde okunsun. Dolar tutarı da yazıya döner ("53,20 $" → "elli üç
    dolar yirmi sent"; DOLAR_YAZIYLA, Rıdvan 30 Kasım 2026 19:28 "A").
    Öbür rakamlar (yüzdeler, kur gibi ikiden çok ondalıklı sayılar, birimsiz sayılar) Gemini'ye kalır (Türkçe
    okuyor: "31,1035" → "otuz bir virgül bin otuz beş")."""
    import re
    m = " " + metin.strip() + " "
    m = re.sub(r"dolar\s*/\s*TL", "dolar kuru", m, flags=re.I)
    m = re.sub(r"(\d[\d.,]*)\s*g\s*/\s*cm³", r"santimetreküpte \1 gram", m)
    m = re.sub(r"\bTL\b", "lira", m)
    m = re.sub(r"±\s*", " artı eksi ", m)
    m = re.sub(r"%\s*(\d[\d.,]*)\+", r"yüzde \1'den fazla", m)
    m = re.sub(r"%\s*(\d[\d.,]*)", r"yüzde \1", m)
    m = re.sub(r"#(\d+)", r"\1 numara", m)
    m = re.sub(r"(\d[\d.,]*)\s*×(?!\s*\d)", r"\1 kat", m)
    m = re.sub(r"(\d)\s*–\s*(\d)", r"\1 ile \2", m)
    m = re.sub(r"(\d)\s*kg\b", r"\1 kilogram", m)
    m = re.sub(r"(\d)\s*g\b", r"\1 gram", m)
    m = re.sub(r"(\d[\d.,]*)\s*\$", r"\1 dolar", m)
    m = re.sub(r"\bAu\b", "altın", m)
    m = re.sub(r"\bAg\b", "gümüş", m)
    for a_, b_ in (("~", " yaklaşık "), ("÷", " bölü "), ("×", " çarpı "), ("=", " eşittir "), ("→", ", "),
                   ("₺", " lira"), ("/", " "), ("·", ","), ("•", ","), ("#", "")):
        m = m.replace(a_, b_)
    m = re.sub(r"\s+([,.;:!?)])", r"\1", m)
    m = re.sub(r"\(\s+", "(", m)
    # en sonda: "₺" ve "TL" artık "lira", aralıklar "ile"; tutarlar yazıya (Rıdvan, 29 Kasım 2026 11:30)
    return para_oku(re.sub(r"\s+", " ", m).strip())


# Kimyasal simgeyi konu edinen bölümde simgeler harf harf okunur (#15 "Gümüşün simgesi neden Ag?": "simgesi gümüş"
# diye okunmasın). Başka her yerde (#4'teki "Au ÷ Ag", pazar yorumu) okunur() Au'yu altın, Ag'yi gümüş okumaya devam eder.
HARF_OKUNAN = {15}
SIMGE_HARF = {"Ag": "A ve G harfleri", "Au": "A ve U harfleri", "Pb": "P ve B harfleri", "Fe": "F ve E harfleri"}


def _harfle(metin):
    import re
    for simge, harf in SIMGE_HARF.items():
        metin = re.sub(rf"\b{simge}\b", harf, metin)
    return metin


def _cumle(metin):
    metin = metin.strip()
    return metin if not metin or metin[-1] in ".!?…:" else metin + "."


# Rehber Reels'inin son karesi (site kartı) okunurken (Rıdvan, 19 Ekim 2026: web sayfası tanıtımı). Alan adı Türkçe
# okunuşuyla yazılır ("gunlukgumus.com" harf harf okunmasın).
SITE_OKUMA = ("Gümüş rehberinin tamamı, hesap makinesi, son 30 günün grafiği ve ay ay geçmiş fiyatlar "
              "günlük gümüş nokta com'da. Link bio'da.")


def rehber_metinleri(no, bolum, kareler, sonraki=None, site_karti=False):
    """Rehber Reels'inin kare kare okunacak metinleri: [kapak, kare 1, …]. kareler: rehber_hikaye.kareleri_planla
    çıktısı (kapak hariç öğe listeleri). Kapakta soru ve elle yazılmış kısa cevap (OKUMA), sonra her karenin yazısı
    (sayfa başlığı, büyük rakam, formül, tablo, maddeler; kaynak notu okunmaz). Son kareye kapanış eklenir."""
    oku = (lambda m: okunur(_harfle(m))) if no in HARF_OKUNAN else okunur
    soru, cevap, _ = (OKUMA[no] if no in OKUMA else
                      (oku(bolum["baslik"]), f"Kısa cevap: {oku(bolum['buyuk'])}, {oku(bolum['buyuk_alt'])}.", ""))
    metinler = [f"{_cumle(soru)} {_cumle(cevap)}"]
    for kare in kareler:
        parcalar = []
        for o in kare:
            t = o["tip"]
            if t == "bas":
                parcalar.append(_cumle(oku(o["baslik"])))
            elif t == "buyuk":
                alt = (o.get("buyuk_alt") or "").strip()
                bag = " eşittir " if alt.startswith("=") else ", "
                alt = alt.lstrip("= ").strip()
                parcalar.append(_cumle(oku(o["buyuk"] + (bag + alt if alt else ""))))
            elif t == "formul":
                parcalar.append(_cumle(oku(o["metin"])))
            elif t == "satir":
                parcalar.append(_cumle(f"{oku(o['etiket'])}: {oku(o['deger'])}"))
            elif t == "madde":
                parcalar.append(_cumle(oku(o["metin"])))
            # "devam" (sayfa başlığı zaten okundu) ve "not" (kaynak) okunmaz
        metinler.append(" ".join(p_ for p_ in parcalar if p_))
    kapanis = "Kaydedin, lazım olunca bakarsınız."
    if sonraki:
        # sonraki: bir sonraki bölümün başlığı (main.py); o bölüm harf okunuyorsa başlığı da öyle okunur
        kapanis += f" Sıradaki bölüm: {_cumle(okunur(_harfle(sonraki) if no + 1 in HARF_OKUNAN else sonraki))}"
    metinler[-1] = f"{metinler[-1]} {kapanis}".strip()
    if site_karti:
        metinler.append(SITE_OKUMA)
    return metinler


def rehber_seslendir(metinler, klasor, ad, ses=SES, anahtar_=None, deneme=False, uslup=USLUP, en_az=None,
                     en_uzun=None, son_an=None):
    """Her karenin (sahnenin) metnini okur, kareleri ses süresine göre zamanlar ve ses izini yazar.
    en_az: her karenin en kısa süresi (liste; yoksa rehber: kapak 3, kare 4 sn). Pazar Reels'i de kullanır
    (erkek sesi, kendi üslubu ve süreleri). son_an: süre bütçesi (seslendir; bot/butce.py → seslendirme_son_ani):
    geçilirse SesHatasi, Reels yalnız müzikle gider.
    Dönüş: {"kare_sn": [her karenin ekranda kalma süresi], "sure", "wav", "ses", "model", "metin", "parca_sn"}."""
    anahtar_ = anahtar_ or anahtar()
    hata, ornekler = None, None
    for model in modeller(deneme):      # bütün kareler aynı modelden (ses tonu karışmasın)
        if hata is not None and _butce_bitti(son_an):   # yedek modele geçmeye süre kalmadı
            break
        try:
            ornekler = [hizlandir(kirp(seslendir(m, ses=ses, uslup=uslup, anahtar_=anahtar_, model=model,
                                                 **_son_an_arg(son_an)))) if m else None
                        for m in metinler]
            break
        except SesHatasi as e:
            hata = e
    if ornekler is None:
        raise hata
    parca = [sure(o) if o is not None else 0.0 for o in ornekler]
    kare_sn = []
    for i, p_ in enumerate(parca):
        alt = en_az[i] if en_az else KARE_EN_AZ["kapak" if i == 0 else "kare"]
        kare_sn.append(round(max(alt, KARE_ON + p_ + KARE_ARD), 2))
    kare_sn[-1] = round(kare_sn[-1] + SON_EK, 2)
    toplam = round(sum(kare_sn), 2)
    if toplam > (en_uzun or REHBER_EN_UZUN):
        raise SesHatasi(f"seslendirme çok uzun ({toplam:.0f} sn)")
    bas, parcalar = 0.0, []
    for o, d in zip(ornekler, kare_sn):
        if o is not None:
            parcalar.append((bas + KARE_ON, o))
        bas += d
    wav = Path(klasor) / f"_ses-{ad}.wav"
    iz_yaz(parcalar, toplam + 0.05, wav)
    return {"kare_sn": kare_sn, "sure": toplam, "wav": wav, "ses": ses, "model": model, "metin": metinler,
            "parca_sn": [round(x, 2) for x in parca]}


# ---------------------------------------------------------------- komut satırı

def ornek_sesler(sesler, klasor, metin=ORNEK_METIN, uslup=USLUP_ERKEK, anahtar_=None, metin_verildi=False):
    """Ses seçimi için örnek: her ses aynı metni bir kez okur (ses başına 1 okuma, yalnızca yedek model; ana
    modelin kotası paylaşıma kalır). Her biri telefonda açılsın diye siyah ekranlı mp4 olur: ses-1.mp4, ses-2.mp4…
    metin_verildi: metin elle verildi (--metin); pazar Reels'indeki yoldan geçer (_cumle(okunur(…)), içinde
    para_oku), Gemini'ye giden son metin günlüğe ve klasöre (metin.txt) yazılır.
    Dönüş: [(dosya adı, ses, süre sn)]. Günlük kota dolarsa kalanlar atlanır, hata yazılır."""
    import subprocess
    anahtar_ = anahtar_ or anahtar()
    klasor = Path(klasor)
    klasor.mkdir(parents=True, exist_ok=True)
    try:
        import shutil
        ffmpeg = shutil.which("ffmpeg") or __import__("imageio_ffmpeg").get_ffmpeg_exe()
    except Exception:
        ffmpeg = None
    sonuc = []
    okunacak = _cumle(okunur(metin)) if metin_verildi else okunur(metin)
    if metin_verildi:
        (klasor / "metin.txt").write_text(okunacak + "\n", encoding="utf-8")
        print(f"Gemini'ye giden metin (model {YEDEK_MODEL}, hız {HIZ}, dolar yazıyla: {DOLAR_YAZIYLA}):\n{okunacak}")
    for i, ad in enumerate(sesler, 1):
        try:
            o = hizlandir(kirp(seslendir(okunacak, ses=ad, uslup=uslup, anahtar_=anahtar_, model=YEDEK_MODEL)))
        except SesHatasi as e:
            print(f"Uyarı: {ad} okunamadı ({e})", file=sys.stderr)
            if "per day" in str(e) or "günlük" in str(e):
                break
            continue
        wav = klasor / f"ses-{i}.wav"
        iz_yaz([(0.3, o)], sure(o) + 0.8, wav)
        dosya = wav
        if ffmpeg:
            mp4 = klasor / f"ses-{i}.mp4"
            subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=0x14161a:s=720x1280:r=10",
                            "-i", str(wav), "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                            "-b:a", "128k", "-movflags", "+faststart", str(mp4)], check=True)
            wav.unlink()
            dosya = mp4
        sonuc.append((dosya.name, ad, round(sure(o), 1)))
        print(f"Ses {i}: {ad} → {dosya.name} ({sure(o):.1f} sn)")
    return sonuc


def _sesler(dil="tr-TR", cinsiyet="female"):
    r = requests.get(SESLER_URL, headers={"x-goog-api-key": anahtar()},
                     params={"language_code": dil, "gender": cinsiyet, "page_size": 200}, timeout=60)
    r.raise_for_status()
    for v in r.json().get("voices", []):
        print(v.get("id"), "|", v.get("display_name"), "|", v.get("language_code"), "|", v.get("gender"),
              "|", v.get("pitch"), "|", (v.get("description") or "")[:120])


def main():
    global DOLAR_YAZIYLA
    ap = argparse.ArgumentParser()
    ap.add_argument("komut", choices=["dene", "sesler", "metin", "ornek"])
    ap.add_argument("--cinsiyet", default="female", choices=["female", "male"])
    ap.add_argument("--sesler", default="", help="ornek: virgülle ses adları, ör. Charon,Orus,Sadaltager")
    ap.add_argument("--uslup", default="", help="ornek: boşsa erkek anlatıcı üslubu (USLUP_ERKEK)")
    ap.add_argument("--metin", default="", help="ornek: okunacak metin; boşsa ORNEK_METIN. Pazar Reels'indeki yoldan "
                    "geçer (okunur → para_oku); --sesler boşsa YORUM_SES")
    ap.add_argument("--dolar-yaziyla", nargs="?", const="true", default="", choices=["", "true", "false"],
                    help="ornek: boşsa ses.DOLAR_YAZIYLA (açık: \"53,20 $\" → \"elli üç dolar yirmi sent\"); "
                    "false: yalnız bu çalıştırmada dolar rakamla")
    ap.add_argument("--konu", type=int, default=3)
    ap.add_argument("--ses", default=SES)
    ap.add_argument("--dil", default="tr-TR")
    ap.add_argument("--cikti", default=".")
    ap.add_argument("--ana-model", action="store_true", help="denemede de ana modeli kullan (günlük kotayı yer)")
    a = ap.parse_args()
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import bilgi
    if a.komut == "sesler":
        _sesler(a.dil, a.cinsiyet)
        return
    if a.komut == "ornek":
        if a.dolar_yaziyla:
            DOLAR_YAZIYLA = a.dolar_yaziyla == "true"
        metin = a.metin.strip()
        sesler = [x.strip() for x in a.sesler.split(",") if x.strip()] or ([YORUM_SES] if metin else [])
        if not sesler:
            raise SystemExit("--sesler gerekli")
        ek = {"metin": metin, "metin_verildi": True} if metin else {}
        if not ornek_sesler(sesler, a.cikti, uslup=a.uslup.strip() or USLUP_ERKEK, **ek):
            raise SystemExit("Hiçbir ses örneği üretilemedi")
        return
    b = bilgi.BOLUMLER[a.konu - 1]
    if a.komut == "metin":
        print(json.dumps(okuma_metni(a.konu, b), ensure_ascii=False, indent=2))
        return
    Path(a.cikti).mkdir(parents=True, exist_ok=True)
    s = kisa_seslendir(a.konu, b, a.cikti, ses=a.ses, deneme=not a.ana_model)
    print(json.dumps({k: (str(v) if isinstance(v, Path) else v) for k, v in s.items()}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
