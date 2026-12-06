# PoC Scope

## Goal
Prove the core invoice-to-PO-to-GRN reconciliation workflow before spending money on OCR, AI, cloud hosting or ERP connectors.

## Included
- CSV upload for invoice, PO and GRN records
- Basic schema validation
- Exact supplier / PO / item-code checks
- Price, quantity and receipt checks
- Duplicate invoice candidate detection within the uploaded invoice set
- Exception results and CSV export

## Excluded
OCR, PDF extraction, LLM, ERP APIs, SaaS tenancy, authentication, approvals, payment execution and production security.

## PoC exit criteria
1. Finance user can import sample files.
2. Sample match and mismatch cases show expected results.
3. Each exception has a readable reason.
4. Results can be exported.
5. At least three target finance users review the workflow and provide feedback.

## Validate with customers
Confirm their PO/GRN export formats, item matching keys, partial receipt rules, credit note handling, tolerance policy, invoice volume and willingness to pay.
