// Joi 6.5.3 — il corpo fisiologico (GPL-3.0).
// Physiomodel 1.0.0 (Physiomodel License 1.0, cioè GPL-3.0 per tutti) con Physiolibrary 2.3.2 (BSD 3-Clause).
// Aggiunge i due segnali del bus che nessun sottosistema di Physiomodel_Main scrive, trovati analizzando il modello
// appiattito: senza di essi OpenModelica si ferma con «2 equazioni in meno».
//   Exercise_MusclePump_Effect: effetto della pompa muscolare sulla colonna idrostatica (1 = a riposo, come il valore
//     predefinito PumpEffect della Physiolibrary; scende sotto 1 quando i muscoli delle gambe pompano);
//   DialyzerActivity_UreaFlux: flusso di urea tolto da un dializzatore (0 = nessuna dialisi).
model JoiCorpo "Il corpo di Joi: Physiomodel completo, chiuso e pronto per gli ingressi delle azioni"
  extends Physiomodel.Physiomodel_Main;

  Physiolibrary.Types.Constants.FractionConst pompaMuscolare(k=1)
    "Pompa muscolare delle gambe: 1 a riposo";
  Physiolibrary.Types.Constants.MolarFlowRateConst dialisiUrea(k=0)
    "Nessun dializzatore";
equation
  connect(pompaMuscolare.y, busConnector.Exercise_MusclePump_Effect);
  connect(dialisiUrea.y, busConnector.DialyzerActivity_UreaFlux);
  annotation (experiment(StopTime=3600, Tolerance=1e-005));
end JoiCorpo;
