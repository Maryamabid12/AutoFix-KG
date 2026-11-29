#!/usr/bin/env python3
"""
build_kg.py  -  Transform the curated CSV tables into the AutoFix-KG A-Box (RDF/Turtle).

Usage (from the project root):
    python Source_Code/build_kg.py                 # uses Dataset/curated/*.csv (sample complaints)
    python Source_Code/build_kg.py --complaints real   # uses complaints_real.csv / recalls_real.csv if present

Outputs:
    RDF_Knowledge_Graph/autofix_kg.ttl          instance data (A-Box) only
    Ontology/autofix_ontology.owl               RDF/XML copy of the ontology (for Protege)
    Results/kg_statistics.txt                   triple counts
"""
import argparse, csv, os, sys
from rdflib import Graph, Namespace, Literal, RDF, RDFS, XSD

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CUR = os.path.join(ROOT, "Dataset", "curated")
AF = Namespace("http://autofix-kg.org/ontology#")
AFR = Namespace("http://autofix-kg.org/resource/")

ap = argparse.ArgumentParser()
ap.add_argument("--complaints", choices=["sample", "real"], default="sample")
args = ap.parse_args()
suffix = "_real" if args.complaints == "real" else ""

def read(name):
    path = os.path.join(CUR, name)
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def split(s):
    return [x for x in (s or "").split(";") if x]

g = Graph()
g.bind("af", AF); g.bind("afr", AFR); g.bind("rdfs", RDFS); g.bind("xsd", XSD)

def uri(kind, ident): return AFR[f"{kind}_{ident}"]
def lit(v, dt=None): return Literal(v, datatype=dt)

# ---------- sources (provenance nodes)
for r in read("sources.csv"):
    s = uri("Source", r["source_id"])
    g.add((s, RDF.type, AF.Source)); g.add((s, RDFS.label, lit(r["label"])))
    g.add((s, AF.description, lit(r["note"])))
SRC_OBD = uri("Source", "OBD_GitHub")
SRC_CUR = uri("Source", "Curated_Repair_Knowledge")
SRC_CMP = uri("Source", "NHTSA_Complaints_Sample")
SRC_RCL = uri("Source", "NHTSA_Recalls_Sample")

# ---------- makes / models / vehicles
for r in read("makes.csv"):
    m = uri("Make", r["make_id"]); g.add((m, RDF.type, AF.Make)); g.add((m, RDFS.label, lit(r["label"])))
for r in read("models.csv"):
    m = uri("Model", r["model_id"])
    g.add((m, RDF.type, AF.VehicleModel)); g.add((m, RDFS.label, lit(f'{r["make_id"]} {r["label"]}')))
    g.add((m, AF.hasMake, uri("Make", r["make_id"])))
for r in read("vehicles.csv"):
    v = uri("Vehicle", r["vehicle_id"])
    g.add((v, RDF.type, AF.Vehicle))
    g.add((v, RDFS.label, lit(f'{r["model_year"]} {r["model_id"].replace("_", " ")}')))
    g.add((v, AF.ofModel, uri("Model", r["model_id"])))
    g.add((v, AF.modelYear, lit(int(r["model_year"]), XSD.integer)))

# ---------- systems and components
comp_class = {}
for r in read("systems.csv"):
    s = uri("System", r["system_id"])
    g.add((s, RDF.type, AF.VehicleSystem)); g.add((s, RDFS.label, lit(r["label"])))
    if r["parent_system_id"]:
        g.add((s, AF.isDirectPartOf, uri("System", r["parent_system_id"])))
    comp_class[r["system_id"]] = AF[r["component_class"]]
for r in read("components.csv"):
    c = uri("Component", r["component_id"])
    g.add((c, RDF.type, comp_class[r["system_id"]]))        # most specific class only
    g.add((c, RDFS.label, lit(r["label"])))
    g.add((c, AF.isDirectPartOf, uri("System", r["system_id"])))

# ---------- symptoms
for r in read("symptoms.csv"):
    s = uri("Symptom", r["symptom_id"]); g.add((s, RDF.type, AF.Symptom)); g.add((s, RDFS.label, lit(r["label"])))

# ---------- parts
for r in read("parts.csv"):
    p = uri("Part", r["part_id"])
    g.add((p, RDF.type, AF.Part)); g.add((p, RDFS.label, lit(r["label"])))
    g.add((p, AF.partSku, lit(r["sku"])))
    g.add((p, AF.unitCostUSD, lit(r["unit_cost_usd"], XSD.decimal)))
    g.add((p, AF.isUniversalFit, lit(r["universal_fit"] == "yes", XSD.boolean)))
    g.add((p, AF.dataOrigin, lit("curated-illustrative")))
    if r["replaces_component"]:
        g.add((p, AF.replacesComponent, uri("Component", r["replaces_component"])))
    for m in split(r["compatible_model_ids"]):
        g.add((p, AF.compatibleWithModel, uri("Model", m)))

# ---------- repairs
for r in read("repairs.csv"):
    x = uri("Repair", r["repair_id"])
    g.add((x, RDF.type, AF.Repair)); g.add((x, RDFS.label, lit(r["label"])))
    g.add((x, AF.laborHours, lit(r["labor_hours"], XSD.decimal)))
    for p in split(r["part_ids"]):
        g.add((x, AF.requiresPart, uri("Part", p)))

