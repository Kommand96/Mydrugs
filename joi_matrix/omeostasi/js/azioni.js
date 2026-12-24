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
    // Limiti tarati sul corpo vero, con una scansione a dose crescente (prove/scansione_esercizio):
    // MotionWatts (le calorie di movimento che vanno al muscolo scheletrico) oltre i 40 W fa perdere
    // il controllo al metabolismo di Physiomodel — a 60 W, in mezz'ora, la glicemia arriva a 139
    // mmol/l e l'osmolarita' a 348: non e' fisiologia, e' il modello che scappa. Sotto i 40 W la
    // risposta e' quella giusta (frequenza e pressione su, pH e saturazione giu', in proporzione).
    // TotalWatts regge bene fino a 400 W. Il solo ritmo delle contrazioni, senza watt, non muove
    // nulla: e' un ingresso che Physiomodel usa solo insieme agli altri.
    contrazioni:       { variabile: 'setup.az_Exercise_Metabolism_ContractionRate', riposo: 0,     min: 0,      max: 3,      pendenza: 0.03 },
    wattMoto:          { variabile: 'setup.az_Exercise_Metabolism_MotionWatts',     riposo: 0,     min: 0,      max: 40,     pendenza: 0.4 },
    wattTotali:        { variabile: 'setup.az_ExerciseMetabolism_TotalWatts',       riposo: 0,     min: 0,      max: 400,    pendenza: 4 },
    // 1 = nessuna pompa muscolare nelle gambe (riposo); camminando le valvole scaricano le vene.
    pompaGambe:        { variabile: 'setup.az_LegMusclePump_Effect',     riposo: 1,                 min: 0.1,    max: 1,      pendenza: 0.01 },
    pompaEsercizio:    { variabile: 'az_PompaMuscolare',                 riposo: 1,                 min: 0.1,    max: 1,      pendenza: 0.01 },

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
    { nome: 'camminare', postura: 1.0, canali: { contrazioni: 1.0, wattMoto: 20, wattTotali: 150, pompaGambe: 0.35, pompaEsercizio: 0.5 } },
    { nome: 'correre',   postura: 1.0, canali: { contrazioni: 2.0, wattMoto: 35, wattTotali: 300, pompaGambe: 0.25, pompaEsercizio: 0.3 } },
    { nome: 'coprirsi',  postura: 0.5, canali: { temperaturaAria: +3, temperaturaPelle: +3 }, relativo: true },
    { nome: 'scoprirsi', postura: 0.5, canali: { temperaturaAria: -3, temperaturaPelle: -3 }, relativo: true }
  ];

  // --- il corpo che agisce -------------------------------------------------------------------------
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

    // Un passo di dt secondi: muove le rampe, poi fa avanzare il corpo.
    passo(dt) {
      this.comandi.applica(dt);
      const ok = this.corpo.passo(dt);
      // La stanchezza da sonno non sta in Physiomodel, che non ha sonno: la aggiungiamo noi, con i
      // tempi di CTCS-HRRL (sveglia 16 ore per arrivare a 1, sonno 8 ore per tornare a 0). E' l'unica
      // variabile interna di Joi che non venga dal corpo, ed e' dichiarata tale anche nel se'.
      const su = dt / (16 * 3600), giu = dt / (8 * 3600);
      this.stanchezzaSonno = Math.min(1, Math.max(0, this.stanchezzaSonno + (this.dormendo ? -giu : su)));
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

  radice.JoiAzioni = { CANALI, COMPORTAMENTI, POSTURE, frazioniPostura, CorpoCheAgisce, Ambiente };

})(typeof self !== 'undefined' ? self : globalThis);

if (typeof module !== 'undefined' && module.exports) module.exports = globalThis.JoiAzioni;
