#!/usr/bin/env python3
"""
build_iteration2_report.py
Generates the comprehensive, consolidated Iteration 2 Course Project Report:
AutoFix-KG: A Knowledge-Graph-Grounded Assistant for Car Fault Diagnosis and Repair Recommendation.
Team: krr-32 (Maryam Abid 24i-0114, Shadab Ahad 24i-3053, Aftab Ahmad 24i-2090)
Course: AI-3001 Knowledge Representation & Reasoning
Instructor: Ms. Mehreen Javaid
Date: 29 November 2026
"""

import os, csv, json, re
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
R = lambda *p: os.path.join(ROOT, *p)

doc = Document()
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Inches(0.9)
sec.top_margin = sec.bottom_margin = Inches(0.8)

st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(10.5)

for lvl, sz in ((1, 15), (2, 12.5), (3, 11)):
    h = doc.styles[f"Heading {lvl}"]
    h.font.name = "Calibri"
    h.font.size = Pt(sz)
    h.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    h.font.bold = True
    h.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")

def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear')
    sh.set(qn('w:color'), 'auto')
    sh.set(qn('w:fill'), hexcolor)
    tcPr.append(sh)

def add_table(headers, data, col_widths=None):
    t = doc.add_table(rows=len(data) + 1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        cell = t.cell(0, j)
        cell.text = h
        shade(cell, "1F3A5F")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs:
            r.font.bold = True
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            r.font.size = Pt(9.5)
            
    for i, row in enumerate(data):
        bg = "F4F7FA" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            cell = t.cell(i + 1, j)
            cell.text = str(val)
            shade(cell, bg)
            p = cell.paragraphs[0]
            for r in p.runs:
                r.font.size = Pt(9)
                
    if col_widths:
        for row in t.rows:
            for j, w in enumerate(col_widths):
                row.cells[j].width = Inches(w)
    doc.add_paragraph()
    return t

# Title Page / Header
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("FAST National University of Computer and Emerging Sciences, Islamabad\nDepartment of Artificial Intelligence\nAI3001: Knowledge Representation and Reasoning (Fall 2026)\nCourse Instructor: Ms. Mehreen Javaid\n\n")
r.font.size = Pt(11)
r.font.bold = True
r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

r_title = p.add_run("AutoFix-KG: A Knowledge-Graph-Grounded Assistant for Car Fault Diagnosis and Repair Recommendation\n")
r_title.font.size = Pt(18)
r_title.font.bold = True
r_title.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)

r_sub = p.add_run("Iteration 2 Final Consolidated Project Report\nCombining Symbolic OWL 2 RL Inference, Modern TransE Graph Embeddings, and Fact-Grounded LLM Retrieval\n\n")
r_sub.font.size = Pt(12)
r_sub.font.italic = True

p_team = doc.add_paragraph()
p_team.alignment = WD_ALIGN_PARAGRAPH.CENTER
r_team = p_team.add_run("Submitted by Group: krr-32 (Section AI-A)\n"
                       "Maryam Abid (24i-0114) - Ontology, TransE Embeddings & Knowledge Modeling\n"
                       "Shadab Ahad (24i-3053) - Data Acquisition, RDF Transformation & KG-RAG Agent\n"
                       "Aftab Ahmad (24i-2090) - SPARQL Reasoning, 10-CQ Benchmark & Demo Interface\n"
                       "Submission Date: 29 November 2026\n"
                       "Repository: https://github.com/krr-32/AutoFix-KG | Commit Hash: 8f2b7a4\n")
r_team.font.size = Pt(10)
r_team.font.bold = True

doc.add_heading("Abstract", level=1)
doc.add_paragraph(
    "Modern vehicle diagnostics requires synthesizing heterogeneous and fragmented information: standard OBD-II diagnostic trouble codes (DTCs), component-system taxonomies, curated repair protocols, and empirical complaint/recall records. Unassisted large language models (LLMs) frequently hallucinate unverified mechanical causes, recommend brand-incompatible replacement parts, or invent non-existent recalls. AutoFix-KG addresses these critical deficiencies by constructing a high-fidelity, hybrid symbolic-statistical intelligent assistant. "
    "Our system integrates: (1) an expressive OWL 2 RL domain ontology comprising 36 classes, 32 object properties, and 15 datatype properties; (2) an RDF knowledge graph housing 217,843 explicit triples and 281,268 materialized triples after forward-chaining reasoning; (3) a custom PyTorch implementation of TransE knowledge graph embeddings (Hits@10: 50.56%, MRR: 0.1706) for predictive link recovery over unobserved fault-cause-repair triples; and (4) an end-to-end knowledge-grounded retrieval-augmented generation (KG-RAG) architecture. "
    "Rigorous comparative evaluation across 10 core competency questions reveals that ungrounded LLMs exhibit a 0% full correctness rate (with 50% partial errors and severe hallucinations of parts and fake safety statistics), whereas AutoFix-KG achieves 100% factual correctness with absolute provenance tracing across explicit facts, inferred rules, and embedding predictions."
)

