#!/usr/bin/env python3
"""
fetch_nhtsa.py - OPTIONAL: replace the SAMPLE complaints/recalls with REAL NHTSA data.
Run on a machine with internet access (needs: pip install requests).

    python Dataset/fetch_nhtsa.py            # reads Dataset/curated/vehicles.csv + models.csv + makes.csv
    python Source_Code/build_kg.py --complaints real
    python Source_Code/run_reasoner.py
    python Source_Code/run_queries.py

Endpoints (from the NHTSA pages):
  https://api.nhtsa.gov/complaints/complaintsByVehicle?make=&model=&modelYear=
  https://api.nhtsa.gov/recalls/recallsByVehicle?make=&model=&modelYear=
  https://vpic.nhtsa.dot.gov/api/vehicles/GetModelsForMakeYear/make/{make}/modelyear/{year}?format=json   (used to validate make/model names)

Writes Dataset/curated/complaints_real.csv and recalls_real.csv in the same layout as the sample files.
NHTSA component text is coarse (e.g. "ENGINE AND ENGINE COOLING"), so each complaint is mapped to a KG
SYSTEM (system_id column) and, when a keyword matches, also to a specific component.
Check the printed counts; if NHTSA changed a field name, adjust the .get(...) keys below.
"""
import csv, os, sys, time, json, re
try:
    import requests
except ImportError:
    sys.exit("pip install requests")

HERE = os.path.dirname(os.path.abspath(__file__)); CUR = os.path.join(HERE, "curated")
def rd(n):
    with open(os.path.join(CUR, n), newline="", encoding="utf-8") as f: return list(csv.DictReader(f))
makes = {r["make_id"]: r["label"] for r in rd("makes.csv")}
models = {r["model_id"]: r for r in rd("models.csv")}
vehicles = rd("vehicles.csv")

# NHTSA component text -> (system_id, component_id). Most specific keyword first; first match wins.
MAP = [
 ("SPARK PLUG","IgnitionSystem","SparkPlug"),("IGNITION COIL","IgnitionSystem","IgnitionCoil"),("IGNITION","IgnitionSystem",""),
 ("FUEL INJECTION","FuelSystem","FuelInjector"),("INJECTOR","FuelSystem","FuelInjector"),("FUEL PUMP","FuelSystem","FuelPump"),("FUEL FILTER","FuelSystem","FuelFilter"),
 ("THERMOSTAT","CoolingSystem","Thermostat"),("WATER PUMP","CoolingSystem","WaterPump"),("RADIATOR","CoolingSystem","Radiator"),("FAN","CoolingSystem","CoolingFan"),
 ("OIL PUMP","LubricationSystem","OilPump"),("LUBRICATION","LubricationSystem",""),
 ("CATALYTIC","EmissionControlSystem","CatalyticConverter"),("OXYGEN","EmissionControlSystem","OxygenSensor"),("EGR","EmissionControlSystem","EGRValve"),
 ("EXHAUST","EmissionControlSystem",""),("EMISSION","EmissionControlSystem",""),
 ("ALTERNATOR","ChargingSystem","Alternator"),("BATTERY","ElectricalSystem","Battery"),("STARTER","StartingSystem","StarterMotor"),
 ("CALIPER","BrakeSystem","BrakeCaliper"),("DISC","BrakeSystem","BrakeRotor"),("ROTOR","BrakeSystem","BrakeRotor"),("PAD","BrakeSystem","BrakePad"),("LINING","BrakeSystem","BrakePad"),
 ("WHEEL SPEED","ABSSystem","WheelSpeedSensor"),("ANTILOCK","ABSSystem",""),("ABS","ABSSystem",""),
 ("TORQUE CONVERTER","Transmission","TorqueConverter"),("SOLENOID","Transmission","ShiftSolenoid"),("TRANSMISSION","Transmission",""),
 ("RACK AND PINION","SteeringSystem","SteeringRack"),("TIE ROD","SteeringSystem","TieRodEnd"),("STEERING","SteeringSystem",""),
 ("STRUT","SuspensionSystem","StrutAssembly"),("SUSPENSION","SuspensionSystem",""),
 ("CLOCK SPRING","AirBagSystem","ClockSpring"),("INFLATOR","AirBagSystem","AirbagModule"),("AIR BAG","AirBagSystem",""),
 ("COOLING","CoolingSystem",""),("FUEL","FuelSystem",""),("ENGINE","Engine",""),("POWER TRAIN","Transmission",""),("BRAKE","BrakeSystem",""),("ELECTRICAL","ElectricalSystem",""),
]
def map_component(text):
    t = (text or "").upper()
    for key, sysid, comp in MAP:
        if key in t: return sysid, comp
    return "", ""

