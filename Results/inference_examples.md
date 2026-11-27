# Inference examples: Explicit Facts -> Rule/Schema Knowledge -> Inferred Fact

Each inferred fact is verified: ASK on the explicit graph = False, ASK on the reasoned graph = True.

## INF-1  Transitive part-of (rdfs:subPropertyOf + owl:TransitiveProperty)

**Explicit facts**
```
afr:Component_IgnitionCoil  af:isDirectPartOf  afr:System_IgnitionSystem
afr:System_IgnitionSystem  af:isDirectPartOf  afr:System_Engine
afr:System_Engine  af:isDirectPartOf  afr:System_Powertrain
```
**Rule / schema knowledge**
```
af:isDirectPartOf rdfs:subPropertyOf af:isPartOf.   af:isPartOf a owl:TransitiveProperty.
```
**Inferred facts**
```
afr:Component_IgnitionCoil  af:isPartOf  afr:System_Engine    [explicit: False | after reasoning: True]
afr:Component_IgnitionCoil  af:isPartOf  afr:System_Powertrain    [explicit: False | after reasoning: True]
```

## INF-2  Class hierarchy (rdfs:subClassOf)

**Explicit facts**
```
afr:Component_SparkPlug  rdf:type  af:IgnitionComponent
```
**Rule / schema knowledge**
```
af:IgnitionComponent rdfs:subClassOf af:EngineComponent.  af:EngineComponent rdfs:subClassOf af:PowertrainComponent.  af:PowertrainComponent rdfs:subClassOf af:Component.
```
**Inferred facts**
```
afr:Component_SparkPlug  rdf:type  af:EngineComponent    [explicit: False | after reasoning: True]
afr:Component_SparkPlug  rdf:type  af:Component    [explicit: False | after reasoning: True]
```

## INF-3  Property chain: a complaint on an engine sub-system implies an ENGINE problem for the vehicle (owl:propertyChainAxiom + owl:inverseOf)

**Explicit facts**
```
afr:Complaint_ODI-10491468  af:aboutVehicle  afr:Vehicle_Nissan_Altima_2013
afr:Complaint_ODI-10491468  af:affectsSystem  afr:System_CoolingSystem
afr:System_CoolingSystem  af:isDirectPartOf  afr:System_Engine
```
**Rule / schema knowledge**
```
af:aboutVehicle owl:inverseOf af:hasComplaint.  af:affectsSystem = affectsComponent o isPartOf.  af:hasSystemProblem = hasComplaint o affectsSystem.
```
**Inferred facts**
```
afr:Vehicle_Nissan_Altima_2013  af:hasComplaint  afr:Complaint_ODI-10491468    [explicit: False | after reasoning: True]
afr:Complaint_ODI-10491468  af:affectsSystem  afr:System_Engine    [explicit: False | after reasoning: True]
afr:Vehicle_Nissan_Altima_2013  af:hasSystemProblem  afr:System_Engine    [explicit: False | after reasoning: True]
```

## INF-4  Defined class (owl:equivalentClass + owl:hasValue): automatic classification of vehicles

**Explicit facts**
```
afr:Complaint_ODI-10491468  af:aboutVehicle  afr:Vehicle_Nissan_Altima_2013
```
**Rule / schema knowledge**
```
af:EngineAffectedVehicle owl:equivalentClass [ Vehicle AND hasSystemProblem hasValue afr:System_Engine ]  +  INF-3.
```
**Inferred facts**
```
afr:Vehicle_Nissan_Altima_2013  rdf:type  af:EngineAffectedVehicle    [explicit: False | after reasoning: True]
```

## INF-5  Diagnosis chain: fault code implicates the Engine system (chain of 3 properties)

**Explicit facts**
```
afr:DTC_P0301  af:hasPossibleCause  afr:Cause_FailedIgnitionCoil
afr:Cause_FailedIgnitionCoil  af:involvesComponent  afr:Component_IgnitionCoil
afr:Component_IgnitionCoil  af:isDirectPartOf  afr:System_IgnitionSystem
afr:System_IgnitionSystem  af:isDirectPartOf  afr:System_Engine
```
**Rule / schema knowledge**
```
af:implicatesComponent = hasPossibleCause o involvesComponent.  af:implicatesSystem = implicatesComponent o isPartOf.
```
**Inferred facts**
```
afr:DTC_P0301  af:implicatesComponent  afr:Component_IgnitionCoil    [explicit: False | after reasoning: True]
afr:DTC_P0301  af:implicatesSystem  afr:System_Engine    [explicit: False | after reasoning: True]
```

## INF-6  Defined class on a datatype value (owl:hasValue true)

**Explicit facts**
```
afr:Complaint_ODI-10511201  rdf:type  af:Complaint
afr:Complaint_ODI-10511201  af:hasFire  true
```
**Rule / schema knowledge**
```
af:FireRelatedComplaint owl:equivalentClass [ Complaint AND hasFire hasValue true ].
```
**Inferred facts**
```
afr:Complaint_ODI-10511201  rdf:type  af:FireRelatedComplaint    [explicit: False | after reasoning: True]
```

All inferred facts absent from explicit graph and present after reasoning: **True**