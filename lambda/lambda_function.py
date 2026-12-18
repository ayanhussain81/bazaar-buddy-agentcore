import json
import random

ORDERS = {
    "KB-1001": {"customer": "Ayesha Khan", "item": "Samsung Galaxy A55", "total_pkr": 109999,
                "status": "delivered", "delivered_on": "2026-12-10"},
    "KB-1002": {"customer": "Bilal Ahmed", "item": "Anker 20W charger", "total_pkr": 3499,
                "status": "delivered", "delivered_on": "2026-11-20"},
    "KB-1003": {"customer": "Sana Raza", "item": "Dell Inspiron 15 laptop", "total_pkr": 189000,
                "status": "in_transit", "courier": "TCS", "expected_on": "2026-12-20"},
    "KB-1004": {"customer": "Usman Ali", "item": "JBL Flip 6 speaker", "total_pkr": 32500,
                "status": "delivered", "delivered_on": "2026-12-15", "box_opened": True},
}

DAYS_SINCE_DELIVERY = {"KB-1001": 8, "KB-1002": 28, "KB-1004": 3}
RETURN_WINDOW_DAYS = 7


def lookup_order(args):
    oid = str(args.get("order_id", "")).strip().upper()
    order = ORDERS.get(oid)
    return {"found": True, "order_id": oid, **order} if order else {"found": False, "message": f"No order {oid}"}


def check_refund_policy(args):
    oid = str(args.get("order_id", "")).strip().upper()
    order = ORDERS.get(oid)
    if not order:
        return {"eligible": False, "reason": "Order not found"}
    if order["status"] != "delivered":
        return {"eligible": False, "reason": "Not delivered yet; it can be cancelled instead."}
    days = DAYS_SINCE_DELIVERY[oid]
    if days > RETURN_WINDOW_DAYS:
        return {"eligible": False, "reason": f"Delivered {days} days ago; return window is {RETURN_WINDOW_DAYS} days."}
    refund = order["total_pkr"]
    result = {"eligible": True, "days_since_delivery": days, "refund_pkr": refund}
    if order.get("box_opened"):
        fee = refund // 10
        result.update(refund_pkr=refund - fee, restocking_fee_pkr=fee, note="Opened items carry a 10% restocking fee.")
    return result


def create_support_ticket(args):
    priority = args.get("priority", "normal")
    return {"ticket_id": f"TKT-{random.randint(10000, 99999)}", "priority": priority,
            "sla": "4 hours" if priority == "high" else "24 hours"}


TOOLS = {"lookup_order": lookup_order, "check_refund_policy": check_refund_policy,
         "create_support_ticket": create_support_ticket}


def lambda_handler(event, context):
    print("event:", json.dumps(event, default=str))
    tool = ""
    if context is not None and getattr(context, "client_context", None):
        tool = (getattr(context.client_context, "custom", None) or {}).get("bedrockAgentCoreToolName", "")
    tool = tool or event.get("name", "")
    tool = tool.split("___", 1)[-1]
    args = event.get("arguments", event)
    fn = TOOLS.get(tool)
    if fn is None:
        return {"status": "error", "result": f"Unknown tool: {tool}"}
    return {"status": "success", "result": json.dumps(fn(args))}
