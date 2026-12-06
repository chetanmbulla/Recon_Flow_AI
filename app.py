from pathlib import Path
from decimal import Decimal
import pandas as pd
import streamlit as st
from reconflow.engine import reconcile
from reconflow.storage import init_db, record_import, history

st.set_page_config(page_title="ReconFlow AI PoC",page_icon="🧾",layout="wide")
st.title("🧾 ReconFlow AI")
st.caption("Zero-budget PoC | Invoice ↔ Purchase Order ↔ Goods Receipt reconciliation")
S=Path("data/sample")
REQ={
"invoices":["invoice_number","supplier_code","invoice_date","po_number","currency","line_number","item_code","description","quantity","unit_price","tax_amount","line_total"],
"purchase_orders":["po_number","supplier_code","po_date","currency","line_number","item_code","description","ordered_quantity","unit_price","line_total","status"],
"grns":["grn_number","po_number","receipt_date","line_number","item_code","accepted_quantity","rejected_quantity","status"]}
def read_sample(k): return pd.read_csv(S/f"{k}.csv",dtype=str).fillna("")
def valid(df,k):
    missing=[x for x in REQ[k] if x not in df.columns]
    if missing: raise ValueError("Missing columns: "+", ".join(missing))
    return df
init_db()
for k in REQ:
    if f"data_{k}" not in st.session_state: st.session_state[f"data_{k}"]=read_sample(k)
with st.sidebar:
    st.header("PoC settings")
    if st.button("Restore sample data",use_container_width=True):
        for k in REQ: st.session_state[f"data_{k}"]=read_sample(k)
        st.success("Sample data restored")
    pt=st.number_input("Unit price tolerance",min_value=0.0,value=0.0,step=0.5)
    qt=st.number_input("Quantity tolerance",min_value=0.0,value=0.0,step=1.0)
    st.caption("Illustrative local controls only.")
def results():
    return reconcile(st.session_state.data_invoices,st.session_state.data_purchase_orders,
                     st.session_state.data_grns,Decimal(str(pt)),Decimal(str(qt)))
tabs=st.tabs(["Overview","Import CSV","Reconciliation","Import history","Limitations"])
with tabs[0]:
    r=results()
    a,b,c,d=st.columns(4)
    a.metric("Invoice lines",len(st.session_state.data_invoices))
    b.metric("PO lines",len(st.session_state.data_purchase_orders))
    c.metric("GRN lines",len(st.session_state.data_grns))
    d.metric("Exceptions",int((r.status=="EXCEPTION").sum()))
    st.dataframe(r,use_container_width=True,hide_index=True)
    st.info("MATCHED means only that this PoC's checks passed. It is not approval or payment authorization.")
with tabs[1]:
    st.write("Upload a CSV to replace the corresponding in-session dataset.")
    for k,label in [("invoices","Invoices"),("purchase_orders","Purchase orders"),("grns","Goods receipts / GRNs")]:
        f=st.file_uploader(label+" CSV",type=["csv"],key="up_"+k)
        if f:
            try:
                df=valid(pd.read_csv(f,dtype=str).fillna(""),k)
                st.session_state[f"data_{k}"]=df
                record_import(k,len(df))
                st.success(f"Imported {len(df)} rows.")
            except Exception as e: st.error(str(e))
    for k in REQ:
        st.download_button(f"Download {k} template",(S/f"{k}.csv").read_bytes(),f"{k}_template.csv","text/csv")
with tabs[2]:
    r=results()
    choices=st.multiselect("Status",["MATCHED","EXCEPTION"],default=["MATCHED","EXCEPTION"])
    r=r[r.status.isin(choices)]
    st.dataframe(r,use_container_width=True,hide_index=True)
    st.download_button("Export reconciliation CSV",r.to_csv(index=False).encode(), "reconflow_results.csv","text/csv")
with tabs[3]:
    st.dataframe(history(),use_container_width=True,hide_index=True)
with tabs[4]:
    st.warning("Local PoC only. Do not use with real customer financial data.")
    st.markdown("""
- CSV only; no OCR/PDF extraction.
- No login, multi-tenancy or RBAC.
- No ERP connectors or approval workflow.
- No payment execution.
- SQLite is local demonstration persistence only.
- Matching uses exact PO number and item code.
- Receipt quantities are aggregated; cumulative invoice-to-receipt allocation is not implemented.
""")
