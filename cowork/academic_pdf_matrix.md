# Cowork Task Brief — Multi-PDF Academic Literature Matrix

## 1. Directory Isolation Rules (Strict)
- **Read-Only Input**: `01_Input/` (15–40 peer-reviewed PDFs or preprints + optional `research_questions.md`). **NEVER rename or delete source PDFs.**
- **Output Destination**: `02_Deliverables/`.

## 2. Objective
Synthesize all PDFs in `01_Input/` into a structured comparative evidence matrix, methodological gap map, and citation-verified BibTeX file.

## 3. Extraction Schema (Per Paper)
- Citation key (`FirstAuthorYearShortTitle`), Venue/Year, Primary Research Question
- Dataset / Sample Size & Experimental Baseline
- Core Quantitative Result (exact reported metrics + page/table number)
- Limitations & Threats to Validity acknowledged by authors

## 4. Required Deliverables in `02_Deliverables/`
- `literature_matrix.csv` — Clean tabular comparison across all papers.
- `synthesis_report.md` — Thematic synthesis grouped by methodology, contradictions across studies, and open research gaps.
- `verified_references.bib` — Only entries directly extracted from files in `01_Input/`; mark missing DOIs as `TODO_VERIFY_DOI` instead of guessing.

## 5. Guardrails
- **Zero citation fabrication**: Every claim in `synthesis_report.md` must cite a filename/citation key present in `01_Input/`.
- If a PDF contains unreadable formulas or figures, flag `(see Figure X, p.Y)` instead of speculating numerical values.
