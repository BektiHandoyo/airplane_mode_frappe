# Copyright (c) 2025, Bekti and contributors
# For license information, please see license.txt

import frappe
from frappe.website.website_generator import WebsiteGenerator


class AirplaneFlight(WebsiteGenerator):
	def before_insert(self):
		
		if not self.gate_number :
			gate = frappe.get_all(
				"Airport Gate",
				filters={"airport": self.source_airport, "status": "Available"},
				pluck="name",
				limit=1 
			)	
			if gate:
				self.gate_number = gate[0]
				frappe.db.set_value("Airport Gate", gate[0], "status", "Occupied")
			else:
				frappe.throw("No available gates at this airport.")

		else :
			gate_doc = frappe.get_doc("Airport Gate", self.gate_number)
			if gate_doc.airport != self.source_airport :
				frappe.throw("Selected gate does not belong to the source airport.")
			frappe.db.set_value("Airport Gate", self.gate_number, "status", "Occupied")			

	def validate(self):
		gate_doc = frappe.get_doc("Airport Gate", self.gate_number)
		if gate_doc.airport != self.source_airport :
			frappe.throw("Selected gate does not belong to the source airport.")

		doc_before_save = self.get_doc_before_save() 

		if doc_before_save.gate_number != self.gate_number :
			flight_with_same_gate_before = frappe.get_all("Airplane Flight", filters={"gate_number" : doc_before_save.gate_number, "docstatus" : 0})
			if len(flight_with_same_gate_before) == 0 :
				frappe.db.set_value("Airport Gate", doc_before_save.gate_number, "status", "Available")
			frappe.db.set_value("Airport Gate", self.gate_number, "status", "Occupied")

	def on_submit(self):
		self.status = "Completed"
		frappe.db.set_value("Airport Gate", self.gate_number, "status", "Available")

		linked_tickets = frappe.get_all("Airplane Ticket", filters={"flight" : self.name}, fields=["status","name"])
		for ticket in linked_tickets :
			if ticket.status == "Boarded" :
				frappe.get_doc("Airplane Ticket", ticket.name).submit() 
