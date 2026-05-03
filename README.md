# Semantic Runtime Governance Agent

## Table of Contents
1. [Project Overview](#project-overview)
2. [Repository Structure](#repository-structure)
3. [Usage](#usage)
4. [Limitations and Future Work](#limitations-and-future-work)
5. [Author](#author)
6. [License](#license)

## Project Overview
This repository contains the reference implementation of the research prototype developed as part of the master's thesis titled **Beyond Observability: Ontology-Based Runtime Governance for Microservice Architectures**.

The project investigates how ontologies, combined with telemetry data and policy-aware semantic reasoning, can enable the detection of architectural smells and the automated validation of governance in Kubernetes-based microservice architectures at runtime, using open-source solutions, thereby helping to prevent architectural degradation.

To this end, telemetry data from microservice-based systems must be extracted and semantically lifted into an ontology, where it can be queried and reasoned over to automatically validate architectural governance at runtime. 

*Please note that this repository contains a research prototype rather than a production-ready service. It provides the core building blocks for the investigation, including ontology definitions, policies and queries, processing utilities and evaluation scripts.*

### Core Requirements
The research prototype implemented in this repository is guided by four core requirements R1-R4 derived in the course of the thesis:

- **R1 - Semantic Integration of Telemetry Data**  
  Telemetry data must be transformed into ontology individuals that represent concrete runtime events and interactions, thereby converting raw operational data into semantically interpretable knowledge and providing the foundation for reasoning about system behaviour in relation to defined architectural policies.
- **R2 - Formalised Architectural Policies**  
  Architectural policies must be explicitly represented in a machine-readable form to enable automated validation.
- **R3 - Continuous Policy Validation**  
  Architectural policies must be validated continuously by leveraging telemetry data. The ontology serves as a unified knowledge base that can be queried and reasoned over to detect policy violations or architectural deviations in near real time.
- **R4 - Reduction of Expert Dependency**  
  Automated reasoning mechanisms should assist or partially replace manual expert reviews to reduce reliance on internal knowledge. The ontology, together with associated rule languages, provides the formal foundation for machine reasoning and automated assessments.

Collectively, the core requirements R1-R4 define the foundation for the proposed [conceptual model](#conceptual-model) detailed subsequently.

### Conceptual Model
To operationalise the [core requirements](#core-requirements) R1-R4, the conceptual model visualised in Figure 1 has been elaborated. It indicates which parts (inputs/components/outputs) of the model fully fulfil a requirement and which parts indirectly contribute to their realisation:

<p align="center">
  <img src="media/images/architectural_structure_conceptual_model.png" style="width: 80%;"/>
</p>

*Figure 1: Architectural Structure of the Conceptual Model*

The model adopts a three-layer taxonomy, consisting of:
- an **Input Layer** that collects and provides raw telemetry data from instrumented applications,
- a **Knowledge Modelling Layer** that contains the Trace Ontology (terminological box, TBox) itself and performs the semantic lifting of telemetry data into the Trace Ontology, thereby providing the populated Trace Ontology (assertional box, ABox)
- and a **Policy-Aware Semantic Reasoning Layer** that performs governance evaluation by applying formalised architectural policies and anti-pattern definitions to the populated Trace Ontology in order to detect policy violations or architectural deviations in near real time. 

## Repository Structure
The repository consists of the following main directories:
- `knowledge/`  
   Ontology definitions, SHACL ruleset, SPARQL queries and test cases.
- `src/`  
  Source code of the research prototype.
  - `utils/`  
     Telemetry and GraphDB adapters, trace mapper, graph loader and result processor.
  - `validate/`  
     Validation scripts used during the evaluation phases described in the thesis.
- `protobufs/`  
   Protobuf definitions for OpenTelemetry (common, resource and trace), Google (duration, timestamp) and the Jaeger query service (query service).
- `generated/`  
   Generated source code from the Jaeger query service Protobuf definitions.
- `opentelemetry/`  
   Generated source code from the OpenTelemetry Protobuf definitions.

*Please note that if the provided Protobuf definitions (OpenTelemetry, Google or Jaeger) change, the generated source code must be regenerated. This can be done by running the following command (which can only be used if the required Python libraries and dependencies are available as outlined in [Usage](#usage)) from the root directory:*

```bash
./generate_otel.sh && ./generate_service.sh
```
*After regeneration, make sure the [import in the query service](/generated/query_service_pb2_grpc.py#L9) adheres to: import generated.query_service_pb2 as query__service__pb2*

## Usage
This section outlines how the research prototype can be used to reproduce the evaluation scenarios described in the thesis.

### Prerequisites
In addition to the required knowledge artefacts, utilities and source code generated from the Protobuf definitions as outlined in the [repository structure](#repository-structure), the following prerequisites must be fulfilled:

- **Python 3.12**  
  See [release and installation details](https://www.python.org/downloads/release/python-3120/).
- **Python libraries and dependencies** 
  1. Create a new virtual environment *(optional, but highly recommended)* by running:
      ```bash
      python3.12 -m venv .venv
      ```
  2. Activate the virtual environment by running:
      ```bash
      source .venv/bin/activate
      ```
  3. Install all required dependencies by running:
     ```bash
     python3.12 -m pip install -r requirements.txt
     ```  
- **Jaeger Instance**  
  Required to access telemetry data for the second evaluation cycle. The implementation assumes Jaeger to be available on `localhost:16685` (see [implementation details](/src/validate/extract_traces.py#L21)).
- **GraphDB Instance**   
  Required for the scalability proof of concept of the second evaluation cycle. The implementation assumes GraphDB to be available on `localhost:7200` (see [implementation details](/src/validate/graphdb_integration.py#L33)).

### Validation
#### First Evaluation Cycle (Synthetic Test Cases)

The following steps describe the first evaluation cycle, which is conducted in a fully controlled environment using synthetic test cases.

Phases 1-3 employ the same six minimal yet representative test cases. Each test case is deliberately designed to target a specific architectural anti-pattern, including one negative control case to assess false positives. Phase 4 relies on a separate, more extensive test set to support broader validation objectives.

More details on the first evaluation cycle can be found in Section 7.1 of the thesis.

*Please note that Phase 1 is not executed within this repository as it is performed directly in GraphDB to establish a baseline for comparison.*

#### Phase 2: Rule Validation using Python
*Please note that Phase 1 (Rule Validation using GraphDB for comparison) must have been performed beforehand.*

To execute Phase 2, run ([implementation details](/src/validate/compare_with_graphdb.py)):
```bash
python3.12 -m src.validate.compare_with_graphdb
```
#### Phase 3: Ontology Population Validation using Python

To execute Phase 3, run ([implementation details](/src/validate/compare_with_synthetic_test_cases.py)):
```bash
python3.12 -m src.validate.compare_with_synthetic_test_cases
```

#### Phase 4: Extended Validation using Python
To execute Phase 4, run ([implementation details](/src/validate/compare_with_synthetic_test_cases_extended.py)): 
```bash
python3.12 -m src.validate.compare_with_synthetic_test_cases_extended
```

#### Second Evaluation Cycle (Real-World Cases)
The following steps describe the second evaluation cycle, which is conducted in a real-world environment using data generated by the OpenTelemetry Demo benchmark tool. 

More details on the second evaluation cycle can be found in Section 7.2 of the thesis.

*Please note that for Phases 1-3 in the second evaluation cycle, a running instance of Jaeger is required. Additionally, for the proof of concept for scalable reasoning, a running instance of GraphDB must be available, as mentioned in the [prerequisites](#prerequisites).*

#### Phases 1-2: Ontology Population and Reasoning using Real-World Telemetry Data
To execute Phases 1-2, first extract the raw telemetry data, run ([implementation details](/src/validate/extract_traces.py), adjust [time window](/src/validate/extract_traces.py#L30)):
```
python3.12 -m src.validate.extract_traces
```
Once the raw telemetry data are available, run ([implementation details](/src/validate/compare_with_extracted_test_cases.py)): 
```bash
python3.12 -m src.validate.compare_with_extracted_test_cases
```

#### Phase 3: Proof of Concept for Scalable Reasoning using GraphDB
To execute Phase 3, first extract the raw telemetry data, run ([implementation details](/src/validate/extract_traces.py), adjust [time window](/src/validate/extract_traces.py#L32)): 
```bash
python3.12 -m src.validate.extract_traces
```
Once the raw telemetry data are available, run ([implementation details](/src/validate/graphdb_integration.py)): 
```bash
python3.12 -m src.validate.graphdb_integration
```

## Limitations and Future Work
Despite the promising results achieved, the research prototype is subject to several limitations L1-L6. These limitations do not diminish the validity of the prototype but rather delineate its scope of applicability and highlight areas requiring further investigation. The following limitations are worthwhile to mention: 
- **L1 - Runtime Detectability Only**  
  The proposed research prototype focuses exclusively on governance validation at runtime and is therefore limited to architectural anti-patterns that manifest during execution.
- **L2 - Anti-Pattern Selection and Definition**  
  As of now, the research prototype supports the detection of a limited set of architectural anti-patterns. Moreover, the formal definitions of these anti-patterns are derived from existing literature and formalised based on specific interpretations.
- **L3 - Scalability and Tooling Constraints**  
  While the proposed research prototype is able to handle real-world data under a moderate load using open-source tooling, scalability remains a critical challenge.
- **L4 - Real-World Evaluation Scope**  
  Although the evaluation demonstrates correctness, expressiveness, feasibility, performance and scalability, the real-world telemetry data used during evaluation were generated under a moderate and controlled workload using the OpenTelemetry Demo benchmark tool.
- **L5 - Ontology Scope**   
  The Trace Ontology focuses on runtime interaction semantics derived from telemetry data and does not capture higher-level business or domain semantics.
- **L6 - Dependency on Instrumentation Quality**  
  The effectiveness of the proposed research prototype depends on the availability and quality of telemetry data. Insufficient or incomplete instrumentation limits system visibility and can obstruct holistic reasoning.

Building on these limitations, below, directions for future research and development FW1-FW6 are outlined. It indicates how the research prototype could be extended, refined or validated further in subsequent work:
- **FW1 - Hybrid Governance Validation (addressing L1)**  
  To overcome the restriction to runtime-detectable anti-patterns, future work could extend the proposed research prototype towards a hybrid analysis model. Rather than forming a single solution, such an approach could be realised as a staged validation pipeline integrated into CI/CD processes, allowing architectural issues to be detected already at earlier lifecycle stages.
- **FW2 - Extension of the Anti-Pattern Catalogue (addressing L2)**  
  Future work could extend the current set of supported architectural anti-patterns by incorporating additional runtime-detectable patterns and alternative definitions proposed in the literature. This includes both technical anti-patterns and, where feasible, organisational anti-patterns that may manifest indirectly through runtime behaviour.
- **FW3 - Scalability-Oriented Reasoning and Data Deduplication Strategies (addressing L3)**  
  To address scalability challenges, future research could explore alternative reasoning architectures and optimisation strategies for handling large volumes of telemetry data. This includes selective ontology population, pattern-specific reasoning scopes and data reduction techniques. In addition, future work could investigate partitioned or incremental reasoning approaches that focus on relevant subsets of the ontology.
- **FW4 - Large-Scale and Long-Running Real-World Evaluation (addressing L4)**   
  Further validation under higher load and more heterogeneous conditions represents an important direction for future work. Once scalability challenges are sufficiently addressed, the proposed research prototype could be deployed as a continuously running governance validation service in a real-world environment. In this context, usability aspects, such as configurable anti-pattern selection, comprehensible reporting and actionable feedback for practitioners, should also be systematically examined.
- **FW5 - Multi-View Ontology Extension (addressing L5)** 
  Future work could extend the proposed ontology beyond service- and interaction-level semantics by incorporating additional viewpoints, such as infrastructure-level or platform-level aspects, where suitable telemetry and configuration data are available.
- **FW6 - Instrumentation Guidelines and Organisational Integration (addressing L6)**  
  Future work could focus on improving adoption by defining clear instrumentation requirements and best practices for semantic runtime governance validation. This includes establishing a catalogue of required telemetry attributes, integrating instrumentation expectations into development guidelines or definitions of done and improving organisational support mechanisms to lower adoption barriers.

More details on limitations and future work can be found in Chapter 8 of the thesis.

## Author
**Christian Bieri**  
Site Reliability Engineer  
Double Degree Student (MSc Computer Science, MSc Information Systems)  
christian.bieri@students.fhnw.ch  
christian.bieri@studenti.unicam.it

## License
This repository is licensed under the terms of the [MIT license](/LICENSE.txt).
