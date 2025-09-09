import frappe

def execute():
    passengers = frappe.db.get_all("Flight Passenger")
    for p in passengers :
        passenger = frappe.get_doc("Flight Passenger", p.name)
        passenger.full_name = f"{passenger.first_name} {passenger.last_name}"
        passenger.save()

    frappe.db.commit()