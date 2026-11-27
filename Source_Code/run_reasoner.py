#!/usr/bin/env python3
"""
run_reasoner.py - OWL 2 RL / RDFS forward-chaining over ontology + KG.
Outputs
  RDF_Knowledge_Graph/autofix_inferred_only.ttl   only the NEW (inferred) triples that are meaningful
  RDF_Knowledge_Graph/autofix_kg_materialized.ttl explicit + inferred (load this if GraphDB has no OWL2-RL ruleset)
  Results/inference_summary.txt
"""
import os
from rdflib import Graph, RDF, RDFS, OWL, Namespace, URIRef, Literal
import owlrl
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
AF = Namespace("http://autofix-kg.org/ontology#")

explicit = Graph()
explicit.parse(os.path.join(ROOT, "Ontology", "autofix_ontology.ttl"))
explicit.parse(os.path.join(ROOT, "RDF_Knowledge_Graph", "autofix_kg.ttl"))
closed = Graph()
for t in explicit: closed.add(t)
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics, axiomatic_triples=False, datatype_axioms=False).expand(closed)

BOILER_OBJ = {OWL.Thing, RDFS.Resource, OWL.NamedIndividual, OWL.Nothing}
def meaningful(s, p, o):
    if isinstance(s, Literal) or p == OWL.sameAs: return False
    if p == RDF.type and o in BOILER_OBJ: return False
    if p in (RDFS.subClassOf, RDFS.subPropertyOf, OWL.equivalentClass, OWL.equivalentProperty): return False
    if not str(s).startswith("http://autofix-kg.org/"): return False
    return True
new = Graph(); new.bind("af", AF); new.bind("afr", Namespace("http://autofix-kg.org/resource/"))
for s, p, o in closed:
    if (s, p, o) not in explicit and meaningful(s, p, o): new.add((s, p, o))
new.serialize(os.path.join(ROOT, "RDF_Knowledge_Graph", "autofix_inferred_only.ttl"), format="turtle")
mat = Graph(); mat.bind("af", AF); mat.bind("afr", Namespace("http://autofix-kg.org/resource/"))
for t in explicit: mat.add(t)
for t in new: mat.add(t)
mat.serialize(os.path.join(ROOT, "RDF_Knowledge_Graph", "autofix_kg_materialized.ttl"), format="turtle")

from collections import Counter
c = Counter(str(p).split("#")[-1] if "#" in str(p) else str(p).split("/")[-1] for _, p, _ in new)
lines = [f"Explicit triples (ontology + data): {len(explicit)}",
         f"New meaningful inferred triples   : {len(new)}",
         f"Materialized total                : {len(mat)}",
         f"Inconsistent (owl:Nothing members): {any(True for _ in closed.subjects(RDF.type, OWL.Nothing))}",
         "Inferred triples by predicate:"] + [f"  {k:24s} {v}" for k, v in c.most_common()]
open(os.path.join(ROOT, "Results", "inference_summary.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
