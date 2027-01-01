// ---- Joi 6.5.3: i comportamenti con cui Joi agisce sul proprio corpo — GPL-3.0 ----
//
// CTCS-HRRL sceglie un comportamento; qui si dice che cosa quel comportamento fa al corpo di
// Physiomodel. Ogni comportamento fissa il bersaglio di uno o piu' «canali»; i canali ci arrivano a
// rampa (corpo.js, classe Comandi), perche' un gradino secco su un parametro fa fallire il solutore:
// provato, CVODE esce con -4 a quattro secondi da un raddoppio dell'assorbimento di glucosio, mentre
// la stessa variazione spalmata su trenta secondi passa senza un intoppo.
//
// Dove sta la leva di ciascun canale:
//  * i 65 ingressi dell'ambiente (bere, muoversi, temperatura percepita, sale) sono parametri
//    `setup.az_*` di JoiSetup.mo, il nostro rimpiazzo di Physiomodel.Setup.ConstantSetup;
//  * mangiare passa per gli obiettivi giornalieri di macronutrienti di GILumen, che in Physiomodel
//    sono gia' parametri «tunable»;
//  * la postura non passa per busConnector.Status_Posture (e' un intero, e OpenModelica lo esporta
//    come parametro «fixed», non scrivibile): si comanda invece la coppia di frazioni idrostatiche
//    dello stato stazionario dei tre tronchi, che sono «tunable». Cosi' la postura diventa pure
//    continua, e si puo' passare da sdraiata a in piedi senza un evento del solutore.
'use strict';

