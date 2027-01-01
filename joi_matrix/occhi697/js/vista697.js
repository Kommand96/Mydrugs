/* Joi 6.9.7 — la vista: disegna ciò che arriva ai due occhi e lo porta al Web Worker degli occhi. GPL-3.0. */
'use strict';
class JoiVista {
  /** opz: { gl, stanza, corpo(VP, cam): disegna il corpo di Joi in cd/m² e distanza, worker, wasm, pesi, seme } */
  constructor(opz) {
    Object.assign(this, opz); const gl = this.gl; this.N = 128; this.NL = 4; this.W = 512; this.H = 256; this.stato = null; this.cose = []; this.occhi = null; this.attesa = null; this.chiuso = false;
    if (!gl.getExtension('EXT_color_buffer_float')) throw new Error('questo browser non disegna in virgola mobile');
    this.tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, this.tex); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA32F, this.W, this.H); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
    this.fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.tex, 0); const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, this.W, this.H); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, r); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    this.pbo = gl.createBuffer(); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, this.pbo); gl.bufferData(gl.PIXEL_PACK_BUFFER, this.W * this.H * 16, gl.STREAM_READ); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); this.riuso = null;
  }
  avvia(testa) { return new Promise((ok, no) => { this.worker.onmessage = ev => { const m = ev.data; if (m.tipo === 'pronto') { this.campi = m.campi; this.occhi = m.prepara; ok(this); } else if (m.tipo === 'errore') no(new Error(m.messaggio)); else if (m.tipo === 'visto') { this.occhi = m.prepara; this.stato = m.stato; this.cose = m.cose; this.ms = m.ms; this.medio = m.medio; this.t = m.t; if (m.corteccia) this.corteccia = m.corteccia; if (m.ritaglio) this.ritaglio = m.ritaglio; this.riuso = m.resa || this.riuso; const f = this.attesa; this.attesa = null; if (f) f(m); } else if (m.tipo === 'prova') { const f = this.attesaProva; this.attesaProva = null; if (f) f(m.v); } }; this.worker.postMessage({ cmd: 'carica', wasm: this.wasm, pesi: this.pesi, seme: this.seme || 1, testa }); }); }
  /** disegna le otto immagini con gli occhi dove stanno adesso */
  disegna() {
    const gl = this.gl, N = this.N; gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); gl.enable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); gl.disable(gl.BLEND); gl.viewport(0, 0, this.W, this.H); gl.clearBufferfv(gl.COLOR, 0, [0, 0, 0, 50]); gl.clearDepth(1); gl.clear(gl.DEPTH_BUFFER_BIT); gl.enable(gl.SCISSOR_TEST);
    for (let e = this.soloSinistro ? 1 : 0; e < 2; e++) { const u = this.occhi.slice(12 * e, 12 * e + 12), p = u.slice(0, 3), f = u.slice(9, 12), su = u.slice(6, 9); this.palpebre = this.occhi[26];
      for (let l = 0; l < this.NL; l++) { const VP = mm4(prospettiva(this.campi[l] * Math.PI / 180, 1, .03, 25), guardaDa(p, [p[0] + f[0], p[1] + f[1], p[2] + f[2]], su)); gl.viewport(l * N, e * N, N, N); gl.scissor(l * N, e * N, N, N); this.stanza.disegna(VP, p, null); if (this.corpo) this.corpo(VP, p, l); } }
    gl.disable(gl.SCISSOR_TEST);
  }
  leggiSubito() { const gl = this.gl, a = this.riuso && this.riuso.buffer.byteLength ? this.riuso : new Float32Array(this.W * this.H * 4); this.riuso = null; gl.readPixels(0, 0, this.W, this.H, gl.RGBA, gl.FLOAT, a); return a; }
  /** legge senza fermare la scheda video: i dati arrivano quando sono pronti */
  leggi() {
    const gl = this.gl; gl.bindBuffer(gl.PIXEL_PACK_BUFFER, this.pbo); gl.readPixels(0, 0, this.W, this.H, gl.RGBA, gl.FLOAT, 0); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); const s = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush();
    return new Promise(ok => { const prova = () => { const x = gl.clientWaitSync(s, 0, 0); if (x === gl.TIMEOUT_EXPIRED) { setTimeout(prova, 2); return; } gl.deleteSync(s); const a = this.riuso && this.riuso.buffer.byteLength ? this.riuso : new Float32Array(this.W * this.H * 4); this.riuso = null; gl.bindBuffer(gl.PIXEL_PACK_BUFFER, this.pbo); gl.getBufferSubData(gl.PIXEL_PACK_BUFFER, 0, a); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); ok(a); }; setTimeout(prova, 1); });
  }
  manda(im, dt, testa, altro) { return new Promise(ok => { this.attesa = ok; this.worker.postMessage(Object.assign({ cmd: 'passo', im, dt, testa }, altro || {}), im ? [im.buffer] : []); }); }
  /** un fotogramma intero */
  async passo(dt, testa, altro, subito) { this.disegna(); const im = subito ? this.leggiSubito() : await this.leggi(); this.gl.bindFramebuffer(this.gl.FRAMEBUFFER, null); return this.manda(im, dt, testa, altro); }
  /** per le prove: classe e distanza vere del punto guardato (la distanza viene dalla scheda video, non dagli occhi) */
  vero(o, f, su) {
    const gl = this.gl, R = [], n = 5, VP = mm4(prospettiva(.35 * Math.PI / 180, 1, .03, 25), guardaDa(o, [o[0] + f[0], o[1] + f[1], o[2] + f[2]], su)), a = new Float32Array(4 * n * n); gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); gl.enable(gl.DEPTH_TEST); gl.viewport(0, 0, n, n); gl.enable(gl.SCISSOR_TEST); gl.scissor(0, 0, n, n);
    for (const id of [1, 0]) { gl.clearBufferfv(gl.COLOR, 0, [0, 0, 0, 0]); gl.clear(gl.DEPTH_BUFFER_BIT); this.stanza.disegna(VP, o, null, false, id); gl.readPixels(0, 0, n, n, gl.RGBA, gl.FLOAT, a); const v = Array.from({ length: n * n }, (_, i) => a[4 * i + 3]).sort((x, y) => x - y); if (id) { const c = {}; for (const x of v) c[x] = (c[x] || 0) + 1; R.push(+Object.entries(c).sort((x, y) => y[1] - x[1])[0][0] - 1); } else R.push(v[n * n >> 1]); }
    gl.disable(gl.SCISSOR_TEST); return { classe: R[0], dist: R[1] };
  }
  prova(che, a) { return new Promise(ok => { this.attesaProva = ok; this.worker.postMessage({ cmd: 'prova', che, a }); }); }
  comando(m) { this.worker.postMessage(m); }
}
