#!/usr/bin/env python3
"""
autofix_agent.py
Knowledge-Grounded Intelligent Application for AutoFix-KG.

Architecture:
User Question -> Entity & Intent Parser -> Graph Query / SPARQL & Symbolic Reasoning -> Grounded Context Builder -> Grounded Answer + Evidence
"""

import os, sys, re, json
import numpy as np
import torch
from rdflib import Graph, Namespace, URIRef, Literal

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KG_EXPLICIT_PATH = os.path.join(ROOT, "RDF_Knowledge_Graph", "autofix_kg.ttl")
KG_INFERRED_PATH = os.path.join(ROOT, "RDF_Knowledge_Graph", "autofix_kg_materialized.ttl")
SPARQL_DIR = os.path.join(ROOT, "SPARQL_Queries")
MODEL_DIR = os.path.join(ROOT, "Models")

AF = Namespace("http://autofix-kg.org/ontology#")
AFR = Namespace("http://autofix-kg.org/resource/")

class AutoFixKGAgent:
    def __init__(self, use_inferred=True):
        print("Initializing AutoFix-KG Agent...")
        self.kg = Graph()
        kg_file = KG_INFERRED_PATH if use_inferred and os.path.exists(KG_INFERRED_PATH) else KG_EXPLICIT_PATH
        print(f"Loading Knowledge Graph from {os.path.basename(kg_file)}...")
        self.kg.parse(kg_file, format="turtle")
        print(f"Graph loaded with {len(self.kg):,} triples.")
        
        # Load SPARQL query files
        self.sparql_queries = {}
        for f in os.listdir(SPARQL_DIR):
            if f.endswith(".rq"):
                q_id = f.split("_")[0]  # Q01, Q02, etc.
                with open(os.path.join(SPARQL_DIR, f), encoding="utf-8") as qf:
                    self.sparql_queries[q_id] = qf.read()
                    
        # Load TransE model for embedding-based link predictions
        self.transe_loaded = False
        vocab_path = os.path.join(MODEL_DIR, "vocab.json")
        model_path = os.path.join(MODEL_DIR, "transe_model.pt")
        if os.path.exists(vocab_path) and os.path.exists(model_path):
            try:
                from transe_reasoner import TransE
                with open(vocab_path) as f:
                    v = json.load(f)
                    self.e2id = v["entities"]
                    self.r2id = v["relations"]
                    self.id2e = {i: e for e, i in self.e2id.items()}
                    self.id2r = {i: r for r, i in self.r2id.items()}
                self.transe = TransE(len(self.e2id), len(self.r2id), embedding_dim=64, margin=1.5, norm=1)
                self.transe.load_state_dict(torch.load(model_path, map_location=torch.device('cpu')))
                self.transe.eval()
                self.transe_loaded = True
                print("TransE embedding model loaded successfully.")
            except Exception as e:
                print(f"Warning: Could not load TransE model: {e}")

    def query_sparql(self, query_str):
        """Execute a SPARQL query over the loaded knowledge graph."""
        res = self.kg.query(query_str)
        return res

    def answer_cq(self, cq_key):
        """Execute the exact SPARQL query for a given CQ (Q01 to Q15) and format results."""
        if cq_key not in self.sparql_queries:
            return {"error": f"Query {cq_key} not found."}
            
        q_str = self.sparql_queries[cq_key]
        res = self.kg.query(q_str)
        rows = []
        for r in res:
            row_dict = {}
            for var in res.vars:
                val = r[var]
                row_dict[str(var)] = str(val).split("/")[-1] if isinstance(val, URIRef) else str(val) if val is not None else ""
            rows.append(row_dict)
        return rows

    def answer_question(self, question):
        """Route natural language questions to appropriate graph queries and reasoning."""
        q_lower = question.lower()
        facts = []
        inferred_facts = []
        predicted_links = []
        
        # Route to respective Competency Queries based on question content
        if "p0301" in q_lower and ("repair" in q_lower or "part" in q_lower) and "civic" in q_lower and "not compatible" not in q_lower and "incompatible" not in q_lower and "cost" not in q_lower:
            rows = self.answer_cq("Q01")
            for r in rows:
                facts.append(f"Cause '{r['cause']}' fixed by repair '{r['repair']}', requiring part '{r['part']}' (SKU: {r['sku']}, Cost: ${float(r['costUSD']):.2f}) [Compatible with Honda Civic]")
            if self.transe_loaded:
                h_idx, r_idx = self.e2id.get("DTC_P0301"), self.r2id.get("hasPossibleCause")
                if h_idx is not None and r_idx is not None:
                    scores = self.transe.predict(h_idx, r_idx).detach().cpu().numpy()
                    for idx in np.argsort(scores)[:3]:
                        predicted_links.append(f"TransE Predicted Link: (DTC_P0301, hasPossibleCause, {self.id2e[idx]}) [Score: {scores[idx]:.3f}]")

        elif "engine system" in q_lower and ("problem" in q_lower or "affect" in q_lower or "sub-component" in q_lower or "ignition coil" in q_lower):
            rows = self.answer_cq("Q02")
            for r in rows[:8]:
                inferred_facts.append(f"Vehicle '{r['vehicle']}' has derived engine problem via sub-component/system hierarchy (Complaints: {r['engineComplaints']})")

        elif "top 5" in q_lower or "5 components" in q_lower or "most complaints" in q_lower:
            rows = self.answer_cq("Q03")
            for r in rows:
                facts.append(f"System/Component '{r['component']}': {r['complaints']} complaints (Avg Crashes: {r['avgCrashes']}, Avg Injuries: {r['avgInjuries']})")

        elif "shaking" in q_lower or "engine shaking" in q_lower:
            rows = self.answer_cq("Q04")
            for r in rows:
                fc = f"Linked Code: {r.get('faultCodes', 'None')}" if 'faultCodes' in r else ""
                rep = f"Repair: {r.get('repairs', 'None')}" if 'repairs' in r else ""
                facts.append(f"Cause '{r['cause']}' -> {fc} -> {rep}")

        elif "overheating" in q_lower or ("camry" in q_lower and "part" in q_lower):
            rows = self.answer_cq("Q05")
            for r in rows[:10]:
                compat = "Compatible with Camry" if r['compatibleWithCamry'] == 'true' else "NOT compatible with Camry"
                facts.append(f"Cause '{r['cause']}' -> Part '{r['part']}' (SKU: {r['sku']}) : {compat}")

        elif "implicate" in q_lower and "engine" in q_lower:
            rows = self.answer_cq("Q06")
            for r in rows[:8]:
                inferred_facts.append(f"Fault code {r['code']} ('{r['description']}') implicates Engine system via {r['implicatedComponents']} component causes.")

        elif "engine components" in q_lower and ("class" in q_lower or "subclass" in q_lower):
            rows = self.answer_cq("Q07")
            for r in rows[:8]:
                inferred_facts.append(f"Component '{r['component']}' inferred as EngineComponent through subClassOf axiom (Direct Class: {r['specificClass']})")

        elif "roll up" in q_lower or "crashes and injuries" in q_lower or "per vehicle system" in q_lower:
            rows = self.answer_cq("Q08")
            for r in rows[:6]:
                inferred_facts.append(f"System '{r['system']}': {r['complaints']} total complaints, {r['totalCrashes']} crashes, {r['totalInjuries']} injuries (rolled up)")

        elif "fire" in q_lower or "injury" in q_lower:
            rows = self.answer_cq("Q09")
            for r in rows[:6]:
                facts.append(f"Complaint {r['complaint']} for {r['vehicle']} on {r['component']} reported {r['reason']}")

        elif "ignition coil" in q_lower and "evidence" in q_lower or "support" in q_lower:
            rows = self.answer_cq("Q10")
            for r in rows:
                facts.append(f"Provenance Evidence: [{r['kind']}] {r['evidence']} - {r['detail']}")

        elif "cost" in q_lower or "labour" in q_lower or "estimate" in q_lower:
            rows = self.answer_cq("Q11")
            for r in rows:
                facts.append(f"Repair '{r['repair']}' for '{r['cause']}': Parts: ${float(r['partsUSD']):.2f}, Labour: {r['labourHours']}h @ $90/h -> Total Estimate: ${float(r['estimateUSD']):.2f}")

        elif "brake" in q_lower and "recall" in q_lower:
            rows = self.answer_cq("Q12")
            for r in rows[:6]:
                rem = f"Remedy: {r['remedy']}" if r.get('remedy') else "No remedy specified"
                facts.append(f"Recall {r['recall']} on {r['recalledItem']} affecting {r['vehicle']} ({rem})")

        elif "three different models" in q_lower or "shared" in q_lower:
            rows = self.answer_cq("Q13")
            for r in rows:
                facts.append(f"Fault Code {r['code']} ('{r['description']}'): Shared across {r['models']} models ({r['vehicles']} vehicles)")

        elif "below the engine" in q_lower or "hierarchy" in q_lower:
            rows = self.answer_cq("Q14")
            for r in rows[:8]:
                facts.append(f"Element '{r['element']}' is part of parent '{r['parent']}' (under Engine hierarchy)")

        elif "not compatible" in q_lower or "incompatible" in q_lower:
            rows = self.answer_cq("Q15")
            for r in rows:
                facts.append(f"Repair '{r['repair']}' uses part '{r['part']}' (SKU: {r['sku']}) which is INCOMPATIBLE with Honda Civic.")

        # Check evidence availability
        has_evidence = bool(facts or inferred_facts or predicted_links)
        
        if not has_evidence:
            ans = (
                "Based on the AutoFix-KG Knowledge Graph, there is insufficient evidence to answer your question. "
                "The graph contains no verified triples or inferred axioms matching the queried entities. "
                "I will not invent or extrapolate ungrounded automotive repair facts."
            )
            return {
                "question": question,
                "answer": ans,
                "has_evidence": False,
                "explicit_facts": [],
                "inferred_facts": [],
                "predicted_links": []
            }
            
        lines = []
        if facts:
            lines.append("According to verified knowledge in AutoFix-KG:")
            for f in facts:
                lines.append(f"- {f}")
        if inferred_facts:
            lines.append("\nLogically inferred facts (via OWL 2 RL rules and property chains):")
            for f in inferred_facts:
                lines.append(f"- {f}")
        if predicted_links:
            lines.append("\nModern KG Reasoning Predictions (TransE link prediction, not confirmed facts):")
            for f in predicted_links:
                lines.append(f"- {f}")
                
        return {
            "question": question,
            "answer": "\n".join(lines),
            "has_evidence": True,
            "explicit_facts": facts,
            "inferred_facts": inferred_facts,
            "predicted_links": predicted_links
        }

if __name__ == "__main__":
    agent = AutoFixKGAgent(use_inferred=True)
    q = "Which repairs and required parts fix the causes of fault code P0301 on a Honda Civic?"
    print("\nQuestion:", q)
    res = agent.answer_question(q)
    print("\nAnswer:\n" + res["answer"])
