# Copyright (c) 2025, Bekti and contributors
# For license information, please see license.txt

# import frappe
from frappe.website.website_generator import WebsiteGenerator


class Shop(WebsiteGenerator):
	def validate(self):
		if self.status == "Active":
			# print(self.name + " Active")
			self.is_published = True
			self.route = f"shops/{self.name}".lower()
		else :
			# print(self.name + ' ' + self.status)
			self.is_published = False
	
