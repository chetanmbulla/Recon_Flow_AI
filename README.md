# ReconFlow AI — Zero-Budget PoC

Local-first demonstration of supplier invoice reconciliation for manufacturing finance teams.

## Run
Requires Python 3.10+.

**Windows PowerShell**
```powershell
py -m venv .venv
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
Open http://localhost:8501.

## Demo
The sample dataset contains an exact match, a receipt quantity shortfall, a unit-price mismatch and a duplicate invoice candidate. Click **Restore sample data** in the sidebar to reset.

## Architecture
Streamlit UI → Python deterministic reconciliation engine → CSV dataframes + local SQLite import history.

## Test
```bash
pytest -q
```

## Repository
```text
reconflow-poc/
├── app.py
├── reconflow/engine.py
├── reconflow/storage.py
├── data/sample/{invoices,purchase_orders,grns}.csv
├── tests/test_engine.py
└── docs/
```

## Limitations
No OCR/PDF extraction, AI, ERP integration, authentication, tenant isolation, approvals or payment execution. SQLite and local session data are for demonstration only. Do not use real customer data until security and privacy controls are reviewed.
