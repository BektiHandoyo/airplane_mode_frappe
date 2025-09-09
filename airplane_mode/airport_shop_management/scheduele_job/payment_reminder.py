import frappe
from frappe.utils import getdate, add_months, today, add_days

def send_rent_reminders():
    today_date = getdate(today())

    contracts = frappe.get_all(
        "Lease Contract",
        filters={"status": "Active", "docstatus": 1},
        fields=["name", "tenant", "tenant.email as tenant_email", "start_date", "end_date",
                "payment_schedule", "rent_due", "rent_amount"]
    )

    for contract in contracts:
        start_date = getdate(contract.start_date)
        end_date = getdate(contract.end_date)

        if today_date > end_date:
            continue

        last_payment = frappe.db.get_value(
            "Rent Payment",
            filters={
                "contract": contract.name,
                "status": "Paid"
            },
            fieldname="payment_date",
            order_by="payment_date desc"
        )

        base_date = getdate(last_payment) if last_payment else start_date

        next_due_date = add_months(base_date, contract.payment_schedule)
        next_due_date = next_due_date.replace(day=contract.rent_due)

        days_diff = (today_date - next_due_date).days

        if today_date == next_due_date:
            frappe.sendmail(
                recipients=contract.tenant_email,
                subject=f"Rent Payment Reminder for {contract.name}",
                message=f"""
                Dear {contract.tenant},<br><br>
                Your rent of {contract.rent_amount} is due today ({next_due_date}).<br>
                Please make the payment to avoid penalties.
                """
            )
        elif days_diff == -7 :
            frappe.sendmail(
                recipients=contract.tenant_email,
                subject=f"Rent Payment Reminder for {contract.name}",
                message=f"""
                Dear {contract.tenant},<br><br>
                Your rent of {contract.rent_amount} is due next week ({next_due_date}).<br>
                Please prepare for the payment.
                """
            )
        elif 1 <= days_diff <= contract.rent_due: 
            frappe.sendmail(
                recipients=contract.tenant_email,
                subject=f"Rent Payment Reminder for {contract.name}",
                message=f"""
                Dear {contract.tenant},<br><br>
                Your rent of {contract.rent_amount} was due on ({next_due_date}).<br>
                Please pay immediately to avoid penalties. You have {contract.rent_due - days_diff} days left before penalty applies.
                """
            )
        elif days_diff > contract.rent_due:
            frappe.sendmail(
                recipients=contract.tenant_email,
                subject=f"Penalty Applied: Overdue Rent Payment for {contract.name}",
                message=f"""
                Dear {contract.tenant},<br><br>
                Your rent of {contract.rent_amount} was due on {next_due_date} and is now overdue.<br>
                A penalty of {contract.penalty} has been applied. Please settle your payment immediately.
                """
            )
        else :
            continue