from decimal import Decimal, InvalidOperation
import pandas as pd

def dec(v):
    try:
        if v is None or pd.isna(v) or str(v).strip()=="":
            return Decimal("0")
        return Decimal(str(v).replace(",", "").strip())
    except (InvalidOperation, ValueError):
        return Decimal("0")

def norm(v):
    return "" if v is None or pd.isna(v) else str(v).strip().upper()

def reconcile(invoices, purchase_orders, grns, price_tolerance=Decimal("0"), quantity_tolerance=Decimal("0")):
    po_map = {}
    for _, p in purchase_orders.iterrows():
        po_map.setdefault((norm(p.get("po_number")), norm(p.get("item_code"))), []).append(p)
    receipts = {}
    for _, g in grns.iterrows():
        if norm(g.get("status", "POSTED")) in {"CANCELLED", "REVERSED"}:
            continue
        k=(norm(g.get("po_number")), norm(g.get("item_code")))
        receipts[k]=receipts.get(k, Decimal("0"))+dec(g.get("accepted_quantity"))
    dup={}
    for _, i in invoices.iterrows():
        k=(norm(i.get("supplier_code")), norm(i.get("invoice_number")), norm(i.get("currency")))
        dup[k]=dup.get(k,0)+1
    out=[]
    for _, i in invoices.iterrows():
        po_num,item,supplier=norm(i.get("po_number")),norm(i.get("item_code")),norm(i.get("supplier_code"))
        currency,invno=norm(i.get("currency")),norm(i.get("invoice_number"))
        matches=po_map.get((po_num,item),[])
        p=matches[0] if matches else None
        exc=[]
        qty,price,total=dec(i.get("quantity")),dec(i.get("unit_price")),dec(i.get("line_total"))
        if p is None:
            exc.append("PO_NOT_FOUND")
        else:
            if supplier != norm(p.get("supplier_code")): exc.append("SUPPLIER_MISMATCH")
            if currency != norm(p.get("currency")): exc.append("CURRENCY_MISMATCH")
            po_qty,po_price=dec(p.get("ordered_quantity")),dec(p.get("unit_price"))
            if abs(price-po_price)>price_tolerance: exc.append("UNIT_PRICE_MISMATCH")
            if qty-po_qty>quantity_tolerance: exc.append("INVOICE_QTY_EXCEEDS_PO")
            if abs(total-(qty*po_price))>price_tolerance: exc.append("LINE_AMOUNT_MISMATCH")
        received=receipts.get((po_num,item),Decimal("0"))
        if received==0: exc.append("GRN_NOT_FOUND")
        elif qty-received>quantity_tolerance: exc.append("INVOICE_QTY_EXCEEDS_RECEIPT")
        if dup.get((supplier,invno,currency),0)>1: exc.append("DUPLICATE_INVOICE_CANDIDATE")
        out.append({
            "invoice_number":i.get("invoice_number",""),"supplier_code":i.get("supplier_code",""),
            "po_number":i.get("po_number",""),"item_code":i.get("item_code",""),"currency":currency,
            "invoice_quantity":str(qty),"po_ordered_quantity":str(dec(p.get("ordered_quantity"))) if p is not None else "",
            "grn_accepted_quantity":str(received),"invoice_unit_price":str(price),
            "po_unit_price":str(dec(p.get("unit_price"))) if p is not None else "",
            "invoice_line_total":str(total),"status":"EXCEPTION" if exc else "MATCHED",
            "exceptions":"; ".join(sorted(set(exc))) if exc else "All configured PoC checks passed."
        })
    return pd.DataFrame(out)
