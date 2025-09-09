# Copyright (c) 2025, Bekti and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class AirplaneTicket(Document):

	def validate(self):
		if self.get_doc_before_save():
			prev_status = self.get_doc_before_save().status
			if prev_status == "Boarded" and not self.docstatus == 1:
				frappe.throw("The ticket is already on 'Boarded' status.")

		unique_dicts = []
		seen_property_values = set()

		for add_on in self.add_ons :
			property_value = add_on.get("item")  
			if property_value not in seen_property_values:
				unique_dicts.append(add_on)
				seen_property_values.add(property_value)

		self.add_ons = unique_dicts

	def assign_seat(self):
		flight = frappe.get_doc("Airplane Flight", self.flight)
		airplane = frappe.get_doc("Airplane", flight.airplane)
		capacity = airplane.capacity

		seat_columns = ['A', 'B', 'C', 'D', 'E']

		existing_seats = frappe.get_all(
			"Airplane Ticket",
			filters={"flight": self.flight, "seat": ["is", "set"]},
			fields=["seat"]
		)

		taken_seats = set([d["seat"] for d in existing_seats])

		total_rows = (capacity + 4) // 5 
		all_possible_seats = [
			f"{row}{col}" for row in range(1, total_rows + 1) for col in seat_columns
		][:capacity] 

		for seat in all_possible_seats:
			if seat not in taken_seats:
				self.seat = seat
				break

	def before_insert(self):
		capacity = frappe.db.get_value("Airplane Flight", self.flight, "airplane.capacity")

		ticket_count = frappe.db.count(
			"Airplane Ticket",
			filters={"flight": self.flight}
		)
		if ticket_count >= capacity:
			frappe.throw("There are no seats available for this flight.")

		self.assign_seat()

	def before_save(self):
		if(type(self.flight_price) is str):
			self.flight_price = int(self.flight_price.replace(".", ""))
		add_ons_price = 0
		for add_on in self.add_ons :
			add_ons_price += add_on.ammount
		self.total_ammount = self.flight_price + add_ons_price

	def before_submit(self):
		if self.status != "Boarded" :
			frappe.throw('Ticket Status is Still not "Boarded"')