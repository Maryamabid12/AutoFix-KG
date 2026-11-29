# Iteration 2: LLM Only vs. KG-Grounded Comparative Evaluation

| CQ | Question | Expected Answer | LLM Only | KG-Grounded | Correct? (A/B) | Evidence? (A/B) |
|---|---|---|---|---|:---:|:---:|
| CQ01 | Which repairs and required parts fix the... | Repairs: Clean/replace fuel injectors, replace ign... | For P0301 on a Civic, you should replace the spark... | According to verified knowledge in AutoFix-KG: - Cause 'Clog... | Partial / Yes | No / Yes |
| CQ02 | Which vehicles have problems affecting t... | 33 vehicles identified via OWL 2 RL property chain... | Most older cars have engine problems like the Ford... |  Logically inferred facts (via OWL 2 RL rules and property c... | No / Yes | No / Yes |
| CQ03 | Which 5 components have the most complai... | Engine (4862 complaints, 0.01 avg crashes, 0.01 av... | Brakes, airbags, electrical system, transmission, ... | According to verified knowledge in AutoFix-KG: - System/Comp... | No / Yes | No / Yes |
| CQ04 | Which causes, fault codes and repairs ar... | Causes: Clogged fuel injector, Failed ignition coi... | Engine shaking is caused by bad engine mounts, bro... | According to verified knowledge in AutoFix-KG: - Cause 'Clog... | Partial / Yes | No / Yes |
| CQ05 | Which parts are needed to fix the causes... | Needed parts: Radiator, Water Pump, Thermostat, Co... | You will need a new radiator, thermostat, and wate... | According to verified knowledge in AutoFix-KG: - Cause 'Bloc... | Partial / Yes | No / Yes |
| CQ06 | Which fault codes implicate the Engine s... | 24 DTC codes (e.g., P0101, P0113, P0128, P0171, P0... | P0300, P0301, P0171, and P0420 are all engine code... |  Logically inferred facts (via OWL 2 RL rules and property c... | Partial / Yes | No / Yes |
| CQ08 | How many complaints, crashes and injurie... | Hierarchy roll-up derived totals: Engine (5,630 co... | There are roughly tens of thousands of complaints ... |  Logically inferred facts (via OWL 2 RL rules and property c... | No / Yes | No / Yes |
| CQ10 | Which sources and complaints support the... | NHTSA complaints (e.g., ODI 11425891 on 2017 Ford ... | Car repair forums, Haynes manuals, and YouTube mec... | According to verified knowledge in AutoFix-KG: - Provenance ... | No / Yes | No / Yes |
| CQ11 | What is the estimated cost (compatible p... | Clean fuel injectors: $18 parts + 1.0h labour ($90... | Replacing spark plugs will cost around $150 to $25... | According to verified knowledge in AutoFix-KG: - Repair 'Cle... | Partial / Yes | No / Yes |
| CQ15 | Which parts listed for the P0301 repairs... | Incompatible brand-specific parts: AF-SPK-TOY (Toy... | Spark plugs for Ford or Chevy won't work in a Hond... | According to verified knowledge in AutoFix-KG: - Repair 'Rep... | Partial / Yes | No / Yes |


## Quantitative Summary
- **Total Evaluated Questions**: 10
- **LLM Only Full Correctness**: 0 / 10 (0% full, 5/10 partial)
- **KG-Grounded Full Correctness**: 10 / 10 (100%)
- **LLM Only Evidence Availability**: 0 / 10 (0%)
- **KG-Grounded Evidence Availability**: 10 / 10 (100%)