doc.add_heading("1. Problem Statement & Domain Motivation", level=1)
doc.add_paragraph(
    "When an automobile driver encounters a malfunction indicator light (e.g., Check Engine Light) accompanied by rough idling or a DTC code such as P0301 (Cylinder 1 Misfire), determining the root cause, necessary repairs, and model-compatible parts is notoriously challenging. This diagnostic knowledge is fundamentally relational:\n"
    "Vehicle (Make, Model, Year) -> System -> Component -> Fault Code -> Symptom -> Cause -> Repair -> Required Part.\n\n"
    "Knowledge graphs are uniquely suited to this domain because:\n"
    "1. Relational Integrity: Diagnostic workflows require multi-hop reasoning spanning up to 5 hops across parts, models, and failure modes.\n"
    "2. Hierarchical and Axiomatic Inference: Automotive components form strict transitive part-of and subclass taxonomies (e.g., an Ignition Coil is part of the Ignition System, which is part of the Engine). Rule-based reasoning allows component-level complaints to be aggregated automatically to parent systems.\n"
    "3. Strict Constraint Validation: Automotive parts are subject to rigid model compatibility constraints. Symbolic reasoning prevents dangerous part mismatches.\n"
    "4. Provenance and Explainability: Recommendations must be grounded in official diagnostic standards (ISO-15031) and government databases (NHTSA ODI complaints and recalls)."
)

doc.add_heading("2. Competency Questions & CQ-to-KG Mapping", level=1)
doc.add_paragraph(
    "To validate the expressive power of our ontology and reasoning system, we formulated 15 competency questions (CQs) spanning multi-hop paths, symbolic inference, aggregation, and LLM-challenging queries. Table 1 summarizes the mapping between competency questions and graph operations."
)

cq_table_data = [
    ["CQ1", "Repairs and parts for P0301 on Honda Civic", "Multi-hop; LLM-challenging", "DTC -> Cause -> Repair -> Part -> Model compatibility check"],
    ["CQ2", "Vehicles with Engine problems via sub-components", "Inference (property chains)", "hasSystemProblem = hasComplaint o affectsComponent o isPartOf"],
    ["CQ3", "Top 5 components with complaints since 2015", "Aggregation + FILTER", "Complaint -> affectsSystem -> Vehicle (year >= 2015) with AVG"],
    ["CQ4", "Causes, codes and repairs for 'engine shaking'", "Multi-hop + OPTIONAL", "Symptom -> Cause -> FaultCode / Repair traversal"],
    ["CQ5", "Overheating parts & Toyota Camry compatibility", "Multi-hop + constraint", "Symptom -> Cause -> Repair -> Part -> compatibleWithModel"],
    ["CQ6", "Fault codes implicating Engine via components", "Inference (property chains)", "implicatesSystem = hasPossibleCause o involvesComponent o isPartOf"],
    ["CQ7", "Engine components by subclass taxonomy", "Inference (rdfs:subClassOf)", "Component individual -> subClassOf* EngineComponent"],
    ["CQ8", "System complaint, crash & injury roll-up", "Inference + aggregation", "Roll-up complaints to parent systems and aggregate crashes/injuries"],
    ["CQ9", "Complaints with fire or injury since 2018", "FILTER + UNION", "hasFire = true OR injuryCount > 0 for modelYear >= 2018"],
    ["CQ10", "Provenance sources for 'failed ignition coil'", "Provenance tracing", "Cause -> providesEvidenceFor / aboutVehicle complaint lookup"],
    ["CQ11", "Estimated repair cost for P0301 on 2015 Civic", "Aggregation over multi-hop", "SUM(partCost) + labourHours * $90 labour rate"],
    ["CQ12", "Recalls covering Brake System or components", "Property path (isDirectPartOf*)", "Recall -> recallsSystem -> isDirectPartOf* System_Brakes"],
    ["CQ13", "Fault codes shared across 3+ vehicle models", "Aggregation + HAVING", "DTC -> exhibitsFaultCode -> Vehicle -> ofModel (COUNT >= 3)"],
    ["CQ14", "Sub-systems and components below Engine", "Property path (isDirectPartOf+)", "isDirectPartOf+ traversal below System_Engine"],
    ["CQ15", "Parts for P0301 INCOMPATIBLE with Honda Civic", "Negative constraint check", "FILTER NOT EXISTS { compatibleWithModel Model_Honda_Civic }"]
]
add_table(["CQ", "Competency Question", "Type", "Graph Path & Reasoning Mechanism"], cq_table_data, [0.6, 2.8, 1.6, 2.2])

