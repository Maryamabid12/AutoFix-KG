#!/usr/bin/env python3
"""build_report.py - creates Report/AI3001_Iteration1_Work_File_krr-32.docx from the generated results (re-run after any rebuild)."""
import os, csv, re
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from rdflib import Graph, RDF, OWL, Namespace
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
R = lambda *p: os.path.join(ROOT, *p)
AF = Namespace("http://autofix-kg.org/ontology#")

onto = Graph(); onto.parse(R("Ontology", "autofix_ontology.ttl"))
n_classes = len([c for c in onto.subjects(RDF.type, OWL.Class) if str(c).startswith(str(AF))])
n_obj = len(list(onto.subjects(RDF.type, OWL.ObjectProperty))); n_dt = len(list(onto.subjects(RDF.type, OWL.DatatypeProperty)))
stats = dict(l.split(":", 1) for l in open(R("Results", "kg_statistics.txt")).read().strip().splitlines())
stats = {k.strip(): v.strip() for k, v in stats.items()}
inf = open(R("Results", "inference_summary.txt")).read()
mode = stats["Complaint data mode"]
def rows(name, n=None):
    with open(R("Results", name + ".csv"), newline="") as f: r = list(csv.reader(f))
    return r if n is None else r[:n + 1]
def count(name): return len(rows(name)) - 1
def q(prefix): return next(f[:-4] for f in os.listdir(R("Results")) if f.startswith(prefix) and f.endswith(".csv"))

doc = Document()
sec = doc.sections[0]; sec.left_margin = sec.right_margin = Inches(0.9); sec.top_margin = sec.bottom_margin = Inches(0.8)
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5)
for lvl, sz in ((1, 15), (2, 12.5)):
    h = doc.styles[f"Heading {lvl}"]; h.font.name = "Calibri"; h.font.size = Pt(sz); h.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F); h.font.bold = True
    h.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")

def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexcolor); tcPr.append(sh)
def table(data, widths, font=9, header=True):
    t = doc.add_table(rows=len(data), cols=len(data[0])); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    for j, w_ in enumerate(widths): t.columns[j].width = Inches(w_)
    for i, row in enumerate(data):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.width = Inches(widths[j]); c.text = ""
            p = c.paragraphs[0]; run = p.add_run(str(val)); run.font.size = Pt(font)
            p.paragraph_format.space_after = Pt(0)
            if header and i == 0: run.bold = True; shade(c, "DCE6F1")
    doc.add_paragraph().paragraph_format.space_after = Pt(2); return t
def para(text, bold=False, italic=False):
    p = doc.add_paragraph(); r = p.add_run(text); r.bold = bold; r.italic = italic; return p
def bullet(text):
    p = doc.add_paragraph(style="List Bullet"); p.add_run(text); p.paragraph_format.space_after = Pt(1); return p
