import frappe
from frappe import _
from frappe.utils import flt, nowdate

from erpnext.accounts.utils import get_balance_on


def get_settings(company=None):
	settings = frappe.get_single("Recharge App Settings")
	company = company or settings.company or frappe.defaults.get_user_default("Company")

	if not company:
		frappe.throw(_("Set Company in Recharge App Settings"))

	required = {
		"cash_account": _("Cash Account"),
		"recharge_expense_account": _("Recharge Expense Account"),
		"recharge_commission_account": _("Recharge Commission Account"),
		"recharge_sales_account": _("Recharge Sales Account"),
		"customer_due_account": _("Customer Due Account"),
		"supplier_due_account": _("Supplier Due Account"),
	}
	for field, label in required.items():
		if not settings.get(field):
			frappe.throw(_("{0} is not set in Recharge App Settings").format(label))

	return settings, company


def get_provider_commission_account(provider):
	account = frappe.db.get_value("Wallet Provider", provider, "commission_account")
	if account:
		return account

	settings, _company = get_settings()
	if settings.mfs_commission_income_account:
		return settings.mfs_commission_income_account

	frappe.throw(_("Commission account is not set for provider {0}").format(provider))


def _apply_cost_center(accounts, cost_center):
	if not cost_center:
		return accounts

	rows = []
	for row in accounts:
		entry = dict(row)
		entry["cost_center"] = cost_center
		rows.append(entry)
	return rows


def create_journal_entry(company, posting_date, accounts, remark, cost_center=None):
	je = frappe.new_doc("Journal Entry")
	je.voucher_type = "Journal Entry"
	je.company = company
	je.posting_date = posting_date or nowdate()
	je.user_remark = remark

	for row in _apply_cost_center(accounts, cost_center):
		if not flt(row.get("debit_in_account_currency")) and not flt(row.get("credit_in_account_currency")):
			continue
		je.append("accounts", row)

	je.flags.ignore_permissions = True
	je.insert()
	je.submit()
	return je.name


def get_operator_asset_account(operator):
	asset_account = frappe.db.get_value("Mobile Operator", operator, "asset_account")
	if not asset_account:
		frappe.throw(_("Asset account is not set for operator {0}").format(operator))
	return asset_account


def get_wallet_asset_account(provider):
	asset_account = frappe.db.get_value("Wallet Provider", provider, "asset_account")
	if not asset_account:
		frappe.throw(_("Asset account is not set for wallet provider {0}").format(provider))
	return asset_account


def add_asset_balance(
	asset_account,
	amount,
	posting_date=None,
	company=None,
	remark=None,
	payment_mode="Cash",
	supplier=None,
	cost_center=None,
):
	amount = flt(amount)
	if amount <= 0:
		frappe.throw(_("Amount must be greater than zero"))

	settings, company = get_settings(company)
	posting_date = posting_date or nowdate()

	credit_row = {"account": settings.cash_account, "credit_in_account_currency": amount}
	if payment_mode == "Supplier Credit":
		credit_row = {
			"account": settings.supplier_due_account,
			"credit_in_account_currency": amount,
			"party_type": "Supplier",
			"party": supplier,
		}
		if not supplier:
			frappe.throw(_("Supplier is required for supplier credit purchase"))

	return create_journal_entry(
		company=company,
		posting_date=posting_date,
		remark=remark or _("Balance purchase"),
		cost_center=cost_center,
		accounts=[
			{"account": asset_account, "debit_in_account_currency": amount},
			credit_row,
		],
	)


def add_operator_balance(
	operator,
	amount,
	posting_date=None,
	company=None,
	payment_mode="Cash",
	supplier=None,
	cost_center=None,
):
	asset_account = get_operator_asset_account(operator)
	return add_asset_balance(
		asset_account,
		amount,
		posting_date,
		company,
		remark=_("Operator balance purchase for {0}").format(operator),
		payment_mode=payment_mode,
		supplier=supplier,
		cost_center=cost_center,
	)


def add_wallet_balance(
	provider,
	amount,
	posting_date=None,
	company=None,
	payment_mode="Cash",
	supplier=None,
	cost_center=None,
):
	asset_account = get_wallet_asset_account(provider)
	return add_asset_balance(
		asset_account,
		amount,
		posting_date,
		company,
		remark=_("Wallet balance purchase for {0}").format(provider),
		payment_mode=payment_mode,
		supplier=supplier,
		cost_center=cost_center,
	)


