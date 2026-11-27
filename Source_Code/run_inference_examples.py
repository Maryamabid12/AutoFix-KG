#!/usr/bin/env python3
"""
run_inference_examples.py - demonstrate inferred facts: Explicit Facts -> Rule/Schema Knowledge -> Inferred Fact.
Each inferred fact is checked with ASK on the explicit graph (must be False) and on the materialized graph (must be True).
Output: Results/inference_examples.md
"""
import os
from rdflib import Graph, Namespace, RDF
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
AF = Namespace("http://autofix-kg.org/ontology#"); AFR = Namespace("http://autofix-kg.org/resource/")
ex = Graph(); ex.parse(os.path.join(ROOT, "Ontology", "autofix_ontology.ttl")); ex.parse(os.path.join(ROOT, "RDF_Knowledge_Graph", "autofix_kg.ttl"))
inf = Graph(); inf.parse(os.path.join(ROOT, "RDF_Knowledge_Graph", "autofix_kg_materialized.ttl"))

def sn(x):
    s = str(x)
    for ns, p in ((str(AF), "af:"), (str(AFR), "afr:"), (str(RDF), "rdf:")):
        if s.startswith(ns): return p + s[len(ns):]
    return s
def fmt(t): return f"{sn(t[0])}  {sn(t[1])}  {sn(t[2])}"

# pick a real complaint on an engine sub-system (component-level preferred, else system-level)
ENG = AFR.System_Engine
def find_example():
    for c in ex.subjects(RDF.type, AF.Complaint):
        v = ex.value(c, AF.aboutVehicle)
        for comp in ex.objects(c, AF.affectsComponent):
            for sysx in ex.objects(comp, AF.isDirectPartOf):
                if (sysx, AF.isDirectPartOf, ENG) in ex: return c, v, comp, sysx
    for c in ex.subjects(AF.affectsSystem, None):
        v = ex.value(c, AF.aboutVehicle)
        for sysx in ex.objects(c, AF.affectsSystem):
            if (sysx, AF.isDirectPartOf, ENG) in ex: return c, v, None, sysx
    return None
found = find_example()
cmp_, civic, comp3, sys3 = found if found else (None, None, None, None)
fire_c = next((c for c in ex.subjects(AF.hasFire, None) if str(ex.value(c, AF.hasFire)) == "true"), None)

EX = [
 ("INF-1  Transitive part-of (rdfs:subPropertyOf + owl:TransitiveProperty)",
  [(AFR.Component_IgnitionCoil, AF.isDirectPartOf, AFR.System_IgnitionSystem), (AFR.System_IgnitionSystem, AF.isDirectPartOf, AFR.System_Engine), (AFR.System_Engine, AF.isDirectPartOf, AFR.System_Powertrain)],
  "af:isDirectPartOf rdfs:subPropertyOf af:isPartOf.   af:isPartOf a owl:TransitiveProperty.",
  [(AFR.Component_IgnitionCoil, AF.isPartOf, AFR.System_Engine), (AFR.Component_IgnitionCoil, AF.isPartOf, AFR.System_Powertrain)]),
 ("INF-2  Class hierarchy (rdfs:subClassOf)",
  [(AFR.Component_SparkPlug, RDF.type, AF.IgnitionComponent)],
  "af:IgnitionComponent rdfs:subClassOf af:EngineComponent.  af:EngineComponent rdfs:subClassOf af:PowertrainComponent.  af:PowertrainComponent rdfs:subClassOf af:Component.",
  [(AFR.Component_SparkPlug, RDF.type, AF.EngineComponent), (AFR.Component_SparkPlug, RDF.type, AF.Component)]),
] + ([] if not found else [
 ("INF-3  Property chain: a complaint on an engine sub-system implies an ENGINE problem for the vehicle (owl:propertyChainAxiom + owl:inverseOf)",
  [(cmp_, AF.aboutVehicle, civic)] + ([(cmp_, AF.affectsComponent, comp3), (comp3, AF.isDirectPartOf, sys3)] if comp3 else [(cmp_, AF.affectsSystem, sys3)]) + [(sys3, AF.isDirectPartOf, ENG)],
  "af:aboutVehicle owl:inverseOf af:hasComplaint.  af:affectsSystem = affectsComponent o isPartOf.  af:hasSystemProblem = hasComplaint o affectsSystem.",
  [(civic, AF.hasComplaint, cmp_), (cmp_, AF.affectsSystem, ENG), (civic, AF.hasSystemProblem, ENG)]),
 ("INF-4  Defined class (owl:equivalentClass + owl:hasValue): automatic classification of vehicles",
  [(cmp_, AF.aboutVehicle, civic)],
  "af:EngineAffectedVehicle owl:equivalentClass [ Vehicle AND hasSystemProblem hasValue afr:System_Engine ]  +  INF-3.",
  [(civic, RDF.type, AF.EngineAffectedVehicle)])]) + [
 ("INF-5  Diagnosis chain: fault code implicates the Engine system (chain of 3 properties)",
  [(AFR.DTC_P0301, AF.hasPossibleCause, AFR.Cause_FailedIgnitionCoil), (AFR.Cause_FailedIgnitionCoil, AF.involvesComponent, AFR.Component_IgnitionCoil), (AFR.Component_IgnitionCoil, AF.isDirectPartOf, AFR.System_IgnitionSystem), (AFR.System_IgnitionSystem, AF.isDirectPartOf, AFR.System_Engine)],
  "af:implicatesComponent = hasPossibleCause o involvesComponent.  af:implicatesSystem = implicatesComponent o isPartOf.",
  [(AFR.DTC_P0301, AF.implicatesComponent, AFR.Component_IgnitionCoil), (AFR.DTC_P0301, AF.implicatesSystem, AFR.System_Engine)]),
]
if fire_c is not None:
    EX.append(("INF-6  Defined class on a datatype value (owl:hasValue true)",
      [(fire_c, RDF.type, AF.Complaint), (fire_c, AF.hasFire, __import__("rdflib").Literal(True))],
      "af:FireRelatedComplaint owl:equivalentClass [ Complaint AND hasFire hasValue true ].",
      [(fire_c, RDF.type, AF.FireRelatedComplaint)]))

out = ["# Inference examples: Explicit Facts -> Rule/Schema Knowledge -> Inferred Fact\n",
       "Each inferred fact is verified: ASK on the explicit graph = False, ASK on the reasoned graph = True.\n"]
ok_all = True
for title, facts, rule, inferred in EX:
    out.append(f"## {title}\n\n**Explicit facts**\n```")
    for t in facts: out.append(fmt(t) + ("" if t in ex else "   <-- NOT FOUND"))
    out.append("```\n**Rule / schema knowledge**\n```\n" + rule + "\n```\n**Inferred facts**\n```")
    for t in inferred:
        e, i = (t in ex), (t in inf); ok_all &= (not e and i)
        out.append(f"{fmt(t)}    [explicit: {e} | after reasoning: {i}]")
    out.append("```\n")
out.append(f"All inferred facts absent from explicit graph and present after reasoning: **{ok_all}**")
open(os.path.join(ROOT, "Results", "inference_examples.md"), "w").write("\n".join(out))
print("\n".join(out)); 
