model JoiSetup
  "Ambiente e ingressi del corpo di Joi: come Physiomodel.Setup.ConstantSetup,
   ma ogni segnale e' comandabile dall'esterno (parametri tunable della FMU)"
  extends Physiolibrary.Icons.Setup;

  // Valori di partenza identici a quelli che ConstantSetup legge da io/input.txt.
  parameter Physiolibrary.Types.Pressure az_AirSupplyInspiredAirPressure = 101325.0
    "AirSupplyInspiredAirPressure [Pa]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Fraction az_Anesthesia_VascularConductance = 1.0
    "Anesthesia_VascularConductance [1]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Fraction az_AnesthesiaTidalVolume = 1.0
    "AnesthesiaTidalVolume [1]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Pressure az_BarometerPressure = 101325.0
    "BarometerPressure [Pa]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Position az_CarotidSinusHeight = 0.0
    "CarotidSinusHeight [m]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_DialyzerActivity_Cl_Flux = 0.0
    "DialyzerActivity_Cl_Flux [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_DialyzerActivity_K_Flux = 0.0
    "DialyzerActivity_K_Flux [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_DialyzerActivity_Na_Flux = 0.0
    "DialyzerActivity_Na_Flux [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Temperature az_DietGoalH2O_DegK = 310.15
    "DietGoalH2O_DegK [K]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_DietIntakeElectrolytes_Cl = 2.3185000000000003e-06
    "DietIntakeElectrolytes_Cl [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_DietIntakeElectrolytes_K = 8.114733333333333e-07
    "DietIntakeElectrolytes_K [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_DietIntakeElectrolytes_Na = 2.08665e-06
    "DietIntakeElectrolytes_Na [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_DietIntakeElectrolytes_PO4 = 3.842933333333334e-07
    "DietIntakeElectrolytes_PO4 [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_DietIntakeElectrolytes_SO4 = 5.796233333333334e-07
    "DietIntakeElectrolytes_SO4 [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Frequency az_Exercise_Metabolism_ContractionRate = 0.0
    "Exercise_Metabolism_ContractionRate [Hz]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Power az_Exercise_Metabolism_MotionWatts = 0.0
    "Exercise_Metabolism_MotionWatts [W]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Power az_ExerciseMetabolism_TotalWatts = 0.0
    "ExerciseMetabolism_TotalWatts [W]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Concentration az_FurosemidePool_Furosemide_conc = 0.0
    "FurosemidePool_Furosemide_conc [mol/m3]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_FurosemidePool_Loss = 0.0
    "FurosemidePool_Loss [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Fraction az_Gravity_Gz = 1.0
    "Gravity_Gz [1]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_GILumenDiarrhea_KLoss = 0.0
    "GILumenDiarrhea_KLoss [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_GILumenDiarrhea_NaLoss = 0.0
    "GILumenDiarrhea_NaLoss [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_GILumenVomitus_ClLoss = 0.0
    "GILumenVomitus_ClLoss [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_Hemorrhage_ClRate = 0.0
    "Hemorrhage_ClRate [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_Hemorrhage_KRate = 0.0
    "Hemorrhage_KRate [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_Hemorrhage_NaRate = 0.0
    "Hemorrhage_NaRate [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.VolumeFlowRate az_Hemorrhage_PlasmaRate = 0.0
    "Hemorrhage_PlasmaRate [m3/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_Hemorrhage_ProteinRate = 0.0
    "Hemorrhage_ProteinRate [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.VolumeFlowRate az_Hemorrhage_RBCRate = 0.0
    "Hemorrhage_RBCRate [m3/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_IVDrip_ClRate = 0.0
    "IVDrip_ClRate [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.VolumeFlowRate az_IVDrip_H2ORate = 0.0
    "IVDrip_H2ORate [m3/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_IVDrip_KRate = 0.0
    "IVDrip_KRate [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_IVDrip_NaRate = 0.0
    "IVDrip_NaRate [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Fraction az_Kidney_NephronCount_Filtering_xNormal = 1.0
    "Kidney_NephronCount_Filtering_xNormal [1]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Fraction az_Kidney_NephronCount_Total_xNormal = 1.0
    "Kidney_NephronCount_Total_xNormal [1]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Fraction az_LegMusclePump_Effect = 1.0
    "LegMusclePump_Effect [1]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Position az_LowerTorsoArtyHeight = 0.0
    "LowerTorsoArtyHeight [m]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Position az_LowerTorsoVeinHeight = 0.0
    "LowerTorsoVeinHeight [m]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Pressure az_pCO = 0.0
    "pCO [Pa]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Pressure az_Pericardium_Pressure = -445.99265328947365
    "Pericardium_Pressure [Pa]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Mass az_skeletalMuscle_SizeMass = 27.400000000000002
    "skeletalMuscle_SizeMass [kg]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Mass az_skinSizeMass = 2.244
    "skinSizeMass [kg]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Fraction az_Status_Posture = 4.0
    "Status_Posture [1]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MassConcentration az_ThiazidePool_Thiazide_conc = 0.0
    "ThiazidePool_Thiazide_conc [kg/m3]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Pressure az_Thorax_AvePressure = -533.2894736842105
    "Thorax_AvePressure [Pa]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Fraction az_Thorax_LungInflation = 1.0
    "Thorax_LungInflation [1]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_Transfusion_ClRate = 0.0
    "Transfusion_ClRate [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_Transfusion_KRate = 0.0
    "Transfusion_KRate [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_Transfusion_NaRate = 0.0
    "Transfusion_NaRate [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.VolumeFlowRate az_Transfusion_PlasmaRate = 0.0
    "Transfusion_PlasmaRate [m3/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_Transfusion_ProteinRate = 0.0
    "Transfusion_ProteinRate [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.VolumeFlowRate az_Transfusion_RBCRate = 0.0
    "Transfusion_RBCRate [m3/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Mass az_WeightCore = 41.7573
    "WeightCore [kg]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.MolarFlowRate az_IVDrip_ProteinRate = 0.0
    "IVDripProteinRate [mol/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Temperature az_AmbientTemperature = 295.37222222222215
    "AmbientTemperature [K]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Fraction az_EnvironmentRelativeHumidity = 0.7
    "EnvironmentRelativeHumidity [1]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.VolumeFlowRate az_DietIntakeH2O_Rate = 2.4823499999999997e-08
    "DietIntakeH2O_Rate [m3/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.VolumeFlowRate az_DialyzerActivity_UltrafiltrationRate = 0.0
    "DialyzerActivity_UltrafiltrationRate [m3/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.VolumeFlowRate az_Hemorrhage_PlasmaRate1 = 0.0
    "Hemorrhage_H2ORate [m3/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.VolumeFlowRate az_Transfusion_PlasmaRate1 = 0.0
    "Transfusion_H2ORate [m3/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.VolumeFlowRate az_GILumenVomitus_H2OTarget = 0.0
    "GILumenVomitus_H2OTarget [m3/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.VolumeFlowRate az_GILumenDiarrhea_H2OTarget = 0.0
    "GILumenDiarrhea_H2OTarget [m3/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Velocity az_Wind_MPH = 0.0
    "WindSpeed [m/s]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.AmountOfSubstance az_GILumenFiber = 0.043
    "GILumenFiber_Mass [mol]" annotation (Evaluate=false);
  parameter Physiolibrary.Types.Pressure az_EnvironmentRelativeHumidity_VaporPressure = 803.758746602066
    "EnviromentRelativeHumidity_VaporPressure [Pa]" annotation (Evaluate=false);

  Physiolibrary.Types.BusConnector busConnector
    annotation (Placement(transformation(extent={{-20,-20},{20,20}}),
      iconTransformation(extent={{60,40},{100,80}})));
