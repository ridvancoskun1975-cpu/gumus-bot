# Şu an ne üzerinde çalışılıyor

Bu depoda aynı anda birden çok Claude sohbeti çalışır. Her sohbet işe başlamadan önce bu dosyayı okur, işe
başlarken bir satır ekler (commit + push), iş bitince ya da bırakılınca satırını siler. Aynı dosyalarda ya da aynı
paylaşım türünde başka bir iş yazılıysa Rıdvan'a sorar (CLAUDE.md → "Ortak çalışma").

| Başladı | Konu | Dokunduğu dosyalar | Dal / durum |
|---|---|---|---|
| 12 Kas 2026 18:12 | Rehber kuyruğunu uzatma #39–#62 (6 parti, 2028 kitabı) | bot/bilgi.py, bot/ses.py, rehber_pdf/bolum-39…62, rehber_pdf/DURUM.md | konu listesi onaylandı (Rıdvan 12 Kas 18:57: "sen kontrol et … bilgiler doğru ise uygula"); **ertelendi** (Rıdvan 12 Kas 22:24 "bu işi ertele"); #39–#42 denetimli, dal rehber-p7-p8'de (main'e alınmadı); kalanlar yarım |
| 30 Kas 2026 20:16 | #57 seslendirmede para tutarı ("yetmiş bir lira kırk dört kuruş"; Rıdvan 29 Kas 11:30) | bot/ses.py, bot/test_para_okunus.py, bot/test_ses.py, .github/workflows/ses-ornek.yml | dal ses-para-okunus-57; ses örneği Rıdvan'da, main onaydan sonra |
| 30 Kas 2026 20:16 | #58 pazar yorumunda Türkiye maddesi İ+ (Rıdvan 30 Kas 19:04 "onaylıyorum") | bot/yorum.py, bot/test_pazar.py, README.md, CLAUDE.md | dal turkiye-maddesi-58-arti; main 2 Ara gündüz |
| 1 Ara 2026 21:25 | #60 aylık ve haftalık özet etiketleri ("Son 1 yıl" bazı, rozet yanı baz 30 px, "geçen ay sonu · değer" / "geçen hafta · değer" çakışmasız; Rıdvan 1 Ara 21:21 "İkisi de uygun") | bot/main.py, templates/ay.html, templates/hafta.html, bot/test_aylik.py, bot/test_kucukme.py | dal aylik-etiket-60 (GitHub'da); ikinci bağımsız denetim sürüyor; main Per 3 Ara gündüz (#57/#58'den sonra) |