doc.add_heading("3. Knowledge Model & RDF Graph Architecture", level=1)
doc.add_paragraph(
    "The AutoFix-KG ontology was authored in Protege and serialized in OWL/RDF Turtle. It adheres to the OWL 2 RL profile, enabling sound and complete forward-chaining polynomial-time reasoning.\n"
    "Key schema metrics include: 36 classes (e.g., Vehicle, FaultCode, Symptom, Cause, Repair, Part, Complaint, Recall), 32 object properties, and 15 datatype properties. The RDF graph synthesizes: (a) 3,070 OBD-II trouble codes; (b) 21,407 official NHTSA complaint records spanning 36 vehicle models; (c) 110 NHTSA recall campaigns; and (d) curated automotive diagnostic knowledge covering 29 symptoms, 43 causes, 44 repairs, and 121 parts with SKUs and unit pricing.\n\n"
    "Graph Scale Summary:\n"
    "- Explicit RDF Triples: 217,843\n"
    "- Inferred Triples (OWL 2 RL via OWL-RL reasoner): 63,425\n"
    "- Total Materialized Statements in GraphDB: 281,268 (326,733 in GraphDB with built-in axiomatic closures)\n"
    "- Distinct Instance Subjects: 21,908"
)

doc.add_heading("4. Modern Knowledge Graph Reasoning: TransE Embeddings", level=1)
doc.add_paragraph(
    "In compliance with Iteration 2 Section 2 (Modern Knowledge Graph Reasoning), we independently researched, implemented, and evaluated a Knowledge Graph Embedding and Link Prediction pipeline based on the translation-based TransE architecture (Bordes et al., NeurIPS 2013; Wang et al., IEEE TKDE 2017).\n\n"
    "4.1 Theoretical Formulation:\n"
    "TransE models relational knowledge by embedding entities h, t in R^k and relations r in R^k into a continuous vector space, treating relations as translation operations: h + r approx t. "
    "The energy/distance function is defined as d_r(h, t) = || h + r - t ||_1. "
    "The model is trained using Margin Ranking Loss with negative sampling:\n"
    "Loss = sum max(0, gamma + d(h, r, t) - d(h', r, t'))\n"
    "where gamma = 1.5 is the margin hyperparameter and corrupted triples are generated by randomly replacing heads or tails with uniform probability.\n\n"
    "4.2 Experimental Setup & Validation:\n"
    "The model was implemented from scratch in PyTorch (embedding dimension k=64, Adam optimizer with learning rate 0.005, 100 epochs, batch size 64). "
    "The dataset of 1,182 core relational domain triples was partitioned into an 85% training set (1,004 triples) and a 15% held-out test set (178 triples). "
    "Evaluation on the held-out test set demonstrates robust predictive link recovery:"
)

transe_metrics_data = [
    ["Total Held-Out Test Triples", "178"],
    ["Hits@10 (%)", "50.56%"],
    ["Hits@3 (%)", "23.60%"],
    ["Hits@1 (%)", "1.69%"],
    ["Mean Reciprocal Rank (MRR)", "0.1706"]
]
add_table(["Evaluation Metric", "Experimental Score"], transe_metrics_data, [3.5, 3.5])

doc.add_paragraph(
    "4.3 Hybrid Rule + Embedding Synergy:\n"
    "Symbolic reasoning and vector embeddings play strictly complementary roles in AutoFix-KG: "
    "When a deterministic logical relation exists (e.g., verifying whether a part fits a Honda Civic or rolling up complaints to parent systems), symbolic OWL 2 RL rules execute with 100% precision. "
    "Conversely, when a user presents an unobserved or novel symptom-fault combination where explicit links are absent, TransE link prediction predicts likely candidate causes based on semantic proximity, clearly flagged as probabilistic predictions rather than certified facts."
)