(function (radice) {

  // --- i canali: nome -> variabile dell'FMU, valore di riposo, limiti, pendenza massima ----------
  // La pendenza e' in unita' al secondo di tempo fisiologico. I limiti sono fisiologici: il se'
  // puo' muovere i bersagli quanto vuole, ma oltre questi non si va.
  const CANALI = {
    // ambiente e coperte -------------------------------------------------------------------------
    // Due leve per la stessa cosa: il bus (che la ventilazione usa per l'aria inspirata) e la
    // costante del sistema del calore (che la pelle usa per lo scambio termico). Vanno insieme.
    temperaturaAria:   { variabile: 'setup.az_AmbientTemperature',      riposo: 295.37222222222215, min: 283.15, max: 313.15, pendenza: 0.02 },
    temperaturaPelle:  { variabile: 'heat.ambientTemperature.T',        riposo: 298.15,             min: 283.15, max: 313.15, pendenza: 0.02 },
    umidita:           { variabile: 'setup.az_EnvironmentRelativeHumidity', riposo: 0.7,            min: 0.1,    max: 1.0,    pendenza: 0.002 },
    vento:             { variabile: 'setup.az_Wind_MPH',                riposo: 0,                  min: 0,      max: 10,     pendenza: 0.05 },

    // bere ---------------------------------------------------------------------------------------
    // ATTENZIONE: busConnector.DietIntakeH2O_Rate e busConnector.DietIntakeElectrolytes_Na/K/Cl/PO4/SO4
    // in Physiomodel 1.0.0 NON hanno lettori: il setup li scrive e nessun sottosistema li usa
    // (verificato contando le connect su tutto package.mo; l'elenco dei quindici segnali morti sta
    // in LEGGIMI.md). Scriverli non muove nulla, ed e' quello che si vedeva: «bere» dava un corpo
    // identico a «riposare» in tutte le cifre. Il bere vero di Physiomodel e'
    //    water.GILumen.Diet.solutionFlow = Normal.k * DietThirst(osmocettori),
    // cioe' 2 l al giorno moltiplicati per la sete; e il sale e'
    //    electrolytes.sodium.gILumen.Diet.soluteFlow = Constant7.k * LeptinEffect2(leptina).
    // Le leve sono quelle due costanti, ed e' li' che tiriamo. DietGoalH2O_DegK invece un lettore ce
    // l'ha (la temperatura dell'acqua bevuta, nel sistema del calore) e resta dov'e'.
    acqua:             { variabile: 'water.GILumen.Normal.k',           riposo: null, min: 0, max: null, scalaMax: 20, tempoRampa: 60 },
    sale:              { variabile: 'electrolytes.sodium.gILumen.Constant7.k', riposo: null, min: 0, max: null, scalaMax: 6, tempoRampa: 60 },
    temperaturaBevanda:{ variabile: 'setup.az_DietGoalH2O_DegK',        riposo: 310.15,             min: 275.15, max: 330.15, pendenza: 0.5 },

    // mangiare: obiettivi giornalieri in calorie ---------------------------------------------------
    carboidrati:       { variabile: 'nutrientsAndMetabolism.GILumen.DietGoalNutrition_Carbo.k',   riposo: null, min: 0, max: null, pendenza: null, scalaMax: 4, tempoRampa: 30 },
    grassi:            { variabile: 'nutrientsAndMetabolism.GILumen.DietGoalNutrition_Fat.k',     riposo: null, min: 0, max: null, pendenza: null, scalaMax: 4, tempoRampa: 30 },
    proteine:          { variabile: 'nutrientsAndMetabolism.GILumen.DietGoalNutrition_Protein.k', riposo: null, min: 0, max: null, pendenza: null, scalaMax: 4, tempoRampa: 30 },

    // muoversi --------------------------------------------------------------------------------------
    // MotionWatts e TotalWatts sono la stessa grandezza: la potenza metabolica in piu' rispetto al
    // riposo. Tutte le curve di Physiomodel che la leggono (ventilazione, flusso ai muscoli, simpatico)
    // hanno l'ascissa fra 0 e 1000 W di potenza totale. Fino alla 6.9.4 qui c'era un limite di 40 W
    // «oltre i quali il modello scappa» (glicemia a 139 mmol/l): non era un limite, era un difetto di
    // Physiomodel 1.0.0 (i watt del glicogeno usati come moli al secondo), corretto nella 6.9.5 con altri
    // tre (rattoppi/physiomodel100_sforzo.diff). Il limite di adesso, 300 W, e' quello fin dove il corpo
    // e' stato controllato: a 400 W iperventila e in mezz'ora il solutore si ferma.
    // Il solo ritmo delle contrazioni, senza watt, non muove nulla.
    contrazioni:       { variabile: 'setup.az_Exercise_Metabolism_ContractionRate', riposo: 0,     min: 0,      max: 3,      pendenza: 0.03 },
    wattMoto:          { variabile: 'setup.az_Exercise_Metabolism_MotionWatts',     riposo: 0,     min: 0,      max: 300,    pendenza: 4 },
    wattTotali:        { variabile: 'setup.az_ExerciseMetabolism_TotalWatts',       riposo: 0,     min: 0,      max: 300,    pendenza: 4 },
    // 1 = nessuna pompa muscolare nelle gambe (riposo); camminando le valvole scaricano le vene.
    pompaGambe:        { variabile: 'setup.az_LegMusclePump_Effect',     riposo: 1,                 min: 0.1,    max: 1,      pendenza: 0.01 },
    // Questa invece va SOPRA 1: moltiplica la colonna che spinge il sangue delle vene verso l'alto. Fino alla
    // 6.9.4 camminando scendeva a 0,5 (al contrario): a 150 W il lattato saliva a 3,9 mmol/l invece di 1,2, e
    // a 300 W il corpo collassava in cinque minuti. Misurato nella 6.9.5 (corpo695/LEGGIMI.md).
    pompaEsercizio:    { variabile: 'az_PompaMuscolare',                 riposo: 1,                 min: 1,      max: 2,      pendenza: 0.01 },

    // postura: 0 sdraiata, 0,5 seduta, 1 in piedi --------------------------------------------------
    postAltoArt:  { variabile: 'water.waterProperties.hydrostatics.UpperTorsoHydrostatics.artyFractGz[Physiomodel.Water.Hydrostatics.Posture.SteadyState]',  riposo: 1.76947,     min: -1, max: 2, pendenza: 0.02 },
    postAltoVen:  { variabile: 'water.waterProperties.hydrostatics.UpperTorsoHydrostatics.veinFractGz[Physiomodel.Water.Hydrostatics.Posture.SteadyState]',  riposo: 1.76947,     min: -1, max: 2, pendenza: 0.02 },
    postMedioArt: { variabile: 'water.waterProperties.hydrostatics.MiddleTorsoHydrostatics.artyFractGz[Physiomodel.Water.Hydrostatics.Posture.SteadyState]', riposo: -0.00024891, min: -1, max: 2, pendenza: 0.02 },
    postMedioVen: { variabile: 'water.waterProperties.hydrostatics.MiddleTorsoHydrostatics.veinFractGz[Physiomodel.Water.Hydrostatics.Posture.SteadyState]', riposo: -0.00024891, min: -1, max: 2, pendenza: 0.02 },
    postBassoArt: { variabile: 'water.waterProperties.hydrostatics.LowerTorsoHydrostatics.artyFractGz[Physiomodel.Water.Hydrostatics.Posture.SteadyState]',  riposo: 0.0190301,   min: -1, max: 2, pendenza: 0.02 },
    postBassoVen: { variabile: 'water.waterProperties.hydrostatics.LowerTorsoHydrostatics.veinFractGz[Physiomodel.Water.Hydrostatics.Posture.SteadyState]',  riposo: 0.0190301,   min: -1, max: 2, pendenza: 0.02 },
    // calorie spese per tenere la postura, nel muscolo scheletrico
    caloriePostura: { variabile: 'nutrientsAndMetabolism.tissuesMetabolism.skeletalMuscle.Posture_Cals.k', riposo: null, min: 0, max: null, scalaMax: 2, tempoRampa: 20 }
  };

  // Le tre posture di Physiomodel (Water.Hydrostatics): frazioni idrostatiche alto/medio/basso.
  const POSTURE = [
    { p: 0.0, v: { postAltoArt: 0,       postAltoVen: 0,   postMedioArt: 0, postMedioVen: 0, postBassoArt: 0,   postBassoVen: 0.2 } }, // sdraiata
    { p: 0.5, v: { postAltoArt: 1,       postAltoVen: 1,   postMedioArt: 1, postMedioVen: 1, postBassoArt: 0.7, postBassoVen: 0.7 } }, // seduta
    { p: 1.0, v: { postAltoArt: 1,       postAltoVen: 1,   postMedioArt: 1, postMedioVen: 1, postBassoArt: 1,   postBassoVen: 1   } }  // in piedi
  ];

  function frazioniPostura(p) {
    p = Math.min(1, Math.max(0, p));
    let i = 0;
    while (i < POSTURE.length - 2 && p > POSTURE[i + 1].p) i++;
    const a = POSTURE[i], b = POSTURE[i + 1];
    const t = (p - a.p) / (b.p - a.p);
    const r = {};
    for (const k in a.v) r[k] = a.v[k] + t * (b.v[k] - a.v[k]);
    return r;
  }

  // --- i dieci comportamenti ----------------------------------------------------------------------
  // «postura» e' il valore 0..1; «cibo» e' un moltiplicatore sull'obiettivo giornaliero di riposo.
  const COMPORTAMENTI = [
    { nome: 'riposare',  postura: 0.5, canali: {} },
    { nome: 'dormire',   postura: 0.0, canali: { temperaturaAria: +1.5, temperaturaPelle: +1.5 }, relativo: true,
      fattori: { caloriePostura: 0.2 }, sonno: true },
    { nome: 'mangiare_carboidrati', postura: 0.5, fattori: { carboidrati: 3 } },
    { nome: 'mangiare_proteine',    postura: 0.5, fattori: { proteine: 3 } },
    { nome: 'mangiare_grassi',      postura: 0.5, fattori: { grassi: 3 } },
    { nome: 'bere',      postura: 0.5, fattori: { acqua: 12, sale: 2 } },
    { nome: 'camminare', postura: 1.0, canali: { contrazioni: 1.0, wattMoto: 150, wattTotali: 150, pompaGambe: 0.35, pompaEsercizio: 1.5 } },
    { nome: 'correre',   postura: 1.0, canali: { contrazioni: 2.0, wattMoto: 300, wattTotali: 300, pompaGambe: 0.25, pompaEsercizio: 1.7 } },
    { nome: 'coprirsi',  postura: 0.5, canali: { temperaturaAria: +3, temperaturaPelle: +3 }, relativo: true },
    { nome: 'scoprirsi', postura: 0.5, canali: { temperaturaAria: -3, temperaturaPelle: -3 }, relativo: true }
  ];

  // --- l'anello del respiro -------------------------------------------------------------------------
  //
  // In Physiomodel 1.0.0 l'anello e' aperto: la spinta calcolata dai chemiocettori e dal movimento
  // (afferentPath.TotalDrive) non arriva ai muscoli del respiro, che ricevono sempre 1. Chiuderlo dentro
  // il modello fa fallire l'inizializzazione (il sistema della CO2 parte lontano dall'equilibrio); si
  // chiude da qui, a corpo caldo, con il ritardo di TAU secondi della risposta centrale.
  const SPINTA_LETTA = 'gases.ventilation.respiratoryNeuralDrive2_1.afferentPath.TotalDrive';
  const SPINTA_SCRITTA = 'gases.ventilation.respiratoryNeuralDrive2_1.spintaRespiro';
  class Respiro {
    constructor(corpo, { tau = 5, da = 60 } = {}) {
      this.corpo = corpo; this.tau = tau; this.da = da; this.spinta = 1; this.scritta = 1;
      this.c_e = !!(corpo.mappa[SPINTA_LETTA] && corpo.mappa[SPINTA_SCRITTA]);   // i corpi fino alla 6.9.4 non ce l'hanno
      if (this.c_e) { this.l = corpo.vr(SPINTA_LETTA); this.s = corpo.vr(SPINTA_SCRITTA); }
    }
    passo(dt) {
      if (!this.c_e || this.corpo.tempo < this.da) return;
      this.spinta += (this.corpo.leggiVR(this.l) - this.spinta) * Math.min(1, dt / this.tau);
      if (Math.abs(this.spinta - this.scritta) > 0.002 * this.scritta) { this.corpo.scriviVR(this.s, this.spinta); this.scritta = this.spinta; }
    }
  }

  // --- lo sforzo misurato sul corpo fisico (6.9.5) -----------------------------------------------------
  //
  // Il motore dei muscoli (motore_c/joi_energia.cpp) manda i joule metabolici spesi in piu' del riposo. Il
  // corpo fisiologico non li paga nello stesso istante: prima li anticipa la fosfocreatina, poi l'ossigeno
  // sale con una costante di tempo di circa 25 s (la cinetica del VO2). La riserva fa questo, e fa anche
  // tornare i conti quando il corpo simulato gira piu' lento del tempo vero: conta l'energia, non i watt.
  class Sforzo {
    constructor({ tau = 25, massimo = 300, coda = 20 } = {}) {
      this.tau = tau; this.massimo = massimo; this.coda = coda;
      this.riserva = 0; this.hz = 0; this.gambe = 0; this.postura = 1; this.silenzio = Infinity;
      this.entrati = 0; this.pagati = 0;                 // i conti, per le prove: joule
    }
    aggiungi({ J = 0, hz = 0, gambe = 0, postura = 1 }) {
      J = Math.max(0, +J || 0); this.riserva += J; this.entrati += J;
      this.hz = +hz || 0; this.gambe = +gambe || 0; this.postura = postura; this.silenzio = 0;
    }
    get attivo() { return this.silenzio < this.coda || this.riserva > 50; }
    get watt() { return Math.min(this.massimo, this.riserva / this.tau); }
    paga(w, dt) { const j = Math.min(this.riserva, w * dt); this.riserva -= j; this.pagati += j; this.silenzio += dt; }
  }

  // --- il corpo che agisce -------------------------------------------------------------------------
  const MOTO_S = 4 * 3600, MOTO_J = 30000;
  class CorpoCheAgisce {
    // corpo: un JoiCorpoFisiologico gia' avviato.
    constructor(corpo, { comportamenti = COMPORTAMENTI } = {}) {
      this.corpo = corpo;
      this.comportamenti = comportamenti;
      // Riempie i valori di riposo lasciati a null leggendoli dal corpo appena nato: sono i valori
      // che Physiomodel si da' da solo, e che non vogliamo ricopiare a mano.
      const canali = {};
      for (const n in CANALI) {
        const c = Object.assign({}, CANALI[n]);
        if (!corpo.mappa[c.variabile]) throw new Error('il corpo non espone ' + c.variabile);
        if (c.riposo === null) c.riposo = corpo.leggi(c.variabile);
        c.riposoBase = c.riposo;        // il riposo «di fabbrica»: l'ambiente puo' muovere c.riposo
        if (c.max === null) c.max = c.riposoBase * (c.scalaMax || 4);
        if (c.pendenza === null || c.pendenza === undefined)
          c.pendenza = (c.max - c.min) / (c.tempoRampa || 30);
        canali[n] = c;
      }
      this.comandi = new radice.JoiComandi(corpo, canali);
      this.canali = canali;
      this.azione = 0;
      this.dormendo = false;
      this.stanchezzaSonno = 0;   // 0..1, vedi piu' sotto
      this.movimento = 0.3;       // 0..1, 6.9.7: il bisogno di muoversi, vedi piu' sotto
      this.respiro = new Respiro(corpo);
      this.sforzo = new Sforzo();
      this.mosso = false;         // il corpo fisico si sta muovendo (o ha appena finito)
      this.esegue = false;        // il comportamento scelto lo sta facendo il corpo fisico: i watt sono quelli misurati
    }

    get nomi() { return this.comportamenti.map(c => c.nome); }

    // Fissa i bersagli del comportamento scelto. Gli altri canali tornano a riposo.
    fai(indice) {
      const c = this.comportamenti[indice];
      if (!c) throw new Error('comportamento sconosciuto: ' + indice);
      this.azione = indice;
      this.dormendo = !!c.sonno;
      this.comandi.riposo();
      const fr = frazioniPostura(c.postura);
      for (const k in fr) this.comandi.punta(k, fr[k]);
      // I fattori (un pasto, una bevuta) sono multipli del riposo DI FABBRICA, non di quello di
      // adesso: se l'ambiente mette il corpo a digiuno, un pasto deve restare un pasto.
      if (c.fattori) for (const k in c.fattori) this.comandi.punta(k, this.canali[k].riposoBase * c.fattori[k]);
      if (c.canali) for (const k in c.canali)
        this.comandi.punta(k, c.relativo ? this.canali[k].riposo + c.canali[k] : c.canali[k]);
    }

    // 6.9.7: quanto varrebbe il bisogno di muoversi fra dt secondi, per ogni comportamento
    dopoMoto(dt) {
      return this.comportamenti.map(c => { const w = c.canali && c.canali.wattMoto || 0; return Math.min(1, this.movimento + (c.sonno ? 0 : dt / MOTO_S)) * Math.exp(-w * dt / MOTO_J); });
    }

    // Joule e ritmo misurati sul corpo fisico. Chi si muove non dorme.
    muovi(m) {
      if (this.dormendo) { if (m.vita) return; this.fai(0); }      // 6.9.7: i piccoli movimenti spontanei non svegliano (nel sonno il PMC sta fermo)
      this.sforzo.aggiungi(m);
      this.mosso = true;
    }

    // Finche' il corpo fisico si muove, watt, ritmo, pompa e postura sono i suoi e non quelli presunti dal comportamento.
    _segui() {
      const s = this.sforzo;
      if (!s.attivo && !this.esegue) { this.mosso = false; this.fai(this.azione); return; }
      if (s.attivo) this.dormendo = false;
      // La pompa si ferma con le gambe; i vasi del muscolo invece restano aperti finche' c'e' debito da pagare
      // (iperemia dopo lo sforzo), quindi il ritmo resta quello dell'ultima misura.
      const w = s.watt, fermo = s.silenzio > 3, hz = fermo && w < 5 ? 0 : s.hz;
      const pompa = fermo ? 0 : Math.min(1, hz) * Math.min(1, s.gambe / 60);   // le vene delle gambe si svuotano se le gambe lavorano, a ogni contrazione
      this.comandi.punta('wattMoto', w); this.comandi.punta('wattTotali', w);
      this.comandi.punta('contrazioni', hz);
      this.comandi.punta('pompaGambe', 1 - 0.65 * pompa); this.comandi.punta('pompaEsercizio', 1 + 0.5 * pompa);
      const fr = frazioniPostura(s.postura);
      for (const k in fr) this.comandi.punta(k, fr[k]);
    }

    // Un passo di dt secondi: muove le rampe, poi fa avanzare il corpo.
    passo(dt) {
      if (this.mosso) this._segui();
      this.comandi.applica(dt);
      if (this.mosso) this.sforzo.paga(this.comandi.ora.wattMoto, dt);
      this.respiro.passo(dt);
      const ok = this.corpo.passo(dt);
      // La stanchezza da sonno non sta in Physiomodel, che non ha sonno: la aggiungiamo noi, con i
      // tempi di CTCS-HRRL (sveglia 16 ore per arrivare a 1, sonno 8 ore per tornare a 0). E' l'unica
      // variabile interna di Joi che non venga dal corpo, ed e' dichiarata tale anche nel se'.
      const su = dt / (16 * 3600), giu = dt / (8 * 3600);
      this.stanchezzaSonno = Math.min(1, Math.max(0, this.stanchezzaSonno + (this.dormendo ? -giu : su)));
      // 6.9.7: il bisogno di muoversi. Come il sonno, non sta in Physiomodel: e' nostro. Sale da 0 a 1 in quattro ore da
      // ferma e cala col lavoro vero dei muscoli: MOTO_J joule in piu' del riposo lo riducono a un terzo (dieci minuti di
      // cammino, circa 90 kJ, lo tolgono quasi tutto). I due numeri sono scelti, non misurati (movimento697/LEGGIMI.md).
      if (!this.dormendo) this.movimento = Math.min(1, this.movimento + dt / MOTO_S);
      this.movimento *= Math.exp(-Math.max(0, this.comandi.ora.wattMoto) * dt / MOTO_J);
      return ok;
    }
  }

  // --- l'ambiente: un mondo che non sta fermo ------------------------------------------------------
  //
  // Senza di questo l'omeostasi e' un problema degenere. Il corpo di Physiomodel a 22 gradi, con la
  // sua dieta di riposo, E' GIA' al suo equilibrio: qualunque cosa Joi faccia non puo' che
  // allontanarlo, e la politica migliore e' non fare niente. Misurato: in sei ore «sempre riposo»
  // da' pulsione media 1,14, il caso 1,34, CTCS-HRRL addestrato 2,18 (LEGGIMI.md, «CTCS-HRRL contro
  // il caso»). Non e' un difetto dell'agente: e' che non c'e' niente da regolare.
  //
  // «Giornata» mette il corpo in un mondo che si muove: la temperatura dell'aria fa il giro del
  // giorno e la dieta di fondo scende, cosi' mangiare, bere, coprirsi e scoprirsi servono davvero.
  // Non cambia il corpo: muove solo i valori di riposo dei canali dell'ambiente, e i comportamenti
  // restano scarti rispetto a quelli (coprirsi e' +3 K su qualunque aria ci sia).
  class Ambiente {
    // ampiezza: mezza escursione del giorno in kelvin; digiuno: quanto resta della dieta di fondo.
    constructor(agire, { periodo = 86400, ampiezza = 6, fase = 0, digiuno = 0.2, umido = 0 } = {}) {
      this.agire = agire; this.periodo = periodo; this.ampiezza = ampiezza; this.fase = fase;
      this.digiuno = digiuno; this.umido = umido;
      this.cibi = ['carboidrati', 'grassi', 'proteine'];
    }

    // t e' il tempo fisiologico in secondi. Da richiamare a ogni decisione.
    passo(t) {
      const c = this.agire.canali;
      const d = this.ampiezza * Math.sin(2 * Math.PI * (t - this.fase) / this.periodo);
      c.temperaturaAria.riposo = c.temperaturaAria.riposoBase + d;
      c.temperaturaPelle.riposo = c.temperaturaPelle.riposoBase + d;
      if (this.umido) c.umidita.riposo = Math.min(1, Math.max(0.1,
        c.umidita.riposoBase + this.umido * Math.sin(2 * Math.PI * (t - this.fase) / this.periodo)));
      for (const k of this.cibi) c[k].riposo = c[k].riposoBase * this.digiuno;
      this.agire.fai(this.agire.azione);     // i bersagli seguono l'ambiente
      return d;
    }
  }

  radice.JoiAzioni = { CANALI, COMPORTAMENTI, POSTURE, frazioniPostura, CorpoCheAgisce, Ambiente, Respiro, Sforzo, MOTO_S, MOTO_J };

})(typeof self !== 'undefined' ? self : globalThis);

if (typeof module !== 'undefined' && module.exports) module.exports = globalThis.JoiAzioni;
