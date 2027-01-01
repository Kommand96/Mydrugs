model JoiCorpo
  "Il corpo di Joi: Physiomodel completo, chiuso, con tutti gli ingressi comandabili"
  import Physiomodel;
  extends Physiolibrary.Icons.PhysicalExercise;

  // I tredici sottosistemi di Physiomodel.Physiomodel_Main, identici all'originale.
  Physiomodel.CardioVascular.CardioVascularSystem cardioVascularSystem;
  Physiomodel.Metabolism.NutrientsAndMetabolism nutrientsAndMetabolism;
  Physiomodel.Electrolytes.Electrolytes electrolytes;
  Physiomodel.Hormones.Hormones hormones;
  Physiomodel.Nerves.Nerves nerves;
  // L'equazione del glomerulo e' una quadratica con due radici (Physiomodel.Water.Kidney.Glomerulus):
  //    q2 = q1 + filtrate.q;  c2 = q1*c1/q2;  COP2 = c2*R*T;
  //    filtrate_pressure = max(0, P_glom - COP2);  filtrate.q = -K*(filtrate_pressure - P_pelvi).
  // La radice buona ha q2 > 0 (deflusso plasmatico positivo): GFR = 135 ml/min, COP2 = +4418 Pa.
  // L'altra ha q2 < 0, quindi COP2 = -27.271 Pa e GFR dieci volte troppo alta, con pO2 tubulare
  // negativa: e' il corpo sbagliato che compariva con --fmiFilter=internal. Quale delle due trova
  // il solutore all'inizializzazione dipende dai valori di partenza, e quindi, senza queste righe,
  // da dettagli della forma simbolica del modello. I numeri sono quelli della simulazione di
  // riferimento di OpenModelica a t = 0.
  Physiomodel.Water.Water water(Kidney(glomerulus2_1(
    c1(start=1.4),
    c2(start=1.7132979503140968),
    q1(start=1.231347087751358e-05),
    q2(start=1.0061798781326181e-05),
    COP1(start=3610.222813428317),
    COP2(start=4418.133818874235),
    filtrate_pressure(start=3463.826533147426))));
  Physiomodel.Proteins.Proteins proteins;
  Physiomodel.Status.TissuesFitness status;
  Physiomodel.Gases.Gases gases(oxygen(tissuesO2(skeletalMuscleO2(O2Tissue(
    a(start=0.518),
    pCO2(displayUnit="mmHg"),
    sO2CO(start=0.367),
    pO2(start=5332.8954966, displayUnit="mmHg"))))));
  Physiomodel.Heat.Heat2 heat;
  Physiolibrary.Types.BusConnector busConnector;

  // Al posto di Physiomodel.Setup.ConstantSetup: stessi valori, ma comandabili.
  JoiSetup setup;

  // I due segnali del bus che nessun sottosistema scrive.
  Physiolibrary.Types.Constants.FractionConst pompaMuscolare(k=az_PompaMuscolare)
    "Pompa muscolare delle gambe: 1 a riposo";
  Physiolibrary.Types.Constants.MolarFlowRateConst dialisiUrea(k=az_DialisiUrea)
    "Nessun dializzatore";
  parameter Physiolibrary.Types.Fraction az_PompaMuscolare = 1.0
    "Exercise_MusclePump_Effect [1]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_DialisiUrea = 0.0
    "DialyzerActivity_UreaFlux [mol/s]" annotation (Evaluate=false);

equation
  connect(status.busConnector, busConnector);
  connect(busConnector, gases.busConnector);
  connect(nutrientsAndMetabolism.busConnector, busConnector);
  connect(cardioVascularSystem.busConnector, busConnector);
  connect(heat.busConnector, busConnector);
  connect(nerves.busConnector, busConnector);
  connect(water.busConnector, busConnector);
  connect(hormones.busConnector, busConnector);
  connect(electrolytes.busConnector, gases.busConnector);
  connect(proteins.busConnector, gases.busConnector);
  connect(setup.busConnector, gases.busConnector);
  connect(pompaMuscolare.y, busConnector.Exercise_MusclePump_Effect);
  connect(dialisiUrea.y, busConnector.DialyzerActivity_UreaFlux);

  annotation (experiment(StopTime=3600, Tolerance=1e-005));
end JoiCorpo;