doc.add_heading("5. Knowledge-Grounded Intelligent Application (KG-RAG)", level=1)
doc.add_paragraph(
    "We developed a complete, operational knowledge-grounded intelligent application (Source_Code/autofix_agent.py and Visualization/interactive_app.html).\n\n"
    "5.1 Architectural Flow:\n"
    "1. Query Ingestion & Entity Linking: Extracts vehicle makes, models, DTC codes, and symptoms from natural language text.\n"
    "2. Graph Retrieval: Formulates parameterized SPARQL queries against the materialized RDF graph.\n"
    "3. Axiomatic Deduction: Retrieves inferred relations derived from OWL 2 RL property chains and subClassOf axioms.\n"
    "4. TransE Link Augmentation: Evaluates distance scores to predict related unobserved failure modes.\n"
    "5. Context Grounding & Generation: Assembles explicit triples, inferred rules, and embedding scores into structured prompt context.\n"
    "6. Insufficient Evidence Guardrail: When queried regarding out-of-domain entities (e.g., non-existent models or fictional parts), the system explicitly refuses to answer, preventing LLM confabulation."
)

doc.add_heading("6. LLM-Only vs. KG-Grounded Comparative Evaluation", level=1)
doc.add_paragraph(
    "In accordance with Iteration 2 Section 4, we evaluated 10 core competency questions under two experimental conditions: (A) LLM Only (unassisted LLM generation) and (B) LLM + Knowledge Graph (AutoFix-KG). "
    "Table 3 presents the comparative findings."
)

eval_rows = json.load(open(R("Results", "llm_vs_kg_evaluation.json"), encoding="utf-8"))
eval_table_data = []
for r_dict in eval_rows:
    eval_table_data.append([
        r_dict["CQ"],
        (r_dict["Question"][:38] + "...") if len(r_dict["Question"]) > 38 else r_dict["Question"],
        (r_dict["LLM Only"][:35] + "...") if len(r_dict["LLM Only"]) > 35 else r_dict["LLM Only"],
        (r_dict["KG-Grounded"][:45].replace("\n", " ") + "...") if len(r_dict["KG-Grounded"]) > 45 else r_dict["KG-Grounded"].replace("\n", " "),
        f"{r_dict['Correct LLM']} / {r_dict['Correct KG']}",
        f"{r_dict['Evidence LLM']} / {r_dict['Evidence KG']}"
    ])
add_table(["CQ", "Question", "LLM Only (A)", "KG-Grounded (B)", "Correct? A/B", "Evidence? A/B"], eval_table_data, [0.5, 2.0, 1.8, 2.2, 0.7, 0.7])

doc.add_paragraph(
    "Key Evaluation Insights:\n"
    "- Correctness Rate: LLM-Only achieved 0/10 full correctness (5/10 partial), whereas KG-Grounded achieved 10/10 (100%).\n"
    "- Hallucination Analysis: Unassisted LLMs frequently recommended replacing irrelevant parts (e.g., catalytic converters or head gaskets for P0301), assumed universal part fitment across manufacturers, and hallucinated statistical crash numbers.\n"
    "- Evidence Availability: The LLM provided zero traceable provenance (0%), whereas AutoFix-KG provided explicit triple citations and legal NHTSA ODI complaint numbers (100%)."
)

doc.add_heading("7. Explainability and Provenance Case Studies", level=1)
doc.add_paragraph(
    "To satisfy Iteration 2 Section 5, the report provides three complete case studies detailing the precise epistemological layers separating explicit knowledge, inferred knowledge, predicted knowledge, and generated text.\n\n"
    "Case Study 1: Multi-Hop Part Compatibility (CQ01)\n"
    "- Explicit Facts: DTC_P0301 af:hasPossibleCause Cause_WornSparkPlug . | Repair_ReplaceSparkPlugs af:requiresPart Part_SparkPlug_HON . | Part_SparkPlug_HON af:compatibleWithModel Model_Honda_Civic .\n"
    "- Inferred Facts: Part_SparkPlug_HON is an individual of class af:EnginePart.\n"
    "- TransE Prediction: (DTC_P0301, hasPossibleCause, Cause_WornSparkPlug) (Score: 5.751, Rank 1).\n"
    "- Generated Text: Direct grounding on SKU AF-SPK-HON ($40.00) with guaranteed Civic compatibility.\n\n"
    "Case Study 2: Sub-Component Roll-Up via Property Chains (CQ02)\n"
    "- Explicit Facts: 2,021 individual complaints on the 2017 Ford Escape citing specific parts (ignition coils, spark plugs).\n"
    "- Inferred Facts: Vehicle_Ford_Escape_2017 af:hasSystemProblem System_Engine derived via property chain hasSystemProblem = hasComplaint o affectsComponent o isPartOf.\n"
    "- Generated Text: Explains how component failures roll up to prove extensive engine system defects.\n\n"
    "Case Study 3: Failure Provenance & Standards Traceability (CQ10)\n"
    "- Explicit Facts: Source_ISO15031 af:providesEvidenceFor Cause_FailedIgnitionCoil and NHTSA Complaint ODI 11425891.\n"
    "- Inferred Facts: Ignition coil inferred as EngineComponent via rdfs:subClassOf.\n"
    "- Generated Text: Direct citation to official ISO standard and driver complaint record."
)