# ---------- causes
cause_comp = {}
for r in read("causes.csv"):
    c = uri("Cause", r["cause_id"])
    g.add((c, RDF.type, AF.Cause)); g.add((c, RDFS.label, lit(r["label"])))
    g.add((c, AF.involvesComponent, uri("Component", r["component_id"])))
    cause_comp[r["cause_id"]] = r["component_id"]
    for s in split(r["symptom_ids"]): g.add((c, AF.producesSymptom, uri("Symptom", s)))
    for rp in split(r["repair_ids"]): g.add((c, AF.isFixedBy, uri("Repair", rp)))
    g.add((c, AF.supportedBy, SRC_CUR))

# ---------- fault codes
for r in read("fault_codes.csv"):
    f = uri("DTC", r["code"])
    g.add((f, RDF.type, AF.FaultCode)); g.add((f, AF.dtcCode, lit(r["code"])))
    g.add((f, RDFS.label, lit(f'{r["code"]} - {r["description_clean"]}')))
    g.add((f, AF.description, lit(r["description_clean"])))
    g.add((f, AF.inSourceDataset, lit(r["in_github_dataset"] == "yes", XSD.boolean)))
    g.add((f, AF.fromSource, SRC_OBD))
    for s in split(r["symptom_ids"]): g.add((f, AF.manifestsAs, uri("Symptom", s)))
    for c in split(r["cause_ids"]): g.add((f, AF.hasPossibleCause, uri("Cause", c)))

# ---------- vehicle <-> fault codes
for r in read("vehicle_fault_codes.csv"):
    for code in split(r["fault_codes"]):
        g.add((uri("Vehicle", r["vehicle_id"]), AF.exhibitsFaultCode, uri("DTC", code)))

# ---------- complaints (sample or real)
cause_by_comp = {}
for cid_, comp in cause_comp.items(): cause_by_comp.setdefault(comp, []).append(cid_)
for r in read(f"complaints{suffix}.csv"):
    c = uri("Complaint", r["complaint_id"])
    g.add((c, RDF.type, AF.Complaint))
    g.add((c, AF.aboutVehicle, uri("Vehicle", r["vehicle_id"])))
    if r["component_id"]:
        g.add((c, AF.affectsComponent, uri("Component", r["component_id"])))
        for cause in cause_by_comp.get(r["component_id"], []):
            g.add((uri("Cause", cause), AF.supportedByComplaint, c))
    if r.get("system_id"):                                   # coarse real NHTSA categories map to systems
        g.add((c, AF.affectsSystem, uri("System", r["system_id"])))
    g.add((c, AF.complaintDate, lit(r["date_filed"], XSD.date)))
    g.add((c, AF.crashCount, lit(int(r["crash_count"]), XSD.integer)))
    g.add((c, AF.injuryCount, lit(int(r["injury_count"]), XSD.integer)))
    g.add((c, AF.hasFire, lit(r["fire"] == "true", XSD.boolean)))
    if r["mileage"]: g.add((c, AF.mileage, lit(int(r["mileage"]), XSD.integer)))
    g.add((c, AF.narrative, lit(r["narrative"])))
    g.add((c, AF.dataOrigin, lit(r["data_origin"])))
    g.add((c, AF.fromSource, SRC_CMP))
    for s in split(r["symptom_ids"]): g.add((c, AF.reportsSymptom, uri("Symptom", s)))

# ---------- recalls
for r in read(f"recalls{suffix}.csv"):
    x = uri("Recall", r["recall_id"])
    g.add((x, RDF.type, AF.Recall)); g.add((x, AF.narrative, lit(r["summary"])))
    if r["component_id"]: g.add((x, AF.recallsComponent, uri("Component", r["component_id"])))
    if r.get("system_id"): g.add((x, AF.recallsSystem, uri("System", r["system_id"])))
    if r["remedy_repair_id"]: g.add((x, AF.remediedBy, uri("Repair", r["remedy_repair_id"])))
    g.add((x, AF.dataOrigin, lit(r["data_origin"]))); g.add((x, AF.fromSource, SRC_RCL))
    for v in split(r["vehicle_ids"]): g.add((x, AF.appliesToVehicle, uri("Vehicle", v)))

# ---------- write
out_dir = os.path.join(ROOT, "RDF_Knowledge_Graph"); os.makedirs(out_dir, exist_ok=True)
g.serialize(os.path.join(out_dir, "autofix_kg.ttl"), format="turtle")

onto = Graph(); onto.parse(os.path.join(ROOT, "Ontology", "autofix_ontology.ttl"), format="turtle")
onto.serialize(os.path.join(ROOT, "Ontology", "autofix_ontology.owl"), format="xml")

os.makedirs(os.path.join(ROOT, "Results"), exist_ok=True)
with open(os.path.join(ROOT, "Results", "kg_statistics.txt"), "w") as f:
    lines = [
        f"Ontology (T-Box) triples        : {len(onto)}",
        f"Instance data (A-Box) triples   : {len(g)}",
        f"Total explicit triples          : {len(g) + len(onto)}",
        f"Distinct subjects (A-Box)       : {len(set(g.subjects()))}",
        f"Complaint data mode             : {args.complaints}",
    ]
    f.write("\n".join(lines) + "\n"); print("\n".join(lines))
