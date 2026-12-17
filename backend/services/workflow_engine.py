from typing import Dict, Any

import repositories
from services.tally_service import enqueue_invoice, enqueue_payment


class WorkflowEngine:
    def run(self, intent: str, entities: Dict[str, Any]) -> Dict[str, Any]:
        try:
            return self._dispatch(intent, entities)
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}

    def _dispatch(self, intent: str, entities: Dict[str, Any]) -> Dict[str, Any]:
        if intent == "create_invoice":
            return self._create_invoice(entities)
        if intent == "record_payment":
            return self._record_payment(entities)
        if intent == "update_stock":
            return self._update_stock(entities)
        if intent == "low_stock":
            return self._low_stock()
        if intent == "customer_balance":
            return self._customer_balance(entities)
        if intent == "revenue_summary":
            return self._revenue_summary()
        if intent == "top_overdue_customers":
            return self._top_overdue_customers()
        if intent == "customers_summary":
            return self._customers_summary()
        if intent == "invoices_summary":
            return self._invoices_summary()
        if intent == "payments_summary":
            return self._payments_summary()
        if intent == "recent_activity":
            return self._recent_activity()
        if intent == "sync_summary":
            return self._sync_summary()
        return {"status": "ignored", "message": "Intent not recognized"}

    def _create_invoice(self, entities: Dict[str, Any]) -> Dict[str, Any]:
        if not entities.get("customer"):
            return {"status": "error", "message": "Customer name is required"}

        item = entities.get("item") or "Misc Item"
        qty = entities.get("qty") or 1
        amount = entities.get("amount") or 0
        if not amount:
            return {"status": "error", "message": "Please tell me the invoice amount"}
        price = amount / qty

        invoice = repositories.create_invoice(
            {
                "customer": entities.get("customer"),
                "amount": amount,
                "line_items": [
                    {"description": item, "qty": qty, "price": price},
                ],
            }
        )
        enqueue_invoice(invoice)

        return {
            "status": "ok",
            "action": "invoice_created",
            "data": {"invoice": invoice},
            "message": f"Invoice {invoice['number']} created",
        }

    def _record_payment(self, entities: Dict[str, Any]) -> Dict[str, Any]:
        if not entities.get("customer"):
            return {"status": "error", "message": "Customer name is required"}
        payment = repositories.create_payment(
            {
                "customer": entities.get("customer"),
                "amount": entities.get("amount") or 0,
                "method": "cash",
            }
        )
        enqueue_payment(payment)
        return {
            "status": "ok",
            "action": "payment_recorded",
            "data": {"payment": payment},
            "message": "Payment recorded",
        }

    def _update_stock(self, entities: Dict[str, Any]) -> Dict[str, Any]:
        if not entities.get("item"):
            return {"status": "error", "message": "Item name is required"}
        item = repositories.find_inventory_by_name(entities.get("item"))
        if not item:
            return {"status": "error", "message": "Item not found"}
        qty = int(entities.get("qty") or 0)
        raw = (entities.get("_raw") or "").lower()
        if any(k in raw for k in ["add", "received", "increase"]):
            new_stock = item["stock"] + qty
        elif any(k in raw for k in ["reduce", "remove", "sold", "decrease"]):
            new_stock = max(item["stock"] - qty, 0)
        else:
            new_stock = qty if qty else item["stock"]
        updated = repositories.update_inventory_stock(item["id"], new_stock)
        return {
            "status": "ok",
            "action": "stock_updated",
            "data": {"item": updated},
            "message": f"Stock updated for {updated['name']}",
        }

    def _low_stock(self) -> Dict[str, Any]:
        items = repositories.list_low_stock()
        return {
            "status": "ok",
            "action": "low_stock",
            "data": {"items": items},
            "message": "Low stock items fetched",
        }

    def _customer_balance(self, entities: Dict[str, Any]) -> Dict[str, Any]:
        # The regex parser often puts "balance of X" into the item slot.
        if not entities.get("customer") and entities.get("item"):
            entities = {**entities, "customer": entities["item"]}
        if not entities.get("customer"):
            return {"status": "error", "message": "Customer name is required"}
        customer = repositories.find_customer_by_name(entities.get("customer"))
        if not customer:
            return {"status": "error", "message": "Customer not found"}
        return {
            "status": "ok",
            "action": "customer_balance",
            "data": {"customer": customer},
            "message": f"{customer['company']} balance is {customer['balance']}",
        }

    def _revenue_summary(self) -> Dict[str, Any]:
        summary = repositories.dashboard_summary()
        return {
            "status": "ok",
            "action": "revenue_summary",
            "data": {"summary": summary},
            "message": f"Revenue {summary['revenue']} with {summary['lowStockItems']} low-stock items.",
        }

    def _top_overdue_customers(self) -> Dict[str, Any]:
        customers = repositories.top_overdue_customers()
        return {
            "status": "ok",
            "action": "top_overdue_customers",
            "data": {"customers": customers},
            "message": "Top overdue customers fetched.",
        }

    def _customers_summary(self) -> Dict[str, Any]:
        summary = repositories.customers_summary()
        return {
            "status": "ok",
            "action": "customers_summary",
            "data": {"summary": summary},
            "message": "Customers summary fetched.",
        }

    def _invoices_summary(self) -> Dict[str, Any]:
        summary = repositories.invoices_summary()
        return {
            "status": "ok",
            "action": "invoices_summary",
            "data": {"summary": summary},
            "message": "Invoices summary fetched.",
        }

    def _payments_summary(self) -> Dict[str, Any]:
        summary = repositories.payments_summary()
        return {
            "status": "ok",
            "action": "payments_summary",
            "data": {"summary": summary},
            "message": "Payments summary fetched.",
        }

    def _recent_activity(self) -> Dict[str, Any]:
        activity = repositories.list_recent_activity()
        return {
            "status": "ok",
            "action": "recent_activity",
            "data": {"activity": activity},
            "message": "Recent activity fetched.",
        }

    def _sync_summary(self) -> Dict[str, Any]:
        summary = repositories.sync_summary()
        return {
            "status": "ok",
            "action": "sync_summary",
            "data": {"summary": summary},
            "message": "Sync summary fetched.",
        }
