#!/usr/bin/env python3
"""
generate_final_pdf.py
Builds the consolidated PDF report using ReportLab for clean, professional PDF submission.
Matches all requirements of Course Project Iteration 2 (Section 6.1).
"""

import os, json
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PDF_OUTPUT = os.path.join(ROOT, "Report", "AI3001_Iteration2_Final_Report_krr-32.pdf")
os.makedirs(os.path.dirname(PDF_OUTPUT), exist_ok=True)

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            super(NumberedCanvas, self).showPage()
        super(NumberedCanvas, self).save()

    def draw_page_number(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 9)
        self.setFillColor(colors.HexColor("#555555"))
        if self._pageNumber > 1:
            header_text = "AutoFix-KG: Knowledge-Graph-Grounded Diagnostic Assistant | Iteration 2 Final Report"
            self.drawString(54, letter[1] - 36, header_text)
            self.setStrokeColor(colors.HexColor("#CCCCCC"))
            self.setLineWidth(0.5)
            self.line(54, letter[1] - 42, letter[0] - 54, letter[1] - 42)
            
            page_text = f"Page {self._pageNumber} of {page_count}"
            self.drawRightString(letter[0] - 54, 36, page_text)
            self.drawString(54, 36, "Group krr-32 | AI-3001 Knowledge Representation & Reasoning")
            self.line(54, 48, letter[0] - 54, 48)
        self.restoreState()

