# Copyright (c) 2026, test and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt, today

from recharge_app.utils.accounting import get_operator_account_balance, make_recharge_journal_entry
from recharge_app.utils.cost_center import get_default_cost_center


class MobileRechargeEntry(Document):
	def before_insert(self):
		self.set_defaults()

	def validate(self):
		self.set_defaults()
		self.calculate_commission()

	def set_defaults(self):
		if not self.date:
			self.date = today()

		if not self.company:
			self.company = frappe.defaults.get_user_default("Company")

		if not self.cost_center:
			self.cost_center = get_default_cost_center(self.company)

		if not self.employee:
			self.employee = frappe.db.get_value("Employee", {"user_id": frappe.session.user}, "name")

		if self.operator and not self.commission_percent:
			self.commission_percent = frappe.db.get_value(
				"Mobile Operator", self.operator, "default_commission_percent"
			)

	def calculate_commission(self):
		self.commission_amount = flt(self.amount) * flt(self.commission_percent) / 100

	def on_submit(self):
		if self.journal_entry:
			return

		if self.operator:
			self.operator_balance = get_operator_account_balance(
				self.operator, self.company, self.cost_center
			)

		self.journal_entry = make_recharge_journal_entry(self)
		frappe.db.set_value(
			"Mobile Recharge Entry",
			self.name,
			{
				"journal_entry": self.journal_entry,
				"operator_balance": self.operator_balance,
			},
			update_modified=False,
		)

	def on_cancel(self):
		if not self.journal_entry:
			return

		je = frappe.get_doc("Journal Entry", self.journal_entry)
		if je.docstatus == 1:
			je.cancel()
