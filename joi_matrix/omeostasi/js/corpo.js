// ---- Joi 6.5.3: il corpo fisiologico di Joi (Physiomodel in WebAssembly) — GPL-3.0 ----
// Physiomodel 1.0.0 (Marek Matejak, Physiomodel License 1.0, compatibile GPL-3.0) e' l'intero HumMod
// riscritto in Modelica: tredici sistemi d'organi (cuore e circolo, metabolismo, elettroliti, ormoni,
// nervi, acqua, proteine, gas, calore, stato dei tessuti) legati da un solo bus di segnali. Qui gira
// come FMU 2.0 di co-simulazione compilata in WebAssembly: JoiCorpo.mo, con JoiSetup.mo al posto di
// Physiomodel.Setup.ConstantSetup perche' i 65 ingressi dell'ambiente siano comandabili da Joi.
//
// Questo file e' il solo punto in cui la pagina tocca l'FMU. Sopra ci stanno:
//   azioni.js      i comportamenti di CTCS-HRRL (mangiare, bere, dormire, muoversi, coprirsi);
//   ctcs_hrrl.js   la scelta dell'azione;
//   se_omeostatico.js  il se', che legge e prevede le variabili fisiologiche e sposta i set point.
'use strict';

(function (radice) {

  // L'FMU e' deterministica ma il solutore e' a passo adattativo: un gradino su un parametro la fa
  // cadere (CVODE -4 a circa 4 s da un raddoppio secco dell'assorbimento di glucosio). Ogni comando
  // passa percio' da una rampa: vedi Comandi, piu' sotto.
  class Corpo {

    // M: il Modulo Emscripten gia' istanziato; variabili: {guid, variabili:{nome:{vr}}}.
    constructor(M, mappa) {
      this.M = M;
      this.guid = mappa.guid;
      this.mappa = mappa.variabili;
      this._crea = M.cwrap('joi_crea', 'number', ['string', 'string', 'number', 'number']);
      this._passo = M.cwrap('joi_passo', 'number', ['number']);
      this._tempo = M.cwrap('joi_tempo', 'number', []);
      this._falliti = M.cwrap('joi_passi_falliti', 'number', []);
      this._leggi = M.cwrap('joi_leggi', 'number', ['number']);
      this._scrivi = M.cwrap('joi_scrivi', 'number', ['number', 'number']);
      this._leggiMolti = M.cwrap('joi_leggi_molti', 'number', ['number', 'number', 'number']);
      this._scriviMolti = M.cwrap('joi_scrivi_molti', 'number', ['number', 'number', 'number']);
      this._salva = M.cwrap('joi_salva', 'number', ['number']);
      this._ripristina = M.cwrap('joi_ripristina', 'number', ['number']);
      this._libera = M.cwrap('joi_libera', 'number', ['number']);
      this._errore = M.cwrap('joi_ultimo_errore', 'string', []);
      this._termina = M.cwrap('joi_termina', 'number', []);
      this._buf = null;     // buffer riusato dalle letture in blocco
      this._bufN = 0;
      this.vivo = false;
    }

    // Monta le risorse dell'FMU e io/input.txt, poi inizializza.
    //   risorse: cartella del filesystem virtuale con JoiCorpo_init.bin e i JoiCorpo_Jac*.bin;
    //   io:      cartella con input.txt (Physiomodel lo apre con percorso relativo alla cartella corrente).
    avvia({ risorse = '/risorse', tolleranza = 1e-5, t0 = 0 } = {}) {
      this.M.FS.chdir('/');
      const s = this._crea(this.guid, risorse, t0, tolleranza);
      if (s) throw new Error('il corpo non parte (' + s + '): ' + this._errore());
      this.vivo = true;
      return this;
    }

    vr(nome) {
      const v = this.mappa[nome];
      if (v === undefined) throw new Error('variabile sconosciuta: ' + nome);
      return v.vr !== undefined ? v.vr : v;
    }

    leggi(nome) { return this._leggi(this.vr(nome)); }
    leggiVR(vr) { return this._leggi(vr); }
    scrivi(nome, v) { return this._scrivi(this.vr(nome), v); }
    scriviVR(vr, v) { return this._scrivi(vr, v); }

    // Una sola chiamata al WebAssembly per n variabili: serve al se', che ne legge qualche decina
    // a ogni passo. vrs: Int32Array o array di numeri. Restituisce un Float64Array nuovo.
    leggiBlocco(vrs) {
      const n = vrs.length, M = this.M;
      if (this._bufN < n) {
        if (this._buf) { M._free(this._buf.vr); M._free(this._buf.val); }
        this._buf = { vr: M._malloc(4 * n), val: M._malloc(8 * n) };
        this._bufN = n;
      }
      M.HEAPU32.set(Int32Array.from(vrs), this._buf.vr >> 2);
      const s = this._leggiMolti(this._buf.vr, this._buf.val, n);
      if (s) throw new Error('lettura in blocco fallita: ' + this._errore());
      return M.HEAPF64.slice(this._buf.val >> 3, (this._buf.val >> 3) + n);
    }

    // Avanza di dt secondi di tempo fisiologico. Restituisce true se e' andata.
    passo(dt) { return this._passo(dt) === 0; }

    get tempo() { return this._tempo(); }
    get passiFalliti() { return this._falliti(); }
    get ultimoErrore() { return this._errore(); }

    // Otto caselle per lo stato dell'FMU (fmi2GetFMUstate): servono al sonno e alle prove.
    salva(i) { return this._salva(i) === 0; }
    ripristina(i) { return this._ripristina(i) === 0; }
    libera(i) { return this._libera(i) === 0; }

    chiudi() { if (this.vivo) { this._termina(); this.vivo = false; } }
  }

  // --- Comandi: ogni grandezza comandabile si muove a rampa verso il bersaglio -------------------
  //
  // «pendenza» e' il massimo cambiamento al secondo di tempo fisiologico. Dove non ha senso cambiare
  // per gradi (la postura, che Physiomodel arrotonda a un intero) la pendenza e' Infinity.
  class Comandi {
    // canali: {nome: {variabile, riposo, min, max, pendenza, intero?}}
    constructor(corpo, canali) {
      this.corpo = corpo;
      this.canali = canali;
      this.ora = {};         // valore scritto nell'FMU
      this.bersaglio = {};
      for (const n in canali) {
        const c = canali[n];
        c.vr = corpo.vr(c.variabile);
        this.ora[n] = c.riposo;
        this.bersaglio[n] = c.riposo;
      }
    }

    // Fissa il bersaglio di un canale, entro i limiti fisiologici dichiarati.
    punta(nome, valore) {
      const c = this.canali[nome];
      if (!c) throw new Error('canale sconosciuto: ' + nome);
      this.bersaglio[nome] = Math.min(c.max, Math.max(c.min, valore));
    }

    // Tutti i canali al valore di riposo.
    riposo() { for (const n in this.canali) this.bersaglio[n] = this.canali[n].riposo; }

    // Avvicina di un passo dt e scrive nell'FMU solo cio' che e' cambiato.
    // Restituisce quanti canali ha toccato.
    applica(dt) {
      let tocchi = 0;
      for (const n in this.canali) {
        const c = this.canali[n];
        const b = this.bersaglio[n];
        let v = this.ora[n];
        if (v === b) continue;
        const d = b - v;
        const massimo = c.pendenza * dt;
        v = Math.abs(d) <= massimo ? b : v + Math.sign(d) * massimo;
        if (c.intero) v = Math.round(v);
        if (v === this.ora[n]) continue;
        this.corpo.scriviVR(c.vr, v);
        this.ora[n] = v;
        tocchi++;
      }
      return tocchi;
    }

    // Quanto manca al bersaglio, in frazione del salto piu' lungo: 0 = comando raggiunto.
    get residuo() {
      let m = 0;
      for (const n in this.canali) {
        const c = this.canali[n], scala = (c.max - c.min) || 1;
        m = Math.max(m, Math.abs(this.bersaglio[n] - this.ora[n]) / scala);
      }
      return m;
    }
  }

  // ---- le risorse del corpo nel MEMFS --------------------------------------------------------
  //
  // Il runtime di OpenModelica apre davvero dei file: JoiCorpo_init.bin, i jacobiani,
  // JoiCorpo_info.json e io/input.txt. In una pagina sola non c'e' una cartella da aprire, quindi
  // prima di creare l'FMU vanno scritti nel MEMFS di Emscripten. strumenti/impacchetta_risorse.py
  // li mette tutti in un archivio gzip+base64 (58 MB -> 3,3 MB); qui si rimette tutto a posto.
  //
  // JoiCorpo_info.json da solo pesa 53 MB e non si puo' lasciar fuori: senza, il modulo cade in
  // «memory access out of bounds» appena parte (provato). Compresso scende a 2,9 MB.
  async function installaRisorse(M, base64) {
    const b = base64 || radice.JoiRisorseCorpo;
    if (!b) throw new Error('risorse del corpo non trovate: manca JoiRisorseCorpo');
    const bin = Uint8Array.from(atob(b), (c) => c.charCodeAt(0));
    let crudo;
    if (typeof DecompressionStream === 'function') {
      const flusso = new Blob([bin]).stream().pipeThrough(new DecompressionStream('gzip'));
      crudo = new Uint8Array(await new Response(flusso).arrayBuffer());
    } else {                                   // Node senza DecompressionStream
      crudo = new Uint8Array(require('zlib').gunzipSync(Buffer.from(bin)));
    }
    const vista = new DataView(crudo.buffer, crudo.byteOffset, crudo.byteLength);
    const nTesta = vista.getUint32(0, true);
    const indice = JSON.parse(new TextDecoder().decode(crudo.subarray(4, 4 + nTesta)));
    let p = 4 + nTesta;
    const cartelle = new Set();
    for (const f of indice) {
      const dir = f.n.slice(0, f.n.lastIndexOf('/'));
      if (dir && !cartelle.has(dir)) { try { M.FS.mkdir(dir); } catch (e) {} cartelle.add(dir); }
      M.FS.writeFile(f.n, crudo.subarray(p, p + f.l));
      p += f.l;
    }
    return indice.length;
  }

  radice.JoiInstallaRisorse = installaRisorse;
  radice.JoiCorpoFisiologico = Corpo;
  radice.JoiComandi = Comandi;

})(typeof self !== 'undefined' ? self : globalThis);

if (typeof module !== 'undefined' && module.exports) {
  module.exports = { Corpo: globalThis.JoiCorpoFisiologico, Comandi: globalThis.JoiComandi,
                     installaRisorse: globalThis.JoiInstallaRisorse };
}
