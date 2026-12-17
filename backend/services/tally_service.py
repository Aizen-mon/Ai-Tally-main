import json
import urllib.request
from xml.sax.saxutils import escape
from typing import Dict, Any, Optional

from config import TALLY_ENDPOINT, OFFLINE_ONLY
from db import now_iso
import repositories


def build_invoice_xml(invoice: Dict[str, Any]) -> str:
    date_str = invoice.get("date") or now_iso()[:10]
    date_yyyymmdd = date_str.replace("-", "")
    party_ledger = escape(invoice.get("party_ledger") or "Customer Ledger Name")
    sales_ledger = escape(invoice.get("sales_ledger") or "Sales Account")
    
    subtotal = invoice.get("subtotal") or sum(
        (li.get("qty") or 0) * (li.get("price") or 0) for li in invoice.get("line_items", [])
    )
    if subtotal == 0:
        subtotal = invoice.get('amount', 0)
        
    xml = f"""<ENVELOPE>
  <HEADER>
    <TALLYREQUEST>Import Data</TALLYREQUEST>
  </HEADER>
  <BODY>
    <IMPORTDATA>
      <REQUESTDESC>
        <REPORTNAME>Vouchers</REPORTNAME>
        <STATICVARIABLES>
          <SVCURRENTCOMPANY>##SVCURRENTCOMPANY##</SVCURRENTCOMPANY>
        </STATICVARIABLES>
      </REQUESTDESC>
      <REQUESTDATA>
        <TALLYMESSAGE xmlns:UDF="TallyUDF">
          <VOUCHER VCHTYPE="Sales" ACTION="Create" OBJVIEW="Accounting Voucher View">
            <DATE>{date_yyyymmdd}</DATE>
            <VOUCHERTYPENAME>Sales</VOUCHERTYPENAME>
            <VOUCHERNUMBER>{escape(invoice.get('number', ''))}</VOUCHERNUMBER>
            <PARTYLEDGERNAME>{party_ledger}</PARTYLEDGERNAME>
            <PERSISTEDVIEW>Invoice Voucher View</PERSISTEDVIEW>
            
            <ALLLEDGERENTRIES.LIST>
              <LEDGERNAME>{party_ledger}</LEDGERNAME>
              <ISDEEMEDPOSITIVE>Yes</ISDEEMEDPOSITIVE>
              <AMOUNT>-{invoice.get('amount', 0)}</AMOUNT>
            </ALLLEDGERENTRIES.LIST>
            
            <ALLLEDGERENTRIES.LIST>
              <LEDGERNAME>{sales_ledger}</LEDGERNAME>
              <ISDEEMEDPOSITIVE>No</ISDEEMEDPOSITIVE>
              <AMOUNT>{subtotal}</AMOUNT>"""

    for li in invoice.get("line_items", []):
        item_name = escape(li.get("item_name") or "Unknown Item")
        qty = li.get("qty", 0)
        price = li.get("price", 0)
        amount = qty * price
        
        xml += f"""
              <INVENTORYALLOCATIONS.LIST>
                 <STOCKITEMNAME>{item_name}</STOCKITEMNAME>
                 <RATE>{price}/pcs</RATE>
                 <AMOUNT>{amount}</AMOUNT>
                 <ACTUALQTY>{qty} pcs</ACTUALQTY>
                 <BILLEDQTY>{qty} pcs</BILLEDQTY>
              </INVENTORYALLOCATIONS.LIST>"""

    xml += """
            </ALLLEDGERENTRIES.LIST>"""
            
    for tax in invoice.get("taxes", []):
        xml += f"""
            <ALLLEDGERENTRIES.LIST>
              <LEDGERNAME>{escape(tax['ledger'])}</LEDGERNAME>
              <ISDEEMEDPOSITIVE>No</ISDEEMEDPOSITIVE>
              <AMOUNT>{tax['amount']}</AMOUNT>
            </ALLLEDGERENTRIES.LIST>"""

    xml += """
          </VOUCHER>
        </TALLYMESSAGE>
      </REQUESTDATA>
    </IMPORTDATA>
  </BODY>
</ENVELOPE>"""
    return xml


def send_to_tally(payload: str) -> Optional[str]:
    if OFFLINE_ONLY or not TALLY_ENDPOINT:
        return None
    req = urllib.request.Request(
        TALLY_ENDPOINT,
        data=payload.encode("utf-8"),
        headers={"Content-Type": "application/xml"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return resp.read().decode("utf-8")


def enqueue_invoice(invoice: Dict[str, Any]) -> Dict[str, Any]:
    payload = {
        "type": "invoice",
        "invoice": invoice,
        "xml": build_invoice_xml(invoice),
        "queued_at": now_iso(),
    }
    return repositories.insert_sync_queue("invoice", payload)


def enqueue_payment(payment: Dict[str, Any]) -> Dict[str, Any]:
    payload = {"type": "payment", "payment": payment, "queued_at": now_iso()}
    return repositories.insert_sync_queue("payment", payload)


def attempt_sync(item: Dict[str, Any]) -> Dict[str, Any]:
    payload = json.loads(item["payload_json"])
    try:
        xml = payload.get("xml") or ""
        if xml:
            send_to_tally(xml)
        repositories.update_sync_status(item["id"], "done")
        return {"status": "done"}
    except Exception as exc:
        repositories.update_sync_status(item["id"], "failed", str(exc))
        return {"status": "failed", "error": str(exc)}
