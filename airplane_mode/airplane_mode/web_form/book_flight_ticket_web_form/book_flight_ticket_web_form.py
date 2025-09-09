import frappe

def get_context(context):
	# do your magic here
    user = frappe.session.user
    roles = frappe.get_roles(user)
    context.is_flight_passenger = "Flight Passenger" in roles
    return context
    