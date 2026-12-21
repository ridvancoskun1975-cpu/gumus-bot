/* © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE */
// El sallayan goril (#74; yalnız özel balon günleri: takipçi teşekkürü, 31 Aralık, 4 Ocak): sağ kolu havada, açık
// eliyle dostça selam verir; sakin gün dönüşümüne girmez. Durağan pozda el havada, gülümser.
// Bot her kare için window.kare(t) çağırır; çağrılmazsa durağan poz çizilir.
(function () {
  const svg = document.getElementById('goril-el');
  if (!svg) return;
  const $ = id => document.getElementById(id);
  const hepsi = $('gw-hepsi'), govde = $('gw-govde'), bas = $('gw-bas'), gozbebek = $('gw-gozbebek'),
        gozler = $('gw-gozler'), kapali = $('gw-kapali'), kontur = $('gw-kol-kontur'), kol = $('gw-kol-ic'),
        el = $('gw-el');

  const GIRIS = 1.35, GIRIS_SURE = 0.45, T0 = GIRIS + GIRIS_SURE;
  const SALLA = 0.8, SALLA_SAYI = 3, DINLEN = 1.2;      // üç sallama, sonra kısa dinlenme
  const OMUZ = [214, 182], MERKEZ = [256, 152], R = 58;
  const kenet = x => Math.min(Math.max(x, 0), 1);
  const geriTasma = x => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };

  function aci(t) {
    if (t === null) return 12;
    if (t < T0) return 0;
    const dongu = SALLA * SALLA_SAYI + DINLEN, q = (t - T0) % dongu;
    if (q >= SALLA * SALLA_SAYI) return 0;
    return 20 * Math.sin(2 * Math.PI * q / SALLA);
  }

  function ciz(t) {
    const tt = t === null ? 0 : t;
    const g = t === null ? 1 : kenet((t - GIRIS) / GIRIS_SURE);
    const s = g === 0 ? 0.0001 : geriTasma(g);
    hepsi.setAttribute('transform', `translate(160 345) scale(${s}) translate(-160 -345)`);

    const a = aci(t), r = a * Math.PI / 180;
    const x = MERKEZ[0] + R * Math.sin(r), y = MERKEZ[1] - R * Math.cos(r);
    const yol = `M${OMUZ[0]} ${OMUZ[1]} Q${(MERKEZ[0] + 8).toFixed(1)} ${(MERKEZ[1] + 26).toFixed(1)} ${x.toFixed(1)} ${(y + 10).toFixed(1)}`;
    kontur.setAttribute('d', yol); kol.setAttribute('d', yol);
    el.setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${(a * 0.6).toFixed(1)})`);

    // gülümser, arada göz kırpar; baş hafifçe sallanır
    const kirp = t !== null && ((tt - T0) % 3.1) > 2.95;
    gozler.setAttribute('opacity', kirp ? 0 : 1);
    kapali.setAttribute('opacity', kirp ? 1 : 0);
    gozbebek.setAttribute('transform', 'translate(0.5 0.5)');
    bas.setAttribute('transform', `rotate(${(2 * Math.sin(2 * Math.PI * tt / 1.6)).toFixed(2)} 160 178)`);
    govde.setAttribute('transform', `translate(160 334) scale(1 ${(1 + 0.012 * Math.sin(2 * Math.PI * tt / 2.4)).toFixed(4)}) translate(-160 -334)`);
  }

  ciz(null);
  const onceki = window.kare;
  window.kare = function (t) { if (typeof onceki === 'function') onceki(t); ciz(t); };
})();