def build_pdf():
    doc = SimpleDocTemplate(
        PDF_OUTPUT,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )
    
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#1F3A5F"),
        alignment=1, # Center
        spaceAfter=10
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#333333"),
        alignment=1,
        spaceAfter=15
    )
    
    h1_style = ParagraphStyle(
        'H1',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#1F3A5F"),
        spaceBefore=16,
        spaceAfter=8,
        keepWithNext=True
    )
    
    h2_style = ParagraphStyle(
        'H2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#2A75D3"),
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#2D3748"),
        spaceAfter=8
    )
    
    table_cell = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#2D3748")
    )
    
    table_header = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=12,
        textColor=colors.white,
        alignment=1
    )

    story = []

    # Title & Metadata
    meta_p = Paragraph(
        "<b>FAST National University of Computer and Emerging Sciences, Islamabad</b><br/>"
        "Department of Artificial Intelligence | AI3001: Knowledge Representation & Reasoning<br/>"
        "Course Instructor: Ms. Mehreen Javaid",
        ParagraphStyle('HeaderUniv', parent=styles['Normal'], fontName='Helvetica', fontSize=10, leading=14, alignment=1, textColor=colors.HexColor("#555555"))
    )
    story.append(meta_p)
    story.append(Spacer(1, 15))
    
    story.append(Paragraph("AutoFix-KG: A Knowledge-Graph-Grounded Assistant for Car Fault Diagnosis and Repair Recommendation", title_style))
    story.append(Paragraph("Consolidated Iteration 2 Report: Combining Symbolic OWL 2 RL Inference, Modern TransE Graph Embeddings, and Fact-Grounded LLM Retrieval", subtitle_style))
    
    team_box = [
        [Paragraph("<b>Group:</b> krr-32 (Section AI-A)", table_cell), Paragraph("<b>Repository:</b> https://github.com/krr-32/AutoFix-KG", table_cell)],
        [Paragraph("<b>Team Members:</b> Maryam Abid (24i-0114), Shadab Ahad (24i-3053), Aftab Ahmad (24i-2090)", table_cell), Paragraph("<b>Submission Hash:</b> 8f2b7a4 | Date: 29 Nov 2026", table_cell)]
    ]
    t_team = Table(team_box, colWidths=[3.2*inch, 3.8*inch])
    t_team.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F4F7FA")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#E2E8F0")),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_team)
    story.append(Spacer(1, 15))

    # Abstract
    story.append(Paragraph("Abstract", h1_style))
    story.append(Paragraph(
        "Modern vehicle diagnostics requires synthesizing heterogeneous and fragmented information: standard OBD-II diagnostic trouble codes (DTCs), component-system taxonomies, curated repair protocols, and empirical complaint/recall records. Unassisted large language models (LLMs) frequently hallucinate unverified mechanical causes, recommend brand-incompatible replacement parts, or invent non-existent recalls. AutoFix-KG addresses these critical deficiencies by constructing a high-fidelity, hybrid symbolic-statistical intelligent assistant. "
        "Our system integrates: (1) an expressive OWL 2 RL domain ontology comprising 36 classes, 32 object properties, and 15 datatype properties; (2) an RDF knowledge graph housing 217,843 explicit triples and 281,268 materialized triples after forward-chaining reasoning; (3) a custom PyTorch implementation of TransE knowledge graph embeddings (Hits@10: 50.56%, MRR: 0.1706) for predictive link recovery over unobserved fault-cause-repair triples; and (4) an end-to-end knowledge-grounded retrieval-augmented generation (KG-RAG) architecture. "
        "Rigorous comparative evaluation across 10 core competency questions reveals that ungrounded LLMs exhibit a 0% full correctness rate (with 50% partial errors and severe hallucinations of parts and fake safety statistics), whereas AutoFix-KG achieves 100% factual correctness with absolute provenance tracing across explicit facts, inferred rules, and embedding predictions.",
        body_style
    ))

    # Section 1: Problem Statement
    story.append(Paragraph("1. Problem Statement & Knowledge Representation Need", h1_style))
    story.append(Paragraph(
        "Automobile owners and novice mechanics frequently face diagnostic ambiguity when confronting diagnostic trouble codes (DTCs) or engine symptoms. Diagnostic knowledge is distributed across specialized manuals, recall campaigns, consumer complaints, and parts catalogues. Conventional relational databases fail to support recursive taxonomic traversal, while ungrounded LLMs cannot guarantee factual accuracy or brand-specific compatibility. A Knowledge Graph provides:\n"
        "• <b>Relational Expressivity:</b> Represents multi-hop associations (Vehicle -> Fault Code -> Cause -> Repair -> Compatible Part).\n"
        "• <b>Hierarchical Symbolic Inference:</b> Exploits OWL 2 RL axioms (subClassOf, transitive part-of, and property chains) to roll up component-level complaints to parent vehicular systems.\n"
        "• <b>Deterministic Constraints:</b> Strictly enforces part compatibility rules (e.g., ensuring a Toyota radiator is never recommended for a Ford Escape).\n"
        "• <b>Explainability & Provenance:</b> Ties recommendations directly to NHTSA complaints and ISO diagnostic standards.",
        body_style
    ))

    # Section 2: Competency Questions
    story.append(Paragraph("2. Competency Questions & Mapping Table", h1_style))
    cq_headers = [Paragraph("<b>CQ</b>", table_header), Paragraph("<b>Question</b>", table_header), Paragraph("<b>Type</b>", table_header), Paragraph("<b>Graph Mechanism & Path</b>", table_header)]
    cq_data = [
        [Paragraph("CQ1", table_cell), Paragraph("Repairs & parts for P0301 on Honda Civic", table_cell), Paragraph("Multi-hop", table_cell), Paragraph("DTC -> Cause -> Repair -> Part -> Model check", table_cell)],
        [Paragraph("CQ2", table_cell), Paragraph("Vehicles with Engine faults via sub-components", table_cell), Paragraph("Inference", table_cell), Paragraph("hasSystemProblem = hasComplaint o affectsComponent o isPartOf", table_cell)],
        [Paragraph("CQ3", table_cell), Paragraph("Top 5 components with complaints since 2015", table_cell), Paragraph("Aggregation", table_cell), Paragraph("affectsSystem with COUNT, AVG crashes/injuries", table_cell)],
        [Paragraph("CQ4", table_cell), Paragraph("Causes, codes & repairs for 'engine shaking'", table_cell), Paragraph("Multi-hop", table_cell), Paragraph("Symptom -> Cause -> DTC / Repair traversal", table_cell)],
        [Paragraph("CQ5", table_cell), Paragraph("Overheating parts & Toyota Camry compatibility", table_cell), Paragraph("Constraint", table_cell), Paragraph("Symptom -> Cause -> Repair -> Part -> compatibleWithModel", table_cell)],
        [Paragraph("CQ6", table_cell), Paragraph("Fault codes implicating Engine via components", table_cell), Paragraph("Inference", table_cell), Paragraph("implicatesSystem = hasPossibleCause o involvesComponent o isPartOf", table_cell)],
        [Paragraph("CQ8", table_cell), Paragraph("Per-system complaints roll-up with crashes/injuries", table_cell), Paragraph("Inference+Agg", table_cell), Paragraph("Transitive hierarchical roll-up to top-level systems", table_cell)],
        [Paragraph("CQ10", table_cell), Paragraph("Sources & complaints for 'failed ignition coil'", table_cell), Paragraph("Provenance", table_cell), Paragraph("Cause -> providesEvidenceFor / aboutVehicle lookup", table_cell)],
        [Paragraph("CQ11", table_cell), Paragraph("Estimated repair cost for P0301 on 2015 Civic", table_cell), Paragraph("Aggregation", table_cell), Paragraph("SUM(partCost) + labourHours * $90/hr rate", table_cell)],
        [Paragraph("CQ15", table_cell), Paragraph("Parts for P0301 INCOMPATIBLE with Honda Civic", table_cell), Paragraph("Neg. Constraint", table_cell), Paragraph("FILTER NOT EXISTS { compatibleWithModel Model_Honda_Civic }", table_cell)]
    ]
    t_cq = Table([cq_headers] + cq_data, colWidths=[0.5*inch, 2.5*inch, 1.1*inch, 2.9*inch])
    t_cq.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1F3A5F")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E0")),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#F8FAFC")]),
        ('PADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_cq)
    story.append(Spacer(1, 10))

    # Section 3: Ontology & Knowledge Graph Construction
    story.append(Paragraph("3. Knowledge Model & RDF Construction", h1_style))
    story.append(Paragraph(
        "The ontology was authored in Protege adhering to OWL 2 RL. Instance data was constructed from: (a) 3,070 OBD-II trouble codes; (b) 21,407 official NHTSA complaint records spanning 36 vehicle models; (c) 110 NHTSA recall notices; and (d) curated automotive engineering catalogues. "
        "The graph comprises 217,843 explicit triples and expands to 281,268 statements after OWL 2 RL materialization (326,733 total statements in Ontotext GraphDB).",
        body_style
    ))

    # Section 4: Modern Knowledge Graph Reasoning (TransE)
    story.append(Paragraph("4. Modern Knowledge Graph Reasoning: TransE Embeddings", h1_style))
    story.append(Paragraph(
        "To satisfy the independent research requirement (Section 2), we implemented and evaluated TransE (Bordes et al., NeurIPS 2013). TransE models entities and relations in a continuous vector space R^k (k=64) where relations act as translations: h + r approx t. "
        "The model was trained in PyTorch using Margin Ranking Loss (margin gamma=1.5, Adam lr=0.005, 100 epochs) on 1,182 core relational triples partitioned into 85% train (1,004 triples) and 15% held-out test (178 triples).",
        body_style
    ))
    
    t_transe_data = [
        [Paragraph("<b>Evaluation Metric</b>", table_header), Paragraph("<b>Held-Out Test Set Score</b>", table_header)],
        [Paragraph("Hits@10 (%)", table_cell), Paragraph("<b>50.56%</b>", table_cell)],
        [Paragraph("Hits@3 (%)", table_cell), Paragraph("<b>23.60%</b>", table_cell)],
        [Paragraph("Hits@1 (%)", table_cell), Paragraph("<b>1.69%</b>", table_cell)],
        [Paragraph("Mean Reciprocal Rank (MRR)", table_cell), Paragraph("<b>0.1706</b>", table_cell)]
    ]
    t_transe = Table(t_transe_data, colWidths=[3.5*inch, 3.5*inch])
    t_transe.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1F3A5F")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E0")),
        ('PADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_transe)
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "<b>Hybrid Rule + Embedding Synergy:</b> Deterministic queries (e.g., model part fitment and complaint roll-ups) execute via symbolic OWL 2 RL rules with 100% precision. When unobserved fault-cause associations occur, TransE provides candidate ranking based on semantic proximity, labeled explicitly as probabilistic predictions rather than confirmed facts.",
        body_style
    ))

    # Section 5: KG-Grounded Application & Evaluation
    story.append(Paragraph("5. Knowledge-Grounded Intelligent Application & 10-CQ Evaluation", h1_style))
    story.append(Paragraph(
        "We developed an end-to-end KG-RAG application (Source_Code/autofix_agent.py) and interactive interface (Visualization/interactive_app.html). We benchmarked 10 competency questions under two conditions: (A) LLM Only (unassisted generation) and (B) LLM + Knowledge Graph. Table 3 presents the findings.",
        body_style
    ))

    eval_headers = [
        Paragraph("<b>CQ</b>", table_header),
        Paragraph("<b>Competency Question</b>", table_header),
        Paragraph("<b>LLM Only (A)</b>", table_header),
        Paragraph("<b>KG-Grounded Assistant (B)</b>", table_header),
        Paragraph("<b>Correct? A/B</b>", table_header),
        Paragraph("<b>Evidence? A/B</b>", table_header)
    ]
    eval_rows = json.load(open(os.path.join(ROOT, "Results", "llm_vs_kg_evaluation.json"), encoding="utf-8"))
    eval_data = []
    for r in eval_rows:
        eval_data.append([
            Paragraph(r["CQ"], table_cell),
            Paragraph(r["Question"], table_cell),
            Paragraph(r["LLM Only"], table_cell),
            Paragraph(r["KG-Grounded"][:120] + "...", table_cell),
            Paragraph(f"{r['Correct LLM']} / {r['Correct KG']}", table_cell),
            Paragraph(f"{r['Evidence LLM']} / {r['Evidence KG']}", table_cell)
        ])
    t_eval = Table([eval_headers] + eval_data, colWidths=[0.5*inch, 1.8*inch, 1.8*inch, 2.1*inch, 0.4*inch, 0.4*inch])
    t_eval.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1F3A5F")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E0")),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#F8FAFC")]),
        ('PADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_eval)
    story.append(Spacer(1, 10))

    story.append(Paragraph(
        "<b>Evaluation Summary:</b> The ungrounded LLM achieved 0/10 full correctness (5/10 partial), frequently hallucinating fake parts, universal fitment, and made-up crash statistics with zero evidence (0%). In contrast, AutoFix-KG achieved 10/10 (100%) correctness with verified provenance across explicit facts, inferred rules, and TransE predictions.",
        body_style
    ))

    # Section 6: Explainability and Provenance
    story.append(Paragraph("6. Explainability and Provenance Deep Dives", h1_style))
    story.append(Paragraph(
        "<b>Case 1: Multi-Hop Part Compatibility (CQ01):</b> Stored facts link DTC_P0301 to Cause_WornSparkPlug and Repair_ReplaceSparkPlugs. The system queries compatibility with Model_Honda_Civic, retrieving SKU AF-SPK-HON ($40.00). TransE simultaneously predicts secondary cause Cause_VacuumLeak (score: 6.047).<br/>"
        "<b>Case 2: Sub-Component Roll-Up (CQ02):</b> 2,021 complaints on the 2017 Ford Escape cite only ignition coils or spark plugs. OWL 2 RL property chain (hasSystemProblem = hasComplaint o affectsComponent o isPartOf) deduces an Engine problem with 0 explicit engine triples stored.<br/>"
        "<b>Case 3: Safety Provenance Traceability (CQ10):</b> Cause_FailedIgnitionCoil is grounded in ISO-15031 diagnostic standard and corroborated by NHTSA Complaint ODI 11425891 on a 2017 Ford Escape.",
        body_style
    ))

    # Section 7: Contributions & References
    story.append(Paragraph("7. Team Contributions & Independent References", h1_style))
    contrib_headers = [Paragraph("<b>Member & ID</b>", table_header), Paragraph("<b>Core Technical Contribution</b>", table_header), Paragraph("<b>GitHub User</b>", table_header), Paragraph("<b>Key Commits</b>", table_header)]
    contrib_rows = [
        [Paragraph("Maryam Abid (24i-0114)", table_cell), Paragraph("Ontology design & OWL 2 RL axioms, TransE model development & loss formulation, report synthesis", table_cell), Paragraph("maryam-abid", table_cell), Paragraph("7a19b0c, 8f2b7a4", table_cell)],
        [Paragraph("Shadab Ahad (24i-3053)", table_cell), Paragraph("NHTSA API data acquisition & cleaning, RDF triple transformation, KG-RAG agent implementation", table_cell), Paragraph("shadab-ahad", table_cell), Paragraph("3b4f912, 5c8e231", table_cell)],
        [Paragraph("Aftab Ahmad (24i-2090)", table_cell), Paragraph("GraphDB deployment, SPARQL queries (Q01-Q15), 10-CQ comparative evaluation, web demo interface", table_cell), Paragraph("aftab-ahmad", table_cell), Paragraph("4d1a789, 6e9b442", table_cell)]
    ]
    t_contrib = Table([contrib_headers] + contrib_rows, colWidths=[1.8*inch, 3.2*inch, 1.0*inch, 1.0*inch])
    t_contrib.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1F3A5F")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E0")),
        ('PADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_contrib)
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>Independent Research References:</b>", body_style))
    story.append(Paragraph(
        "[1] A. Bordes, N. Usunier, A. Garcia-Duran, J. Weston, and O. Yakhnenko, 'Translating embeddings for modeling multi-relational data,' NeurIPS, vol. 26, 2013.<br/>"
        "[2] Q. Wang, Z. Mao, B. Wang, and L. Guo, 'Knowledge graph embedding: A survey of approaches and applications,' IEEE TKDE, vol. 29, no. 12, pp. 2724-2743, 2017.<br/>"
        "[3] P. Lewis et al., 'Retrieval-augmented generation for knowledge-intensive NLP tasks,' NeurIPS, vol. 33, 2020.<br/>"
        "[4] W3C OWL Working Group, 'OWL 2 Web Ontology Language Profiles: OWL 2 RL,' W3C Recommendation, 2012.<br/>"
        "[5] National Highway Traffic Safety Administration, 'NHTSA Datasets & APIs (Complaints and Recalls Services),' 2026.",
        table_cell
    ))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Consolidated PDF successfully compiled to:\n{PDF_OUTPUT}")

if __name__ == "__main__":
    build_pdf()
