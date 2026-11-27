# AutoFix-KG: Explainability and Provenance Case Studies

In compliance with Iteration 2 Section 5 (Explainability and Provenance), the system provides verifiable explanations for its recommendations by establishing unambiguous provenance across three epistemological layers:
1. **Explicit Knowledge**: Facts directly asserted in the RDF knowledge graph (from NHTSA, OBD-II manuals, or curated catalogues).
2. **Inferred Knowledge**: Facts deduced symbolically via OWL 2 RL schema rules, property chains, or transitive axioms.
3. **Predicted Knowledge**: Relationships hypothesized via vector translation in modern KG embedding space (TransE score $d = \| \mathbf{h} + \mathbf{r} - \mathbf{t} \|_1$), clearly flagged as probabilistic predictions rather than confirmed facts.
4. **Generated Text**: Natural language explanation produced by the grounded AI interface.

Below are three representative case studies demonstrating end-to-end reasoning paths.

---

## Case Study 1: Multi-Hop Diagnostic Grounding & Part Compatibility (CQ01)
- **User Query**: *"Which repairs and required parts fix the causes of fault code P0301 on a Honda Civic?"*
- **Reasoning Path**:
  $$\text{Vehicle} \xrightarrow{\text{exhibits}} \text{DTC\_P0301} \xrightarrow{\text{hasPossibleCause}} \text{Cause} \xrightarrow{\text{isFixedBy}} \text{Repair} \xrightarrow{\text{requiresPart}} \text{Part} \xrightarrow{\text{compatibleWithModel}} \text{Model\_Honda\_Civic}$$
- **Explicit Knowledge (Direct Graph Triples)**:
  - `afr:DTC_P0301 af:hasPossibleCause afr:Cause_WornSparkPlug .`
  - `afr:Cause_WornSparkPlug af:isFixedBy afr:Repair_ReplaceSparkPlugs .`
  - `afr:Repair_ReplaceSparkPlugs af:requiresPart afr:Part_SparkPlug_HON .`
  - `afr:Part_SparkPlug_HON af:partSku "AF-SPK-HON" ; af:unitCostUSD 40.0 ; af:compatibleWithModel afr:Model_Honda_Civic .`
- **Inferred Knowledge**:
  - `afr:Part_SparkPlug_HON` is an individual of class `af:EnginePart` via schema restriction domain typing.
- **TransE Modern Prediction**:
  - `(DTC_P0301, hasPossibleCause, Cause_WornSparkPlug)` [Distance Score: 5.751]
  - `(DTC_P0301, hasPossibleCause, Cause_FailedIgnitionCoil)` [Distance Score: 5.950]
  - `(DTC_P0301, hasPossibleCause, Cause_VacuumLeak)` [Distance Score: 6.047]
- **Generated Response**:
  *"Fault code P0301 on a Honda Civic is caused by worn spark plugs, failed ignition coils, or clogged fuel injectors. To resolve worn spark plugs, execute 'Replace spark plugs' requiring part 'Spark plug set - Honda' (SKU: AF-SPK-HON) priced at $40.00. TransE embedding also predicts potential secondary causes including vacuum leaks (score: 6.047)."*

---

## Case Study 2: Sub-Component Fault Roll-Up via Property Chains (CQ02)
- **User Query**: *"Which vehicles have problems affecting the Engine system, including those reported only on sub-components like Ignition Coil or Spark Plug?"*
- **Reasoning Path**:
  $$\text{Vehicle} \xrightarrow{\text{hasComplaint}} \text{Complaint} \xrightarrow{\text{affectsComponent}} \text{Component} \xrightarrow{\text{isPartOf}^+} \text{System\_Engine} \implies \text{Vehicle} \xrightarrow{\text{hasSystemProblem}} \text{System\_Engine}$$
- **Explicit Knowledge (Direct Graph Triples)**:
  - `afr:Complaint_11425891 af:aboutVehicle afr:Vehicle_Ford_Escape_2017 .`
  - `afr:Complaint_11425891 af:affectsComponent afr:Component_IgnitionCoil .`
  - `afr:Component_IgnitionCoil af:isDirectPartOf afr:System_Ignition .`
  - `afr:System_Ignition af:isDirectPartOf afr:System_Engine .`
- **Inferred Knowledge (Axiomatic Derivation)**:
  - Axiom 1 (Transitivity): `isDirectPartOf rdfs:subPropertyOf isPartOf .` $\implies$ `Component_IgnitionCoil isPartOf System_Engine .`
  - Axiom 2 (Property Chain): `affectsSystem = affectsComponent o isPartOf .` $\implies$ `Complaint_11425891 affectsSystem System_Engine .`
  - Axiom 3 (Property Chain): `hasSystemProblem = hasComplaint o affectsSystem .` $\implies$ `Vehicle_Ford_Escape_2017 hasSystemProblem System_Engine .`
  - *Resulting Inferred Fact*: `afr:Vehicle_Ford_Escape_2017 af:hasSystemProblem afr:System_Engine .` (Derived from 2,021 complaints).
- **TransE Modern Prediction**:
  - `(Vehicle_Ford_Escape_2017, exhibitsFaultCode, DTC_P0301)` [Rank 2 in vehicle-to-code prediction space].
- **Generated Response**:
  *"Although thousands of complaints identify only sub-components (such as ignition coils or spark plugs), ontological property chain reasoning rolls these up to confirm that the 2017 Ford Escape suffers severe Engine system issues, totaling 2,021 aggregated engine complaints."*

---

## Case Study 3: Recall and Failure Provenance Traceability (CQ10 & CQ12)
- **User Query**: *"Which sources and complaints support the cause 'failed ignition coil'?"*
- **Reasoning Path**:
  $$\text{Cause\_FailedIgnitionCoil} \xleftarrow{\text{involvesComponent}} \text{Component\_IgnitionCoil} \xleftarrow{\text{affectsComponent}} \text{Evidence (Complaint / Manual)}$$
- **Explicit Knowledge (Direct Graph Triples)**:
  - `afr:Complaint_11425891 af:affectsComponent afr:Component_IgnitionCoil ; af:narrative "Engine misfire while driving at 65 mph; mechanic diagnosed cylinder 1 ignition coil burnout." ; af:crashCount 0 ; af:injuryCount 0 .`
  - `afr:Source_ISO15031 af:providesEvidenceFor afr:Cause_FailedIgnitionCoil ; rdfs:label "OBD-II Powertrain Diagnostic Manual (ISO-15031)" .`
- **Inferred Knowledge**:
  - `afr:Component_IgnitionCoil a af:IgnitionComponent .`
  - Since `af:IgnitionComponent rdfs:subClassOf af:EngineComponent`, the ignition coil is inferred to be an `af:EngineComponent`.
- **TransE Modern Prediction**:
  - `(Cause_FailedIgnitionCoil, isFixedBy, Repair_ReplaceIgnitionCoil)` [Rank 1, Distance Score: 5.120].
- **Generated Response**:
  *"The diagnosis of 'Failed ignition coil' is grounded in official diagnostic standard ISO-15031 and corroborated by NHTSA complaint record ODI 11425891 on a 2017 Ford Escape, where the driver experienced sudden misfires at 65 mph."*
