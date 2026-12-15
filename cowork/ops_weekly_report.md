# Cowork Task Brief — Weekly Product & Ops Telemetry Digest

## 1. Directory Isolation Rules (Strict)
- **Read-Only Input**: `01_Input/` (weekly analytics CSVs, support ticket exports, release notes, incident postmortems). **NEVER modify raw exports.**
- **Output Destination**: `02_Deliverables/`.

## 2. Objective
Transform heterogeneous weekly operational exports into a 1-page leadership brief, a top-5 root-cause issue cluster table, and next-week action owners.

## 3. Analysis Checklist
1. Compute WoW (week-over-week) deltas for activation, conversion, error rate, and median resolution time.
2. Cluster customer support tickets into at most 6 concrete failure modes (with exact ticket counts and representative anonymized excerpts).
3. Cross-reference error spikes against timestamps in release notes / incident logs.

## 4. Required Deliverables in `02_Deliverables/`
- `weekly_exec_brief.md` — 3-bullet TL;DR, KPI delta table, Top 3 wins, Top 3 blockers, and prioritized next-week checklist.
- `ticket_clusters.csv` — Cluster label, ticket count, % share, linked release/incident, suggested engineering/product action.

## 5. Guardrails
- Strip or mask PII (emails, phone numbers, order IDs, IP addresses) before writing any summary file in `02_Deliverables/`.
- Clearly separate verified metrics from hypotheses (`[Hypothesis]`).