def get_asset_account_balance(asset_account, company=None, cost_center=None):
	_, company = get_settings(company)
	return get_balance_on(account=asset_account, company=company, cost_center=cost_center)


def get_operator_account_balance(operator, company=None, cost_center=None):
	return get_asset_account_balance(get_operator_asset_account(operator), company, cost_center)


def get_wallet_account_balance(provider, company=None, cost_center=None):
	return get_asset_account_balance(get_wallet_asset_account(provider), company, cost_center)


def get_total_wallet_balance(company=None, cost_center=None):
	total = 0
	for provider in frappe.get_all("Wallet Provider", pluck="name"):
		total += flt(get_wallet_account_balance(provider, company, cost_center))
	return total


def make_recharge_journal_entry(doc):
	settings, company = get_settings(doc.company)
	asset_account = get_operator_asset_account(doc.operator)
	cost_center = doc.get("cost_center")
	amount = flt(doc.amount)
	commission = flt(doc.commission_amount)
	cost = amount - commission
	payment_mode = doc.get("payment_mode") or "Cash"

	if amount <= 0:
		frappe.throw(_("Amount must be greater than zero"))

	if payment_mode == "Due":
		if not doc.get("customer"):
			frappe.throw(_("Customer is required for due recharge"))
		accounts = [
			{
				"account": settings.customer_due_account,
				"debit_in_account_currency": amount,
				"party_type": "Customer",
				"party": doc.customer,
			},
			{"account": settings.recharge_sales_account, "credit_in_account_currency": amount},
		]
	elif payment_mode == "Float":
		accounts = [
			{"account": settings.recharge_expense_account, "debit_in_account_currency": cost},
			{"account": settings.recharge_commission_account, "debit_in_account_currency": commission},
			{"account": asset_account, "credit_in_account_currency": amount},
		]
	else:
		accounts = [
			{"account": settings.cash_account, "debit_in_account_currency": amount},
			{"account": asset_account, "credit_in_account_currency": cost},
			{"account": settings.recharge_commission_account, "credit_in_account_currency": commission},
		]

	return create_journal_entry(
		company=company,
		posting_date=doc.date,
		remark=_("Mobile recharge {0}").format(doc.name),
		cost_center=cost_center,
		accounts=accounts,
	)


def make_wallet_journal_entry(doc):
	settings, company = get_settings(doc.company)
	asset_account = get_wallet_asset_account(doc.provider)
	cash_account = settings.cash_account
	income_account = get_provider_commission_account(doc.provider)
	cost_center = doc.get("cost_center")

	amount = flt(doc.amount)
	profit = flt(doc.profit)

	if amount <= 0:
		frappe.throw(_("Amount must be greater than zero"))

	remark = _("Wallet {0} {1} - {2}").format(doc.service_type, doc.provider, doc.name)
	accounts = []

	if doc.service_type == "Cash In":
		accounts = [
			{"account": cash_account, "debit_in_account_currency": amount},
			{"account": asset_account, "credit_in_account_currency": amount - profit},
			{"account": income_account, "credit_in_account_currency": profit},
		]

	elif doc.service_type == "Cash Out":
		customer_paid = amount + profit
		accounts = [
			{"account": cash_account, "debit_in_account_currency": customer_paid},
			{"account": asset_account, "credit_in_account_currency": amount},
			{"account": income_account, "credit_in_account_currency": profit},
		]

	elif doc.service_type == "Send Money":
		total = amount + profit
		accounts = [
			{"account": cash_account, "debit_in_account_currency": total},
			{"account": asset_account, "credit_in_account_currency": amount},
			{"account": income_account, "credit_in_account_currency": profit},
		]

	elif doc.service_type == "Payment":
		accounts = [
			{"account": cash_account, "debit_in_account_currency": amount},
			{"account": asset_account, "credit_in_account_currency": amount - profit},
			{"account": income_account, "credit_in_account_currency": profit},
		]

	else:
		frappe.throw(_("Unsupported service type: {0}").format(doc.service_type))

	return create_journal_entry(
		company=company,
		posting_date=doc.date,
		remark=remark,
		cost_center=cost_center,
		accounts=accounts,
	)
