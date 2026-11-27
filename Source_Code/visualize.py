#!/usr/bin/env python3
"""visualize.py - creates PNGs in Visualization/: schema (T-Box), P0301/Civic sub-graph (A-Box), system hierarchy + inferred edge."""
import os, textwrap
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, networkx as nx
from rdflib import Graph, Namespace, RDFS, RDF
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "Visualization"); os.makedirs(OUT, exist_ok=True)
AF = Namespace("http://autofix-kg.org/ontology#"); AFR = Namespace("http://autofix-kg.org/resource/")
g = Graph(); g.parse(os.path.join(ROOT, "RDF_Knowledge_Graph", "autofix_kg_materialized.ttl"))
lab = lambda n: str(g.value(n, RDFS.label) or str(n).split("_", 1)[-1]).replace(" - ", "\n")
wrap = lambda s, w=18: "\n".join(textwrap.wrap(s, w)) if "\n" not in s else s

def draw(G, pos, colors, title, fname, edge_labels=True, size=(15, 9), nsize=2600, fs=8, inferred=()):
    fig, ax = plt.subplots(figsize=size)
    ec = ["#d62728" if (u, v) in inferred else "#888888" for u, v in G.edges()]
    ew = [2.6 if (u, v) in inferred else 1.2 for u, v in G.edges()]
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color=ec, width=ew, arrows=True, arrowsize=14, node_size=nsize, connectionstyle="arc3,rad=0.06")
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=[colors[n] for n in G.nodes()], node_size=nsize, edgecolors="#333333")
    nx.draw_networkx_labels(G, pos, ax=ax, labels={n: G.nodes[n]["label"] for n in G.nodes()}, font_size=fs)
    if edge_labels:
        nx.draw_networkx_edge_labels(G, pos, ax=ax, edge_labels={(u, v): d["label"] for u, v, d in G.edges(data=True)}, font_size=fs - 1, label_pos=0.5)
    ax.set_title(title, fontsize=13); ax.axis("off"); fig.tight_layout(); fig.savefig(os.path.join(OUT, fname), dpi=150); plt.close(fig)

# ---- 1. Schema (T-Box) overview
S = nx.DiGraph()
edges = [("Make","VehicleModel","hasMake (inv.)"),("VehicleModel","Vehicle","ofModel (inv.)"),("Vehicle","FaultCode","exhibitsFaultCode"),
 ("FaultCode","Cause","hasPossibleCause"),("FaultCode","Symptom","manifestsAs"),("Cause","Symptom","producesSymptom"),
 ("Cause","Component","involvesComponent"),("Cause","Repair","isFixedBy"),("Repair","Part","requiresPart"),("Part","Component","replacesComponent"),
 ("Part","VehicleModel","compatibleWithModel"),("Component","VehicleSystem","isDirectPartOf"),("VehicleSystem","VehicleSystem","isDirectPartOf"),
 ("Vehicle","Complaint","hasComplaint"),("Complaint","Component","affectsComponent"),("Complaint","Symptom","reportsSymptom"),
 ("Recall","Vehicle","appliesToVehicle"),("Recall","Component","recallsComponent"),("Recall","Repair","remediedBy"),("Cause","Source","supportedBy")]
for a, b, l in edges: S.add_edge(a, b, label=l)
for n in S.nodes(): S.nodes[n]["label"] = n
pos = {"Make":(0,4),"VehicleModel":(2,4),"Vehicle":(4,4),"FaultCode":(6,4),"Cause":(8,4),"Repair":(10,4),"Part":(12,4),
       "Symptom":(7,6),"Complaint":(4,6),"Recall":(2,6),"Component":(8,2),"VehicleSystem":(10,2),"Source":(10,6)}
col = {n: "#9ecae1" for n in S.nodes()}
for n in ("FaultCode","Symptom","Cause"): col[n] = "#fdd0a2"
for n in ("Repair","Part"): col[n] = "#c7e9c0"
for n in ("Complaint","Recall","Source"): col[n] = "#dadaeb"
draw(S, pos, col, "AutoFix-KG - ontology schema (classes and object properties)", "01_schema_tbox.png", size=(17, 8), nsize=3200, fs=9)

# ---- 2. A-Box: P0301 on Honda Civic
A = nx.DiGraph(); colors = {}
def add(n, kind, color):
    if n not in A: A.add_node(n, label=wrap(lab(n))); colors[n] = color
