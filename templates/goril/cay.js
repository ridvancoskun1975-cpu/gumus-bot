/* © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE */
// Çay içen goril (sakin gün pozu, #74): elindeki tabakta ince belli bardak; bardaktan buhar tüter, ara ara bir
// yudum alır, gözlerini kapatıp keyif yapar. Durağan pozda bardak elde, buhar tüter.
// Bot her kare için window.kare(t) çağırır; çağrılmazsa durağan poz çizilir.
(function () {
  const svg = document.getElementById('goril-cay');
  if (!svg) return;
  const $ = id => document.getElementById(id);
  const hepsi = $('gc-hepsi'), govde = $('gc-govde'), bas = $('gc-bas'), gozbebek = $('gc-gozbebek'),
        gozler = $('gc-gozler'), kapali = $('gc-kapali'), kontur = $('gc-kol-kontur'), kol = $('gc-kol-ic'),
        el = $('gc-el'), bardak = $('gc-bardak');
  const buhar = Array.from($('gc-buhar').children);

  const GIRIS = 1.35, GIRIS_SURE = 0.45, T0 = GIRIS + GIRIS_SURE + 0.6;
  const P = 4.6;                                    // bir yudum döngüsü
  const OMUZ = [214, 182], DINLEN = [204, 240], YUDUM = [178, 188];
  const BUYUK = 1.3;                                // bardak ve tabak küçük görselde de seçilsin
  const kenet = x => Math.min(Math.max(x, 0), 1);
  const yum = x => { x = kenet(x); return x * x * (3 - 2 * x); };
  const ara = (a, b, u) => a + (b - a) * u;
  const geriTasma = x => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };

  function yudum(t) {
    // 0: bardak dinlenmede, 1: bardak ağızda
    if (t === null || t < T0) return 0;
    const p = ((t - T0) / P) % 1;
    if (p < 0.35) return 0;
    if (p < 0.50) return yum((p - 0.35) / 0.15);
    if (p < 0.72) return 1;
    if (p < 0.87) return 1 - yum((p - 0.72) / 0.15);
    return 0;
  }

  function ciz(t) {
    const tt = t === null ? 0 : t;
    const g = t === null ? 1 : kenet((t - GIRIS) / GIRIS_SURE);
    const s = g === 0 ? 0.0001 : geriTasma(g);
    hepsi.setAttribute('transform', `translate(160 345) scale(${s}) translate(-160 -345)`);

    const u = yudum(t);
    const x = ara(DINLEN[0], YUDUM[0], u), y = ara(DINLEN[1], YUDUM[1], u) - 10 * Math.sin(Math.PI * u);
    const dx = x - OMUZ[0], dy = y - OMUZ[1], L = Math.hypot(dx, dy) || 1;
    const cx = (OMUZ[0] + x) / 2 + 42 * dy / L, cy = (OMUZ[1] + y) / 2 - 42 * dx / L + 14;
    const yol = `M${OMUZ[0]} ${OMUZ[1]} Q${cx.toFixed(1)} ${cy.toFixed(1)} ${x.toFixed(1)} ${y.toFixed(1)}`;
    kontur.setAttribute('d', yol); kol.setAttribute('d', yol);
    el.setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)})`);
    const aci = -26 * u;
    bardak.setAttribute('transform', `translate(${x.toFixed(1)} ${(y - 12).toFixed(1)}) rotate(${aci.toFixed(1)}) scale(${BUYUK})`);

    // buhar: bardak dinlenirken tüter, yudumda söner
    const boy = 34 * BUYUK;
    const ust = [x + boy * Math.sin(aci * Math.PI / 180), y - 12 - boy * Math.cos(aci * Math.PI / 180)];
    const gorun = 1 - kenet(u * 3);
    buhar.forEach((b, i) => {
      const q = ((t === null ? 0.25 : tt * 0.55) + i / 3) % 1;
      const o = Math.sin(Math.PI * q) * 0.65 * gorun * (t === null ? 1 : kenet((tt - GIRIS - GIRIS_SURE) / 0.4));
      b.setAttribute('transform', `translate(${(ust[0] + (i - 1) * 7).toFixed(1)} ${(ust[1] - 3 - 20 * q).toFixed(1)}) scale(${(0.55 + 0.45 * q).toFixed(3)})`);
      b.setAttribute('opacity', o.toFixed(3));
    });

    // gözler: bardağa bakar, yudumda kapanır (keyif)
    const kapa = u > 0.6;
    gozler.setAttribute('opacity', kapa ? 0 : 1);
    kapali.setAttribute('opacity', kapa ? 1 : 0);
    gozbebek.setAttribute('transform', `translate(${(2.2 - 3 * u).toFixed(2)} ${(2.4 - 1.5 * u).toFixed(2)})`);
    bas.setAttribute('transform', `rotate(${(-3 * u + 1.5 * Math.sin(2 * Math.PI * tt / P)).toFixed(2)} 160 178)`);
    govde.setAttribute('transform', `translate(160 334) scale(1 ${(1 + 0.012 * Math.sin(2 * Math.PI * tt / 2.4)).toFixed(4)}) translate(-160 -334)`);
  }

  ciz(null);
  const onceki = window.kare;
  window.kare = function (t) { if (typeof onceki === 'function') onceki(t); ciz(t); };
})();
