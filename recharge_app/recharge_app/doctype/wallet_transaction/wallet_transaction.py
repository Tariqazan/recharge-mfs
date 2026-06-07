# Copyright (c) 2026, test and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt, today

from recharge_app.utils.accounting import get_wallet_account_balance, make_wallet_journal_entry
from recharge_app.utils.cost_center import get_default_cost_center


class WalletTransaction(Document):
	def before_insert(self):
		self.set_defaults()

	def validate(self):
		self.set_defaults()
		self.calculate_amounts()

	def set_defaults(self):
		if not self.date:
			self.date = today()

		if not self.company:
			self.company = frappe.defaults.get_user_default("Company")

		if not self.cost_center:
			self.cost_center = get_default_cost_center(self.company)

		if self.provider and self.service_type and not self.rate_percent and self.service_type != "Send Money":
			self.rate_percent = frappe.db.get_value(
				"Wallet Service Rate",
				{
					"parent": self.provider,
					"parenttype": "Wallet Provider",
					"service_type": self.service_type,
				},
				"default_rate_percent",
			)

	def calculate_amounts(self):
		amount = flt(self.amount)
		rate = flt(self.rate_percent)
		cost = flt(self.cost)

		if self.service_type == "Cash In":
			self.profit = amount * rate / 100
			self.customer_paid = 0

		elif self.service_type == "Cash Out":
			self.profit = amount * rate / 100
			self.customer_paid = amount + self.profit

		elif self.service_type == "Send Money":
			self.profit = cost
			self.customer_paid = amount + cost if cost else amount

		elif self.service_type == "Payment":
			self.profit = amount * rate / 100
			self.customer_paid = 0

	def on_submit(self):
		if self.journal_entry:
			return

		if self.provider:
			self.provider_balance = get_wallet_account_balance(
				self.provider, self.company, self.cost_center
			)

		self.journal_entry = make_wallet_journal_entry(self)
		frappe.db.set_value(
			"Wallet Transaction",
			self.name,
			{
				"journal_entry": self.journal_entry,
				"provider_balance": self.provider_balance,
			},
			update_modified=False,
		)

	def on_cancel(self):
		if not self.journal_entry:
			return

		je = frappe.get_doc("Journal Entry", self.journal_entry)
		if je.docstatus == 1:
			je.cancel()
