/* © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE */
// Gazete okuyan goril (sakin gün pozu, #74): iki eliyle gazeteyi tutar; gözleri satırları soldan sağa izler, başı
// her satırda hafifçe iner, ara ara kaşını kaldırıp gazeteyi düzeltir. Büyük açık yaprak göğüs hizasında, goril
// üstünden bakar; manşet şeridi, sütunlar, resim kutusu var, okunur yazı yok (yalnız şerit ve çizgi).
// Bot her kare için window.kare(t) çağırır; çağrılmazsa durağan poz çizilir.
(function () {
  const svg = document.getElementById('goril-gazete');
  if (!svg) return;
  const $ = id => document.getElementById(id);
  const hepsi = $('gg-hepsi'), govde = $('gg-govde'), bas = $('gg-bas'), gozbebek = $('gg-gozbebek'),
        kas = $('gg-kas'), gazete = $('gg-gazete'), kollar = $('gg-kollar'),
        eller = $('gg-eller');

  const GIRIS = 1.35, GIRIS_SURE = 0.45, T0 = GIRIS + GIRIS_SURE;
  const SATIR = 1.15, HISIR = 5.0;                  // bir satırı okuma süresi; gazeteyi düzeltme aralığı
  const kenet = x => Math.min(Math.max(x, 0), 1);
  const yum = x => { x = kenet(x); return x * x * (3 - 2 * x); };
  const geriTasma = x => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };

  function ciz(t) {
    const tt = t === null ? 0 : t;
    const g = t === null ? 1 : kenet((t - GIRIS) / GIRIS_SURE);
    const s = g === 0 ? 0.0001 : geriTasma(g);
    hepsi.setAttribute('transform', `translate(160 345) scale(${s}) translate(-160 -345)`);

    // göz: satır boyunca soldan sağa, sonra hızla başa
    let gx = -1.5, satirNo = 0;
    if (t !== null && t >= T0) {
      const q = ((t - T0) / SATIR) % 1;
      satirNo = Math.floor((t - T0) / SATIR);
      gx = q < 0.82 ? -2.8 + 5.6 * yum(q / 0.82) : 2.8 - 5.6 * yum((q - 0.82) / 0.18);
    }
    const gy = 3 + 0.5 * (satirNo % 4);
    gozbebek.setAttribute('transform', `translate(${gx.toFixed(2)} ${gy.toFixed(2)})`);
    bas.setAttribute('transform', `rotate(${(0.4 * gx).toFixed(2)} 160 178) translate(0 ${(0.6 * (satirNo % 4)).toFixed(2)})`);

    // gazeteyi düzeltme (hışırtı) ve kaş kaldırma
    let h = 0;
    if (t !== null && t >= T0 + 1.5) {
      const q = ((t - T0 - 1.5) % HISIR) / 0.6;
      h = q < 1 ? Math.sin(Math.PI * q) : 0;
    }
    const ac = 0.8 * Math.sin(2 * Math.PI * tt / 3.1) + 2.5 * h;
    gazete.setAttribute('transform', `translate(160 ${(232 - 4 * h).toFixed(2)}) rotate(${ac.toFixed(2)})`);
    kollar.setAttribute('transform', `translate(0 ${(-4 * h).toFixed(2)})`);
    eller.setAttribute('transform', `translate(0 ${(-4 * h).toFixed(2)})`);
    kas.setAttribute('transform', `translate(0 ${(-3 * h).toFixed(2)})`);
    govde.setAttribute('transform', `translate(160 334) scale(1 ${(1 + 0.012 * Math.sin(2 * Math.PI * tt / 2.4)).toFixed(4)}) translate(-160 -334)`);
  }

  ciz(null);
  const onceki = window.kare;
  window.kare = function (t) { if (typeof onceki === 'function') onceki(t); ciz(t); };
})();
