import datetime as dt
import random

TODAY = dt.date(2026, 12, 18)

ORDERS = {
    "KB-1001": {"customer": "Ayesha Khan", "item": "Samsung Galaxy A55", "total_pkr": 109_999,
                "status": "delivered", "delivered_on": "2026-12-10", "category": "phone"},
    "KB-1002": {"customer": "Bilal Ahmed", "item": "Anker 20W charger", "total_pkr": 3_499,
                "status": "delivered", "delivered_on": "2026-11-20", "category": "accessory"},
    "KB-1003": {"customer": "Sana Raza", "item": "Dell Inspiron 15 laptop", "total_pkr": 189_000,
                "status": "in_transit", "expected_on": "2026-12-20", "courier": "TCS",
                "category": "laptop"},
    "KB-1004": {"customer": "Usman Ali", "item": "JBL Flip 6 speaker", "total_pkr": 32_500,
                "status": "delivered", "delivered_on": "2026-12-15", "category": "audio",
                "opened": True},
}

POLICY = {
    "return_window_days": 7,
    "opened_audio_restocking_fee_pct": 10,
}

TICKETS: dict[str, dict] = {}


def lookup_order(order_id: str) -> dict:
    order = ORDERS.get(order_id.strip().upper())
    if not order:
        return {"found": False, "message": f"No order with ID {order_id}"}
    return {"found": True, "order_id": order_id.upper(), **order}


def check_refund_policy(order_id: str) -> dict:
    order = ORDERS.get(order_id.strip().upper())
    if not order:
        return {"eligible": False, "reason": "Order not found"}
    if order["status"] != "delivered":
        return {"eligible": False, "reason": "Order is not delivered yet; it can be cancelled instead of refunded."}
    days = (TODAY - dt.date.fromisoformat(order["delivered_on"])).days
    if days > POLICY["return_window_days"]:
        return {"eligible": False,
                "reason": f"Delivered {days} days ago; the return window is {POLICY['return_window_days']} days."}
    result = {"eligible": True, "days_since_delivery": days, "refund_pkr": order["total_pkr"]}
    if order.get("opened") and order["category"] == "audio":
        fee = order["total_pkr"] * POLICY["opened_audio_restocking_fee_pct"] // 100
        result.update(refund_pkr=order["total_pkr"] - fee, restocking_fee_pkr=fee,
                      note="Opened audio items carry a 10% restocking fee.")
    return result


def create_support_ticket(order_id: str, summary: str, priority: str = "normal") -> dict:
    ticket_id = f"TKT-{random.randint(10000, 99999)}"
    TICKETS[ticket_id] = {"order_id": order_id, "summary": summary, "priority": priority}
    return {"ticket_id": ticket_id, "priority": priority,
            "sla": "4 hours" if priority == "high" else "24 hours"}


IMPLEMENTATIONS = {
    "lookup_order": lookup_order,
    "check_refund_policy": check_refund_policy,
    "create_support_ticket": create_support_ticket,
}


def execute(name: str, args: dict) -> tuple[dict, str]:
    fn = IMPLEMENTATIONS.get(name)
    if fn is None:
        return {"error": f"Unknown tool {name}"}, "error"
    try:
        return fn(**args), "success"
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}"}, "error"


def _inline(name: str, description: str, properties: dict, required: list[str]) -> dict:
    return {
        "type": "inline_function",
        "name": name,
        "config": {"inlineFunction": {
            "description": description,
            "inputSchema": {"type": "object", "properties": properties, "required": required},
        }},
    }


TOOL_SPECS = [
    _inline("lookup_order",
            "Look up a Karachi Bazaar order by ID (format KB-1234). Returns customer, item, "
            "price in PKR and delivery status.",
            {"order_id": {"type": "string", "description": "Order ID, e.g. KB-1001"}},
            ["order_id"]),
    _inline("check_refund_policy",
            "Check whether an order can be returned or refunded under store policy, and how "
            "much would be refunded.",
            {"order_id": {"type": "string"}},
            ["order_id"]),
    _inline("create_support_ticket",
            "Escalate to a human support agent. Use when the customer is unhappy, asks for a "
            "human, or the issue cannot be solved with the other tools.",
            {"order_id": {"type": "string"},
             "summary": {"type": "string", "description": "One-line summary of the problem"},
             "priority": {"type": "string", "enum": ["normal", "high"]}},
            ["order_id", "summary"]),
]
