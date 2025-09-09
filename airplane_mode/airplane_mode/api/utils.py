import frappe

@frappe.whitelist()
def check_gate_status(gate, airport):
    status = frappe.db.get_value("Airport Gate", {"name": gate, "airport": airport}, "status")
    return status or "Unknown"