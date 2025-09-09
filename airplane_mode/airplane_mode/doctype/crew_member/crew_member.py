# Copyright (c) 2025, Bekti and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class CrewMember(Document):
	def before_save(self) :
		if self.linked_user :
			user_detail = frappe.get_doc("User", self.linked_user)
			user_roles = frappe.get_roles(user_detail.name)
			
			if "Flight Crew Member" not in user_roles :
				frappe.throw("Linked User isn't Flight Crew Member")

			if not self.first_name : 
				self.first_name = user_detail.first_name
			if not self.last_name :
				self.last_name = user_detail.last_name
			frappe.db.set_value("Crew Member", self.name, "owner", user_detail.name)