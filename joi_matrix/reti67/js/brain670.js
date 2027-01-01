// ---- Joi 6.7: il Brain a 4096 neuroni ----
// 1024 neuroni «di adesso»: la rete della 6.5.1, raddoppiata, con le stesse regole (ricorrenza, omeostasi, memoria a chiavi, modello di sé).
// 3072 neuroni di memoria: una ricorrenza che non si spegne (ogni neurone passa rho = 0,9 del suo stato al successivo), fuori dall'omeostasi
// e dal modello di sé, che la cancellavano. Le misure con cui sono scelte forme e numeri sono in reti67/LEGGIMI.md.
// I pesi casuali si rifanno da un seme e non si salvano; i prodotti fra matrici girano in WebAssembly (js/nucleo670.c).
const BRAIN670 = { mem: 3072, rho: 0.9, a: 0.2, cap: 300, storia: 60, ritardi: 16, dAtt: 512 };   // dAtt: le due attenzioni restano nette come con 512 neuroni
const NUCLEO670 = '@NUCLEO@';
/** gaussiane riproducibili da un seme (mulberry32 + Box-Muller): gli stessi pesi a ogni apertura della pagina */
function gauss670(seme, out, scala) {
  let a = seme >>> 0; const u = () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  for (let i = 0; i < out.length; i += 2) { const r = Math.sqrt(-2 * Math.log(1 - u())), f = 2 * Math.PI * u(); out[i] = r * Math.cos(f) * scala; if (i + 1 < out.length) out[i + 1] = r * Math.sin(f) * scala; }
}
/** le parole come le vede il Brain: senza punteggiatura (nella 6.6 «cane?» e «cane» erano due parole diverse) */
const parole670 = t => String(t).toLowerCase().replace(/[’‘`´]/g, "'").split(/[^\p{L}\p{N}\p{M}']+/u).map(w => w.replace(/^'+|'+$/g, '')).filter(Boolean);
/** il posto (0..m-1) e il segno di una parola nell'ingresso */
const posto670 = (w, m) => { let h = 0; for (let i = 0; i < w.length; i++) h = (h * 31 + w.charCodeAt(i)) >>> 0; return [h % m, (h & 1) ? 1 : -1]; };
class Nucleo670 {
  constructor(d, m, seme, scalaRec) {
    Object.assign(this, { d, m, seme: seme >>> 0, M: BRAIN670.mem, scalaRec });
    const bin = atob(NUCLEO670), u8 = new Uint8Array(bin.length); for (let i = 0; i < u8.length; i++) u8[i] = bin.charCodeAt(i);
    const x = this.W = new WebAssembly.Instance(new WebAssembly.Module(u8), {}).exports, B = BRAIN670;
    let p = (x.base() + 63) & ~63; const posti = {}, posto = (k, n) => { posti[k] = [p, n]; p += n * 4; };
    posto('Wrec', d * d); posto('Wpred', m * d); posto('K', (B.cap + 1) * d); posto('V', (B.cap + 1) * d); posto('H', B.storia * d);
    posto('x', Math.max(d, m)); posto('y', Math.max(d, m)); posto('w', Math.max(m, B.cap + 4, B.storia + 4));
    const manca = Math.ceil((p - x.memory.buffer.byteLength) / 65536); if (manca > 0) x.memory.grow(manca);
    this.p = {}; for (const k in posti) { this.p[k] = posti[k][0]; this[k] = new Float32Array(x.memory.buffer, posti[k][0], posti[k][1]); }
    // ingresso: per colonne, perché una frase accende poche delle m righe; la somma delle colonne serve a togliere la media
    this.Win = new Float32Array(m * d); gauss670(this.seme, this.Win, 1); this.WinS = this.sommaColonne(this.Win, d);
    this.Wmem = new Float32Array(m * this.M); gauss670(this.seme + 1, this.Wmem, 1); this.WmemS = this.sommaColonne(this.Wmem, this.M);
    gauss670(this.seme + 2, this.Wrec, scalaRec / Math.sqrt(d));   // il predittore dell'ingresso (Wpred) parte da zero: con pesi a caso sbagliava dieci volte più di chi non prevede nulla
  }
  sommaColonne(W, d) { const s = new Float64Array(d); for (let j = 0; j < this.m; j++) for (let i = 0, o = j * d; i < d; i++) s[i] += W[o + i]; return s; }
  /** W · (g (v - media(v))), con v quasi tutto a zero */
  entra(W, S, d, v, media, g) { const o = new Float64Array(d); for (let j = 0; j < v.length; j++) { if (!v[j]) continue; const q = v[j] * g, c = j * d; for (let i = 0; i < d; i++) o[i] += W[c + i] * q; } const z = media * g; for (let i = 0; i < d; i++) o[i] -= S[i] * z; return Array.from(o); }
  ingresso(v, media, g) { return this.entra(this.Win, this.WinS, this.d, v, media, g); }
  ricorrenza(s) { this.x.set(s); this.W.mv(this.p.Wrec, this.p.x, this.p.y, this.d, this.d); return Array.from(this.y.subarray(0, this.d)); }
  prevedi(s) { this.x.set(s); this.W.mv(this.p.Wpred, this.p.x, this.p.y, this.m, this.d); return Array.from(this.y.subarray(0, this.m)); }
  impara(e, s, lr) { this.x.set(s); for (let i = 0; i < this.m; i++) this.w[i] = lr * e[i]; this.W.rango1(this.p.Wpred, this.p.w, this.p.x, this.m, this.d); }
  /** attenzione sulle righe di Q (r righe): softmax(Q q / (radice(n) t) + b), poi la somma pesata delle righe di R */
  attenzione(Q, R, r, q, n, t, b) {
    this.x.set(q); this.W.mv(this.p[Q], this.p.x, this.p.w, r, this.d); const s = new Array(r), c = Math.sqrt(n) * t; let mx = -Infinity, Z = 0;
    for (let i = 0; i < r; i++) { s[i] = this.w[i] / c + b[i]; if (s[i] > mx) mx = s[i]; } for (let i = 0; i < r; i++) Z += s[i] = Math.exp(s[i] - mx); for (let i = 0; i < r; i++) this.w[i] = s[i] /= Z || 1;
    this.y.fill(0); this.W.tmv(this.p[R], this.p.w, this.p.y, r, this.d); return { out: this.y, w: s };
  }
  /** un passo dei neuroni di memoria: r = stato di prima; torna lo stato nuovo */
  memoria(r, v, media, g) { const M = this.M, h = this.entra(this.Wmem, this.WmemS, M, v, media, g), o = new Float32Array(M); for (let i = 0; i < M; i++) o[i] = Math.tanh(BRAIN670.rho * r[(i + M - 1) % M] + BRAIN670.a * h[i]); return o; }
  /** quel che non si può rifare dal seme: il predittore dell'ingresso, i ricordi in uso e la storia del modello di sé (copie, non viste sulla memoria WebAssembly) */
  salva(posti) { const d = this.d, K = new Float32Array(posti.length * d), V = new Float32Array(posti.length * d); posti.forEach((i, j) => { K.set(this.K.subarray(i * d, i * d + d), j * d); V.set(this.V.subarray(i * d, i * d + d), j * d); }); return { seme: this.seme, scalaRec: this.scalaRec, Wpred: this.Wpred.slice(), K, V, H: this.H.slice() }; }
  /** quanto le parole di un nome sono ancora nei neuroni di memoria m, passo per passo all'indietro: ampiezza della parola nella frase di j passi fa
   *  (0 = non c'era; circa 1 / radice del numero di parole = c'era). Nessun elenco: si legge solo lo stato, con i pesi d'ingresso ruotati di j */
  presenza(m, testo) {
    const M = this.M, w = parole670(testo).slice(0, 8), o = new Float64Array(BRAIN670.ritardi); if (!w.length) return o;
    for (const p of w) { const [h, s] = posto670(p, this.m), c = h * M; let k = 1; for (let j = 0; j < o.length; j++, k *= BRAIN670.rho) { let q = 0; for (let i = 0; i < M; i++) q += m[i] * this.Wmem[c + (i - j + M) % M]; o[j] += s * q / (M * BRAIN670.a * k) / w.length; } }
    return o;
  }
  normaRec() { let q = 0; for (const v of this.Wrec) q += v * v; return Math.sqrt(q); }
}
/** la memoria a chiavi della 6.5 con chiavi e valori nel nucleo: `keys` tiene solo il posto di ogni ricordo */
class KVMemoria670 extends KVMemory {
  constructor(N, decayLambda) { super(N.d, N.d, decayLambda); this.N = N; this.liberi = Array.from({ length: BRAIN670.cap + 1 }, (_, i) => BRAIN670.cap - i); }
  write(k, v, s) {
    const i = this.liberi.pop(), d = this.dKey; this.N.K.set(k, i * d); this.N.V.set(v, i * d); this.keys.push(i); this.ages.push(0); this.salience.push(s);
    if (this.keys.length > this.capacity) { let q = 0, peggio = Infinity; for (let j = 0; j < this.keys.length; j++) { const p = this.salience[j] - this.decayLambda * this.ages[j]; if (p < peggio) { peggio = p; q = j; } } this.liberi.push(this.keys[q]); for (const a of [this.keys, this.ages, this.salience]) a.splice(q, 1); }
  }
  retrieve(query, temp) {
    const n = this.keys.length; if (!n) return { out: this.lungo ? this.lungo.slice() : zeros(this.dVal), w: [] };
    const r = BRAIN670.cap + 1, b = new Array(r).fill(-Infinity); for (let j = 0; j < n; j++) b[this.keys[j]] = -this.decayLambda * this.ages[j] + this.salience[j];
    const { out, w } = this.N.attenzione('K', 'V', r, query, this.dKey, (temp || 1) * Math.sqrt(this.dKey / BRAIN670.dAtt), b), L = this.lungo, o = new Array(this.dVal); for (let j = 0; j < this.dVal; j++) o[j] = out[j] + (L ? L[j] : 0);
    return { out: o, w: this.keys.map(i => w[i]) };
  }
}
/** il modello di sé della 6.5, con la storia nel nucleo (l'entropia resta la coordinata in più della chiave) */
class ModelloSe670 extends SelfModel {
  constructor(N, tol, iter, alpha) { super(N.d, tol, iter, alpha); this.N = N; }
  step(s0, entropia, storia) {
    const n = storia.attnEntropy.length; if (!n) return { s: s0, converged: false, iters: 0, entropy: 0 };
    const d = this.d, t = Math.sqrt(d / BRAIN670.dAtt), c = Math.sqrt(d + 1) * t, b = storia.attnEntropy.map(e => e * entropia / c); let s = s0.slice(), w = [], fermo = false, it = 0;
    for (it = 0; it < this.maxIter; it++) { const r = this.N.attenzione('H', 'H', n, s, d + 1, t, b); w = r.w; let q = 0; const o = new Array(d); for (let i = 0; i < d; i++) { o[i] = Math.tanh(s[i] + this.alpha * r.out[i]); const e = o[i] - s[i]; q += e * e; } s = o; if (Math.sqrt(q) < this.tol) { fermo = true; it++; break; } }
    return { s, converged: fermo, iters: it, entropy: -w.reduce((a, p) => a + p * Math.log(p + 1e-12), 0) };
  }
}
/** salvataggio e ripristino del Brain: circa 7 MB in numeri binari (nella 6.6 erano 34, un numero alla volta) */
function salvaBrain670(b) {
  const M = b.memory, h = b.selfHistory;
  return { v: 670, d: b.d, mem: b.mem.slice(), nucleo: b.N.salva(M.keys), recGain: b.recGain, ctxGain: b.ctxGain, t: b.t, s: b.s,
    memory: { decayLambda: M.decayLambda, capacity: M.capacity, ages: M.ages, salience: M.salience }, selfHistory: { attnEntropy: h.attnEntropy, posto: h.posto },
    phi: { hist: b.phi.hist, deltaThreshold: b.phi.deltaThreshold, lastPhi: b.phi.lastPhi }, lastSelfConverged: b.lastSelfConverged, lastSelfEntropy: b.lastSelfEntropy,
    energy: b.energy, tension: b.tension, identityAnchor: b.identityAnchor, continuity: b.continuity, normStat: b.normStat };
}
/** vero se il salvataggio è di un Brain fatto così; uno della 6.6 o prima (altri neuroni) riparte da capo e il resto di Joi resta */
function brainSalvato670(sb, d, m) { const n = sb && sb.v === 670 && sb.d === d && sb.nucleo, A = sb && sb.memory && sb.memory.ages; return !!(n && n.Wpred instanceof Float32Array && n.Wpred.length === m * d && n.H.length === BRAIN670.storia * d && A && n.K.length === A.length * d && n.V.length === A.length * d && sb.mem.length === BRAIN670.mem && sb.s.length === d); }
function ripristinaBrain670(b, sb) {
  const n = sb.nucleo, d = b.d, q = b.memory.salience ? sb.memory.ages.length : 0, N = b.N = new Nucleo670(d, b.inputDim, n.seme, n.scalaRec);
  N.Wpred.set(n.Wpred); N.K.set(n.K); N.V.set(n.V); N.H.set(n.H); b.selfModel.N = N;
  const M = new KVMemoria670(N, sb.memory.decayLambda); M.capacity = sb.memory.capacity; M.keys = Array.from({ length: q }, (_, i) => i); M.ages = sb.memory.ages; M.salience = sb.memory.salience; M.liberi = M.liberi.filter(i => i >= q); b.memory = M;
  b.mem = Float32Array.from(sb.mem); b.selfHistory = sb.selfHistory; for (const k of ['recGain', 'ctxGain', 't', 's', 'lastSelfConverged', 'lastSelfEntropy', 'energy', 'tension', 'identityAnchor', 'continuity', 'normStat']) b[k] = sb[k]; Object.assign(b.phi, sb.phi);
}
