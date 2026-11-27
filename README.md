# AutoFix-KG - Iteration 1 (Phase 1) - Group krr-32

Maryam Abid (24i-0114), Shadab Ahad (24i-3053), Aftab Ahmad (24i-2090) - Section AI-A

## Folder map
| Folder | Content |
|---|---|
| Dataset/ | `raw/` original GitHub OBD-II list; `curated/` cleaned CSV tables + generator; `fetch_nhtsa.py` (real NHTSA data); `DATA_DESCRIPTION.md` |
| Ontology/ | `autofix_ontology.ttl` (open this in Protege) and `.owl` copy |
| RDF_Knowledge_Graph/ | `autofix_kg.ttl` (data), `autofix_inferred_only.ttl`, `autofix_kg_materialized.ttl` (data + inferences) |
| SPARQL_Queries/ | 15 queries (`Q01..Q15 .rq`) + `competency_questions.csv` (CQ -> KG mapping) |
| Results/ | one CSV per query, `query_results.md`, `inference_examples.md`, `inference_summary.txt`, `kg_statistics.txt` |
| Visualization/ | schema, P0301 sub-graph, hierarchy PNGs (+ add your GraphDB screenshots here) |
| Report/ | `AI3001_Iteration1_Work_File_krr-32.docx` |
| Source_Code/ | all Python scripts |

## 1. Run everything (about 1 minute)
```
python -m venv venv
venv\Scripts\activate          (Windows)      |   source venv/bin/activate   (Mac/Linux)
pip install -r requirements.txt
python Source_Code/run_all.py
```
`run_all.py` runs, in order: build_kg.py -> run_reasoner.py -> run_queries.py -> run_inference_examples.py -> visualize.py -> build_report.py.
Expected last line: `ALL STEPS DONE`. Triple count is printed by build_kg.py (about 5,800).

## 2. Use REAL NHTSA complaints and recalls (needs internet, do this once)
```
python Dataset/fetch_nhtsa.py
python Source_Code/run_all.py --complaints real
```
(Takes a few minutes to download, and the rebuild afterwards 3-10 minutes because of ~20,000 complaints - just wait.) This downloads complaints/recalls for the 36 vehicles from api.nhtsa.gov, maps NHTSA's component text to KG systems and rebuilds KG, results, figures and report.
Until you do this the complaints/recalls are SAMPLE records (labelled `synthetic-sample` in the data and `SAMPLE-` in IDs). Check the printed counts; if NHTSA changed a field name, edit the `.get(...)` keys in fetch_nhtsa.py.
If the queries return fewer rows with real data, that is normal - the queries are generic.

## 3. Protege (ontology + reasoner)
1. Open Protege -> File -> Open -> `Ontology/autofix_ontology.ttl`.
2. Tab "Classes": check the hierarchy (Component -> PowertrainComponent -> EngineComponent -> IgnitionComponent ...). Tab "Object properties": check isPartOf (transitive), isDirectPartOf (sub-property), property chains.
3. To see inferred instances: with the ontology open, use File -> Open and choose `RDF_Knowledge_Graph/autofix_kg.ttl`, then answer *Add to current window* (not a new window). Reasoner -> HermiT -> Start reasoner. Select class `EngineAffectedVehicle`: the Instances panel lists the vehicles inferred by the reasoner (shown in yellow). Take a screenshot.
   If HermiT refuses to start (property chains + transitive property can violate OWL 2 DL regularity checks in some versions), skip this step: the OWL 2 RL reasoning is already done by `Source_Code/run_reasoner.py` and by GraphDB below.

## 4. GraphDB (SPARQL + visual graph)
1. Start GraphDB Desktop (http://localhost:7200) -> Setup -> Repositories -> Create new repository.
   - Repository ID: `AutoFixKG`; **Ruleset: OWL2-RL (Optimized)** (supports transitivity, inverse, property chains, defined classes).
2. Import -> Upload RDF files -> upload `Ontology/autofix_ontology.ttl` and `RDF_Knowledge_Graph/autofix_kg.ttl` (GraphDB computes the inferences itself).
   Fallback if the ruleset is not available: use ruleset *RDFS-Plus (Optimized)* and upload `RDF_Knowledge_Graph/autofix_kg_materialized.ttl` instead (inferences already included).
3. SPARQL tab: paste each file from `SPARQL_Queries/` and run. Keep the "Include inferred data" button ON for Q02, Q06, Q07, Q08. Compare with it OFF to show the answer disappears (this is your proof of inference).
4. Explore -> Visual graph: enter `http://autofix-kg.org/resource/Vehicle_Honda_Civic_2015`, expand the nodes (exhibitsFaultCode, hasPossibleCause, isFixedBy, requiresPart). Screenshot into `Visualization/`.
5. Optional: save GraphDB results as CSV next to ours in `Results/`.

## 5. Submission checklist
- [ ] Ran `fetch_nhtsa.py` and `run_all.py --complaints real` (or decided and wrote in the report that sample data is used)
- [ ] GraphDB screenshots added to Visualization/
- [ ] Report: check member contributions match what each of you actually did; re-open the docx and read it
- [ ] Zip the whole folder as `AI3001_Iteration1_krr-32.zip` (delete `venv/` first)
- [ ] Every member can explain: URI design, the property chains, one inference example, Q01, Q03, Q15
