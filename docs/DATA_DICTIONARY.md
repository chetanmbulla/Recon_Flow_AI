# Data Dictionary

## Invoice CSV
invoice_number, supplier_code, invoice_date, po_number, currency, line_number, item_code, description, quantity, unit_price, tax_amount, line_total.

## Purchase order CSV
po_number, supplier_code, po_date, currency, line_number, item_code, description, ordered_quantity, unit_price, line_total, status.

## GRN CSV
grn_number, po_number, receipt_date, line_number, item_code, accepted_quantity, rejected_quantity, status.

Dates use YYYY-MM-DD. Numeric values use decimal notation. Currency uses ISO 4217 (e.g. INR). PoC assumes invoice line_total is comparable to quantity × unit price before tax. Confirm this convention for each customer before pilot use.
