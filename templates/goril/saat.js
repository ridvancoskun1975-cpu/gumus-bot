/* © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE */
// Saatine bakan goril (sakin gün pozu, #74): elinde başı kadar büyük, yuvarlak bir cep saati; beyaz kadran, kalın
// akrep ve yelkovan, 12/3/6/9 çentikleri. Saate bakar, yelkovan ilerler; ara ara başını kaldırıp izleyiciye bakar,
// sonra yine saate döner. Durağan pozda saate bakarken.
// Bot her kare için window.kare(t) çağırır; çağrılmazsa durağan poz çizilir.
(function () {
  const svg = document.getElementById('goril-saat');
  if (!svg) return;
  const $ = id => document.getElementById(id);
  const hepsi = $('gt-hepsi'), govde = $('gt-govde'), bas = $('gt-bas'), gozbebek = $('gt-gozbebek'),
        kas = $('gt-kas'), kontur = $('gt-kol-kontur'), kol = $('gt-kol-ic'), el = $('gt-el'), saat = $('gt-saat'),
        akrep = $('gt-akrep'), yelkovan = $('gt-yelkovan');

  const GIRIS = 1.35, GIRIS_SURE = 0.45, KALK = GIRIS + GIRIS_SURE, KALK_SURE = 0.6;
  const P = 3.8;
  const OMUZ = [214, 182];
  const ALT = { el: [214, 286], k: [262, 262] }, UST = { el: [212, 262], k: [262, 252] };
  const kenet = x => Math.min(Math.max(x, 0), 1);
  const yum = x => { x = kenet(x); return x * x * (3 - 2 * x); };
  const ara = (a, b, u) => a + (b - a) * u;
  const geriTasma = x => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };

  function bakis(t) {
    // 1: saate bakıyor, 0: izleyiciye
    if (t === null) return 1;
    const t0 = KALK + KALK_SURE;
    if (t < t0) return 1;
    const p = ((t - t0) / P) % 1;
    if (p < 0.55) return 1;
    if (p < 0.65) return 1 - yum((p - 0.55) / 0.10);
    if (p < 0.88) return 0;
    return yum((p - 0.88) / 0.12);
  }

  function ciz(t) {
    const tt = t === null ? 0 : t;
    const g = t === null ? 1 : kenet((t - GIRIS) / GIRIS_SURE);
    const s = g === 0 ? 0.0001 : geriTasma(g);
    hepsi.setAttribute('transform', `translate(160 345) scale(${s}) translate(-160 -345)`);

    const u = t === null ? 1 : yum((t - KALK) / KALK_SURE);     // saat göz hizasına kalkar
    const x = ara(ALT.el[0], UST.el[0], u), y = ara(ALT.el[1], UST.el[1], u);
    const yol = `M${OMUZ[0]} ${OMUZ[1]} Q${ara(ALT.k[0], UST.k[0], u).toFixed(1)} ${ara(ALT.k[1], UST.k[1], u).toFixed(1)} ${x.toFixed(1)} ${y.toFixed(1)}`;
    kontur.setAttribute('d', yol); kol.setAttribute('d', yol);
    el.setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)})`);
    const tik = t === null ? 0 : Math.max(0, 1 - ((tt * 2) % 1) * 6);    // her yarım saniyede küçük sıçrama
    saat.setAttribute('transform', `translate(${x.toFixed(1)} ${(y - 46 - 1.5 * tik).toFixed(1)})`);
    yelkovan.setAttribute('transform', `rotate(${t === null ? 60 : (60 + Math.floor(tt * 2) * 12) % 360})`);
    akrep.setAttribute('transform', `rotate(${t === null ? -60 : (-60 + tt * 3).toFixed(1)})`);

    const b = bakis(t) * u;
    gozbebek.setAttribute('transform', `translate(${(2.8 * b).toFixed(2)} ${(2.8 * b).toFixed(2)})`);
    bas.setAttribute('transform', `rotate(${(6 * b).toFixed(2)} 160 178)`);
    kas.setAttribute('transform', `translate(0 ${(-2.5 * b).toFixed(2)})`);
    govde.setAttribute('transform', `translate(160 334) scale(1 ${(1 + 0.012 * Math.sin(2 * Math.PI * tt / 2.4)).toFixed(4)}) translate(-160 -334)`);
  }

  ciz(null);
  const onceki = window.kare;
  window.kare = function (t) { if (typeof onceki === 'function') onceki(t); ciz(t); };
})();