protected
  Physiolibrary.Types.Constants.PressureConst AirSupplyInspiredAirPressure(k=az_AirSupplyInspiredAirPressure);
  Physiolibrary.Types.Constants.FractionConst Anesthesia_VascularConductance(k=az_Anesthesia_VascularConductance);
  Physiolibrary.Types.Constants.FractionConst AnesthesiaTidalVolume(k=az_AnesthesiaTidalVolume);
  Physiolibrary.Types.Constants.PressureConst BarometerPressure(k=az_BarometerPressure);
  Physiolibrary.Types.Constants.PositionConst CarotidSinusHeight(k=az_CarotidSinusHeight);
  Physiolibrary.Types.Constants.MolarFlowRateConst DialyzerActivity_Cl_Flux(k=az_DialyzerActivity_Cl_Flux);
  Physiolibrary.Types.Constants.MolarFlowRateConst DialyzerActivity_K_Flux(k=az_DialyzerActivity_K_Flux);
  Physiolibrary.Types.Constants.MolarFlowRateConst DialyzerActivity_Na_Flux(k=az_DialyzerActivity_Na_Flux);
  Physiolibrary.Types.Constants.TemperatureConst DietGoalH2O_DegK(k=az_DietGoalH2O_DegK);
  Physiolibrary.Types.Constants.MolarFlowRateConst DietIntakeElectrolytes_Cl(k=az_DietIntakeElectrolytes_Cl);
  Physiolibrary.Types.Constants.MolarFlowRateConst DietIntakeElectrolytes_K(k=az_DietIntakeElectrolytes_K);
  Physiolibrary.Types.Constants.MolarFlowRateConst DietIntakeElectrolytes_Na(k=az_DietIntakeElectrolytes_Na);
  Physiolibrary.Types.Constants.MolarFlowRateConst DietIntakeElectrolytes_PO4(k=az_DietIntakeElectrolytes_PO4);
  Physiolibrary.Types.Constants.MolarFlowRateConst DietIntakeElectrolytes_SO4(k=az_DietIntakeElectrolytes_SO4);
  Physiolibrary.Types.Constants.FrequencyConst Exercise_Metabolism_ContractionRate(k=az_Exercise_Metabolism_ContractionRate);
  Physiolibrary.Types.Constants.PowerConst Exercise_Metabolism_MotionWatts(k=az_Exercise_Metabolism_MotionWatts);
  Physiolibrary.Types.Constants.PowerConst ExerciseMetabolism_TotalWatts(k=az_ExerciseMetabolism_TotalWatts);
  Physiolibrary.Types.Constants.ConcentrationConst FurosemidePool_Furosemide_conc(k=az_FurosemidePool_Furosemide_conc);
  Physiolibrary.Types.Constants.MolarFlowRateConst FurosemidePool_Loss(k=az_FurosemidePool_Loss);
  Physiolibrary.Types.Constants.FractionConst Gravity_Gz(k=az_Gravity_Gz);
  Physiolibrary.Types.Constants.MolarFlowRateConst GILumenDiarrhea_KLoss(k=az_GILumenDiarrhea_KLoss);
  Physiolibrary.Types.Constants.MolarFlowRateConst GILumenDiarrhea_NaLoss(k=az_GILumenDiarrhea_NaLoss);
  Physiolibrary.Types.Constants.MolarFlowRateConst GILumenVomitus_ClLoss(k=az_GILumenVomitus_ClLoss);
  Physiolibrary.Types.Constants.MolarFlowRateConst Hemorrhage_ClRate(k=az_Hemorrhage_ClRate);
  Physiolibrary.Types.Constants.MolarFlowRateConst Hemorrhage_KRate(k=az_Hemorrhage_KRate);
  Physiolibrary.Types.Constants.MolarFlowRateConst Hemorrhage_NaRate(k=az_Hemorrhage_NaRate);
  Physiolibrary.Types.Constants.VolumeFlowRateConst Hemorrhage_PlasmaRate(k=az_Hemorrhage_PlasmaRate);
  Physiolibrary.Types.Constants.MolarFlowRateConst Hemorrhage_ProteinRate(k=az_Hemorrhage_ProteinRate);
  Physiolibrary.Types.Constants.VolumeFlowRateConst Hemorrhage_RBCRate(k=az_Hemorrhage_RBCRate);
  Physiolibrary.Types.Constants.MolarFlowRateConst IVDrip_ClRate(k=az_IVDrip_ClRate);
  Physiolibrary.Types.Constants.VolumeFlowRateConst IVDrip_H2ORate(k=az_IVDrip_H2ORate);
  Physiolibrary.Types.Constants.MolarFlowRateConst IVDrip_KRate(k=az_IVDrip_KRate);
  Physiolibrary.Types.Constants.MolarFlowRateConst IVDrip_NaRate(k=az_IVDrip_NaRate);
  Physiolibrary.Types.Constants.FractionConst Kidney_NephronCount_Filtering_xNormal(k=az_Kidney_NephronCount_Filtering_xNormal);
  Physiolibrary.Types.Constants.FractionConst Kidney_NephronCount_Total_xNormal(k=az_Kidney_NephronCount_Total_xNormal);
  Physiolibrary.Types.Constants.FractionConst LegMusclePump_Effect(k=az_LegMusclePump_Effect);
  Physiolibrary.Types.Constants.PositionConst LowerTorsoArtyHeight(k=az_LowerTorsoArtyHeight);
  Physiolibrary.Types.Constants.PositionConst LowerTorsoVeinHeight(k=az_LowerTorsoVeinHeight);
  Physiolibrary.Types.Constants.PressureConst pCO(k=az_pCO);
  Physiolibrary.Types.Constants.PressureConst Pericardium_Pressure(k=az_Pericardium_Pressure);
  Physiolibrary.Types.Constants.MassConst skeletalMuscle_SizeMass(k=az_skeletalMuscle_SizeMass);
  Physiolibrary.Types.Constants.MassConst skinSizeMass(k=az_skinSizeMass);
  Physiolibrary.Types.Constants.FractionConst Status_Posture(k=az_Status_Posture);
  Physiolibrary.Types.Constants.MassConcentrationConst ThiazidePool_Thiazide_conc(k=az_ThiazidePool_Thiazide_conc);
  Physiolibrary.Types.Constants.PressureConst Thorax_AvePressure(k=az_Thorax_AvePressure);
  Physiolibrary.Types.Constants.FractionConst Thorax_LungInflation(k=az_Thorax_LungInflation);
  Physiolibrary.Types.Constants.MolarFlowRateConst Transfusion_ClRate(k=az_Transfusion_ClRate);
  Physiolibrary.Types.Constants.MolarFlowRateConst Transfusion_KRate(k=az_Transfusion_KRate);
  Physiolibrary.Types.Constants.MolarFlowRateConst Transfusion_NaRate(k=az_Transfusion_NaRate);
  Physiolibrary.Types.Constants.VolumeFlowRateConst Transfusion_PlasmaRate(k=az_Transfusion_PlasmaRate);
  Physiolibrary.Types.Constants.MolarFlowRateConst Transfusion_ProteinRate(k=az_Transfusion_ProteinRate);
  Physiolibrary.Types.Constants.VolumeFlowRateConst Transfusion_RBCRate(k=az_Transfusion_RBCRate);
  Physiolibrary.Types.Constants.MassConst WeightCore(k=az_WeightCore);
  Physiolibrary.Types.Constants.MolarFlowRateConst IVDrip_ProteinRate(k=az_IVDrip_ProteinRate);
  Physiolibrary.Types.Constants.TemperatureConst AmbientTemperature(k=az_AmbientTemperature);
  Physiolibrary.Types.Constants.FractionConst EnvironmentRelativeHumidity(k=az_EnvironmentRelativeHumidity);
  Physiolibrary.Types.Constants.VolumeFlowRateConst DietIntakeH2O_Rate(k=az_DietIntakeH2O_Rate);
  Physiolibrary.Types.Constants.VolumeFlowRateConst DialyzerActivity_UltrafiltrationRate(k=az_DialyzerActivity_UltrafiltrationRate);
  Physiolibrary.Types.Constants.VolumeFlowRateConst Hemorrhage_PlasmaRate1(k=az_Hemorrhage_PlasmaRate1);
  Physiolibrary.Types.Constants.VolumeFlowRateConst Transfusion_PlasmaRate1(k=az_Transfusion_PlasmaRate1);
  Physiolibrary.Types.Constants.VolumeFlowRateConst GILumenVomitus_H2OTarget(k=az_GILumenVomitus_H2OTarget);
  Physiolibrary.Types.Constants.VolumeFlowRateConst GILumenDiarrhea_H2OTarget(k=az_GILumenDiarrhea_H2OTarget);
  Physiolibrary.Types.Constants.VelocityConst Wind_MPH(k=az_Wind_MPH);
  Physiolibrary.Types.Constants.AmountOfSubstanceConst GILumenFiber(k=az_GILumenFiber);
  Physiolibrary.Types.Constants.PressureConst EnvironmentRelativeHumidity_VaporPressure(k=az_EnvironmentRelativeHumidity_VaporPressure);
