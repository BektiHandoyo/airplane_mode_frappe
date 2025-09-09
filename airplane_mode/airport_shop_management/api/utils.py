import frappe
import datetime

@frappe.whitelist()
def accept_amendment(contract):
    print("accept_amandment API has been called")
    old_contract = frappe.get_doc("Lease Contract", contract)
    old_contract.cancel()

    new_contract = frappe.copy_doc(old_contract)
    new_contract.amended_from = old_contract.name
    new_contract.status = "Active"
    new_contract.insert()

    return {"new_contract": new_contract.name}

@frappe.whitelist(allow_guest=True)
def get_shop_list():
    if frappe.session.user == "Guest":
        return "You must be logged in to view this resource"

    shops = frappe.get_all("Shop", fields=["*"])
    return shops


@frappe.whitelist(allow_guest=True)
def get_unit_list():
    if frappe.session.user == "Guest":
        return "You must be logged in to view this resource"

    shops = frappe.get_all("Lease Unit", fields=["*"])
    return shops

@frappe.whitelist(allow_guest=True)
def create_shop_contract(
    start_date=None,
    end_date=None,
    rent_amount=None,
    lease_unit=None,
    payment_scheduele=None,
    rent_due=None,
    penalty=500000
):
    try :
        
        missing = []
        for p in ["start_date", "end_date", "rent_amount", "lease_unit", "payment_scheduele", "rent_due"] :
            if locals().get(p) == None :
                missing.append(p)    

        if missing:
            # Ambil metadata untuk bantu user
            contract_metadata = frappe.get_meta("Lease Contract")
            shown_metadata = []
            not_shown = ("column_break", "section_break", "amended_from", "contract_duration_section", "status", 'cancellation_reason', 'cancel_detail')
            for field in contract_metadata.fields:
                if field.fieldname.startswith(not_shown):
                    continue
                metadata = {
                    "fieldname": field.fieldname,
                    "label": field.label,
                    "fieldtype":field.fieldtype
                }
                if field.description:
                    metadata["description"] = field.description
                if field.non_negative :
                    metadata["Non Negative"] = True
                if field.options :
                    metadata["Options"] = field.options.split("\n")
                shown_metadata.append(metadata)

            return {
                "error": f"Missing required fields: {', '.join(missing)}",
                "fields": shown_metadata
            }
        
        user_session = frappe.get_doc("User", frappe.session.user)
        role = user_session.roles[0].role
        if role != "Tenant User" :
            return {"error" : "You must be logged in as Tenant User to view this resource"} 
        owned_tenant = frappe.db.get_value("Tenant", user_session.name, "name" )
        if not owned_tenant :
            return {"error" : "Your tenant profile isn't registered yet, register first on /shop-leads"}
        
        new_contract = frappe.new_doc("Lease Contract")
        new_contract.update({
            "rent_amount" : int(rent_amount),
            "tenant" : owned_tenant,
            "status" : "Under Review",
            "start_date" : start_date,
            "end_date" : end_date,
            "lease_unit" : lease_unit,
            "payment_schedule" : int(payment_scheduele),
            "rent_due" : int(rent_due),
            "penalty" : penalty
        })

        new_contract.owner = user_session.name

        new_contract.insert(ignore_permissions=True)

        return {"success": True, "contract": new_contract.name, "message":"Your contract has been made, waiting for aiport authority's validation. Check your company's e-mail regularly if the contract's accepted."}
    except Exception as e :
        if "Incorrect date value" in e.__str__() :
            return "The date format should be {YYYY}-{MM}-{DD}"
        return f"An error occured: {e}"
