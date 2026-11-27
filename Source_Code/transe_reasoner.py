#!/usr/bin/env python3
"""
transe_reasoner.py
Independent research implementation of TransE Knowledge Graph Embedding & Link Prediction.
References:
- Bordes et al., "Translating Embeddings for Modeling Multi-relational Data", NeurIPS 2013.
- Wang et al., "Knowledge Graph Embedding: A Survey of Approaches and Applications", IEEE TKDE 2017.
"""

import os, random, json
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from rdflib import Graph, URIRef

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KG_PATH = os.path.join(ROOT, "RDF_Knowledge_Graph", "autofix_kg.ttl")
MODEL_DIR = os.path.join(ROOT, "Models")
RESULTS_DIR = os.path.join(ROOT, "Results")
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(RESULTS_DIR, exist_ok=True)

# Set seeds for exact reproducibility
torch.manual_seed(42)
np.random.seed(42)
random.seed(42)

CORE_RELATIONS = [
    'exhibitsFaultCode',
    'hasPossibleCause',
    'isFixedBy',
    'requiresPart',
    'producesSymptom',
    'manifestsAs',
    'involvesComponent',
    'isDirectPartOf',
    'compatibleWithModel',
    'replacesComponent',
    'recallsSystem'
]

def load_graph():
    print(f"Loading RDF knowledge graph from {KG_PATH}...")
    g = Graph()
    g.parse(KG_PATH, format="turtle")
    triples = []
    for s, p, o in g:
        p_str = str(p).split("#")[-1]
        if p_str in CORE_RELATIONS and isinstance(s, URIRef) and isinstance(o, URIRef):
            s_name = str(s).split("/")[-1]
            o_name = str(o).split("/")[-1]
            triples.append((s_name, p_str, o_name))
    triples = sorted(list(set(triples)))
    print(f"Extracted {len(triples)} core relational triples across {len(CORE_RELATIONS)} relations.")
    return triples

class TransE(nn.Module):
    def __init__(self, num_entities, num_relations, embedding_dim=64, margin=1.0, norm=1):
        super(TransE, self).__init__()
        self.embedding_dim = embedding_dim
        self.margin = margin
        self.norm = norm
        
        self.entity_embeddings = nn.Embedding(num_entities, embedding_dim)
        self.relation_embeddings = nn.Embedding(num_relations, embedding_dim)
        
        # Xavier uniform initialization
        nn.init.xavier_uniform_(self.entity_embeddings.weight.data)
        nn.init.xavier_uniform_(self.relation_embeddings.weight.data)
        
        # Normalize relations
        self.relation_embeddings.weight.data = nn.functional.normalize(
            self.relation_embeddings.weight.data, p=2, dim=1
        )

    def forward(self, heads, relations, tails):
        h = self.entity_embeddings(heads)
        r = self.relation_embeddings(relations)
        t = self.entity_embeddings(tails)
        
        # Normalize entity vectors to unit sphere as per Bordes et al.
        h = nn.functional.normalize(h, p=2, dim=-1)
        t = nn.functional.normalize(t, p=2, dim=-1)
        
        # Distance score: || h + r - t ||
        score = torch.norm(h + r - t, p=self.norm, dim=-1)
        return score

    def predict(self, head_idx, rel_idx):
        """Rank all possible tails for a given (head, relation) query"""
        h = self.entity_embeddings(torch.tensor([head_idx]))
        r = self.relation_embeddings(torch.tensor([rel_idx]))
        all_t = self.entity_embeddings.weight
        
        h = nn.functional.normalize(h, p=2, dim=-1)
        all_t = nn.functional.normalize(all_t, p=2, dim=-1)
        
        scores = torch.norm(h + r - all_t, p=self.norm, dim=-1)
        return scores

