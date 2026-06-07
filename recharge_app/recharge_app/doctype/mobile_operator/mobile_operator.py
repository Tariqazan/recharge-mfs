# Copyright (c) 2026, test and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document

from recharge_app.utils.accounting import add_operator_balance, get_operator_account_balance


class MobileOperator(Document):
	def validate(self):
		if not self.company:
			self.company = frappe.defaults.get_user_default("Company")

	def onload(self):
		if self.asset_account:
			self.current_balance = get_operator_account_balance(self.name, self.company)


@frappe.whitelist()
def add_balance(
	operator,
	amount,
	posting_date=None,
	company=None,
	payment_mode="Cash",
	supplier=None,
	cost_center=None,
):
	if not frappe.has_permission("Mobile Operator", "write"):
		frappe.throw(_("Not permitted"), frappe.PermissionError)

	journal_entry = add_operator_balance(
		operator,
		amount,
		posting_date,
		company,
		payment_mode=payment_mode,
		supplier=supplier,
		cost_center=cost_center,
	)
	balance = get_operator_account_balance(operator, company, cost_center)

	return {
		"journal_entry": journal_entry,
		"balance": balance,
		"message": _("Balance purchase completed"),
	}


@frappe.whitelist()
def get_balance(operator, company=None, cost_center=None):
	if not frappe.has_permission("Mobile Operator", "read"):
		frappe.throw(_("Not permitted"), frappe.PermissionError)

	return {"balance": get_operator_account_balance(operator, company, cost_center)}
