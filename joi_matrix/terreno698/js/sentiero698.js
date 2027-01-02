// ---- Joi 6.9.8: da che parte passare su un terreno qualunque. GPL-3.0 ----
// Sale e scende di petto o in diagonale, evita i fianchi troppo inclinati e i punti dove il piede scivolerebbe: cammino minimo (Dijkstra) su una rete di 25 cm.
// Le pendenze che regge dipendono dalla direzione (LIMITI, misurati nelle prove: LEGGIMI di terreno698).
'use strict';
const JoiSentiero = (function () {
  const MU = [1, .75, .8, .6, .7, .4, .5, .7, .3], G = Math.PI / 180, LIMITI = { su: 16, giu: 25, lato: 10, scarto: .07 };
  const DIR = []; for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) if ((i || j) && !(i % 2 === 0 && j % 2 === 0)) DIR.push([i, j]);
  /** g: la griglia di jv_griglia; da, a: [x, y]; torna { via: [[x, y], …], costo } oppure { perche } */
  function via(g, da, a, o = {}) {
    const L = Object.assign({}, LIMITI, o.limiti), mu = o.attriti || MU, P = o.passo || .25, q = (x, y) => { const u = Math.max(0, Math.min(g.nx - 1.001, (x - g.x0) / g.cella)), v = Math.max(0, Math.min(g.ny - 1.001, (y - g.y0) / g.cella)), i = u | 0, j = v | 0, s = u - i, t = v - j, h = g.quote, k = j * g.nx + i; return (h[k] * (1 - s) + h[k + 1] * s) * (1 - t) + (h[k + g.nx] * (1 - s) + h[k + g.nx + 1] * s) * t; };
    const X1 = g.x0 + (g.nx - 1) * g.cella, Y1 = g.y0 + (g.ny - 1) * g.cella, n = Math.floor((X1 - g.x0 - .6) / P) + 1, m = Math.floor((Y1 - g.y0 - .6) / P) + 1, px = i => g.x0 + .3 + i * P, py = j => g.y0 + .3 + j * P, N = n * m, S = new Float32Array(4 * N);
    for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) {      // pendenza media sotto un passo, e quanto il suolo se ne scosta (sassi, gradini)
      const x = px(i), y = py(j); let z = 0, gx = 0, gy = 0, s = 0, e = 0; const c = []; for (let k = 0; k < 13; k++) { const r = k ? (k < 7 ? .12 : .24) : 0, t = k * Math.PI / 3 + (k > 6 ? .5 : 0), dx = r * Math.cos(t), dy = r * Math.sin(t), h = q(x + dx, y + dy); c.push([dx, dy, h]); z += h / 13; gx += dx * h; gy += dy * h; s += dx * dx; }
      gx /= s; gy /= s; for (const [dx, dy, h] of c) e = Math.max(e, Math.abs(h - z - gx * dx - gy * dy)); const k = 4 * (j * n + i), im = Math.round((x - g.x0) / g.cella), jm = Math.round((y - g.y0) / g.cella); S[k] = gx; S[k + 1] = gy; S[k + 2] = e; S[k + 3] = mu[g.materiali[jm * g.nx + im]] || 1; }
    /** quanto costa passare dal nodo k andando verso (ux, uy): Infinity dove cadrebbe o scivolerebbe */
    const prezzo = (k, ux, uy) => { k *= 4; const s = S[k] * ux + S[k + 1] * uy, l = Math.abs(S[k] * uy - S[k + 1] * ux), v = s > 0 ? s / Math.tan(L.su * G) : -s / Math.tan(L.giu * G), w = l / Math.tan(L.lato * G), r = S[k + 2] / L.scarto, a = Math.hypot(S[k], S[k + 1]) / (.8 * S[k + 3]), p = Math.hypot(v, w); return p > 1 || r > 1 || a > 1 ? Infinity : 1 + 2 * p * p + 2 * r * r + a * a; };
    const nodo = ([x, y]) => { const i = Math.round((x - g.x0 - .3) / P), j = Math.round((y - g.y0 - .3) / P); return i < 0 || j < 0 || i >= n || j >= m ? -1 : j * n + i; }, A = nodo(da), B = nodo(a); if (A < 0 || B < 0) return { perche: 'la meta è fuori dal terreno' };
    const D = new Float64Array(N).fill(Infinity), da_ = new Int32Array(N).fill(-1), F = [[0, A]], metti = e => { let i = F.push(e) - 1; while (i) { const p = (i - 1) >> 1; if (F[p][0] <= e[0]) break; F[i] = F[p]; i = p; } F[i] = e; }, togli = () => { const t = F[0], e = F.pop(); if (F.length) { let i = 0; for (;;) { let c = 2 * i + 1; if (c >= F.length) break; if (c + 1 < F.length && F[c + 1][0] < F[c][0]) c++; if (F[c][0] >= e[0]) break; F[i] = F[c]; i = c; } F[i] = e; } return t; };
    D[A] = 0; while (F.length) { const [d, k] = togli(); if (d > D[k]) continue; if (k === B) break; const i = k % n, j = (k - i) / n;
      for (const [di, dj] of DIR) { const u = i + di, v = j + dj; if (u < 0 || v < 0 || u >= n || v >= m) continue; const l = Math.hypot(di, dj), w = v * n + u, c = k === A ? prezzo(w, di / l, dj / l) : .5 * (prezzo(k, di / l, dj / l) + prezzo(w, di / l, dj / l)), e = d + c * l * P; if (e < D[w]) { D[w] = e; da_[w] = k; metti([e, w]); } } }
    if (!isFinite(D[B])) return { perche: 'da qui a lì il terreno è troppo ripido, sconnesso o scivoloso per le sue gambe' };
    const C = []; for (let k = B; k >= 0; k = da_[k]) C.push(k); C.reverse(); const V = C.map(k => [px(k % n), py(Math.floor(k / n))]); V[0] = da.slice(0, 2); V[V.length - 1] = a.slice(0, 2);
    const libero = (p, r) => { const l = Math.hypot(r[0] - p[0], r[1] - p[1]), c = Math.max(1, Math.ceil(l / .12)); let t = 0; for (let s = 1; s <= c; s++) t += prezzo(Math.max(0, nodo([p[0] + (r[0] - p[0]) * s / c, p[1] + (r[1] - p[1]) * s / c])), (r[0] - p[0]) / l, (r[1] - p[1]) / l) * l / c; return t; };
    const T = [V[0]]; for (let i = 0; i < V.length - 1;) { let j = V.length - 1; for (; j > i + 1; j--) { let c = 0; for (let s = i; s < j; s++) c += libero(V[s], V[s + 1]); if (libero(V[i], V[j]) <= 1.05 * c) break; } T.push(V[j]); i = j; }      // i punti in linea si tolgono
    return { via: T.slice(1), costo: D[B] };
  }
  return { via, LIMITI, MU };
})();
if (typeof module !== 'undefined') module.exports = JoiSentiero;
