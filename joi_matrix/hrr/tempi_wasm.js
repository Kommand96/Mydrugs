// Tempi della memoria HRR in WebAssembly (node). Uso: node tempi_wasm.js
(async () => {
const M = await require('./wasm/joi_hrr.js')();
const D = M._hrr_init(1.0, 0.05);
const semi = M._hrr_semi() >> 2, h = M._hrr_buf(0);
let x = 12345n;
const rnd = () => { x = (x * 6364136223846793005n + 1442695040888963407n) & ((1n << 64n) - 1n); return Number(x >> 33n); };
const ora = () => Number(process.hrtime.bigint()) / 1e6;
const N = 768, tW = [];
for (let i = 0; i < N; i++) {
  for (let j = 0; j < 6; j++) M.HEAPU32[semi + j] = rnd();
  M._hrr_fatto(3, h);
  const t = ora(); M._hrr_scrivi(h, i % 2 ? 1 : -1, 1); tW.push(ora() - t);
}
tW.sort((a, b) => a - b);
const u = M._hrr_buf(1), out = M._malloc(4 * 2000);
let t = ora(); for (let k = 0; k < 20; k++) M._hrr_slega(0, 2, u); const tSlega = (ora() - t) / 20;
for (let j = 0; j < 4000; j++) M.HEAPU32[semi + j] = rnd();
t = ora(); M._hrr_punteggi(u, 1000, out); const tPunt = ora() - t;
t = ora(); for (let k = 0; k < 20; k++) M._hrr_varianza(h); const tVar = (ora() - t) / 20;
const rg = M._malloc(24), o = M._malloc(8 * 5);
M.HEAPF64.set([0.01, 0.05, 0.25], rg >> 3);
t = ora(); M._hrr_sonno(0.9, rg, 3, o); const tSonno = ora() - t;
const ris = { fatti: N, ms_scrittura_mediana: +tW[N >> 1].toFixed(3), ms_scrittura_p95: +tW[Math.floor(N * 0.95)].toFixed(3),
  ms_slegamento_fft: +tSlega.toFixed(4), ms_punteggi_1000_candidati: +tPunt.toFixed(3), ms_varianza: +tVar.toFixed(3), ms_sonno_3_evidenze: +tSonno.toFixed(1),
  r_scelto: M.HEAPF64[o >> 3], deriva: M.HEAPF64[(o >> 3) + 1], node: process.version };
console.log(JSON.stringify(ris));
})();
