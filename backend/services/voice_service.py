from typing import Dict, Any

from services.entity_parser import parse_text
from services.workflow_engine import WorkflowEngine


def process_text(text: str) -> Dict[str, Any]:
    parsed = parse_text(text)
    engine = WorkflowEngine()
    result = engine.run(parsed["intent"], {**parsed["entities"], "_raw": parsed["raw"]})
    response_text = _build_response(parsed, result)
    return {
        "input": parsed["raw"],
        "intent": parsed["intent"],
        "entities": parsed["entities"],
        "result": result,
        "response": response_text,
    }


def _inr(value: Any) -> str:
    """Format a number the Indian way, e.g. 1234567 -> Rs 12,34,567."""
    try:
        n = int(round(float(value or 0)))
    except (TypeError, ValueError):
        return str(value)
    sign, digits = ("-" if n < 0 else ""), str(abs(n))
    if len(digits) > 3:
        head, tail = digits[:-3], digits[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        digits = ",".join(groups + [tail])
    return f"{sign}\u20b9{digits}"


def _build_response(parsed: Dict[str, Any], result: Dict[str, Any]) -> str:
    if result.get("status") == "error":
        return result.get("message", "Sorry, I need more details.")
    if result.get("action") == "invoice_created":
        inv = result["data"]["invoice"]
        return (
            f"Invoice {inv['number']} for {_inr(inv['amount'])} created for "
            f"{parsed['entities'].get('customer', '')} and queued for Tally."
        )
    if result.get("action") == "stock_updated":
        item = result.get("data", {}).get("item", {})
        return f"{item.get('name', 'Item')} stock is now {item.get('stock', 0)}."
    if result.get("action") == "payment_recorded":
        pay = result.get("data", {}).get("payment", {})
        return f"Payment of {_inr(pay.get('amount', 0))} recorded."
    if result.get("action") == "low_stock":
        items = result.get("data", {}).get("items", [])
        if not items:
            return "All items are above reorder level."
        names = ", ".join(i["name"] for i in items[:3])
        return f"Low stock: {names}."
    if result.get("action") == "customer_balance":
        cust = result.get("data", {}).get("customer", {})
        return f"{cust.get('company', 'Customer')} balance is {_inr(cust.get('balance', 0))}."
    if result.get("action") == "revenue_summary":
        summary = result.get("data", {}).get("summary", {})
        revenue = summary.get("revenue", 0)
        outstanding = summary.get("outstanding", 0)
        return f"Revenue collected {_inr(revenue)}. Still to collect {_inr(outstanding)}."
    if result.get("action") == "top_overdue_customers":
        customers = result.get("data", {}).get("customers", [])
        if not customers:
            return "No overdue customers found."
        names = ", ".join(c.get("company", "") for c in customers[:3])
        return f"Top overdue customers: {names}."
    if result.get("action") == "customers_summary":
        summary = result.get("data", {}).get("summary", {})
        return f"Customers {summary.get('total', 0)}. Overdue {summary.get('overdue', 0)}."
    if result.get("action") == "invoices_summary":
        summary = result.get("data", {}).get("summary", {})
        return (
            f"Invoices {summary.get('total', 0)}. Paid {summary.get('paid', 0)}, "
            f"pending {summary.get('pending', 0)}, overdue {summary.get('overdue', 0)}."
        )
    if result.get("action") == "payments_summary":
        summary = result.get("data", {}).get("summary", {})
        return f"{summary.get('total', 0)} payments totalling {_inr(summary.get('amount', 0))}."
    if result.get("action") == "recent_activity":
        activity = result.get("data", {}).get("activity", [])
        if not activity:
            return "No recent activity."
        return f"Recent activity: {activity[0].get('message', '')}."
    if result.get("action") == "sync_summary":
        summary = result.get("data", {}).get("summary", {})
        return (
            f"Sync queue total {summary.get('total', 0)}. "
            f"Pending {summary.get('pending', 0)}, failed {summary.get('failed', 0)}."
        )
    return result.get("message", "Done.")
