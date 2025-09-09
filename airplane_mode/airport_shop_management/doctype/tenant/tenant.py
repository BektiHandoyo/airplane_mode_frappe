# Copyright (c) 2025, Bekti and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Tenant(Document):
	def after_insert(self):
		try :
			user = frappe.db.get("User", {"email": self.email})
			if user:
				if user.enabled:
					frappe.throw("Already Registered")
				else:
					frappe.throw("Registered but disabled")
			# Buat user otomatis setelah tenant terdaftar
			user = frappe.get_doc({
				"doctype": "User",
				"email": self.email,
				"first_name": self.company_name,  # atau self.company_name sebagai nama perusahaan
				"phone_number" : self.phone_number,
				"roles": [{"role": "Tenant User"}]
			})
			user.insert(ignore_permissions=True)

			frappe.db.set_value("Tenant", self.name, "owner", user.name)

			frappe.db.commit()
		except Exception as e :
			frappe.throw(f"An Error occured: {e}")