import frappe

def get_context(context):
    context.login_required = 0
    return context