equation
  connect(AirSupplyInspiredAirPressure.y, busConnector.AirSupplyInspiredAirPressure);
  connect(Anesthesia_VascularConductance.y, busConnector.Anesthesia_VascularConductance);
  connect(AnesthesiaTidalVolume.y, busConnector.AnesthesiaTidalVolume);
  connect(BarometerPressure.y, busConnector.BarometerPressure);
  connect(CarotidSinusHeight.y, busConnector.CarotidSinusHeight);
  connect(DialyzerActivity_Cl_Flux.y, busConnector.DialyzerActivity_Cl_Flux);
  connect(DialyzerActivity_K_Flux.y, busConnector.DialyzerActivity_K_Flux);
  connect(DialyzerActivity_Na_Flux.y, busConnector.DialyzerActivity_Na_Flux);
  connect(DietGoalH2O_DegK.y, busConnector.DietGoalH2O_DegK);
  connect(DietIntakeElectrolytes_Cl.y, busConnector.DietIntakeElectrolytes_Cl);
  connect(DietIntakeElectrolytes_K.y, busConnector.DietIntakeElectrolytes_K);
  connect(DietIntakeElectrolytes_Na.y, busConnector.DietIntakeElectrolytes_Na);
  connect(DietIntakeElectrolytes_PO4.y, busConnector.DietIntakeElectrolytes_PO4);
  connect(DietIntakeElectrolytes_SO4.y, busConnector.DietIntakeElectrolytes_SO4);
  connect(Exercise_Metabolism_ContractionRate.y, busConnector.Exercise_Metabolism_ContractionRate);
  connect(Exercise_Metabolism_MotionWatts.y, busConnector.Exercise_Metabolism_MotionWatts);
  connect(ExerciseMetabolism_TotalWatts.y, busConnector.ExerciseMetabolism_TotalWatts);
  connect(FurosemidePool_Furosemide_conc.y, busConnector.FurosemidePool_Furosemide_conc);
  connect(FurosemidePool_Loss.y, busConnector.FurosemidePool_Loss);
  connect(Gravity_Gz.y, busConnector.Gravity_Gz);
  connect(GILumenDiarrhea_KLoss.y, busConnector.GILumenDiarrhea_KLoss);
  connect(GILumenDiarrhea_NaLoss.y, busConnector.GILumenDiarrhea_NaLoss);
  connect(GILumenVomitus_ClLoss.y, busConnector.GILumenVomitus_ClLoss);
  connect(Hemorrhage_ClRate.y, busConnector.Hemorrhage_ClRate);
  connect(Hemorrhage_KRate.y, busConnector.Hemorrhage_KRate);
  connect(Hemorrhage_NaRate.y, busConnector.Hemorrhage_NaRate);
  connect(Hemorrhage_PlasmaRate.y, busConnector.Hemorrhage_PlasmaRate);
  connect(Hemorrhage_ProteinRate.y, busConnector.Hemorrhage_ProteinRate);
  connect(Hemorrhage_RBCRate.y, busConnector.Hemorrhage_RBCRate);
  connect(IVDrip_ClRate.y, busConnector.IVDrip_ClRate);
  connect(IVDrip_H2ORate.y, busConnector.IVDrip_H2ORate);
  connect(IVDrip_KRate.y, busConnector.IVDrip_KRate);
  connect(IVDrip_NaRate.y, busConnector.IVDrip_NaRate);
  connect(Kidney_NephronCount_Filtering_xNormal.y, busConnector.Kidney_NephronCount_Filtering_xNormal);
  connect(Kidney_NephronCount_Total_xNormal.y, busConnector.Kidney_NephronCount_Total_xNormal);
  connect(LegMusclePump_Effect.y, busConnector.LegMusclePump_Effect);
  connect(LowerTorsoArtyHeight.y, busConnector.LowerTorsoArtyHeight);
  connect(LowerTorsoVeinHeight.y, busConnector.LowerTorsoVeinHeight);
  connect(pCO.y, busConnector.pCO);
  connect(Pericardium_Pressure.y, busConnector.Pericardium_Pressure);
  connect(skeletalMuscle_SizeMass.y, busConnector.skeletalMuscle_SizeMass);
  connect(skinSizeMass.y, busConnector.skinSizeMass);
  connect(Status_Posture.y, busConnector.Status_Posture);
  connect(ThiazidePool_Thiazide_conc.y, busConnector.ThiazidePool_Thiazide_conc);
  connect(Thorax_AvePressure.y, busConnector.Thorax_AvePressure);
  connect(Thorax_LungInflation.y, busConnector.Thorax_LungInflation);
  connect(Transfusion_ClRate.y, busConnector.Transfusion_ClRate);
  connect(Transfusion_KRate.y, busConnector.Transfusion_KRate);
  connect(Transfusion_NaRate.y, busConnector.Transfusion_NaRate);
  connect(Transfusion_PlasmaRate.y, busConnector.Transfusion_PlasmaRate);
  connect(Transfusion_ProteinRate.y, busConnector.Transfusion_ProteinRate);
  connect(Transfusion_RBCRate.y, busConnector.Transfusion_RBCRate);
  connect(WeightCore.y, busConnector.WeightCore);
  connect(IVDrip_ProteinRate.y, busConnector.IVDripProteinRate);
  connect(AmbientTemperature.y, busConnector.AmbientTemperature);
  connect(EnvironmentRelativeHumidity.y, busConnector.EnvironmentRelativeHumidity);
  connect(DietIntakeH2O_Rate.y, busConnector.DietIntakeH2O_Rate);
  connect(DialyzerActivity_UltrafiltrationRate.y, busConnector.DialyzerActivity_UltrafiltrationRate);
  connect(Hemorrhage_PlasmaRate1.y, busConnector.Hemorrhage_H2ORate);
  connect(Transfusion_PlasmaRate1.y, busConnector.Transfusion_H2ORate);
  connect(GILumenVomitus_H2OTarget.y, busConnector.GILumenVomitus_H2OTarget);
  connect(GILumenDiarrhea_H2OTarget.y, busConnector.GILumenDiarrhea_H2OTarget);
  connect(Wind_MPH.y, busConnector.WindSpeed);
  connect(GILumenFiber.y, busConnector.GILumenFiber_Mass);
  connect(EnvironmentRelativeHumidity_VaporPressure.y, busConnector.EnviromentRelativeHumidity_VaporPressure);
  annotation (Icon(coordinateSystem(preserveAspectRatio=true,
    extent={{-100,-100},{100,100}}), graphics={Text(extent={{-120,-42},{122,-76}},
    lineColor={0,0,255}, textString="%name")}));
end JoiSetup;
