// ---- Joi 6.9.8: terreni di prova — quote e materiali, generati da un seme. GPL-3.0 ----
// Un terreno è una griglia di quote (m) con un materiale per punto: la stessa forma che un gioco può passare a Joi (jv_griglia).
'use strict';
const JoiTerreni = (function () {
  const M = { roccia: 0, erba: 1, terra: 2, sabbia: 3, sabbia_bagnata: 4, fango: 5, roccia_bagnata: 6, legno: 7, neve: 8 };
  const dado = seme => { let a = seme | 0; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
  // rumore liscio: valori a caso sui nodi di una rete larga `passo` metri, uniti con una curva senza spigoli; media circa 0, ampiezza circa ±1
  function rumore(seme, passo) {
    const h = (i, j) => { let a = (Math.imul(i, 374761393) + Math.imul(j, 668265263) + Math.imul(seme, 1274126177)) | 0; a = Math.imul(a ^ (a >>> 13), 1274126177); return (((a ^ (a >>> 16)) >>> 0) / 2147483648) - 1; }, f = t => t * t * t * (t * (6 * t - 15) + 10);
    return (x, y) => { x /= passo; y /= passo; const i = Math.floor(x), j = Math.floor(y), u = f(x - i), v = f(y - j); return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v; };
  }
  // dove nasce, il terreno è quasi piatto: un cerchio di raggio r che si unisce al resto
  const spiazzo = (x, y, r) => { const d = Math.hypot(x, y); return d < r ? 0 : d > 2 * r ? 1 : (t => t * t * (3 - 2 * t))((d - r) / r); };
  const FORME = {
    prato: { nome: 'prato', descrive: 'erba con piccole gobbe, fino a 4 cm', fa(s) { const a = rumore(s, 1.1), b = rumore(s + 1, .45); return (x, y) => [spiazzo(x, y, .3) * (.03 * a(x, y) + .01 * b(x, y)), M.erba]; } },
    colline: { nome: 'colline', descrive: 'terra ed erba, pendenze fino a circa 15 gradi', fa(s) { const a = rumore(s, 3.2), b = rumore(s + 1, .8); return (x, y) => { const z = .42 * a(x, y) + .02 * b(x, y); return [z, a(x + 9, y) > .2 ? M.terra : M.erba]; }; } },
    dune: { nome: 'dune', descrive: 'sabbia asciutta: molle e scivolosa', fa(s) { const a = rumore(s, 2.6); return (x, y) => [.16 * (1 - Math.abs(Math.sin(.55 * x + 1.1 * a(x, y)))) + .03 * a(y, x), M.sabbia]; } },
    sassi: { nome: 'sassi', descrive: 'pietre basse larghe 20-45 cm, alte fino a 5 cm', fa(s) { const u = dado(s), P = []; for (let k = 0; k < 220; k++) P.push([12 * (u() - .5), 12 * (u() - .5), .10 + .13 * u(), .015 + .035 * u()]); return (x, y) => { let z = 0; for (const p of P) { const d = Math.hypot(x - p[0], y - p[1]) / p[2]; if (d < 1) z = Math.max(z, p[3] * Math.min(1, 1.6 * (1 - d * d))); } return [z * spiazzo(x, y, .25), z > .002 ? M.roccia : M.terra]; }; } },
    gradini: { nome: 'gradini', descrive: 'terrazze larghe 60 cm, alte 8 cm', fa() { return (x, y) => { const k = Math.max(0, Math.floor((-y - .5) / .6) + 1), f = ((-y - .5) / .6) - Math.floor((-y - .5) / .6); return [k ? .08 * (k - 1 + Math.min(1, f * 12)) : 0, M.legno]; }; } },
    riva: { nome: 'riva', descrive: 'dalla sabbia asciutta a quella bagnata al fango, in discesa di 6 gradi', fa(s) { const a = rumore(s, 1.4); return (x, y) => [.105 * Math.min(0, y + .6) + .012 * a(x, y), y > -1 ? M.sabbia : y > -2.5 ? M.sabbia_bagnata : M.fango]; } }
  };
  /** griglia pronta per jv_griglia: lato in metri, cella in metri */
  function griglia(tipo, seme = 1, lato = 12, cella = .05) {
    const f = FORME[tipo].fa(seme), n = Math.round(lato / cella) + 1, q = new Float32Array(n * n), m = new Uint8Array(n * n), x0 = -lato / 2; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const r = f(x0 + i * cella, x0 + j * cella); q[j * n + i] = r[0]; m[j * n + i] = r[1]; }
    return { nx: n, ny: n, x0, y0: x0, cella, quote: q, materiali: m };
  }
  return { M, FORME, griglia };
})();
if (typeof module !== 'undefined') module.exports = JoiTerreni;
