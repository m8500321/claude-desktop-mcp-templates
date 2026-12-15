# Cowork Task Brief — Monthly Finance & Expense Reconciliation

## 1. Directory Isolation Rules (Strict)
- **Read-Only Input**: `01_Input/` (bank CSV exports, vendor invoices PDF/XLSX, cost-center mapping table). **NEVER modify, rename, or delete files inside `01_Input/`.**
- **Output Destination**: `02_Deliverables/` (all generated reports, reconciled CSV/XLSX, and exception logs).

## 2. Objective
Reconcile bank statement rows against vendor invoices for the target billing month, flag unmatched entries or tax-rate discrepancies, and generate an audit-ready summary package.

## 3. Step-by-Step Workflow
1. Inventory every file in `01_Input/` and verify date range, currency, and encoding (UTF-8 / GBK).
2. Normalize amounts to exact integers (cents / fen) before summing — do not rely on floating-point rounding.
3. Match bank debits against invoices by `(vendor, exact_amount, date ± 3 business days)`.
4. Separate all items into three buckets:
   - `MATCHED`: 1:1 confirmed pairs with invoice reference ID.
   - `PARTIAL_OR_FX_DIFF`: matched vendor/date with FX or fee delta (list exact delta).
   - `UNMATCHED`: missing invoice or duplicate charge requiring finance review.

## 4. Required Deliverables in `02_Deliverables/`
- `reconciliation_summary.md` — Executive totals, match rate %, and top 10 exceptions with source file + line numbers.
- `reconciled_ledger.csv` — UTF-8 with BOM (Excel-friendly on Windows), columns: `txn_date,vendor,currency,bank_amount,invoice_id,invoice_amount,delta,status,source_file`.
- `missing_invoices_checklist.md` — Actionable follow-up list grouped by department owner.

## 5. Stop Conditions & Guardrails
- If any file is password-protected or unreadable, log it in `reconciliation_summary.md` under `Unreadable Files` and continue.
- Never fabricate invoice numbers or extrapolate missing line items.
