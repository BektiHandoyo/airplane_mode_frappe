# Copyright (c) 2025, Bekti and contributors
# For license information, please see license.txt

import frappe
import re
from frappe.model.document import Document
from frappe.model.naming import make_autoname


class LeaseContract(Document):
	def autoname(self) :
		cleaned_tenant_name = re.sub(r"\s+", "", self.tenant)
		self.name = make_autoname(f"{self.lease_unit}-{cleaned_tenant_name}-.###")

	def validate(self):
		minimum_amount = frappe.db.get_single_value("Shop Settings", "standard_amount")
		if self.rent_amount < minimum_amount :
			frappe.throw(f"Rent Amount must be more than {frappe.utils.fmt_money(minimum_amount, currency='Rp')}")

		lease_unit = frappe.get_doc("Lease Unit", self.lease_unit)

		if lease_unit.status != "Vacant":
			if self.amended_from :
				previous_contract_unit = frappe.get_value("Lease Contract", self.amended_from, "lease_unit")
				if previous_contract_unit != self.lease_unit :
					frappe.throw(f"Chosen unit from Amended contract is not same")
				else :
					pass
			else :
				frappe.throw(f"Chosen unit is not vacant, search other unit")

	def before_insert(self):
		if not self.tenant : 
			user_session = frappe.get_doc("User", frappe.session.user)
			print(user_session.name)
			role = user_session.roles[0].role
			print(role)
			if role != "Tenant User" :
				frappe.throw("You must be logged in as Tenant User to view this resource") 
			owned_tenant = frappe.db.get_value("Tenant", {"owner":user_session.name}, "name" )
			print(owned_tenant)
			if not owned_tenant :
				frappe.throw("Your tenant profile isn't registered yet, register first on /shop-leads")
			self.tenant = owned_tenant
			self.owner = user_session.name

	def on_submit(self):
		self.status = "Active"
		self.save()
		lease_unit = frappe.get_doc("Lease Unit", self.lease_unit)

		if lease_unit.status != "Vacant" :
			if self.amended_from :
				previous_contract_unit = frappe.get_value("Lease Contract", self.amended_from, "lease_unit")
				if previous_contract_unit != self.lease_unit :
					frappe.throw(f"Chosen unit from Amended contract is not same")
				else :
					pass
			else :
				frappe.throw(f"Chosen unit is not vacant, Other tenant might already claim the contract")

		lease_unit.status = "Occupied"

		if not self.amended_from :
			new_shop = frappe.new_doc("Shop")

			new_shop.update({
				"shop_name" : f"{self.tenant} {lease_unit.airport} Airport Shop",
				"lease_unit" : self.lease_unit,
				"categrory" : "Service",
				"occuptant" : self.tenant,
				"contract" : self.name,
			}) 
			
			new_shop.owner = self.owner

			new_shop.insert()
		else :
			old_contract = frappe.get_value("Shop", {"contract":self.amended_from}, ["name","contract.status as status"], as_dict=1)
			if old_contract.status == "Under Review":
				frappe.set_value("Shop", {"contract":self.amended_from}, "contract", self.name)
			else :
				frappe.throw(f"Amended Contract {old_contract.name} has status {old_contract.status}")
		
		lease_unit.save()
		tenant_email = frappe.get_value("Tenant", self.tenant, "email")
		if tenant_email:
			frappe.sendmail(
				recipients=[tenant_email],
				subject=f"Lease Contract {self.name} Activated",
				message=f"""
				Dear {self.tenant},<br><br>
				Your lease contract <b>{self.name}</b> for unit <b>{self.lease_unit}</b>
				at {lease_unit.airport} Airport has been activated.<br><br>
				Contract Period: {self.start_date} to {self.end_date}<br>
				Monthly Rent: {self.rent_amount}<br><br>
				Thank you for choosing our service.<br>
				Airport Authority
				""",
			)


	# def before_cancel(self):
	# 	if self.cancellation_reason == "Amendment" and not self.cancel_detail:
	# 		frappe.throw("Please give the amendment reason.")

	def on_cancel(self):
		if self.status == "Terminated":
			frappe.set_value("Shop", {"contract":self.name}, "status", "Inactive")
			frappe.set_value("Lease Unit", self.lease_unit, "status", "Vacant")
		elif self.status == "Under Review":
			frappe.set_value("Shop", {"contract":self.name}, "status", "Active")
		else :
			frappe.throw(f"Contract {self.name} have invalid status '{self.status}' In Cancellation process")
			# self.status = "Terminated"
		# 	frappe.set_value("Shop", {"contract":self.name}, "status", "On Hold")
		# 	frappe.get_doc("Lease Unit", self.lease_unit).add_comment('Comment', text=f'Contract {self.name} canceled. Shop set to On Hold, lease unit needs to be released.')
		
		frappe.db.commit()

	def before_update_after_submit(self):
    # Jika sedang diubah ke "Under Review" karena Amendment
		if self.cancellation_reason == "Amendment" and self.status == "Under Review":
			# Cari shop yang terkait dengan kontrak ini
			# shops = frappe.get_all(
			# 	"Shop",
			# 	filters={"contract": self.name},
			# 	fields=["name"]
			# )
			# for shop in shops:
			# 	frappe.db.set_value("Shop", shop.name, "status", "On Hold")

			frappe.set_value("Shop", {"contract":self.name}, "status", "On Hold")
			
			frappe.msgprint(
				f"Contract {self.name} set to Under Review. Related shop(s) are now On Hold.",
				alert=True
			)

		if self.status == "Active" and not self.cancellation_reason and not self.cancel_detail :
			shops = frappe.get_all(
				"Shop",
				filters={"contract": self.name},
				fields=["name"]
			)
			for shop in shops:
				frappe.db.set_value("Shop", shop.name, "status", "Active")

			frappe.msgprint(
				f"Contract amandment is declined",
				alert=True
			)