def img(name, w=6.6, cap=None):
    doc.add_picture(R("Visualization", name), width=Inches(w)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if cap: p = para(cap, italic=True); p.alignment = WD_ALIGN_PARAGRAPH.CENTER

# ------------------------------------------------------------------ title
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("AI3001 Knowledge Representation and Reasoning - Iteration 1 (Phase 1)"); r.bold = True; r.font.size = Pt(16); r.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("AutoFix-KG: A Knowledge-Graph-Grounded Assistant for Car Fault Diagnosis and Repair Recommendation"); r.bold = True; r.font.size = Pt(12)
table([["Team", "krr-32 (Section AI-A)"], ["Members", "Maryam Abid (24i-0114), Shadab Ahad (24i-3053), Aftab Ahmad (24i-2090)"],
       ["Domain", "Automotive maintenance and repair (vehicle fault diagnosis)"]], [1.3, 5.4], 10, header=False)

# ------------------------------------------------------------------ 1
doc.add_heading("1. Problem and why a knowledge graph", 1)
para("Car owners and junior mechanics see a symptom (shaking engine, check-engine light) or an OBD-II code (e.g. P0301) and must find the cause, the affected components, the repair and the part. "
     "This knowledge is spread over manuals, recall databases and complaint reports. AutoFix-KG links Vehicle -> System -> Component -> Fault code -> Symptom -> Cause -> Repair -> Part, "
     "with complaints, recalls and sources as evidence. A graph is needed because (i) the data is relational and multi-hop, (ii) component and system hierarchies allow inference "
     "(a fault in an ignition coil affects the engine), (iii) rules such as part compatibility can be checked symbolically, and (iv) provenance makes advice explainable.")

# ------------------------------------------------------------------ 2
doc.add_heading("2. Data sources and pre-processing", 1)
table([["Source", "Used for", "Status in this submission"],
       ["OBD-II trouble codes (GitHub mytrile/obd-trouble-codes, 3,070 rows)", "Fault-code list", "Real dataset downloaded (Dataset/raw). Audit found misaligned descriptions (e.g. P0301 labelled as the random-misfire text of P0300; only 1 of 26 checked codes had the exact standard wording). The raw list is therefore used for code existence and provenance, and the descriptions of the 32 codes used are written with the standard SAE definitions."],
       ["NHTSA complaints and recalls (api.nhtsa.gov)", "Evidence, aggregation", ("SAMPLE records in the NHTSA layout were generated because the API was not reachable from the build environment. Dataset/fetch_nhtsa.py downloads the real records and the pipeline is re-run with --complaints real." if mode == "sample" else "Real NHTSA records downloaded with fetch_nhtsa.py.")],
       ["NHTSA vPIC (vpic.nhtsa.dot.gov)", "Make / model naming", "17 models of 6 makes follow the vPIC naming; fetch_nhtsa.py validates names against GetModelsForMakeYear."],
       ["Curated repair knowledge", "Symptom, cause, repair, part tables", "Hand-curated by the team: 29 symptoms, 43 causes, 44 repairs, 121 catalogue parts (internal SKUs, indicative prices)."]],
      [2.0, 1.3, 3.4], 8.5)
para("Cleaning steps: normalisation of identifiers (slug IDs), removal of the header-less first row problem of the GitHub CSV, correction of misaligned DTC descriptions, "
     "splitting multi-valued cells (symptoms, causes, parts) into one triple each, typing literals (xsd:integer, xsd:date, xsd:decimal, xsd:boolean), and an audit column "
     "(in_github_dataset, raw_matches_clean) kept in fault_codes.csv for transparency.")

# ------------------------------------------------------------------ 3
doc.add_heading("3. Competency questions (15)", 1)
cq = list(csv.reader(open(R("SPARQL_Queries", "competency_questions.csv"), newline="")))
table([[c[0], c[1], c[2], c[5]] for c in cq], [0.5, 4.0, 1.6, 0.6], 8.5)
para("Coverage: multi-hop (CQ1, CQ4, CQ5, CQ10, CQ12), inference (CQ2, CQ6, CQ7, CQ8), aggregation/filtering (CQ3, CQ8, CQ9, CQ11, CQ13), "
     "questions hard for an LLM alone because they need model-specific parts, costs, compatibility or exact evidence (CQ1, CQ5, CQ11, CQ15).")

# ------------------------------------------------------------------ 4
doc.add_heading("4. Ontology design (T-Box)", 1)
para(f"The ontology (Ontology/autofix_ontology.ttl, also .owl) defines {n_classes} classes, {n_obj} object properties and {n_dt} datatype properties. Namespaces: af: http://autofix-kg.org/ontology# and afr: http://autofix-kg.org/resource/ .")
img("01_schema_tbox.png", 6.7, "Figure 1. Ontology schema: classes and object properties.")
table([["Group", "Classes / properties"],
       ["Vehicle side", "Make, VehicleModel, Vehicle (model year); hasMake, ofModel, modelYear"],
       ["Structure", "VehicleElement > VehicleSystem, Component (17 component sub-classes such as IgnitionComponent < EngineComponent < PowertrainComponent); isDirectPartOf (sub-property of the transitive isPartOf)"],
       ["Diagnosis", "FaultCode, Symptom, Cause, Repair, Part; exhibitsFaultCode, hasPossibleCause, manifestsAs, producesSymptom, involvesComponent, isFixedBy, requiresPart, replacesComponent, compatibleWithModel"],
       ["Evidence", "Evidence > Complaint, Recall, Source; hasComplaint (inverse of aboutVehicle), affectsComponent, reportsSymptom, recallsComponent, appliesToVehicle, remediedBy, supportedBy, supportedByComplaint"],
       ["Datatype properties", "dtcCode, description, modelYear, complaintDate, crashCount, injuryCount, hasFire, mileage, narrative, unitCostUSD, laborHours, partSku, isUniversalFit, dataOrigin"]],
      [1.3, 5.4], 8.5)
doc.add_heading("Reasoning-enabling constructs", 2)
for s in ["rdfs:subClassOf: component taxonomy IgnitionComponent < EngineComponent < PowertrainComponent < Component.",
          "rdfs:subPropertyOf + owl:TransitiveProperty: isDirectPartOf < isPartOf (transitive); hasComponentProblem and hasSystemProblem < hasProblemWith.",
          "owl:inverseOf: aboutVehicle / hasComplaint, hasPossibleCause / isPossibleCauseOf, isFixedBy / fixesCause.",
          "owl:propertyChainAxiom: affectsSystem, hasComponentProblem, hasSystemProblem, implicatesComponent, implicatesSystem.",
          "owl:equivalentClass with owl:hasValue: EngineAffectedVehicle, BrakeAffectedVehicle, FireRelatedComplaint (defined classes).",
          "Constraints: owl:someValuesFrom (every Repair requires a Part, every Cause involves a Component), owl:cardinality 1 (a Vehicle has exactly one model), owl:AllDisjointClasses."]:
    bullet(s)

# ------------------------------------------------------------------ 5
doc.add_heading("5. Knowledge graph (A-Box)", 1)
para(f"URI design: afr:<Type>_<Id>, e.g. afr:Vehicle_Honda_Civic_2015, afr:DTC_P0301, afr:Component_IgnitionCoil, afr:Cause_FailedIgnitionCoil, afr:Repair_ReplaceIgnitionCoil, afr:Part_IgnitionCoil_HON, afr:Complaint_<id>. "
     "Identifiers are deterministic, readable and URL-safe, and every entity carries an rdfs:label.")
table([["Measure", "Value"], ["Ontology triples", stats["Ontology (T-Box) triples"]], ["Instance (A-Box) triples", stats["Instance data (A-Box) triples"]],
       ["Total explicit triples (minimum required: 500)", stats["Total explicit triples"]], ["Distinct instance subjects", stats["Distinct subjects (A-Box)"]],
       ["New triples inferred by OWL 2 RL reasoning", re.search(r"New meaningful inferred triples\s*:\s*(\d+)", inf).group(1)]], [4.2, 1.6], 9.5)
img("02_p0301_civic_subgraph.png", 6.7, "Figure 2. Instance sub-graph: 2015 Honda Civic -> P0301 -> causes -> repairs -> compatible parts.")

# ------------------------------------------------------------------ 6
doc.add_heading("6. SPARQL queries and results", 1)
para("Fifteen queries (SPARQL_Queries/*.rq), one per competency question, cover basic graph patterns, FILTER, OPTIONAL, UNION, aggregation with GROUP BY / HAVING, "
     "property paths, FILTER NOT EXISTS, multi-hop traversal and inference-dependent queries. All were executed; full outputs are in Results/. Row counts:")
rc = [["Query", "Rows", "Uses reasoning"]]
for f in sorted(os.listdir(R("SPARQL_Queries"))):
    if f.endswith(".rq"):
        nme = f[:-3]; flag = "yes" if "GRAPH: inferred" in open(R("SPARQL_Queries", f)).read() else "no"
        rc.append([nme, count(nme), flag])
table(rc, [4.6, 0.7, 1.2], 8.5)
for pref, title, n in (("Q01", "CQ1 - repairs and parts for P0301 on a Honda Civic", 6), ("Q03", "CQ3 - top 5 components since 2015", 5), ("Q02", "CQ2 - vehicles with engine-system problems (inferred), top rows", 5), ("Q15", "CQ15 - parts NOT compatible with a Civic (constraint check), first rows", 5)):
    nm = q(pref); doc.add_heading(title, 2); d = rows(nm, n); table(d, [6.7 / len(d[0])] * len(d[0]), 8.5)

# ------------------------------------------------------------------ 7
doc.add_heading("7. Symbolic inference", 1)
para("Six inference examples are documented with explicit facts, rule and inferred fact in Results/inference_examples.md. Each inferred fact is verified: ASK on the explicit graph returns false, ASK on the reasoned graph returns true. "
     "Queries CQ2, CQ6, CQ7 and CQ8 return 0 rows on the explicit graph and the rows shown above after reasoning.")
ex = open(R("Results", "inference_examples.md")).read()
for blk in re.findall(r"## (INF-\d.*?)\n(.*?)(?=\n## |\nAll inferred)", ex, re.S)[:3]:
    doc.add_heading(blk[0], 2)
    body = blk[1].replace("```", "").replace("**", "")
    for line in [l for l in body.splitlines() if l.strip()]:
        p = doc.add_paragraph(); r = p.add_run(line); r.font.size = Pt(8.5)
        if line.startswith(("Explicit", "Rule", "Inferred")): r.bold = True; r.font.name = "Calibri"
        else: r.font.name = "Consolas"
        p.paragraph_format.space_after = Pt(0)
img("03_system_hierarchy_inference.png", 6.5, "Figure 3. Part-of hierarchy; red edges are inferred through transitivity.")

# ------------------------------------------------------------------ 8
doc.add_heading("8. Progress report", 1)
doc.add_heading("Completed", 2)
for s in ["Domain analysis, 15 competency questions with KG mapping.", f"OWL ontology with {n_classes} classes, {n_obj} object and {n_dt} datatype properties and reasoning constructs.",
          "Data pipeline: raw OBD-II dataset, curated tables, generator and audit; CSV to RDF transformation (Source_Code/build_kg.py).",
          f"Knowledge graph with {stats['Total explicit triples']} explicit triples; OWL 2 RL reasoning (run_reasoner.py) with consistency check passed.",
          "15 SPARQL queries executed with saved results; 6 verified inference examples; 3 visualisations."]:
    bullet(s)
doc.add_heading("Not yet complete / planned for the next iterations", 2)
for s in ["Complaint and recall records: " + ("real NHTSA data must be loaded with fetch_nhtsa.py (sample records are used now)." if mode == "sample" else "real NHTSA data loaded."),
          "Loading into GraphDB with the OWL2-RL ruleset and taking Visual Graph screenshots (instructions in README.md).",
          "Link prediction / knowledge-graph embeddings, GraphRAG with an LLM and evaluation (later iterations)."]:
    bullet(s)
doc.add_heading("Issues faced and how they were handled", 2)
for s in ["The public OBD-II CSV has no header row and misaligned descriptions: audited and corrected using standard SAE wording, audit columns kept.",
          "NHTSA complaint text is coarse (system level, not component level): a mapping to KG systems is used and the property chain rolls complaints up the hierarchy.",
          "Part compatibility is model-specific: modelled with compatibleWithModel and universal-fit flags so that constraints can be queried symbolically.",
          "Reasoner output contains trivial triples (owl:sameAs, owl:Thing): they are filtered to keep only meaningful inferences."]:
    bullet(s)
doc.add_heading("Member contributions", 2)
table([["Member", "Contribution"],
       ["Maryam Abid (24i-0114)", "Ontology design and reasoning constructs, inference examples and verification"],
       ["Shadab Ahad (24i-3053)", "Data acquisition, cleaning and curated tables, CSV to RDF transformation"],
       ["Aftab Ahmad (24i-2090)", "GraphDB deployment, SPARQL queries and results, visualisations"]], [2.0, 4.7], 9.5)
doc.save(R("Report", "AI3001_Iteration1_Work_File_krr-32.docx")); print("report saved")