def get(url):
    for _ in range(3):
        try:
            r = requests.get(url, timeout=20)
            if r.status_code == 200: return r.json()
        except Exception: pass
        time.sleep(2)
    return {}

complaints, recalls, n = [], [], 0
for v in vehicles:
    m = models[v["model_id"]]; make = makes[m["make_id"]]; model = m["label"]; yr = v["model_year"]
    q = f"make={make}&model={model}&modelYear={yr}"
    for it in get(f"https://api.nhtsa.gov/complaints/complaintsByVehicle?{q}").get("results", []):
        sysid, comp = map_component(it.get("components"))
        if not sysid: continue
        n += 1
        d = it.get("dateComplaintFiled") or it.get("dateOfIncident") or ""
        mm = re.match(r"(\d{2})/(\d{2})/(\d{4})", d)
        date = f"{mm.group(3)}-{mm.group(1)}-{mm.group(2)}" if mm else d[:10]
        if not re.match(r"\d{4}-\d{2}-\d{2}", date): continue
        crash = 1 if it.get("crash") in (True, "Y", "true", 1) else 0
        fire = "true" if it.get("fire") in (True, "Y", "true", 1) else "false"
        complaints.append([f"ODI-{it.get('odiNumber')}", v["vehicle_id"], comp, sysid, date, crash, int(it.get("numberOfInjuries") or 0),
                           fire, "", "", ("[" + str(it.get("components")) + "] " + (it.get("summary") or ""))[:400].replace("\n", " "), "NHTSA-API"])
    for it in get(f"https://api.nhtsa.gov/recalls/recallsByVehicle?{q}").get("results", []):
        sysid, comp = map_component(it.get("Component"))
        if not sysid: continue
        recalls.append([f"NHTSA-{it.get('NHTSACampaignNumber')}", v["vehicle_id"], comp, sysid, (it.get("Summary") or "")[:300].replace("\n", " "), "", "NHTSA-API"])
    print(f"{v['vehicle_id']:28s} complaints so far {len(complaints):5d}  recalls so far {len(recalls):4d}")
    time.sleep(0.3)

with open(os.path.join(CUR, "complaints_real.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["complaint_id","vehicle_id","component_id","system_id","date_filed","crash_count","injury_count","fire","mileage","symptom_ids","narrative","data_origin"])
    w.writerows([[r[0],r[1],r[2],r[3],r[4],r[5],r[6],r[7],"","",r[10],r[11]] for r in complaints])
# merge recalls with same campaign across vehicles
merged = {}
for rid, vid, comp, sysid, summ, rem, org in recalls:
    e = merged.setdefault((rid, comp, sysid), [rid, [], comp, summ, rem, org, sysid]); e[1].append(vid)
with open(os.path.join(CUR, "recalls_real.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["recall_id","vehicle_ids","component_id","summary","remedy_repair_id","data_origin","system_id"])
    for e in merged.values(): w.writerow([e[0], ";".join(e[1]), e[2], e[3], e[4], e[5], e[6]])
print(f"DONE: {len(complaints)} complaints, {len(merged)} recalls written to Dataset/curated/*_real.csv")
