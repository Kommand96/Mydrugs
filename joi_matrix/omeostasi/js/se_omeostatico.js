// ---- Joi 6.5.3: il se' che sente, prevede e regola il proprio corpo — GPL-3.0 ----
//
// Il se' di Joi (previsione65.js) e' gia' un modello di predizione: prevede che cosa provochera' la
// propria risposta. Qui fa la stessa cosa verso l'interno, e in piu' regola.
//
//  1. INTEROCEZIONE. A ogni decisione legge dal corpo di Physiomodel un pugno di variabili (la
//     temperatura centrale, la glicemia, l'osmolarita', il pH, la pressione, l'ossigeno, il lattato
//     del muscolo, la vescica) e le porta a scarto normalizzato: z = (valore - set point) / scala.
//     Queste sono le variabili omeostatiche dello zeta di CTCS-HRRL.
//  2. PREVISIONE. Una lettura lineare V·x, appresa con la regola delta normalizzata (NLMS), prevede
//     lo z del prossimo passo da [stato del Brain, z di ora, azione scelta, stanchezza]. L'errore di
//     questa previsione e' la sorpresa del se' sul proprio corpo: una misura onesta, perche' il
//     confronto e' con il corpo vero, non con il modello interno dell'agente.
//  3. ALLOSTASI. Dalla previsione il se' sposta in anticipo i set point e i pesi della spinta di
//     CTCS-HRRL: se prevede che la glicemia stia scendendo, alza il set point prima che scenda, e
//     l'agente mangia prima di avere fame. E' allostasi: regolare per il bisogno previsto, non per
//     quello presente. I set point restano dentro una banda fisiologica dichiarata.
//  4. REGOLAZIONE DIRETTA. Il se' muove anche una decina di guadagni veri di Physiomodel (tono
//     simpatico, risposta barocettiva, sudorazione, brivido, adrenalina, renina, aldosterone,
//     cronotropia simpatica e vagale), ciascuno fra meta' e il doppio del suo valore di riposo e a
//     rampa lenta. Non e' un'azione: e' il modo in cui il se' «si predispone».
//
// Attenzione a che cosa viene da dove: tutte le variabili interocettive vengono da Physiomodel,
// tranne una. Physiomodel non ha il sonno, quindi la stanchezza da sonno e' una variabile aggiunta
// da noi (azioni.js), con i tempi di CTCS-HRRL. E' segnata come tale in ELENCO_INTEROCETTIVE.
'use strict';

