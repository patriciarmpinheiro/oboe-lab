/* The Oboe Playground — motor do leitor de multifonicos.
   Usado pela pagina /analyser/ e, embutido, pelo Archive Studio.
   Nada daqui toca no DOM: recebe um AudioBuffer e devolve numeros e SVG. */
(function (root) {
  'use strict';

  var NOTES = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'];
  var A4 = 440;
  var NG = 32768;   // janela grande, para a frequencia sair fina
  var NF = 8192;    // janela curta, para ver aparecer e desaparecer

  function toNote(hz) {
    var midi = 69 + 12 * Math.log2(hz / A4);
    var near = Math.round(midi);
    return {
      midi: near,
      name: NOTES[((near % 12) + 12) % 12] + (Math.floor(near / 12) - 1),
      cents: Math.round((midi - near) * 100)
    };
  }
  function centsBetween(a, b) { return 1200 * Math.log2(a / b); }

  /* ---------- FFT, radix-2 ---------- */
  function fft(re, im) {
    var n = re.length, i, j, k, m, t;
    for (i = 1, j = 0; i < n; i++) {
      var bit = n >> 1;
      for (; j & bit; bit >>= 1) j ^= bit;
      j ^= bit;
      if (i < j) { t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; }
    }
    for (m = 2; m <= n; m <<= 1) {
      var ang = -2 * Math.PI / m, wr = Math.cos(ang), wi = Math.sin(ang);
      for (i = 0; i < n; i += m) {
        var ur = 1, ui = 0;
        for (k = 0; k < m / 2; k++) {
          var xr = re[i + k + m / 2] * ur - im[i + k + m / 2] * ui;
          var xi = re[i + k + m / 2] * ui + im[i + k + m / 2] * ur;
          re[i + k + m / 2] = re[i + k] - xr;
          im[i + k + m / 2] = im[i + k] - xi;
          re[i + k] += xr; im[i + k] += xi;
          var nur = ur * wr - ui * wi; ui = ur * wi + ui * wr; ur = nur;
        }
      }
    }
  }

  function hann(N) {
    var w = new Float64Array(N);
    for (var i = 0; i < N; i++) w[i] = 0.5 - 0.5 * Math.cos(2 * Math.PI * i / (N - 1));
    return w;
  }
  var WG = hann(NG), WF = hann(NF);

  function spectrum(data, off, N, w) {
    var re = new Float64Array(N), im = new Float64Array(N), i;
    for (i = 0; i < N; i++) {
      var s = (off + i >= 0 && off + i < data.length) ? data[off + i] : 0;
      re[i] = s * w[i];
    }
    fft(re, im);
    var mag = new Float64Array(N / 2);
    for (i = 0; i < N / 2; i++) mag[i] = Math.sqrt(re[i] * re[i] + im[i] * im[i]);
    return mag;
  }

  /* picos, em dB relativos a uma referencia comum */
  function peaksOf(mag, binHz, ref, floor) {
    var lo = Math.max(2, Math.floor(55 / binHz));
    var hi = Math.min(mag.length - 2, Math.floor(6000 / binHz));
    var out = [];
    for (var i = lo; i < hi; i++) {
      if (mag[i] <= mag[i - 1] || mag[i] < mag[i + 1]) continue;
      var d0 = 20 * Math.log10((mag[i] || 1e-12) / ref);
      if (d0 < floor) continue;
      var dm = 20 * Math.log10((mag[i - 1] || 1e-12) / ref);
      var dp = 20 * Math.log10((mag[i + 1] || 1e-12) / ref);
      var d = 0.5 * (dm - dp) / (dm - 2 * d0 + dp || 1e-9);
      if (!isFinite(d) || Math.abs(d) > 1) d = 0;
      out.push({ hz: (i + d) * binHz, db: d0 });
    }
    return out;
  }

  /* devolve { erro } ou a analise crua, para os cursores so re-filtrarem */
  function listen(buffer, selA, selB) {
    var data = buffer.getChannelData(0);
    var a = Math.max(0, Math.min(selA, data.length - 1));
    var b = Math.max(a + 1, Math.min(selB, data.length));
    var len = b - a, sr = buffer.sampleRate, i;

    if (len < NF) return { erro: 'curto' };

    /* espectro médio de toda a selecção, janela grande */
    var gAcc = new Float64Array(NG / 2), gN = 0;
    var passos = Math.max(1, Math.min(14, Math.floor(len / (NG / 2))));
    var dg = passos > 1 ? Math.floor((len - NG) / (passos - 1)) : 0;
    for (var h = 0; h < passos; h++) {
      var off = a + h * dg;
      if (off + NG > data.length) { if (gN) break; off = Math.max(0, data.length - NG); }
      var mg = spectrum(data, off, NG, WG);
      for (i = 0; i < gAcc.length; i++) gAcc[i] += mg[i];
      gN++;
    }
    for (i = 0; i < gAcc.length; i++) gAcc[i] /= (gN || 1);
    var gMax = 0;
    for (i = 0; i < gAcc.length; i++) if (gAcc[i] > gMax) gMax = gAcc[i];
    if (!gMax) return { erro: 'silencio' };

    /* janelas curtas ao longo do tempo */
    var hop = Math.max(Math.floor(NF / 3), Math.ceil(len / 240));
    var nF = Math.max(1, Math.floor((len - NF) / hop) + 1);
    var frames = [], fMax = 0;
    for (var f = 0; f < nF; f++) {
      var m2 = spectrum(data, a + f * hop, NF, WF);
      frames.push(m2);
      for (i = 0; i < m2.length; i++) if (m2[i] > fMax) fMax = m2[i];
    }
    if (!fMax) fMax = 1;

    return {
      gAcc: gAcc, gMax: gMax, gBin: sr / NG,
      frames: frames, fMax: fMax, fBin: sr / NF,
      nF: nF, dur: len / sr
    };
  }

  /* agrupa os picos em parciais e mede quanto tempo cada uma dura */

  /* op: { floor (dB), minPres (0-1), maxN } */
  function build(cache, op) {
    if (!cache || cache.erro) return [];
    var floor = op.floor, minPres = op.minPres, maxN = op.maxN;

    var cand = peaksOf(cache.gAcc, cache.gBin, cache.gMax, floor)
      .map(function (p) { return { hz: p.hz, db: p.db, fine: true }; });

    var perFrame = cache.frames.map(function (mg) {
      return peaksOf(mg, cache.fBin, cache.fMax, floor);
    });

    /* as que só aparecem a meio não estão no espectro médio: entram aqui */
    perFrame.forEach(function (ps) {
      ps.forEach(function (p) {
        for (var i = 0; i < cand.length; i++) {
          if (Math.abs(centsBetween(p.hz, cand[i].hz)) < 65) return;
        }
        cand.push({ hz: p.hz, db: p.db, fine: false });
      });
    });

    cand.sort(function (x, y) { return y.db - x.db; });
    var keep = [];
    cand.forEach(function (c) {
      for (var i = 0; i < keep.length; i++) if (Math.abs(centsBetween(c.hz, keep[i].hz)) < 65) return;
      keep.push(c);
    });

    keep.forEach(function (k) {
      k.on = new Array(cache.nF);
      k.hits = []; k.lvls = [];
      perFrame.forEach(function (ps, fi) {
        var best = null;
        ps.forEach(function (p) {
          if (Math.abs(centsBetween(p.hz, k.hz)) > 65) return;
          if (!best || p.db > best.db) best = p;
        });
        k.on[fi] = !!best;
        if (best) { k.hits.push(best.hz); k.lvls.push(best.db); }
      });
      k.presence = k.hits.length / cache.nF;
      if (k.lvls.length) k.db = Math.max.apply(null, k.lvls);
      /* se só aparece de vez em quando, a mediana das janelas é mais honesta
         do que o espectro médio, onde ela quase não pesa */
      if (!k.fine && k.hits.length) {
        var s = k.hits.slice().sort(function (x, y) { return x - y; });
        k.hz = s[Math.floor(s.length / 2)];
      }
    });

    var out = keep.filter(function (k) { return k.presence >= minPres; });
    out.sort(function (x, y) { return (y.presence * 40 + y.db) - (x.presence * 40 + x.db); });
    out = out.slice(0, maxN);
    out.sort(function (x, y) { return x.hz - y.hz; });

    return out.map(function (k) {
      var n = toNote(k.hz);
      return {
        hz: k.hz, db: k.db, on: k.on, presence: k.presence,
        midi: n.midi, name: n.name, cents: n.cents,
        sempre: k.presence >= 0.8,
        beat: beatAt(cache, k.hz, k.db)
      };
    });
  }

  /* Duas componentes quase na mesma nota nao se escrevem como duas notas:
     escreve-se uma nota que bate. Aqui mede-se a quantas vezes por segundo.
     Procura-se no espectro fino, dentro do meio-tom a volta da parcial. */
  function beatAt(cache, hz, db) {
    var bin = cache.gBin, g = cache.gAcc;
    var lo = Math.max(2, Math.floor(hz * Math.pow(2, -70 / 1200) / bin));
    var hi = Math.min(g.length - 2, Math.ceil(hz * Math.pow(2, 70 / 1200) / bin));
    var dB = function (i) { return 20 * Math.log10((g[i] || 1e-12) / cache.gMax); };
    var picos = [];
    for (var i = lo; i <= hi; i++) {
      if (g[i] <= g[i - 1] || g[i] < g[i + 1]) continue;
      var d0 = dB(i);
      if (d0 < db - 6) continue;               // tem de estar a par em forca
      var dm = dB(i - 1), dp = dB(i + 1);
      var dd = 0.5 * (dm - dp) / (dm - 2 * d0 + dp || 1e-9);
      if (!isFinite(dd) || Math.abs(dd) > 1) dd = 0;
      picos.push({ i: i, hz: (i + dd) * bin, db: d0 });
    }
    if (picos.length < 2) return 0;
    picos.sort(function (a, b) { return b.db - a.db; });
    var a = picos[0], b2 = picos[1];
    var f = Math.abs(a.hz - b2.hz);
    /* abaixo de tres larguras de bin e a mesma risca alargada;
       acima de doze por segundo ja nao se ouve bater, ouvem-se duas notas */
    if (f < bin * 3 || f > 12) return 0;
    /* e tem de haver um vale a serio entre as duas, senao e so o
       alargamento de uma nota que oscila de afinacao */
    var i0 = Math.min(a.i, b2.i), i1 = Math.max(a.i, b2.i), vale = Infinity;
    for (var j = i0 + 1; j < i1; j++) vale = Math.min(vale, dB(j));
    if (vale > Math.min(a.db, b2.db) - 5) return 0;
    return Math.round(f * 10) / 10;
  }

  /* Contornos de Noto Music (SIL Open Font License 1.1), convertidos em
     caminhos para a pauta sair igual no ecra e no PNG exportado.
     Unidade: 250 = um espaco da pauta; a origem e a linha de baixo. */
  var GL = {
    gclef: { d: 'M185 -245Q185 -197 211.5 -165.0Q238 -133 287 -133Q329 -133 355.5 -163.5Q382 -194 382 -236Q382 -272 357.0 -299.0Q332 -326 292 -326H282Q308 -365 364 -365Q433 -365 472.0 -320.0Q511 -275 511 -205Q511 -188 507.0 -159.5Q503 -131 493.0 -91.0Q483 -51 477.5 -25.0Q472 1 470 12Q436 2 390 2Q304 2 222 52Q142 102 96.0 184.0Q50 266 50 361Q50 451 91.0 530.0Q132 609 192.5 675.0Q253 741 314 801Q300 854 291.0 906.0Q282 958 282 1012Q282 1059 288.5 1100.5Q295 1142 307 1177Q320 1217 341.0 1252.5Q362 1288 385.5 1311.0Q409 1334 427 1334Q451 1334 493 1249Q514 1206 524.0 1156.0Q534 1106 534 1049Q534 978 515.0 907.5Q496 837 459.5 775.0Q423 713 372 666L407 498Q422 500 432.0 501.0Q442 502 447 502Q508 502 556.0 467.5Q604 433 632.5 377.0Q661 321 661 254Q661 177 621.5 115.5Q582 54 503 25Q508 8 532 -117Q538 -147 541.0 -164.5Q544 -182 545.0 -195.0Q546 -208 546 -225Q546 -275 521.5 -314.5Q497 -354 455.5 -376.0Q414 -398 363 -398Q311 -398 271.0 -378.5Q231 -359 208.0 -324.5Q185 -290 185 -245ZM380 31Q400 31 420.5 35.0Q441 39 464 45L398 379Q371 373 347.0 353.5Q323 334 308.5 306.5Q294 279 294 248Q294 223 307.0 196.5Q320 170 339 154Q352 142 365 136Q380 129 380 123Q380 120 370 117Q332 126 301.5 151.0Q271 176 253.5 211.5Q236 247 236 287Q236 330 253.5 370.0Q271 410 302.5 442.0Q334 474 374 490L345 641Q229 547 174.5 456.5Q120 366 120 277Q120 212 154.0 156.0Q188 100 247.0 65.5Q306 31 380 31ZM495 55Q593 97 593 227Q593 270 571.0 305.5Q549 341 512.0 362.0Q475 383 429 383ZM341 826Q364 838 390.0 870.5Q416 903 440.0 945.0Q464 987 479.0 1029.5Q494 1072 494 1106Q494 1142 483.0 1163.0Q472 1184 445 1184Q421 1184 398.5 1162.0Q376 1140 358.5 1103.5Q341 1067 331.0 1022.0Q321 977 321 930Q321 898 327.5 872.0Q334 846 341 826Z', b: [50,-398,661,1334] },
    fclef: { d: 'M50 123Q216 231 288 301Q336 348 373.0 408.5Q410 469 431.5 536.0Q453 603 453 669Q453 728 435.0 773.5Q417 819 383.0 845.0Q349 871 302 871Q284 871 264.5 867.0Q245 863 224 855Q181 839 158.0 813.5Q135 788 135 765Q135 756 143.0 752.0Q151 748 158 748Q168 748 183 752Q190 754 196.5 755.0Q203 756 210 756Q248 756 272.0 733.5Q296 711 296 674Q296 638 266.0 612.0Q236 586 195 586Q146 586 111.0 617.0Q76 648 76 697Q76 756 109.0 802.0Q142 848 198.5 874.0Q255 900 324 900Q400 900 460.0 867.0Q520 834 555.5 776.5Q591 719 591 646Q591 551 538 464Q511 419 476.5 379.0Q442 339 389.0 297.5Q336 256 256.0 208.0Q176 160 57 101ZM648.0 495.5Q632 511 632.0 534.0Q632 557 648.0 573.0Q664 589 687.0 589.0Q710 589 726.0 573.0Q742 557 742.0 534.0Q742 511 726.0 495.5Q710 480 687.0 480.0Q664 480 648.0 495.5ZM648.0 715.5Q632 731 632.0 754.0Q632 777 648.0 793.0Q664 809 687.0 809.0Q710 809 726.0 793.0Q742 777 742.0 754.0Q742 731 726.0 715.5Q710 700 687.0 700.0Q664 700 648.0 715.5Z', b: [50,101,742.0,900] },
    sharp: { d: 'M97 -59 50 -71V32L97 46V189L50 177V277L97 290V486H128V298L195 314V509H226V322L275 333V234L226 220V77L275 89V-14L226 -26V-214H195V-34L128 -52V-247H97ZM128 54 195 70V214L128 197Z', b: [50,-247,275,509] },
    flat: { d: 'M50 615H81V225Q118 262 165 262Q197 262 223.0 240.5Q249 219 249 178Q249 146 230.0 119.0Q211 92 179 65L110 6Q91 -10 76.0 -25.5Q61 -41 50 -55ZM81 12Q107 40 125.0 63.5Q143 87 153 105Q164 124 169.5 140.0Q175 156 175 170Q175 198 162.0 210.5Q149 223 134 223Q118 223 102.5 211.5Q87 200 81 180Z', b: [50,-55,249,615] },
    natural: { d: 'M195 -9 50 -46V486H83V279L226 316V-221H195ZM81 56 197 84V212L81 183Z', b: [50,-221,226,486] },
    whole: { d: 'M50 135Q50 172 77.0 200.0Q104 228 150.5 244.0Q197 260 253.5 260.0Q310 260 358.0 244.5Q406 229 435.0 201.0Q464 173 464 135Q464 96 436.0 67.5Q408 39 361.5 23.5Q315 8 259.0 8.0Q203 8 155.5 23.0Q108 38 79.0 66.5Q50 95 50 135ZM280 28Q314 28 326.5 53.0Q339 78 339 112Q339 147 324.5 176.0Q310 205 286.0 222.5Q262 240 232 240Q198 240 186.5 215.0Q175 190 175.0 156.0Q175 122 189.0 93.0Q203 64 226.5 46.0Q250 28 280 28Z', b: [50,8.0,464,260.0] },
  };
  var SVG_W = 680;

  /* semLegenda: usado quando duas pautas partilham a mesma legenda */
  function staveSVG(ps, semLegenda) {
    var W = SVG_W;
    var L = 80, R = W - 34, g = 11, sc = g / 250;
    var tBottom = 118, bBottom = 232;
    var tTop = tBottom - 4 * g, bTop = bBottom - 4 * g;
    function r2(n) { return Math.round(n * 100) / 100; }

    var steps = [0,0,1,1,2,3,3,4,4,5,5,6];
    function dia(m) { return Math.floor(m / 12) * 7 + steps[((m % 12) + 12) % 12]; }
    function place(midi) {
      if (midi >= 60) return { y: tBottom - (dia(midi) - dia(64)) * (g / 2), top: true };
      return { y: bBottom - (dia(midi) - dia(43)) * (g / 2), top: false };
    }
    function isSharp(m) { return [1,3,6,8,10].indexOf(((m % 12) + 12) % 12) >= 0; }

    /* um sinal da fonte musical. 'base' assenta na linha de baixo da pauta
       (e assim a clave cai onde deve); senao, centra-se na nota. */
    function glyph(k, x, y, base, k2) {
      var G = GL[k], b = G.b, s2 = (k2 || 1) * sc, X, Y;
      if (base) { X = x - s2 * b[0]; Y = y; }
      else { X = x - s2 * (b[0] + b[2]) / 2; Y = y + s2 * (b[1] + b[3]) / 2; }
      return '<path d="' + G.d + '" fill="#000181" transform="translate(' + r2(X) + ' ' + r2(Y)
           + ') scale(' + r2(s2 * 1000) / 1000 + ' ' + r2(-s2 * 1000) / 1000 + ')"/>';
    }
    function gw(k, k2) { var b = GL[k].b; return (b[2] - b[0]) * (k2 || 1) * sc; }

    var at = ps.map(function (p) { return place(p.midi); });
    /* so se desenha a pauta que tem notas; um sistema vazio so rouba espaco */
    var usaSol = at.some(function (a) { return a.top; });
    var usaFa = at.some(function (a) { return !a.top; });
    if (!usaSol && !usaFa) usaSol = true;
    var sTop = usaSol ? tTop : bTop, sBottom = usaFa ? bBottom : tBottom;

    var yMin = sTop, yMax = sBottom;
    ps.forEach(function (p, i) {
      var y = at[i].y, fora = p.sempre ? 26 : 42;
      var bat = p.beat ? 26 : 12;
      var hi = at[i].top ? y - fora : y - Math.max(12, bat);
      var lo = at[i].top ? y + Math.max(12, bat) : y + fora;
      if (hi < yMin) yMin = hi;
      if (lo > yMax) yMax = lo;
    });
    var legendY = yMax + 38;
    var vTop = yMin - 20;
    var H = Math.round((semLegenda ? yMax + 14 : legendY + 16) - vTop);

    var s = '', bases = [];
    if (usaSol) bases.push(tBottom);
    if (usaFa) bases.push(bBottom);
    bases.forEach(function (base) {
      for (var i = 0; i < 5; i++) {
        var y = base - i * g;
        s += '<line x1="' + L + '" y1="' + y + '" x2="' + R + '" y2="' + y + '" stroke="#000181" stroke-width="1.1" opacity=".75"/>';
      }
    });

    if (usaSol && usaFa) {
      var bx = L - 14, mid = (tTop + bBottom) / 2;
      s += '<path d="M ' + bx + ' ' + tTop
         + ' C ' + (bx - 9) + ' ' + r2((tTop + mid) / 2) + ' ' + (bx + 7) + ' ' + r2((tTop + mid) / 2) + ' ' + (bx - 3) + ' ' + mid
         + ' C ' + (bx + 7) + ' ' + r2((mid + bBottom) / 2) + ' ' + (bx - 9) + ' ' + r2((mid + bBottom) / 2) + ' ' + bx + ' ' + bBottom
         + '" fill="none" stroke="#000181" stroke-width="2.4" stroke-linecap="round"/>';
    }
    s += '<line x1="' + L + '" y1="' + sTop + '" x2="' + L + '" y2="' + sBottom + '" stroke="#000181" stroke-width="1.6"/>';

    var clefW = 0;
    if (usaSol) { s += glyph('gclef', L + 7, tBottom, true); clefW = Math.max(clefW, gw('gclef')); }
    if (usaFa) { s += glyph('fclef', L + 7, bBottom, true); clefW = Math.max(clefW, gw('fclef')); }

    /* folga para o sustenido da primeira nota nao encostar a clave */
    var acc = ps.length && isSharp(ps[0].midi) ? gw('sharp') + 6 : 0;
    var x0 = L + 7 + clefW + 22 + acc, span = R - 24 - x0;
    var dx = ps.length > 1 ? Math.min(98, span / (ps.length - 1)) : 0;
    if (ps.length === 1) x0 = x0 + span / 2;
    else x0 = x0 + (span - dx * (ps.length - 1)) / 2;

    var half = gw('whole') / 2;

    ps.forEach(function (p, i) {
      var pos = at[i], x = x0 + i * dx, y = pos.y;
      var base = pos.top ? tBottom : bBottom, top = pos.top ? tTop : bTop;
      var lw = half + 4;

      for (var ly = base + g; ly <= y + 0.5; ly += g)
        s += '<line x1="' + r2(x - lw) + '" y1="' + ly + '" x2="' + r2(x + lw) + '" y2="' + ly + '" stroke="#000181" stroke-width="1.1"/>';
      for (var uy = top - g; uy >= y - 0.5; uy -= g)
        s += '<line x1="' + r2(x - lw) + '" y1="' + uy + '" x2="' + r2(x + lw) + '" y2="' + uy + '" stroke="#000181" stroke-width="1.1"/>';

      s += glyph('whole', x, y);

      var esq = x - half - 3;
      if (isSharp(p.midi)) {
        esq -= gw('sharp') / 2;
        s += glyph('sharp', esq, y);
        esq -= gw('sharp') / 2 + 3;
      }

      /* o que vai e vem fica entre parenteses, como se le numa parte */
      if (!p.sempre) {
        var pe = r2(esq - 4), pd = r2(x + half + 7);
        s += '<path d="M ' + pe + ' ' + r2(y - 9) + ' Q ' + r2(pe - 4) + ' ' + y + ' ' + pe + ' ' + r2(y + 9)
           + '" fill="none" stroke="#000181" stroke-width="1.4" stroke-linecap="round"/>';
        s += '<path d="M ' + pd + ' ' + r2(y - 9) + ' Q ' + r2(pd + 4) + ' ' + y + ' ' + pd + ' ' + r2(y + 9)
           + '" fill="none" stroke="#000181" stroke-width="1.4" stroke-linecap="round"/>';
      }

      var lab = (p.cents > 0 ? '+' : '') + p.cents + 'c';
      s += '<text x="' + r2(x) + '" y="' + r2(pos.top ? y - 14 : y + 20) + '" text-anchor="middle" font-family="Space Grotesk, Helvetica, sans-serif" font-size="11" font-weight="600" fill="#000181">' + lab + '</text>';
      if (!p.sempre)
        s += '<text x="' + r2(x) + '" y="' + r2(pos.top ? y - 27 : y + 33) + '" text-anchor="middle" font-family="Space Grotesk, Helvetica, sans-serif" font-size="9.5" font-weight="600" fill="#006EE9">' + Math.round(p.presence * 100) + '%</text>';
      /* uma nota que bate leva o numero de batimentos por segundo */
      if (p.beat)
        s += '<text x="' + r2(x) + '" y="' + r2(pos.top ? y + 20 : y - 14) + '" text-anchor="middle" font-family="Space Grotesk, Helvetica, sans-serif" font-size="9" font-weight="600" fill="#8E3FBE">≈' + p.beat + '/s</text>';
    });

    if (!semLegenda) {
      var fy = legendY, k2 = 0.78;
      s += glyph('whole', L + 8, fy - 4, false, k2);
      s += '<text x="' + (L + 22) + '" y="' + (fy) + '" font-family="Space Grotesk, Helvetica, sans-serif" font-size="9.5" font-weight="600" letter-spacing="1.4" fill="rgba(0,1,129,.6)">ALWAYS THERE</text>';
      var lx = L + 166;
      s += glyph('whole', lx, fy - 4, false, k2);
      s += '<path d="M ' + (lx - 11) + ' ' + (fy - 11) + ' Q ' + (lx - 14) + ' ' + (fy - 4) + ' ' + (lx - 11) + ' ' + (fy + 3) + '" fill="none" stroke="#000181" stroke-width="1.2" stroke-linecap="round"/>';
      s += '<path d="M ' + (lx + 11) + ' ' + (fy - 11) + ' Q ' + (lx + 14) + ' ' + (fy - 4) + ' ' + (lx + 11) + ' ' + (fy + 3) + '" fill="none" stroke="#000181" stroke-width="1.2" stroke-linecap="round"/>';
      s += '<text x="' + (lx + 20) + '" y="' + fy + '" font-family="Space Grotesk, Helvetica, sans-serif" font-size="9.5" font-weight="600" letter-spacing="1.4" fill="rgba(0,1,129,.6)">COMES AND GOES</text>';
      s += '<text x="' + R + '" y="' + fy + '" text-anchor="end" font-family="Instrument Serif, Georgia, serif" font-size="13" fill="rgba(0,1,129,.5)">The Oboe Playground</text>';
  
    }

    return {
      w: W, h: H,
      svg: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 ' + r2(vTop) + ' ' + W + ' ' + H + '" width="' + W + '" height="' + H + '">'
         + '<rect x="0" y="' + r2(vTop) + '" width="' + W + '" height="' + H + '" fill="#F6F5EC"/>' + s + '</svg>'
    };
  }
  /* ---------- a nota toda, sem o ataque nem a queda ---------- */
  function trimEnds(buffer) {
    var d = buffer.getChannelData(0), n = d.length;
    var win = Math.max(256, Math.floor(buffer.sampleRate * 0.02));
    var peak = 0, i, env = [];
    for (i = 0; i + win <= n; i += win) {
      var s = 0;
      for (var j = 0; j < win; j++) s += d[i + j] * d[i + j];
      var r = Math.sqrt(s / win); env.push(r); if (r > peak) peak = r;
    }
    if (!peak || env.length < 4) return { a: 0, b: n };
    var lim = peak * 0.2, a = 0, b = env.length - 1;
    while (a < env.length && env[a] < lim) a++;
    while (b > a && env[b] < lim) b--;
    var na = Math.max(0, (a + 2) * win), nb = Math.min(n, (b - 1) * win);
    if (nb - na < NF) { na = 0; nb = n; }
    return { a: na, b: nb };
  }

  /* ---------- a pauta em PNG ----------
     Os sinais de musica sao caminhos, nao texto, por isso
     a imagem sai igual ao que esta no ecra. */
  function stavePNG(ps, cb) {
    var out = staveSVG(ps), img = new Image();
    img.onload = function () {
      var cv = document.createElement('canvas');
      cv.width = out.w * 3; cv.height = out.h * 3;
      var c = cv.getContext('2d');
      c.fillStyle = '#F6F5EC'; c.fillRect(0, 0, cv.width, cv.height);
      c.drawImage(img, 0, 0, cv.width, cv.height);
      cb(cv.toDataURL('image/png'));
    };
    img.onerror = function () { cb(null); };
    img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(out.svg);
  }

  /* ---------- oboe e corne ingles ----------
     O microfone ouve o som real. O corne ingles esta em fa: o que o
     oboista le esta uma quinta perfeita acima do que soa. */
  function noteName(midi) {
    return NOTES[((midi % 12) + 12) % 12] + (Math.floor(midi / 12) - 1);
  }
  function midiOf(nome) {
    var m = /^([A-G])(#|b)?(-?\d+)$/.exec(String(nome || '').trim());
    if (!m) return NaN;
    var base = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 }[m[1]];
    return base + (m[2] === '#' ? 1 : (m[2] === 'b' ? -1 : 0)) + (parseInt(m[3], 10) + 1) * 12;
  }
  function transposeOf(instrument) {
    var s = String(instrument || '');
    if (/angl|ingl|english/i.test(s)) return 7;   // corne ingles em fa
    if (/amore/i.test(s)) return 3;               // oboe d'amore em la
    return 0;                                     // oboe
  }
  function asWritten(ps, semitones) {
    if (!semitones) return ps;
    return ps.map(function (p) {
      var q = {}, k;
      for (k in p) if (Object.prototype.hasOwnProperty.call(p, k)) q[k] = p[k];
      q.midi = p.midi + semitones;
      q.name = noteName(q.midi);
      return q;
    });
  }

  /* o que fica guardado no arquivo volta a ser legivel pela pauta */
  function fromStored(partials) {
    return (partials || []).map(function (p) {
      var midi = typeof p.midi === 'number' ? p.midi : midiOf(p.name);
      var pr = typeof p.presence === 'number' ? (p.presence > 1 ? p.presence / 100 : p.presence) : 1;
      return {
        name: p.name || noteName(midi), midi: midi,
        cents: p.cents || 0, hz: p.hz || 0, presence: pr,
        sempre: p.always !== undefined ? !!p.always
              : (p.sempre !== undefined ? !!p.sempre : pr >= 0.8),
        on: p.on || [], beat: p.beat || 0
      };
    }).filter(function (p) { return isFinite(p.midi); });
  }

  /* A leitura inteira: o que soa e, num instrumento transpositor,
     tambem o que se le. Duas pautas no mesmo desenho. */
  function readingSVG(ps, opt) {
    opt = opt || {};
    var t = typeof opt.transpose === 'number' ? opt.transpose : transposeOf(opt.instrument);
    var a = staveSVG(ps);
    if (!t) return a;

    a = staveSVG(ps, true);                      // a legenda fica so na de baixo
    var b = staveSVG(asWritten(ps, t));
    var CAP = 24, W = a.w, H = CAP + a.h + CAP + b.h + 10;
    function etiqueta(y, texto) {
      return '<text x="34" y="' + (y + 15) + '" font-family="Space Grotesk, Helvetica, sans-serif"'
           + ' font-size="9.5" font-weight="600" letter-spacing="1.6" fill="#006EE9">' + texto + '</text>';
    }
    function dentro(o, y) {
      var vb = /viewBox="([^"]+)"/.exec(o.svg)[1];
      var corpo = o.svg.replace(/^<svg[^>]*>/, '').replace(/<\/svg>$/, '');
      return '<svg x="0" y="' + y + '" width="' + o.w + '" height="' + o.h + '" viewBox="' + vb + '">' + corpo + '</svg>';
    }
    var y1 = CAP, y2 = CAP + a.h + CAP;
    return {
      w: W, h: H, transposed: true,
      svg: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H + '">'
         + '<rect width="' + W + '" height="' + H + '" fill="#F6F5EC"/>'
         + etiqueta(0, 'SOUNDING') + dentro(a, y1)
         + etiqueta(y2 - CAP, 'AS WRITTEN · ' + (t === 7 ? 'COR ANGLAIS' : 'TRANSPOSED')) + dentro(b, y2)
         + '</svg>'
    };
  }

  function readingPNG(ps, opt, cb) {
    var out = readingSVG(ps, opt), img = new Image();
    img.onload = function () {
      var cv = document.createElement('canvas');
      cv.width = out.w * 3; cv.height = out.h * 3;
      var c = cv.getContext('2d');
      c.fillStyle = '#F6F5EC'; c.fillRect(0, 0, cv.width, cv.height);
      c.drawImage(img, 0, 0, cv.width, cv.height);
      cb(cv.toDataURL('image/png'));
    };
    img.onerror = function () { cb(null); };
    img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(out.svg);
  }

  /* ---------- como se escreve uma leitura em texto ---------- */
  function pitchList(ps) {
    return ps.map(function (p) {
      return p.name + ' (' + (p.cents > 0 ? '+' : '') + p.cents + ')'
           + (p.sempre ? '' : ' ~' + Math.round(p.presence * 100) + '%')
           + (p.beat ? ' beating ' + p.beat + '/s' : '');
    }).join(', ');
  }
  function resumo(ps) {
    var fixos = ps.filter(function (p) { return p.sempre; });
    var idos = ps.filter(function (p) { return !p.sempre; });
    var bate = ps.filter(function (p) { return p.beat; });
    if (!ps.length) return '';
    return (fixos.length ? fixos.map(function (p) { return p.name; }).join(', ') + ' hold all the way through. ' : '')
         + (idos.length ? idos.map(function (p) { return p.name; }).join(', ') + ' come and go. '
                        : 'Nothing comes and goes \u2014 the sound holds steady. ')
         + (bate.length ? (bate.length === 1 ? bate[0].name + ' beats' : bate.map(function (p) { return p.name; }).join(', ') + ' beat')
              + ' at ' + bate.map(function (p) { return p.beat; }).join(', ') + ' a second.' : '');
  }

  root.OPReader = {
    NG: NG, NF: NF,
    toNote: toNote, noteName: noteName, midiOf: midiOf,
    listen: listen, build: build, trimEnds: trimEnds,
    staveSVG: staveSVG, stavePNG: stavePNG,
    readingSVG: readingSVG, readingPNG: readingPNG,
    transposeOf: transposeOf, asWritten: asWritten, fromStored: fromStored,
    pitchList: pitchList, resumo: resumo
  };
})(typeof window !== 'undefined' ? window : this);
