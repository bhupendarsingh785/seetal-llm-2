# Self-model: capability registry, knowledge graph, evidence ledger (27 Dec 2026)

## 1. Capability registry — `scripts/capability_registry.py`
26 capabilities, 8 states (AVAILABLE_AND_VERIFIED / AVAILABLE_BUT_UNTESTED / PARTIALLY_AVAILABLE /
IMPLEMENTED_BUT_BROKEN / NOT_IMPLEMENTED / EXTERNAL_DEPENDENCY_REQUIRED / PERMISSION_REQUIRED / RESOURCE_LIMITED).
Abhi: **VERIFIED 6 · PARTIAL 17 · NOT_IMPLEMENTED 3** (reasoning, temporal, spatial).
Report: `reports/capability-registry.json`

## 2. Knowledge graph — `scripts/knowledge_graph.py`
Nodes: scripts 51 · docs 52 · data 15 · platforms 12 = **130 nodes**, **205 edges**
(uses_data 41, imports 14, mentions 150). Graph: `reports/knowledge-graph.json`.
Kisi bhi file se puchho: "isko kaun use karta hai" → graph edge.

## 3. Evidence ledger — `scripts/evidence_ledger.py`
Append-only JSONL: task_id, execution_id, status, executed, verified, evidence, error, timestamp.
States: CREATED → VALIDATING → EXECUTING → VERIFYING → COMPLETED_VERIFIED / FAILED / BLOCKED ...
Abhi 6 rows: 4 VERIFIED_COMPLETE · 1 NOT_EXECUTED (VAANI training) · 1 BLOCKED (Kaggle).
`--add`, `--list`, `--summary`.