(function (radice) {

  // --- che cosa Joi sente di se' -----------------------------------------------------------------
  // riferimento: il valore della simulazione di riferimento a t = 0 (corpo a riposo, 22 C).
  // banda: quanto il se' puo' spostare il set point rispetto al riferimento (allostasi).
  const ELENCO_INTEROCETTIVE = [
    { nome: 'temperatura', variabile: 'busConnector.rightHeart_T',            riferimento: 310.15,    scala: 0.5,     peso: 1.5, banda: 0.6 },
    { nome: 'glicemia',    variabile: 'busConnector.Glucose',                 riferimento: 6.0212944, scala: 1.0,     peso: 1.0, banda: 1.5 },
    { nome: 'osmolarita',  variabile: 'busConnector.ECFVOsmolarity',          riferimento: 287.74884, scala: 5.0,     peso: 1.0, banda: 6.0 },
    { nome: 'pH',          variabile: 'busConnector.BloodPh_ArtysPh',         riferimento: 7.4307902, scala: 0.05,    peso: 2.0, banda: 0.04 },
    { nome: 'pressione',   variabile: 'busConnector.SystemicArtys_Pressure',  riferimento: 12933.132, scala: 1333.22, peso: 0.8, banda: 1333.22 },
    { nome: 'ossigeno',    variabile: 'busConnector.O2Artys_sO2',             riferimento: null,      scala: 0.03,    peso: 1.2, banda: 0.03 },
    { nome: 'lattato',     variabile: 'busConnector.skeletalMuscle_cLactate', riferimento: null,      scala: 0.5,     peso: 0.6, banda: 0.5 },
    { nome: 'vescica',     variabile: 'busConnector.BladderVolume_Mass',      riferimento: null,      scala: 2e-4,    peso: 0.4, banda: 0 },
    { nome: 'liquidi',     variabile: 'busConnector.ECFV_Vol',                riferimento: null,      scala: 1e-3,    peso: 0.7, banda: 1e-3 },
    { nome: 'sonno',       variabile: null, interna: true,                    riferimento: 0,         scala: 0.5,     peso: 0.8, banda: 0 }
  ];

  // --- che cosa il se' puo' predisporre (guadagni veri di Physiomodel) -----------------------------
  // Tutti «tunable», tutti fra 0,5 e 2 volte il valore di riposo, tutti a rampa lenta: sono
  // predisposizioni, non interruttori.
  const ELENCO_REGOLAZIONI = [
    { nome: 'tonoSimpatico',  variabile: 'nerves.sympatheticCNS.gain.k' },
    { nome: 'baroriflesso',   variabile: 'nerves.sympatheticCNS.baroEffect.Yscale' },
    { nome: 'sudorazione',    variabile: 'heat.sweatGland.NerveEffect.Yscale' },
    { nome: 'brivido',        variabile: 'heat.hypothalamus.HypothalamusShiveringAcclimation.spline.Yscale' },
    { nome: 'sogliaSudore',   variabile: 'heat.hypothalamus.SkinTempOffset_Sweating.Yscale' },
    { nome: 'adrenalina',     variabile: 'hormones.catechols.epinephrine.AdrenalNerveEffect.Yscale' },
    { nome: 'renina',         variabile: 'hormones.renin.SympsEffect.Yscale' },
    { nome: 'aldosterone',    variabile: 'hormones.aldosterone.A2Effect.Yscale' },
    { nome: 'cuoreSimpatico', variabile: 'cardioVascularSystem.heart.SA_node.sympatheticEffect.Yscale' },
    { nome: 'cuoreVagale',    variabile: 'cardioVascularSystem.heart.SA_node.parasympatheticEffect.Yscale' }
  ];

  const clip = (v, a, b) => (v < a ? a : v > b ? b : v);

  class SeOmeostatico {
    // corpo: JoiCorpoFisiologico avviato. dBrain: quanti neuroni dello stato del Brain entrano
    // nella lettura (0 per usare solo l'interocezione). nAzioni: quante azioni ha CTCS-HRRL.
    constructor(corpo, { dBrain = 0, nAzioni = 10, mu = 0.05, guadagnoAllostasi = 0.6,
                         guadagnoPesi = 0.5, pendenzaRegolazioni = 1 / 600 } = {}) {
      this.corpo = corpo;
      this.mu = mu;
      this.guadagnoAllostasi = guadagnoAllostasi;
      this.guadagnoPesi = guadagnoPesi;

      // Le variabili interocettive che il corpo espone davvero.
      this.variabili = [];
      this.mancanti = [];
      for (const v of ELENCO_INTEROCETTIVE) {
        if (v.interna) { this.variabili.push(Object.assign({}, v)); continue; }
        if (!corpo.mappa[v.variabile]) { this.mancanti.push(v.nome); continue; }
        const c = Object.assign({}, v);
        c.vr = corpo.vr(v.variabile);
        if (c.riferimento === null) c.riferimento = corpo.leggiVR(c.vr);  // il valore a riposo del corpo
        this.variabili.push(c);
      }
      this.n = this.variabili.length;
      this.vrLettura = this.variabili.filter(v => !v.interna).map(v => v.vr);

      // Il set point mobile (allostasi) parte dal riferimento; i pesi dal peso dichiarato.
      this.setPoint = Float64Array.from(this.variabili.map(v => v.riferimento));
      this.setPointBase = Float64Array.from(this.setPoint);
      this.pesoBase = Float64Array.from(this.variabili.map(v => v.peso));
      this.peso = Float64Array.from(this.pesoBase);

      // La lettura lineare: x = [stato del Brain, z, azione in one-hot, stanchezza, 1].
      this.dBrain = dBrain; this.nAzioni = nAzioni;
      this.nIngresso = dBrain + this.n + nAzioni + 1;
      this.V = Array.from({ length: this.n }, () => new Float64Array(this.nIngresso));
      this.previsione = new Float64Array(this.n);
      this.ultimoX = null;
      this.erroreMedio = new Float64Array(this.n);
      this.passi = 0;

      // Le regolazioni che il corpo espone davvero.
      const canali = {};
      this.regolazioni = [];
      for (const r of ELENCO_REGOLAZIONI) {
        if (!corpo.mappa[r.variabile]) { this.mancanti.push(r.nome); continue; }
        const riposo = corpo.leggi(r.variabile);
        const min = Math.min(riposo * 0.5, riposo * 2), max = Math.max(riposo * 0.5, riposo * 2);
        canali[r.nome] = { variabile: r.variabile, riposo, min, max,
                           pendenza: Math.abs(max - min) * pendenzaRegolazioni };
        this.regolazioni.push(r.nome);
      }
      this.comandi = new radice.JoiComandi(corpo, canali);
    }

    // Legge il corpo. «interne» da' i valori delle variabili non fisiologiche (per ora: sonno).
    osserva(interne = {}) {
      const grezzi = new Float64Array(this.n);
      const letti = this.vrLettura.length ? this.corpo.leggiBlocco(this.vrLettura) : [];
      let j = 0;
      for (let i = 0; i < this.n; i++) {
        const v = this.variabili[i];
        grezzi[i] = v.interna ? (interne[v.nome] || 0) : letti[j++];
      }
      return grezzi;
    }

    // Scarto normalizzato dal set point mobile: e' la parte omeostatica dello zeta di CTCS-HRRL.
    scarti(grezzi) {
      const z = new Float64Array(this.n);
      for (let i = 0; i < this.n; i++) z[i] = (grezzi[i] - this.setPoint[i]) / this.variabili[i].scala;
      return z;
    }

    _ingresso(statoBrain, z, azione, stanchezza) {
      const x = new Float64Array(this.nIngresso);
      let p = 0;
      if (this.dBrain && statoBrain) for (let i = 0; i < this.dBrain; i++) x[p++] = statoBrain[i];
      else p = this.dBrain;
      for (let i = 0; i < this.n; i++) x[p++] = z[i];
      if (azione >= 0 && azione < this.nAzioni) x[p + azione] = 1;
      p += this.nAzioni;
      x[p] = 1;                                  // termine costante
      return x;
    }

    // Prevede lo z del prossimo passo e lo tiene da parte per imparare dopo.
    prevedi(statoBrain, z, azione, stanchezza) {
      const x = this._ingresso(statoBrain, z, azione, stanchezza);
      for (let k = 0; k < this.n; k++) {
        let v = 0; const V = this.V[k];
        for (let i = 0; i < this.nIngresso; i++) v += V[i] * x[i];
        this.previsione[k] = v;
      }
      this.ultimoX = x;
      return this.previsione;
    }

    // Impara dal corpo vero: regola delta normalizzata, la stessa di previsione65.
    impara(zReale) {
      if (!this.ultimoX) return null;
      const x = this.ultimoX;
      let nx = 1; for (let i = 0; i < this.nIngresso; i++) nx += x[i] * x[i];
      const errori = new Float64Array(this.n);
      for (let k = 0; k < this.n; k++) {
        const e = zReale[k] - this.previsione[k];
        errori[k] = e;
        const V = this.V[k];
        for (let i = 0; i < this.nIngresso; i++) V[i] += this.mu * e * x[i] / nx;
      }
      this.passi++;
      const a = 1 / Math.min(this.passi, 200);
      for (let k = 0; k < this.n; k++)
        this.erroreMedio[k] += a * (Math.abs(errori[k]) - this.erroreMedio[k]);
      this.ultimoX = null;
      return errori;
    }

    // Allostasi: regolare per il bisogno previsto, non per quello presente.
    //
    // Conta il CAMBIAMENTO previsto, non il livello previsto. Se si usa il livello, un corpo fermo
    // ma fuori set point si tira dietro il proprio set point e la spinta cresce senza fine (visto:
    // in venti minuti la spinta era passata da 3,8 a 8,6 con il corpo quasi immobile). Con il
    // cambiamento, a corpo fermo lo spostamento e' zero e il set point torna al suo valore di base:
    // l'anticipo c'e' solo quando qualcosa si sta davvero muovendo.
    //
    // Il segno: se il se' prevede che la glicemia stia per scendere, il set point SALE, la spinta
    // cresce ora e l'agente mangia prima di avere fame. I pesi crescono dove il corpo si muove di
    // piu', cosi' l'agente guarda per prima la cosa che sta per uscire di posto.
    allostasi(deriva, z) {
      for (let i = 0; i < this.n; i++) {
        const v = this.variabili[i];
        const cambio = z ? deriva[i] - z[i] : deriva[i];
        if (v.banda > 0) {
          const spostamento = clip(-this.guadagnoAllostasi * cambio * v.scala, -v.banda, v.banda);
          this.setPoint[i] = this.setPointBase[i] + spostamento;
        }
        this.peso[i] = this.pesoBase[i] * clip(1 + this.guadagnoPesi * Math.abs(cambio), 0.2, 5);
      }
      return { setPoint: this.setPoint, peso: this.peso };
    }

    // Riprende i riferimenti dal corpo com'e' adesso. Va chiamata dopo il riscaldamento: a t = 0
    // Physiomodel non e' ancora a regime (la saturazione arteriosa, per dire, parte da 0,872 e in
    // dieci minuti arriva a 0,970), e un riferimento preso li' lascia uno scarto che non si chiude.
    azzeraRiferimenti() {
      const grezzi = this.osserva();
      for (let i = 0; i < this.n; i++) {
        const v = this.variabili[i];
        if (v.interna || v.riferimentoFisso) continue;
        this.setPointBase[i] = grezzi[i];
        this.setPoint[i] = grezzi[i];
      }
      return Array.from(this.setPointBase);
    }

    // Travasa set point e pesi nell'agente CTCS-HRRL.
    aggiornaAgente(agente) {
      agente.setPoint.set(this.setPoint);
      agente.peso.set(this.peso);
    }

    // Predisposizione: muove i guadagni veri di Physiomodel. «voluti» e' {nome: frazione -1..+1},
    // dove 0 e' il valore di riposo, +1 il doppio, -1 la meta'.
    predisponi(voluti) {
      for (const nome in voluti) {
        const c = this.comandi.canali[nome];
        if (!c) continue;
        const f = clip(voluti[nome], -1, 1);
        this.comandi.punta(nome, c.riposo * (f >= 0 ? 1 + f : 1 / (1 - f * 0.5)));
      }
    }

    // Un passo delle rampe delle regolazioni (il corpo lo fa avanzare azioni.js).
    passo(dt) { return this.comandi.applica(dt); }

    rapporto() {
      const r = {};
      this.variabili.forEach((v, i) => {
        r[v.nome] = { setPoint: this.setPoint[i], peso: this.peso[i], errore: this.erroreMedio[i] };
      });
      return { variabili: r, mancanti: this.mancanti.slice(), passi: this.passi };
    }
  }

  radice.JoiSe = { SeOmeostatico, ELENCO_INTEROCETTIVE, ELENCO_REGOLAZIONI };

})(typeof self !== 'undefined' ? self : globalThis);

if (typeof module !== 'undefined' && module.exports) module.exports = globalThis.JoiSe;
