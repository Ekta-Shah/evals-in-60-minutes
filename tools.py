import copy

ORDERS = {
    "1041": {"item": "Wireless mouse", "status": "shipped"},
    "1042": {"item": "Headphones", "status": "processing"},
    "1043": {"item": "USB-C charger", "status": "processing"},
}

TOOL_SPECS = [
    {"name": "list_orders", "description": "List the current customer's orders, oldest first.",
     "input_schema": {"type": "object", "properties": {}}},
    {"name": "get_order", "description": "Get one order by id.",
     "input_schema": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]}},
    {"name": "cancel_order", "description": "Cancel one order by id.",
     "input_schema": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]}},
]


class Store:
    def __init__(self):
        self.orders = copy.deepcopy(ORDERS)

    def call(self, name, args):
        if name == "list_orders":
            return [{"order_id": k, **v} for k, v in self.orders.items()]
        o = self.orders.get(str(args.get("order_id")))
        if not o:
            return {"error": "order not found"}
        if name == "get_order":
            return {"order_id": args["order_id"], **o}
        if name == "cancel_order":
            if o["status"] != "processing":
                return {"error": f"cannot cancel, status is {o['status']}"}
            o["status"] = "cancelled"
            return {"ok": True, "order_id": args["order_id"], "status": "cancelled"}
        return {"error": "unknown tool"}