def train_and_evaluate():
    triples = load_graph()
    
    entities = sorted(list(set([t[0] for t in triples] + [t[2] for t in triples])))
    relations = sorted(list(set([t[1] for t in triples])))
    
    e2id = {e: i for i, e in enumerate(entities)}
    r2id = {r: i for i, r in enumerate(relations)}
    id2e = {i: e for e, i in e2id.items()}
    id2r = {i: r for r, i in r2id.items()}
    
    # Save vocab mappings
    with open(os.path.join(MODEL_DIR, "vocab.json"), "w") as f:
        json.dump({"entities": e2id, "relations": r2id}, f, indent=2)
        
    random.shuffle(triples)
    split_idx = int(len(triples) * 0.85)
    train_triples = triples[:split_idx]
    test_triples = triples[split_idx:]
    
    print(f"Train triples: {len(train_triples)}, Test (held-out) triples: {len(test_triples)}")
    
    model = TransE(len(entities), len(relations), embedding_dim=64, margin=1.5, norm=1)
    optimizer = optim.Adam(model.parameters(), lr=0.005)
    criterion = nn.MarginRankingLoss(margin=1.5)
    
    train_data = [(e2id[h], r2id[r], e2id[t]) for h, r, t in train_triples]
    
    print("Training TransE embedding model (100 epochs)...")
    epochs = 100
    batch_size = 64
    
    for epoch in range(epochs):
        model.train()
        total_loss = 0.0
        random.shuffle(train_data)
        
        for i in range(0, len(train_data), batch_size):
            batch = train_data[i:i+batch_size]
            heads = torch.tensor([b[0] for b in batch], dtype=torch.long)
            rels = torch.tensor([b[1] for b in batch], dtype=torch.long)
            tails = torch.tensor([b[2] for b in batch], dtype=torch.long)
            
            # Negative sampling: corrupt tail or head with 50% probability
            corrupted_tails = tails.clone()
            corrupted_heads = heads.clone()
            for j in range(len(batch)):
                if random.random() < 0.5:
                    corrupted_tails[j] = random.randint(0, len(entities) - 1)
                else:
                    corrupted_heads[j] = random.randint(0, len(entities) - 1)
                    
            pos_scores = model(heads, rels, tails)
            neg_scores = model(corrupted_heads, rels, corrupted_tails)
            
            target = torch.full((len(batch),), -1.0)
            loss = criterion(pos_scores, neg_scores, target)
            
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
            
        if (epoch + 1) % 25 == 0:
            print(f"  Epoch {epoch+1:3d}/{epochs} - Loss: {total_loss:.4f}")
            
    torch.save(model.state_dict(), os.path.join(MODEL_DIR, "transe_model.pt"))
    print("Model saved successfully.")
    
    # Evaluate Link Prediction on Test Triples
    print("\n--- Evaluating Link Prediction on Held-Out Test Set ---")
    model.eval()
    hits_at_1 = 0
    hits_at_3 = 0
    hits_at_10 = 0
    mrr = 0.0
    
    with torch.no_grad():
        for h, r, t in test_triples:
            h_idx, r_idx, t_idx = e2id[h], r2id[r], e2id[t]
            scores = model.predict(h_idx, r_idx).cpu().numpy()
            
            # Rank tails (lower score = higher rank)
            ranked_indices = np.argsort(scores)
            rank = np.where(ranked_indices == t_idx)[0][0] + 1
            
            mrr += 1.0 / rank
            if rank <= 1: hits_at_1 += 1
            if rank <= 3: hits_at_3 += 1
            if rank <= 10: hits_at_10 += 1
            
    n_test = len(test_triples)
    metrics = {
        "Total Test Triples": n_test,
        "Hits@1": hits_at_1 / n_test,
        "Hits@3": hits_at_3 / n_test,
        "Hits@10": hits_at_10 / n_test,
        "Mean Reciprocal Rank (MRR)": mrr / n_test
    }
    
    print(f"Results on {n_test} held-out relational facts:")
    for k, v in metrics.items():
        if isinstance(v, float):
            print(f"  {k}: {v*100:.2f}%" if "Hits" in k else f"  {k}: {v:.4f}")
        else:
            print(f"  {k}: {v}")
            
    with open(os.path.join(RESULTS_DIR, "transe_evaluation.json"), "w") as f:
        json.dump(metrics, f, indent=2)
        
    # Generate Sample Qualitative Predictions for Automotive Faults
    print("\n--- Qualitative Link Prediction Demonstrations ---")
    demo_queries = [
        ("DTC_P0301", "hasPossibleCause", "Cause_WornSparkPlug"),
        ("Cause_WornSparkPlug", "isFixedBy", "Repair_ReplaceSparkPlugs"),
        ("Repair_ReplaceSparkPlugs", "requiresPart", "Part_SparkPlug_HON"),
        ("DTC_P0420", "hasPossibleCause", "Cause_DegradedCatalyst"),
        ("Symptom_EngineShaking", "manifestsAs", "DTC_P0301")
    ]
    
    demo_results = []
    with torch.no_grad():
        for h, r, expected_t in demo_queries:
            if h in e2id and r in r2id:
                h_idx, r_idx = e2id[h], r2id[r]
                scores = model.predict(h_idx, r_idx).cpu().numpy()
                ranked_indices = np.argsort(scores)[:5]
                top_preds = [(id2e[idx], float(scores[idx])) for idx in ranked_indices]
                demo_results.append({
                    "head": h,
                    "relation": r,
                    "expected": expected_t,
                    "top_predictions": top_preds
                })
                print(f"Query: ({h}, {r}, ?)")
                print(f"  Expected: {expected_t}")
                print(f"  Top-3 Predictions: {top_preds[:3]}")
            else:
                print(f"Warning: {h} or {r} not found in vocabulary.")
                
    with open(os.path.join(RESULTS_DIR, "transe_demo_predictions.json"), "w") as f:
        json.dump(demo_results, f, indent=2)

if __name__ == "__main__":
    train_and_evaluate()
