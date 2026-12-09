# Şu an ne üzerinde çalışılıyor

Bu depoda aynı anda birden çok Claude sohbeti çalışır. Her sohbet işe başlamadan önce bu dosyayı okur, işe
başlarken bir satır ekler (commit + push), iş bitince ya da bırakılınca satırını siler. Aynı dosyalarda ya da aynı
paylaşım türünde başka bir iş yazılıysa Rıdvan'a sorar (CLAUDE.md → "Ortak çalışma").

| Başladı | Konu | Dokunduğu dosyalar | Dal / durum |
|---|---|---|---|
| 12 Kas 2026 18:12 | Rehber kuyruğunu uzatma #39–#62 (6 parti, 2028 kitabı) | bot/bilgi.py, bot/ses.py, rehber_pdf/bolum-39…62, rehber_pdf/DURUM.md | konu listesi onaylandı (Rıdvan 12 Kas 18:57: "sen kontrol et … bilgiler doğru ise uygula"); **ertelendi** (Rıdvan 12 Kas 22:24 "bu işi ertele"); #39–#42 denetimli, dal rehber-p7-p8'de (main'e alınmadı); kalanlar yarım |
| 9 Ara 2026 08:30 | Kitap 2027 yayın dalı hazırlığı (Rıdvan 9 Ara 08:27 "şimdi yap", "depoya yaz"); main'e 14 Ara 14:47 "Kitap 2027 baskısı: yayına al" görevi ikinci denetimden sonra alır ve bu satırı siler | rehber_pdf/yayin/gumus-rehberi-2027.pdf, bot/rehber_pdf.py (BASKILAR), rehber_pdf/DURUM.md (## Baskılar) | dal kitap-2027-hazir |
| 9 Ara 2026 14:45 | Kitap tanıtım Reels'i (12/19/26/28 Ara; Reels + hikâye + gönderi, önceden kayıtlı ses; Rıdvan 9 Ara 14:23–14:36) | bot/kitap_tanitim.py, bot/test_kitap_tanitim.py, templates/kitap.html, templates/kitap-gonderi.html, assets/kitap-kapak-2027.png, bot/sinir.py (KITAP_TANITIM_MUAF), bot/main.py (boyut), bot/vitrin.py (rozet_ekle y), bot/rapor.py, .github/workflows/paylas.yml, .github/workflows/ses-ornek.yml, README.md, CLAUDE.md | dal kitap-reels (önizlemede; main'e alınmadı) |