v = AFR.Vehicle_Honda_Civic_2015; f = AFR.DTC_P0301
add(v, "v", "#9ecae1"); add(f, "f", "#fdd0a2"); A.add_edge(v, f, label="exhibitsFaultCode")
for c in g.objects(f, AF.hasPossibleCause):
    add(c, "c", "#fdd0a2"); A.add_edge(f, c, label="hasPossibleCause")
    for comp in g.objects(c, AF.involvesComponent): add(comp, "k", "#9ecae1"); A.add_edge(c, comp, label="involvesComponent")
    for r in g.objects(c, AF.isFixedBy):
        add(r, "r", "#c7e9c0"); A.add_edge(c, r, label="isFixedBy")
        for p in g.objects(r, AF.requiresPart):
            if (p, AF.compatibleWithModel, AFR.Model_Honda_Civic) in g or (p, AF.isUniversalFit, None) in g and str(g.value(p, AF.isUniversalFit)) == "true":
                add(p, "p", "#c7e9c0"); A.add_edge(r, p, label="requiresPart")
for s in g.objects(f, AF.manifestsAs): add(s, "s", "#fcbba1"); A.add_edge(f, s, label="manifestsAs")
layers = {v:0, f:1}
for c in g.objects(f, AF.hasPossibleCause): layers[c] = 2
pos = {}; cols = {0:[v],1:[f],2:list(g.objects(f, AF.hasPossibleCause)),3:[],4:[]}
for c in g.objects(f, AF.hasPossibleCause):
    cols[3] += [x for x in g.objects(c, AF.involvesComponent)] + [x for x in g.objects(c, AF.isFixedBy)]
for r in set(x for c in g.objects(f, AF.hasPossibleCause) for x in g.objects(c, AF.isFixedBy)):
    cols[4] += [p for p in g.objects(r, AF.requiresPart) if p in A]
for x, nodes in cols.items():
    nodes = [n for i, n in enumerate(nodes) if n in A and n not in nodes[:i]]
    for i, n in enumerate(nodes): pos[n] = (x * 3.2, -(i - (len(nodes) - 1) / 2) * 1.5)
for i, sy in enumerate(g.objects(f, AF.manifestsAs)): pos[sy] = (4.2, -5.2 - i * 1.4)
draw(A, pos, colors, "Instance graph: 2015 Honda Civic -> P0301 -> causes -> repairs -> compatible parts", "02_p0301_civic_subgraph.png", size=(19, 10), nsize=2300, fs=7)

# ---- 3. System hierarchy with inferred edge
H = nx.DiGraph(); hc = {}; inferred = set()
for s in g.subjects(RDF.type, AF.VehicleSystem):
    H.add_node(s, label=wrap(lab(s), 14)); hc[s] = "#fdd0a2"
    for p in g.objects(s, AF.isDirectPartOf): H.add_edge(s, p, label="")
for comp in [AFR.Component_IgnitionCoil, AFR.Component_SparkPlug, AFR.Component_Thermostat]:
    H.add_node(comp, label=wrap(lab(comp), 14)); hc[comp] = "#9ecae1"
    for p in g.objects(comp, AF.isDirectPartOf): H.add_edge(comp, p, label="")
H.add_edge(AFR.Component_IgnitionCoil, AFR.System_Engine, label="isPartOf (INFERRED)"); inferred.add((AFR.Component_IgnitionCoil, AFR.System_Engine))
H.add_edge(AFR.Component_IgnitionCoil, AFR.System_Powertrain, label="isPartOf (INFERRED)"); inferred.add((AFR.Component_IgnitionCoil, AFR.System_Powertrain))
roots = [n for n in H.nodes() if (n, RDF.type, AF.VehicleSystem) in g and not any(True for _ in g.objects(n, AF.isDirectPartOf))]
depth = {}
def d(n):
    if n in depth: return depth[n]
    ps = [p for p in g.objects(n, AF.isDirectPartOf)]
    depth[n] = 0 if not ps else 1 + max(d(p) for p in ps); return depth[n]
for n in H.nodes(): d(n)
byd = {}
for n in H.nodes(): byd.setdefault(depth[n], []).append(n)
pos = {}
for dd, ns in byd.items():
    for i, n in enumerate(sorted(ns, key=lambda x: str(x))): pos[n] = ((i - (len(ns) - 1) / 2) * 2.2, -dd * 2.2)
draw(H, pos, hc, "Part-of hierarchy (grey = asserted, red = inferred by transitivity)", "03_system_hierarchy_inference.png", edge_labels=False, size=(18, 9), nsize=2200, fs=7, inferred=inferred)
print("saved:", sorted(os.listdir(OUT)))
