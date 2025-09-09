import frappe

def execute() :
    airports = frappe.get_all("Airport", fields=["name", "code"])
    for airport in airports :
        for alphabet in ["A", "B", "C", "D", "E"] :
            for number in ["1", "2", "3", "4", "5"] :
                gate = frappe.new_doc("Airport Gate")
                gate.update({
                    "airport": airport["name"],
                    "airport_code": airport["code"],
                    "status" : "Available",
                    "gate_number" : alphabet+number                
                })
                gate.name = f"{airport['code']}-{alphabet}{number}"
                gate.insert()
                
    frappe.db.commit()