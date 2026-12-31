/* Joi 6.9.7 — per dove passare nella stanza: griglia di 15 cm, tutte le distanze da dove sta (Dijkstra), strada accorciata a pochi punti. GPL-3.0.
 * Le cose della stanza non sono corpi nella fisica (non si possono urtare): si evitano passando di fianco. */
'use strict';
const JoiStrada = (function () {
  const PASSO = .15, CORPO = .27;
  /** ostacoli: [nome, x, y, raggio]; P: pareti; da: [x, y]. Ritorna { via(p) → [[x, y], …] | null, lunga(p) → m | Infinity, libero(p) } */
  function mappa(da, ostacoli, P, corpo = CORPO) {
    const nx = Math.ceil((P.x1 - P.x0) / PASSO), ny = Math.ceil((P.y1 - P.y0) / PASSO), nn = nx * ny, X = i => P.x0 + (i + .5) * PASSO, Y = j => P.y0 + (j + .5) * PASSO, chiuso = new Uint8Array(nn);
    const occupato = (x, y, r = corpo) => x < P.x0 + r || x > P.x1 - r || y < P.y0 + r || y > P.y1 - r || ostacoli.some(o => Math.hypot(x - o[1], y - o[2]) < o[3] + r);
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) chiuso[j * nx + i] = occupato(X(i), Y(j)) ? 1 : 0;
    const cella = p => { const i = Math.max(0, Math.min(nx - 1, Math.floor((p[0] - P.x0) / PASSO))), j = Math.max(0, Math.min(ny - 1, Math.floor((p[1] - P.y0) / PASSO))); if (!chiuso[j * nx + i]) return j * nx + i; let best = -1, bd = 40; for (let k = 0; k < nn; k++) if (!chiuso[k]) { const d = (k % nx - i) ** 2 + (Math.floor(k / nx) - j) ** 2; if (d < bd) { bd = d; best = k; } } return best; };
    const s = cella(da), G = new Float64Array(nn).fill(1e9), prima = new Int32Array(nn).fill(-1), H = []; const su = (g, k) => { let c = H.length; H.push([g, k]); while (c) { const q = (c - 1) >> 1; if (H[q][0] <= H[c][0]) break; [H[q], H[c]] = [H[c], H[q]]; c = q; } }, giu = () => { const r = H[0], z = H.pop(); if (H.length) { H[0] = z; let c = 0; for (;;) { let m = c; for (const q of [2 * c + 1, 2 * c + 2]) if (q < H.length && H[q][0] < H[m][0]) m = q; if (m === c) break; [H[m], H[c]] = [H[c], H[m]]; c = m; } } return r; };
    if (s >= 0) { G[s] = 0; su(0, s); } while (H.length) { const [g, c] = giu(); if (g > G[c]) continue; const i = c % nx, j = Math.floor(c / nx); for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) { if (!di && !dj) continue; const x = i + di, y = j + dj; if (x < 0 || y < 0 || x >= nx || y >= ny) continue; const k = y * nx + x; if (chiuso[k]) continue; const q = g + Math.hypot(di, dj); if (q < G[k] - 1e-6) { G[k] = q; prima[k] = c; su(q, k); } } }
    const libera = (p, q) => { const n = Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]) / .06); for (let k = 1; k < n; k++) { const x = p[0] + (q[0] - p[0]) * k / n, y = p[1] + (q[1] - p[1]) * k / n; if (occupato(x, y, corpo - .04) && Math.hypot(x - da[0], y - da[1]) > .3) return false; } return true; };
    return {
      libero: p => !occupato(p[0], p[1]), lunga: p => { const t = cella(p); return t < 0 || G[t] > 1e8 ? Infinity : G[t] * PASSO; },
      via(a) {
        const t = cella(a); if (s < 0 || t < 0 || G[t] > 1e8) return null; const via = []; for (let k = t; k >= 0; k = prima[k]) { via.unshift([X(k % nx), Y(Math.floor(k / nx))]); if (k === s) break; }
        if (!occupato(a[0], a[1])) via[via.length - 1] = [a[0], a[1]]; if (via.length < 2) return [via[0]]; via[0] = [da[0], da[1]]; const R = []; let k = 0; while (k < via.length - 1) { let q = via.length - 1; while (q > k + 1 && !libera(via[k], via[q])) q--; R.push(via[q]); k = q; } return R;
      },
      /** davanti a una cosa [nome, x, y, raggio], a una distanza comoda, dalla parte da cui si arriva prima */
      davanti(c, dist = .5) { let best = null; for (let k = 0; k < 24; k++) { const a = k * Math.PI / 12, r = c[3] + dist, p = [c[1] + r * Math.cos(a), c[2] + r * Math.sin(a)]; if (occupato(p[0], p[1], .33)) continue; const d = this.lunga(p); if (d < (best ? best.d : 1e8)) best = { p, d }; } return best && Object.assign(best, { v: this.via(best.p) }); },
    };
  }
  /** quanto ci si deve girare in tutto (rad) lungo la strada, partendo rivolti verso `dir` (0 = −y, positivo verso x) */
  function girate(da, dir, via) { let s = 0, p = da, a = dir; for (const q of via) { const b = Math.atan2(q[0] - p[0], -(q[1] - p[1])); let d = b - a; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; s += Math.abs(d); a = b; p = q; } return s; }
  return { mappa, girate };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = JoiStrada;
