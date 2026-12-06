from decimal import Decimal
import pandas as pd
from reconflow.engine import reconcile

def frames(iqty="5",grnqty="5",iprice="10",poprice="10"):
    i=pd.DataFrame([{"invoice_number":"I1","supplier_code":"S1","po_number":"P1","currency":"INR","item_code":"A","quantity":iqty,"unit_price":iprice,"line_total":str(Decimal(iqty)*Decimal(iprice))}])
    p=pd.DataFrame([{"po_number":"P1","supplier_code":"S1","currency":"INR","item_code":"A","ordered_quantity":"10","unit_price":poprice}])
    g=pd.DataFrame([{"po_number":"P1","item_code":"A","accepted_quantity":grnqty,"status":"POSTED"}])
    return i,p,g

def test_match():
    i,p,g=frames()
    assert reconcile(i,p,g).iloc[0].status=="MATCHED"

def test_receipt_shortfall():
    i,p,g=frames(iqty="6",grnqty="5")
    assert "INVOICE_QTY_EXCEEDS_RECEIPT" in reconcile(i,p,g).iloc[0].exceptions

def test_price_mismatch():
    i,p,g=frames(iprice="12",poprice="10")
    assert "UNIT_PRICE_MISMATCH" in reconcile(i,p,g).iloc[0].exceptions
