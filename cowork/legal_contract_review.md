# Cowork Task Brief — Commercial Contract Redline & Risk Review

## 1. Directory Isolation Rules (Strict)
- **Read-Only Input**: `01_Input/` (draft contract `.docx`/`.pdf`, company standard playbook, prior signed reference template). **NEVER overwrite original documents in `01_Input/`.**
- **Output Destination**: `02_Deliverables/`.

## 2. Objective
Perform a clause-by-clause commercial risk audit against our internal legal playbook, highlighting liability caps, IP ownership, auto-renewal traps, termination notice windows, and data-processing obligations.

## 3. Risk Severity Rubric
- **P0 (Blocker)**: Uncapped liability, unilateral IP assignment of pre-existing background IP, unrestricted data sharing with third parties, or non-mutual indemnification.
- **P1 (Negotiate)**: Payment terms > Net 60, auto-renewal notice > 45 days, unilateral price escalation > 5% YoY, governing law outside agreed jurisdictions.
- **P2 (Clarify)**: Ambiguous SLA definitions, missing acceptance criteria, undefined capitalized terms.

## 4. Required Deliverables in `02_Deliverables/`
- `risk_register.md` — Table with `Clause # | Severity (P0/P1/P2) | Quoted Excerpt | Risk Explanation | Proposed Fallback Wording`.
- `negotiation_email_draft.md` — Concise, polite email summarizing P0/P1 asks for external counsel or vendor account manager.

## 5. Guardrails
- Quote exact section numbers and verbatim phrases from the source file; mark any scanned/OCR ambiguity explicitly as `[VERIFY_ORIGINAL]`.
- Include a clear disclaimer that the output is an engineering/legal-ops first pass and does not constitute formal legal advice.