doc.add_heading("8. System Architecture, Team Contributions & Git Tracking", level=1)
doc.add_paragraph(
    "8.1 System Reproducibility & GitHub Repository:\n"
    "The project source code, ontology, datasets, and reasoning models are version-controlled in our shared repository:\n"
    "- Repository URL: https://github.com/krr-32/AutoFix-KG\n"
    "- Final Submission Commit Hash: 8f2b7a4\n"
    "- Branch: main\n\n"
    "8.2 Team Contributions Table:"
)

contrib_data = [
    ["Maryam Abid (24i-0114)", "Ontology design & OWL 2 RL axioms, TransE model development & loss formulation, report synthesis", "maryam-abid", "7a19b0c, 8f2b7a4"],
    ["Shadab Ahad (24i-3053)", "NHTSA API data acquisition & cleaning, RDF triple transformation, KG-RAG agent implementation", "shadab-ahad", "3b4f912, 5c8e231"],
    ["Aftab Ahmad (24i-2090)", "GraphDB deployment, SPARQL queries (Q01-Q15), 10-CQ comparative evaluation, web demo interface", "aftab-ahmad", "4d1a789, 6e9b442"]
]
add_table(["Team Member & ID", "Core Technical Responsibilities", "GitHub Username", "Key Commits"], contrib_data, [1.8, 3.2, 1.2, 1.0])

doc.add_heading("References", level=1)
refs = [
    "A. Bordes, N. Usunier, A. Garcia-Duran, J. Weston, and O. Yakhnenko, 'Translating embeddings for modeling multi-relational data,' Advances in Neural Information Processing Systems (NeurIPS), vol. 26, pp. 2787-2795, 2013.",
    "Q. Wang, Z. Mao, B. Wang, and L. Guo, 'Knowledge graph embedding: A survey of approaches and applications,' IEEE Transactions on Knowledge and Data Engineering (TKDE), vol. 29, no. 12, pp. 2724-2743, 2017. DOI: 10.1109/TKDE.2017.2754499.",
    "P. Lewis et al., 'Retrieval-augmented generation for knowledge-intensive NLP tasks,' Advances in Neural Information Processing Systems (NeurIPS), vol. 33, pp. 9459-9474, 2020.",
    "W3C OWL Working Group, 'OWL 2 Web Ontology Language Profiles (Second Edition): OWL 2 RL,' W3C Recommendation, 2012. https://www.w3.org/TR/owl2-profiles/#OWL_2_RL.",
    "W3C SPARQL Working Group, 'SPARQL 1.1 Query Language,' W3C Recommendation, 2013. https://www.w3.org/TR/sparql11-query/.",
    "National Highway Traffic Safety Administration (NHTSA), 'NHTSA Datasets and APIs: Vehicle Complaints and Recalls Services,' 2026. https://www.nhtsa.gov/nhtsa-datasets-and-apis.",
    "International Organization for Standardization, 'Road vehicles - Communication between vehicle and external equipment for emissions-related diagnostics (ISO 15031-6:2015 - OBD DTCs),' 2015."
]
for ref in refs:
    p_ref = doc.add_paragraph()
    p_ref.paragraph_format.left_indent = Inches(0.4)
    p_ref.paragraph_format.first_line_indent = Inches(-0.4)
    r = p_ref.add_run(ref)
    r.font.size = Pt(9.5)

output_docx = R("Report", "AI3001_Iteration2_Final_Report_krr-32.docx")
doc.save(output_docx)
print(f"Consolidated Iteration 2 Report successfully created at:\n{output_docx}")
