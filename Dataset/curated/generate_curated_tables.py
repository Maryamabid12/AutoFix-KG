#!/usr/bin/env python3
"""
AutoFix-KG - curated table generator (Phase 1)
Writes the curated CSV tables used by Source_Code/build_kg.py.

  * Hand-authored knowledge (systems, components, symptoms, fault codes, causes, repairs)
    is written in the lists below  -> "manually curated" source.
  * Fault-code descriptions are checked against the real GitHub OBD list in Dataset/raw/.
  * complaints / recalls / vehicle-fault-code links / part catalogue are SAMPLE tables
    (seeded, reproducible). They follow the NHTSA record layout but are NOT real NHTSA records.
    Run Dataset/fetch_nhtsa.py on a machine with internet to replace them with real data.
"""
import csv, os, random, re, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "raw", "obd-trouble-codes.csv")
random.seed(3053)

def w(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        cw = csv.writer(f); cw.writerow(header); cw.writerows(rows)
    print(f"{name:28s} {len(rows):4d} rows")

def cid(s):  # safe identifier
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")

# ---------------------------------------------------------------- makes / models / vehicles
MODELS = {
 "Honda":     [("Civic",[2013,2015,2017,2019]),("Accord",[2014,2016]),("CR-V",[2015,2018])],
 "Toyota":    [("Corolla",[2014,2017]),("Camry",[2015,2018]),("RAV4",[2016,2019])],
 "Ford":      [("Focus",[2013,2016]),("F-150",[2015,2018]),("Escape",[2014,2017])],
 "Chevrolet": [("Cruze",[2014,2017]),("Silverado",[2015,2019]),("Malibu",[2016,2018])],
 "Nissan":    [("Altima",[2013,2016]),("Sentra",[2015,2018])],
 "Hyundai":   [("Elantra",[2014,2017]),("Sonata",[2015,2018]),("Tucson",[2016,2019])],
}
TRUCKS = {"Ford_F_150","Chevrolet_Silverado"}
mk_rows, mo_rows, ve_rows = [], [], []
for mk, ms in MODELS.items():
    mk_rows.append([mk, mk])
    for m, yrs in ms:
        mid_ = f"{mk}_{cid(m)}"
        mo_rows.append([mid_, m, mk])
        for y in yrs:
            ve_rows.append([f"{mid_}_{y}", mid_, y])
w("makes.csv", ["make_id","label"], mk_rows)
w("models.csv", ["model_id","label","make_id"], mo_rows)
w("vehicles.csv", ["vehicle_id","model_id","model_year"], ve_rows)

# ---------------------------------------------------------------- systems (id,label,parent,component_class,component_class_parent)
SYSTEMS = [
 ("Powertrain","Powertrain","","PowertrainComponent",""),
 ("Engine","Engine","Powertrain","EngineComponent","PowertrainComponent"),
 ("IgnitionSystem","Ignition System","Engine","IgnitionComponent","EngineComponent"),
 ("FuelSystem","Fuel System","Engine","FuelComponent","EngineComponent"),
 ("CoolingSystem","Cooling System","Engine","CoolingComponent","EngineComponent"),
 ("LubricationSystem","Lubrication System","Engine","LubricationComponent","EngineComponent"),
 ("EmissionControlSystem","Emission Control System","Engine","EmissionControlComponent","EngineComponent"),
 ("IntakeAirSystem","Intake Air System","Engine","IntakeAirComponent","EngineComponent"),
 ("EngineControlSystem","Engine Control System","Engine","EngineControlComponent","EngineComponent"),
 ("Transmission","Transmission","Powertrain","TransmissionComponent","PowertrainComponent"),
 ("ElectricalSystem","Electrical System","","ElectricalComponent",""),
 ("ChargingSystem","Charging System","ElectricalSystem","ChargingComponent","ElectricalComponent"),
 ("StartingSystem","Starting System","ElectricalSystem","StartingComponent","ElectricalComponent"),
 ("BrakeSystem","Brake System","","BrakeComponent",""),
 ("ABSSystem","Anti-lock Brake System (ABS)","BrakeSystem","ABSComponent","BrakeComponent"),
 ("SteeringSystem","Steering System","","SteeringComponent",""),
 ("SuspensionSystem","Suspension System","","SuspensionComponent",""),
 ("AirBagSystem","Air Bag System","","AirBagComponent",""),
]
w("systems.csv", ["system_id","label","parent_system_id","component_class","component_class_parent"], SYSTEMS)

# ---------------------------------------------------------------- components (id,label,system)
COMPONENTS = [
 ("IgnitionCoil","Ignition Coil","IgnitionSystem"),("SparkPlug","Spark Plug","IgnitionSystem"),
 ("FuelInjector","Fuel Injector","FuelSystem"),("FuelPump","Fuel Pump","FuelSystem"),("FuelFilter","Fuel Filter","FuelSystem"),
 ("Thermostat","Thermostat","CoolingSystem"),("WaterPump","Water Pump","CoolingSystem"),("Radiator","Radiator","CoolingSystem"),
 ("CoolingFan","Cooling Fan","CoolingSystem"),("CoolantTemperatureSensor","Coolant Temperature Sensor","CoolingSystem"),
 ("OilPump","Oil Pump","LubricationSystem"),("OilPressureSensor","Oil Pressure Sensor","LubricationSystem"),
 ("OxygenSensor","Oxygen (O2) Sensor","EmissionControlSystem"),("CatalyticConverter","Catalytic Converter","EmissionControlSystem"),
 ("EGRValve","EGR Valve","EmissionControlSystem"),("GasCap","Fuel Filler Cap","EmissionControlSystem"),
 ("EvapPurgeValve","EVAP Purge Valve","EmissionControlSystem"),
 ("MassAirFlowSensor","Mass Air Flow Sensor","IntakeAirSystem"),("VacuumHose","Vacuum Hose","IntakeAirSystem"),
 ("CrankshaftPositionSensor","Crankshaft Position Sensor","EngineControlSystem"),
 ("CamshaftPositionSensor","Camshaft Position Sensor","EngineControlSystem"),
 ("EngineControlModule","Engine Control Module (ECM)","EngineControlSystem"),
 ("TransmissionControlModule","Transmission Control Module","Transmission"),("TorqueConverter","Torque Converter","Transmission"),
 ("InputSpeedSensor","Input Speed Sensor","Transmission"),("ShiftSolenoid","Shift Solenoid","Transmission"),
 ("Alternator","Alternator","ChargingSystem"),("Battery","Battery","ElectricalSystem"),
 ("StarterMotor","Starter Motor","StartingSystem"),("StarterRelay","Starter Relay","StartingSystem"),
 ("BrakePad","Brake Pad","BrakeSystem"),("BrakeRotor","Brake Rotor","BrakeSystem"),("BrakeCaliper","Brake Caliper","BrakeSystem"),
 ("WheelSpeedSensor","Wheel Speed Sensor","ABSSystem"),("ABSControlModule","ABS Control Module","ABSSystem"),
 ("PowerSteeringPump","Power Steering Pump","SteeringSystem"),("SteeringRack","Steering Rack","SteeringSystem"),
 ("TieRodEnd","Tie Rod End","SteeringSystem"),("StrutAssembly","Strut Assembly","SuspensionSystem"),
 ("ClockSpring","Clock Spring","AirBagSystem"),("AirbagModule","Air Bag Module","AirBagSystem"),
]
w("components.csv", ["component_id","label","system_id"], COMPONENTS)
comp_label = {c[0]: c[1] for c in COMPONENTS}

# ---------------------------------------------------------------- symptoms
SYMPTOMS = [
 ("EngineShaking","Engine shaking / rough idle"),("EngineMisfire","Engine misfire / hesitation"),
 ("CheckEngineLight","Check engine light on"),("PoorFuelEconomy","Poor fuel economy"),
 ("HardStart","Hard starting / long crank"),("EngineStalling","Engine stalling"),("LossOfPower","Loss of power"),
 ("Overheating","Engine overheating"),("WeakHeater","Poor cabin heater output"),("CoolantLoss","Coolant leak / low coolant"),
 ("BrakeSqueal","Squealing noise when braking"),("BrakeGrinding","Grinding noise when braking"),
 ("BrakePedalVibration","Vibration when braking"),("ABSLightOn","ABS warning light on"),
 ("HeavySteering","Heavy / stiff steering"),("SteeringWhine","Whining noise when steering"),
 ("BatteryLightOn","Battery / charging warning light"),("DimLights","Dim or flickering lights"),
 ("NoStartClick","No start, clicking sound"),("TransSlipping","Transmission slipping"),
 ("HarshShifting","Harsh or delayed shifting"),("LimpMode","Transmission limp mode"),
 ("FuelSmell","Raw fuel smell"),("BlackSmoke","Black exhaust smoke"),("RottenEggSmell","Rotten-egg smell from exhaust"),
 ("AirbagLightOn","Air bag warning light on"),("LowOilPressureWarning","Low oil pressure warning"),
 ("SuspensionClunk","Clunking noise over bumps"),("FuelCapMessage","Loose fuel cap message"),
]
w("symptoms.csv", ["symptom_id","label"], SYMPTOMS)
sym_label = dict(SYMPTOMS)

# ---------------------------------------------------------------- causes: (id,label,component,symptoms,repairs)
CAUSES = [
 ("FailedIgnitionCoil","Failed ignition coil","IgnitionCoil","EngineMisfire;EngineShaking;CheckEngineLight;PoorFuelEconomy","ReplaceIgnitionCoil"),
 ("WornSparkPlug","Worn or fouled spark plug","SparkPlug","EngineMisfire;EngineShaking;HardStart;PoorFuelEconomy","ReplaceSparkPlugs"),
 ("CloggedFuelInjector","Clogged fuel injector","FuelInjector","EngineMisfire;EngineShaking;PoorFuelEconomy;LossOfPower","CleanFuelInjectors;ReplaceFuelInjector"),
 ("LeakingFuelInjector","Leaking fuel injector","FuelInjector","FuelSmell;BlackSmoke;PoorFuelEconomy","ReplaceFuelInjector"),
 ("VacuumLeak","Intake vacuum leak","VacuumHose","EngineShaking;CheckEngineLight;PoorFuelEconomy","ReplaceVacuumHose"),
 ("DirtyMAFSensor","Dirty or failed MAF sensor","MassAirFlowSensor","EngineStalling;LossOfPower;PoorFuelEconomy;CheckEngineLight","CleanMAFSensor;ReplaceMAFSensor"),
 ("FailingFuelPump","Failing fuel pump","FuelPump","LossOfPower;HardStart;EngineStalling","ReplaceFuelPump"),
 ("CloggedFuelFilter","Clogged fuel filter","FuelFilter","LossOfPower;HardStart","ReplaceFuelFilter"),
 ("FailedO2Sensor","Failed oxygen sensor","OxygenSensor","CheckEngineLight;PoorFuelEconomy","ReplaceO2Sensor"),
 ("DegradedCatalyst","Degraded catalytic converter","CatalyticConverter","CheckEngineLight;RottenEggSmell;LossOfPower","ReplaceCatalyticConverter"),
 ("StuckEGRValve","Stuck or clogged EGR valve","EGRValve","EngineShaking;CheckEngineLight;HardStart","CleanEGRValve;ReplaceEGRValve"),
 ("ThermostatStuckOpen","Thermostat stuck open","Thermostat","WeakHeater;CheckEngineLight;PoorFuelEconomy","ReplaceThermostat"),
 ("ThermostatStuckClosed","Thermostat stuck closed","Thermostat","Overheating","ReplaceThermostat"),
 ("FailingWaterPump","Failing water pump","WaterPump","Overheating;CoolantLoss","ReplaceWaterPump"),
 ("BlockedRadiator","Blocked or leaking radiator","Radiator","Overheating;CoolantLoss","ReplaceRadiator"),
 ("FailedCoolingFan","Failed cooling fan","CoolingFan","Overheating","ReplaceCoolingFan"),
 ("FaultyCoolantTempSensor","Faulty coolant temperature sensor","CoolantTemperatureSensor","BlackSmoke;HardStart;CheckEngineLight","ReplaceECTSensor"),
 ("FailedCrankSensor","Failed crankshaft position sensor","CrankshaftPositionSensor","EngineStalling;HardStart;CheckEngineLight","ReplaceCrankSensor"),
 ("FailedCamSensor","Failed camshaft position sensor","CamshaftPositionSensor","HardStart;EngineStalling;CheckEngineLight","ReplaceCamSensor"),
 ("FaultyOilPressureSensor","Faulty oil pressure sensor","OilPressureSensor","LowOilPressureWarning;CheckEngineLight","ReplaceOilPressureSensor"),
 ("WornOilPump","Worn oil pump","OilPump","LowOilPressureWarning","ReplaceOilPump"),
 ("WornAlternator","Worn alternator","Alternator","BatteryLightOn;DimLights;NoStartClick","ReplaceAlternator"),
 ("WeakBattery","Weak or dead battery","Battery","NoStartClick;DimLights;HardStart","ReplaceBattery"),
 ("FailedStarter","Failed starter motor","StarterMotor","NoStartClick;HardStart","ReplaceStarter"),
 ("BadStarterRelay","Bad starter relay","StarterRelay","NoStartClick","ReplaceStarterRelay"),
 ("WornBrakePads","Worn brake pads","BrakePad","BrakeSqueal;BrakeGrinding","ReplaceBrakePads"),
 ("WarpedBrakeRotor","Warped brake rotor","BrakeRotor","BrakePedalVibration","ReplaceBrakeRotors"),
 ("SeizedBrakeCaliper","Seized brake caliper","BrakeCaliper","BrakeGrinding;BrakePedalVibration","ReplaceBrakeCaliper"),
 ("FailedWheelSpeedSensor","Failed wheel speed sensor","WheelSpeedSensor","ABSLightOn","ReplaceWheelSpeedSensor"),
 ("ABSModuleFault","ABS control module fault","ABSControlModule","ABSLightOn","ReplaceABSModule"),
 ("FailedTCM","Failed transmission control module","TransmissionControlModule","LimpMode;HarshShifting","ReplaceTCM"),
 ("TorqueConverterFailure","Torque converter failure","TorqueConverter","TransSlipping;HarshShifting","ReplaceTorqueConverter"),
 ("FailedInputSpeedSensor","Failed input speed sensor","InputSpeedSensor","HarshShifting;LimpMode","ReplaceInputSpeedSensor"),
 ("WornShiftSolenoid","Worn shift solenoid","ShiftSolenoid","HarshShifting;TransSlipping","ReplaceShiftSolenoid"),
 ("FailedPowerSteeringPump","Failed power steering pump","PowerSteeringPump","HeavySteering;SteeringWhine","ReplacePowerSteeringPump"),
 ("LeakingSteeringRack","Leaking steering rack","SteeringRack","HeavySteering","ReplaceSteeringRack"),
 ("WornTieRodEnd","Worn tie rod end","TieRodEnd","SuspensionClunk;HeavySteering","ReplaceTieRodEnd"),
 ("WornStrut","Worn strut assembly","StrutAssembly","SuspensionClunk","ReplaceStrut"),
 ("FaultyClockSpring","Faulty clock spring","ClockSpring","AirbagLightOn","ReplaceClockSpring"),
 ("AirbagModuleFault","Air bag module fault","AirbagModule","AirbagLightOn","ReplaceAirbagModule"),
 ("LooseGasCap","Loose or damaged fuel cap","GasCap","CheckEngineLight;FuelCapMessage","TightenOrReplaceGasCap"),
 ("FailedPurgeValve","Failed EVAP purge valve","EvapPurgeValve","CheckEngineLight;HardStart","ReplacePurgeValve"),
 ("ECMFault","Engine control module fault","EngineControlModule","CheckEngineLight;EngineStalling;LimpMode","ReplaceECM"),
]
w("causes.csv", ["cause_id","label","component_id","symptom_ids","repair_ids"], CAUSES)

# ---------------------------------------------------------------- fault codes: (code, clean description, symptoms, causes)
DTC = [
 ("P0300","Random/Multiple Cylinder Misfire Detected","EngineMisfire;EngineShaking;CheckEngineLight","FailedIgnitionCoil;WornSparkPlug;CloggedFuelInjector;VacuumLeak;FailingFuelPump"),
 ("P0301","Cylinder 1 Misfire Detected","EngineMisfire;EngineShaking;CheckEngineLight","FailedIgnitionCoil;WornSparkPlug;CloggedFuelInjector"),
 ("P0302","Cylinder 2 Misfire Detected","EngineMisfire;EngineShaking;CheckEngineLight","FailedIgnitionCoil;WornSparkPlug;CloggedFuelInjector"),
 ("P0303","Cylinder 3 Misfire Detected","EngineMisfire;EngineShaking;CheckEngineLight","FailedIgnitionCoil;WornSparkPlug;CloggedFuelInjector"),
 ("P0304","Cylinder 4 Misfire Detected","EngineMisfire;EngineShaking;CheckEngineLight","FailedIgnitionCoil;WornSparkPlug;CloggedFuelInjector"),
 ("P0171","System Too Lean (Bank 1)","CheckEngineLight;PoorFuelEconomy;LossOfPower","VacuumLeak;DirtyMAFSensor;FailingFuelPump;CloggedFuelFilter"),
 ("P0172","System Too Rich (Bank 1)","CheckEngineLight;BlackSmoke;PoorFuelEconomy","LeakingFuelInjector;FaultyCoolantTempSensor;DirtyMAFSensor"),
 ("P0420","Catalyst System Efficiency Below Threshold (Bank 1)","CheckEngineLight;RottenEggSmell","DegradedCatalyst;FailedO2Sensor"),
 ("P0430","Catalyst System Efficiency Below Threshold (Bank 2)","CheckEngineLight;RottenEggSmell","DegradedCatalyst;FailedO2Sensor"),
 ("P0128","Coolant Thermostat (Coolant Temperature Below Thermostat Regulating Temperature)","CheckEngineLight;WeakHeater","ThermostatStuckOpen;FaultyCoolantTempSensor"),
 ("P0335","Crankshaft Position Sensor A Circuit Malfunction","EngineStalling;HardStart;CheckEngineLight","FailedCrankSensor"),
 ("P0340","Camshaft Position Sensor A Circuit Malfunction (Bank 1 or Single Sensor)","HardStart;EngineStalling;CheckEngineLight","FailedCamSensor"),
 ("P0562","System Voltage Low","BatteryLightOn;DimLights","WornAlternator;WeakBattery"),
 ("P0455","Evaporative Emission System Leak Detected (Large Leak)","CheckEngineLight;FuelCapMessage","LooseGasCap;FailedPurgeValve"),
 ("P0442","Evaporative Emission System Leak Detected (Small Leak)","CheckEngineLight","LooseGasCap;FailedPurgeValve"),
 ("P0401","Exhaust Gas Recirculation Flow Insufficient Detected","CheckEngineLight;EngineShaking","StuckEGRValve"),
 ("P0101","Mass or Volume Air Flow Circuit Range/Performance Problem","CheckEngineLight;LossOfPower;EngineStalling","DirtyMAFSensor;VacuumLeak"),
 ("P0131","O2 Sensor Circuit Low Voltage (Bank 1 Sensor 1)","CheckEngineLight;PoorFuelEconomy","FailedO2Sensor"),
 ("P0135","O2 Sensor Heater Circuit Malfunction (Bank 1 Sensor 1)","CheckEngineLight","FailedO2Sensor"),
 ("P0087","Fuel Rail/System Pressure Too Low","LossOfPower;HardStart;EngineStalling","FailingFuelPump;CloggedFuelFilter"),
 ("P0217","Engine Coolant Over Temperature Condition","Overheating;CheckEngineLight","ThermostatStuckClosed;FailingWaterPump;BlockedRadiator;FailedCoolingFan"),
 ("P0700","Transmission Control System (MIL Request)","LimpMode;HarshShifting","FailedTCM;WornShiftSolenoid"),
 ("P0715","Input/Turbine Speed Sensor A Circuit Malfunction","HarshShifting;LimpMode","FailedInputSpeedSensor"),
 ("P0741","Torque Converter Clutch Circuit Performance or Stuck Off","TransSlipping;HarshShifting","TorqueConverterFailure;WornShiftSolenoid"),
 ("P0520","Engine Oil Pressure Sensor/Switch A Circuit Malfunction","LowOilPressureWarning;CheckEngineLight","FaultyOilPressureSensor"),
 ("P0524","Engine Oil Pressure Too Low","LowOilPressureWarning","WornOilPump;FaultyOilPressureSensor"),
 ("P0606","Control Module Processor Fault (ECM/PCM)","CheckEngineLight;EngineStalling;LimpMode","ECMFault"),
 ("P0620","Generator Control Circuit Malfunction","BatteryLightOn","WornAlternator"),
 ("P0615","Starter Relay Circuit Malfunction","NoStartClick","BadStarterRelay;FailedStarter"),
 ("C0035","Left Front Wheel Speed Sensor Circuit","ABSLightOn","FailedWheelSpeedSensor"),
 ("C0040","Right Front Wheel Speed Sensor Circuit","ABSLightOn","FailedWheelSpeedSensor"),
 ("U0100","Lost Communication With ECM/PCM A","CheckEngineLight;EngineStalling","ECMFault"),
]
raw = {}
with open(RAW, newline="", encoding="utf-8") as f:
    for r in csv.reader(f):
        raw[r[0]] = r[1]
norm = lambda s: re.sub(r"[^a-z0-9]","",s.lower())
dtc_rows, mism = [], 0
for code, desc, sy, ca in DTC:
    in_raw = code in raw
    raw_desc = raw.get(code, "")
    ok = in_raw and norm(raw_desc) == norm(desc)
    mism += (in_raw and not ok)
    dtc_rows.append([code, desc, raw_desc, "yes" if in_raw else "no", "yes" if ok else ("no" if in_raw else "n/a"), sy, ca])
w("fault_codes.csv", ["code","description_clean","description_raw_github","in_github_dataset","raw_matches_clean","symptom_ids","cause_ids"], dtc_rows)
print(f"   -> {sum(1 for r in dtc_rows if r[3]=='yes')} of {len(DTC)} codes found in GitHub list; {mism} had a different raw description (data-quality audit)")

# ---------------------------------------------------------------- repairs + parts
MAKE_CODE = {"Honda":"HON","Toyota":"TOY","Ford":"FOR","Chevrolet":"CHE","Nissan":"NIS","Hyundai":"HYU"}
MAKE_MULT = {"Honda":1.00,"Toyota":1.05,"Ford":0.95,"Chevrolet":0.90,"Nissan":0.95,"Hyundai":0.90}
VARIANT = {  # key: (label, component, base cost, sku prefix)
 "IgnitionCoil":("Ignition coil","IgnitionCoil",55,"IGC"),"SparkPlug":("Spark plug set","SparkPlug",40,"SPK"),
 "MAF":("Mass air flow sensor","MassAirFlowSensor",120,"MAF"),"O2":("Oxygen sensor","OxygenSensor",85,"O2S"),
 "Cat":("Catalytic converter","CatalyticConverter",650,"CAT"),"Thermostat":("Thermostat with housing","Thermostat",60,"THM"),
 "WaterPump":("Water pump","WaterPump",110,"WPM"),"Alternator":("Alternator","Alternator",280,"ALT"),
 "FuelPump":("Fuel pump module","FuelPump",240,"FPM"),"BrakePad":("Front brake pad set","BrakePad",55,"BPD"),
 "BrakeRotor":("Front brake rotor pair","BrakeRotor",120,"BRT"),"WheelSpeed":("Wheel speed sensor","WheelSpeedSensor",45,"WSS"),
 "CrankSensor":("Crankshaft position sensor","CrankshaftPositionSensor",50,"CKS"),"FuelInjector":("Fuel injector","FuelInjector",95,"INJ"),
}
UNIVERSAL = {  # key: (label, component or "", cost)
 "FuelInjectorCleaner":("Fuel injector cleaning kit","FuelInjector",18),"VacuumHoseKit":("Vacuum hose kit","VacuumHose",22),
 "MAFCleaner":("MAF sensor cleaner","MassAirFlowSensor",9),"FuelFilter":("In-line fuel filter","FuelFilter",25),
 "EGRValve":("EGR valve (multi-fit)","EGRValve",130),"EGRGasket":("EGR gasket set","EGRValve",8),
 "ThermostatGasket":("Thermostat gasket","Thermostat",6),"Coolant":("Engine coolant 1 gal","",16),
 "Radiator":("Radiator (multi-fit)","Radiator",190),"CoolingFan":("Cooling fan assembly (multi-fit)","CoolingFan",120),
 "ECTSensor":("Coolant temperature sensor","CoolantTemperatureSensor",25),"CamSensor":("Camshaft position sensor","CamshaftPositionSensor",45),
 "OilPressureSensor":("Oil pressure sensor","OilPressureSensor",30),"OilPump":("Oil pump","OilPump",150),
 "EngineOil":("Engine oil 5 qt","",28),"Battery":("12V battery (multi-fit)","Battery",140),
 "Starter":("Starter motor","StarterMotor",150),"StarterRelay":("Starter relay","StarterRelay",14),
 "BrakeCaliper":("Brake caliper","BrakeCaliper",85),"ABSModule":("ABS control module","ABSControlModule",320),
 "TCM":("Transmission control module","TransmissionControlModule",400),"TorqueConverter":("Torque converter","TorqueConverter",380),
 "InputSpeedSensor":("Input speed sensor","InputSpeedSensor",35),"ShiftSolenoid":("Shift solenoid","ShiftSolenoid",70),
 "PSPump":("Power steering pump","PowerSteeringPump",190),"SteeringRack":("Steering rack","SteeringRack",420),
 "TieRodEnd":("Tie rod end","TieRodEnd",30),"Strut":("Strut assembly","StrutAssembly",110),
 "ClockSpring":("Clock spring","ClockSpring",45),"AirbagModule":("Air bag module","AirbagModule",350),
 "GasCap":("Fuel filler cap","GasCap",12),"PurgeValve":("EVAP purge valve","EvapPurgeValve",38),"ECM":("Engine control module","EngineControlModule",450),
}
REPAIRS = [ # id,label,labor_hours,part keys
 ("ReplaceIgnitionCoil","Replace ignition coil",0.5,["IgnitionCoil"]),("ReplaceSparkPlugs","Replace spark plugs",0.7,["SparkPlug"]),
 ("CleanFuelInjectors","Clean fuel injectors",0.8,["FuelInjectorCleaner"]),("ReplaceFuelInjector","Replace fuel injector",1.5,["FuelInjector"]),
 ("ReplaceVacuumHose","Replace vacuum hose",0.6,["VacuumHoseKit"]),("CleanMAFSensor","Clean MAF sensor",0.3,["MAFCleaner"]),
 ("ReplaceMAFSensor","Replace MAF sensor",0.4,["MAF"]),("ReplaceFuelPump","Replace fuel pump",2.5,["FuelPump"]),
 ("ReplaceFuelFilter","Replace fuel filter",0.8,["FuelFilter"]),("ReplaceO2Sensor","Replace oxygen sensor",0.6,["O2"]),
 ("ReplaceCatalyticConverter","Replace catalytic converter",2.0,["Cat"]),("ReplaceEGRValve","Replace EGR valve",1.2,["EGRValve","EGRGasket"]),
 ("CleanEGRValve","Clean EGR valve",1.0,["EGRGasket"]),("ReplaceThermostat","Replace thermostat",1.0,["Thermostat","ThermostatGasket","Coolant"]),
 ("ReplaceWaterPump","Replace water pump",3.0,["WaterPump","Coolant"]),("ReplaceRadiator","Replace radiator",2.5,["Radiator","Coolant"]),
 ("ReplaceCoolingFan","Replace cooling fan",1.5,["CoolingFan"]),("ReplaceECTSensor","Replace coolant temperature sensor",0.4,["ECTSensor"]),
 ("ReplaceCrankSensor","Replace crankshaft position sensor",1.0,["CrankSensor"]),("ReplaceCamSensor","Replace camshaft position sensor",0.8,["CamSensor"]),
 ("ReplaceOilPressureSensor","Replace oil pressure sensor",0.5,["OilPressureSensor"]),("ReplaceOilPump","Replace oil pump",4.5,["OilPump","EngineOil"]),
 ("ReplaceAlternator","Replace alternator",1.5,["Alternator"]),("ReplaceBattery","Replace battery",0.4,["Battery"]),
 ("ReplaceStarter","Replace starter motor",1.5,["Starter"]),("ReplaceStarterRelay","Replace starter relay",0.3,["StarterRelay"]),
 ("ReplaceBrakePads","Replace front brake pads",1.0,["BrakePad"]),("ReplaceBrakeRotors","Replace front brake rotors and pads",1.5,["BrakeRotor","BrakePad"]),
 ("ReplaceBrakeCaliper","Replace brake caliper",1.5,["BrakeCaliper"]),("ReplaceWheelSpeedSensor","Replace wheel speed sensor",0.8,["WheelSpeed"]),
 ("ReplaceABSModule","Replace ABS control module",2.0,["ABSModule"]),("ReplaceTCM","Replace transmission control module",1.5,["TCM"]),
 ("ReplaceTorqueConverter","Replace torque converter",8.0,["TorqueConverter"]),("ReplaceInputSpeedSensor","Replace input speed sensor",1.0,["InputSpeedSensor"]),
 ("ReplaceShiftSolenoid","Replace shift solenoid",3.0,["ShiftSolenoid"]),("ReplacePowerSteeringPump","Replace power steering pump",2.0,["PSPump"]),
 ("ReplaceSteeringRack","Replace steering rack",3.5,["SteeringRack"]),("ReplaceTieRodEnd","Replace tie rod end",1.0,["TieRodEnd"]),
 ("ReplaceStrut","Replace strut assembly",2.0,["Strut"]),("ReplaceClockSpring","Replace clock spring",1.2,["ClockSpring"]),
 ("ReplaceAirbagModule","Replace air bag module",1.0,["AirbagModule"]),("TightenOrReplaceGasCap","Tighten or replace fuel cap",0.1,["GasCap"]),
 ("ReplacePurgeValve","Replace EVAP purge valve",0.7,["PurgeValve"]),("ReplaceECM","Replace engine control module",1.5,["ECM"]),
]
parts, repair_rows = [], []
for key,(lab,comp,base,pre) in VARIANT.items():
    for mk in MODELS:
        mods = [f"{mk}_{cid(m)}" for m,_ in MODELS[mk]]
        groups = [(mods,"")]
        if key in ("BrakePad","BrakeRotor") and mk in ("Ford","Chevrolet"):
            trk = [m for m in mods if m in TRUCKS]; car = [m for m in mods if m not in TRUCKS]
            groups = [(car,""),(trk,"-TRK")]
        for ms, suf in groups:
            sku = f"AF-{pre}-{MAKE_CODE[mk]}{suf}"
            lbl = f"{lab} - {mk}" + (" truck fitment" if suf else "")
            parts.append([f"{key}_{MAKE_CODE[mk]}{suf.replace('-','_')}", sku, lbl, comp, round(base*MAKE_MULT[mk],2), "no", ";".join(ms)])
for key,(lab,comp,cost) in UNIVERSAL.items():
    parts.append([f"U_{key}", f"AF-U-{key.upper()[:8]}", lab, comp, cost, "yes", ""])
w("parts.csv", ["part_id","sku","label","replaces_component","unit_cost_usd","universal_fit","compatible_model_ids"], parts)
variant_parts = {k:[p[0] for p in parts if p[0].startswith(k+"_") and p[5]=="no"] for k in VARIANT}
for rid, lab, hrs, keys in REPAIRS:
    pids = []
    for k in keys:
        pids += variant_parts[k] if k in VARIANT else [f"U_{k}"]
    repair_rows.append([rid, lab, hrs, ";".join(pids)])
w("repairs.csv", ["repair_id","label","labor_hours","part_ids"], repair_rows)

# ---------------------------------------------------------------- SAMPLE complaints (NHTSA layout, synthetic)
cause_by_comp = {}
for c in CAUSES: cause_by_comp.setdefault(c[2], []).append(c)
code_by_cause = {}
for code,_,_,ca in DTC:
    for c in ca.split(";"): code_by_cause.setdefault(c, []).append(code)
W = {k:1 for k,_,_ in COMPONENTS}
W.update({"IgnitionCoil":7,"SparkPlug":3,"FuelPump":4,"Alternator":4,"CatalyticConverter":4,"TorqueConverter":3,"BrakeRotor":3,
          "AirbagModule":3,"PowerSteeringPump":3,"Thermostat":3,"WaterPump":3,"Battery":3,"WheelSpeedSensor":3,"FuelInjector":3})
comp_ids = [c[0] for c in COMPONENTS]
FIRE_COMP = {"Battery","Alternator","FuelInjector","FuelPump","StarterMotor","CatalyticConverter"}
complaints, n = [], 0
for vid, mdl, yr in ve_rows:
    k = random.randint(3,7) + (6 if vid=="Honda_Civic_2015" else 0)
    for i in range(k):
        comp = "IgnitionCoil" if (vid=="Honda_Civic_2015" and i<4) else (
               "SparkPlug" if (vid=="Honda_Civic_2015" and i<6) else random.choices(comp_ids, [W[c] for c in comp_ids])[0])
        n += 1
        d0 = datetime.date(yr+1,1,1); span = (datetime.date(2025,12,31)-d0).days
        date = d0 + datetime.timedelta(days=random.randint(0, span))
        miles = random.randint(8000,140000)
        crash = 1 if random.random()<0.07 else 0
        inj = random.choice([1,1,2]) if (crash and random.random()<0.5) else 0
        fire = 1 if (comp in FIRE_COMP and random.random()<0.12) else 0
        pool = cause_by_comp[comp][0][3].split(";") if comp in cause_by_comp else []
        syms = random.sample(pool, k=min(2,len(pool))) if pool else []
        narr = (f"SAMPLE RECORD. Owner reports {comp_label[comp].lower()} problem at {miles} miles"
                + (f"; noticed: {', '.join(sym_label[s].lower() for s in syms)}" if syms else "") + ".")
        complaints.append([f"SAMPLE-C{n:04d}", vid, comp, date.isoformat(), crash, inj, "true" if fire else "false", miles, ";".join(syms), narr, "synthetic-sample"])
w("complaints.csv", ["complaint_id","vehicle_id","component_id","date_filed","crash_count","injury_count","fire","mileage","symptom_ids","narrative","data_origin"], complaints)

# ---------------------------------------------------------------- SAMPLE recalls
rc_comps = ["AirbagModule","FuelPump","Alternator","BrakeRotor","CatalyticConverter","IgnitionCoil","SteeringRack","WaterPump","TorqueConverter","StarterMotor","BrakeCaliper","WheelSpeedSensor"]
repair_of = {c[2]: c[4].split(";")[0] for c in CAUSES}
recalls = []
for i, comp in enumerate(rc_comps, 1):
    vs = random.sample([v[0] for v in ve_rows], random.randint(2,4))
    recalls.append([f"SAMPLE-RC{i:03d}", ";".join(vs), comp, f"SAMPLE RECALL. {comp_label[comp]} may fail prematurely; dealer will inspect and replace.", repair_of[comp], "synthetic-sample"])
w("recalls.csv", ["recall_id","vehicle_ids","component_id","summary","remedy_repair_id","data_origin"], recalls)

# ---------------------------------------------------------------- vehicle -> observed fault codes (derived from complaints, curated sample)
veh_codes = {}
for c in complaints:
    for cause in cause_by_comp.get(c[2], []):
        for code in code_by_cause.get(cause[0], []):
            if random.random() < 0.7: veh_codes.setdefault(c[1], set()).add(code)
for vid, mdl, yr in ve_rows:
    if mdl == "Honda_Civic": veh_codes.setdefault(vid,set()).update({"P0301","P0300"})
rows = [[v, ";".join(sorted(cs))] for v, cs in sorted(veh_codes.items())]
w("vehicle_fault_codes.csv", ["vehicle_id","fault_codes"], rows)

w("sources.csv", ["source_id","label","kind","url","note"], [
 ["OBD_GitHub","OBD-II trouble code list (mytrile/obd-trouble-codes)","dataset","https://github.com/mytrile/obd-trouble-codes","Real third-party dataset; descriptions audited and corrected for the codes used."],
 ["NHTSA_Complaints_Sample","NHTSA-style complaints (SAMPLE)","dataset","https://www.nhtsa.gov/nhtsa-datasets-and-apis","Synthetic records in NHTSA layout; replace with real data via Dataset/fetch_nhtsa.py."],
 ["NHTSA_Recalls_Sample","NHTSA-style recalls (SAMPLE)","dataset","https://www.nhtsa.gov/nhtsa-datasets-and-apis","Synthetic records in NHTSA layout; replace with real data via Dataset/fetch_nhtsa.py."],
 ["Curated_Repair_Knowledge","Team-curated symptom-cause-repair mappings","manual","","Compiled by the team from general public repair knowledge; cite specific guides in the report."],
])
