# Copyright (c) 2025, Bekti and contributors
# For license information, please see license.txt

# import frappe
import re
from frappe.model.document import Document
from frappe.model.naming import make_autoname

class Airplane(Document):
	# pass
	def autoname(self):
		cleaned = re.sub(r"\s+", "", self.airline)
		self.name = make_autoname(f"{cleaned}-.###")
