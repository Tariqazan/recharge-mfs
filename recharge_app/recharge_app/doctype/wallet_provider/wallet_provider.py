# Copyright (c) 2026, test and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document

from recharge_app.utils.accounting import add_wallet_balance, get_wallet_account_balance


class WalletProvider(Document):
	def validate(self):
		if not self.company:
			self.company = frappe.defaults.get_user_default("Company")

	def onload(self):
		if self.asset_account:
			self.current_balance = get_wallet_account_balance(self.name, self.company)


@frappe.whitelist()
def add_balance(
	provider,
	amount,
	posting_date=None,
	company=None,
	payment_mode="Cash",
	supplier=None,
	cost_center=None,
):
	if not frappe.has_permission("Wallet Provider", "write"):
		frappe.throw(_("Not permitted"), frappe.PermissionError)

	journal_entry = add_wallet_balance(
		provider,
		amount,
		posting_date,
		company,
		payment_mode=payment_mode,
		supplier=supplier,
		cost_center=cost_center,
	)
	balance = get_wallet_account_balance(provider, company, cost_center)

	return {
		"journal_entry": journal_entry,
		"balance": balance,
		"message": _("Balance purchase completed"),
	}


@frappe.whitelist()
def get_balance(provider, company=None, cost_center=None):
	if not frappe.has_permission("Wallet Provider", "read"):
		frappe.throw(_("Not permitted"), frappe.PermissionError)

	return {"balance": get_wallet_account_balance(provider, company, cost_center)}


@frappe.whitelist()
def get_service_rate(provider, service_type):
	rate = frappe.db.get_value(
		"Wallet Service Rate",
		{"parent": provider, "parenttype": "Wallet Provider", "service_type": service_type},
		"default_rate_percent",
	)
	return {"default_rate_percent": rate}
