/* © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE */
// Esneyip gerinen goril (sakin gün pozu, #74): kollarını başının üstüne kaldırıp gerinir, ağzı kocaman açılır,
// gözleri kapanır; sonra kollar yeniden iner. Durağan pozda tam gerinmiş ve esnerken.
// Bot her kare için window.kare(t) çağırır; çağrılmazsa durağan poz çizilir.
(function () {
  const svg = document.getElementById('goril-esneme');
  if (!svg) return;
  const $ = id => document.getElementById(id);
  const hepsi = $('ge-hepsi'), govde = $('ge-govde'), bas = $('ge-bas'), gozler = $('ge-gozler'),
        kapali = $('ge-kapali'), kas = $('ge-kas'), agiz = $('ge-agiz'), esneme = $('ge-esneme');
  const KOL = {
    sol: { kontur: $('ge-sol-kontur'), ic: $('ge-sol-ic'), el: $('ge-el-sol'), omuz: [106, 182],
           sark: [48, 290], sarkK: [50, 222], dis: [10, 160], ust: [120, 56], ustK: [72, 116] },
    sag: { kontur: $('ge-sag-kontur'), ic: $('ge-sag-ic'), el: $('ge-el-sag'), omuz: [214, 182],
           sark: [272, 290], sarkK: [270, 222], dis: [310, 160], ust: [200, 56], ustK: [248, 116] },
  };

  const GIRIS = 1.35, GIRIS_SURE = 0.45, T0 = GIRIS + GIRIS_SURE + 0.3;
  const P = 5.2;
  const kenet = x => Math.min(Math.max(x, 0), 1);
  const yum = x => { x = kenet(x); return x * x * (3 - 2 * x); };
  const ara = (a, b, u) => a + (b - a) * u;
  const geriTasma = x => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };

  function gerinme(t) {
    if (t === null) return 1;
    if (t < T0) return 0;
    const p = ((t - T0) / P) % 1;
    if (p < 0.10) return 0;
    if (p < 0.36) return yum((p - 0.10) / 0.26);
    if (p < 0.66) return 1;
    if (p < 0.86) return 1 - yum((p - 0.66) / 0.20);
    return 0;
  }

  function kolCiz(k, u, sallan) {
    // el sarkık konumdan dışarıdan dolanarak başın üstüne çıkar (ikinci derece eğri)
    const a = 1 - u;
    const x = a * a * k.sark[0] + 2 * a * u * k.dis[0] + u * u * (k.ust[0] + sallan);
    const y = a * a * k.sark[1] + 2 * a * u * k.dis[1] + u * u * k.ust[1];
    const cx = ara(k.sarkK[0], k.ustK[0], u), cy = ara(k.sarkK[1], k.ustK[1], u);
    const yol = `M${k.omuz[0]} ${k.omuz[1]} Q${cx.toFixed(1)} ${cy.toFixed(1)} ${x.toFixed(1)} ${y.toFixed(1)}`;
    k.kontur.setAttribute('d', yol); k.ic.setAttribute('d', yol);
    k.el.setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${(180 * u).toFixed(1)})`);
  }

  function ciz(t) {
    const tt = t === null ? 0 : t;
    const g = t === null ? 1 : kenet((t - GIRIS) / GIRIS_SURE);
    const s = g === 0 ? 0.0001 : geriTasma(g);
    hepsi.setAttribute('transform', `translate(160 345) scale(${s}) translate(-160 -345)`);

    const u = gerinme(t);
    const sallan = u >= 1 && t !== null ? 3 * Math.sin(2 * Math.PI * tt / 1.3) : 0;
    kolCiz(KOL.sol, u, sallan);
    kolCiz(KOL.sag, u, sallan);
    const agizU = kenet((u - 0.2) / 0.6);
    esneme.setAttribute('transform', `translate(160 165) scale(${Math.max(0.0001, agizU).toFixed(3)})`);
    agiz.setAttribute('opacity', agizU > 0.15 ? 0 : 1);
    const kapa = u > 0.4;
    gozler.setAttribute('opacity', kapa ? 0 : 1);
    kapali.setAttribute('opacity', kapa ? 1 : 0);
    kas.setAttribute('transform', `translate(0 ${(-3 * u).toFixed(2)})`);
    bas.setAttribute('transform', `translate(0 ${(-5 * u).toFixed(2)})`);
    govde.setAttribute('transform', `translate(160 334) scale(1 ${(1 + 0.03 * u + 0.01 * Math.sin(2 * Math.PI * tt / 2.4)).toFixed(4)}) translate(-160 -334)`);
  }

  ciz(null);
  const onceki = window.kare;
  window.kare = function (t) { if (typeof onceki === 'function') onceki(t); ciz(t); };
})();
