import frappe
from frappe.utils import today, getdate

def expire_contracts():
    contracts = frappe.get_all(
        "Lease Contract",
        filters={"status": "Active"},
        fields=["name", "end_date"]
    )

    for c in contracts:
        if c.end_date and getdate(c.end_date) < getdate(today()):
            # expire contract
            frappe.db.set_value("Lease Contract", c.name, "status", "Expired")

            # related shops
            shops = frappe.get_all("Shop", filters={"contract": c.name}, fields=["name", "lease_unit"])
            for s in shops:
                frappe.db.set_value("Shop", s.name, "status", "Inactive")
                frappe.db.set_value("Lease Unit", s.lease_unit, "status", "Vacant")

            frappe.logger().info(f"Contract {c.name} expired.")

    frappe.db.commit()
