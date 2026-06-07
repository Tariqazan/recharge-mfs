import frappe
from frappe import _
from frappe.utils import flt, getdate

from erpnext.accounts.utils import get_balance_on


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = get_columns()
	data = get_data(filters)
	return columns, data


def get_columns():
	return [
		{"label": _("Particular"), "fieldname": "particular", "fieldtype": "Data", "width": 280},
		{"label": _("Amount"), "fieldname": "amount", "fieldtype": "Currency", "width": 160},
	]


def get_data(filters):
	if not filters.get("date"):
		frappe.throw(_("Date is required"))

	settings = frappe.get_single("Recharge App Settings")
	company = filters.company or settings.company
	cash_account = settings.cash_account
	cost_center = filters.get("cost_center")
	report_date = getdate(filters.date)

	if not cash_account:
		frappe.throw(_("Cash Account is not configured in Recharge App Settings"))

	prev_balance = get_balance_on(
		cash_account, company=company, date=report_date, start_date=True, cost_center=cost_center
	)
	closing_balance = get_balance_on(
		cash_account, company=company, date=report_date, cost_center=cost_center
	)

	recharge_income = _sum_recharge_commission(report_date, company, cost_center)
	cash_in_charge = _sum_wallet_profit(report_date, company, "Cash In", cost_center)
	cash_out_charge = _sum_wallet_profit(report_date, company, "Cash Out", cost_center)
	send_money_charge = _sum_wallet_profit(report_date, company, "Send Money", cost_center)
	payment_charge = _sum_wallet_profit(report_date, company, "Payment", cost_center)
	recharge_cash = _sum_recharge_cash(report_date, company, cost_center)
	wallet_cash_in = _sum_wallet_amount(report_date, company, "Cash In", cost_center)
	balance_purchase = _sum_balance_purchase_cash(report_date, company, cash_account)
	cash_expense = _sum_cash_expenses(report_date, company, cash_account, settings)

	data = [
		{"particular": _("Opening Cash Balance"), "amount": prev_balance},
		{"particular": _("--- Cash Received ---"), "amount": None},
		{"particular": _("Recharge Cash Received"), "amount": recharge_cash},
		{"particular": _("Wallet Cash In Received"), "amount": wallet_cash_in},
		{"particular": _("Recharge Commission Income"), "amount": recharge_income},
		{"particular": _("Cash In Charge"), "amount": cash_in_charge},
		{"particular": _("Cash Out Charge"), "amount": cash_out_charge},
		{"particular": _("Send Money Charge"), "amount": send_money_charge},
		{"particular": _("Payment Charge"), "amount": payment_charge},
		{"particular": _("--- Cash Paid ---"), "amount": None},
		{"particular": _("Balance Purchase (Cash)"), "amount": -flt(balance_purchase)},
		{"particular": _("Cash Expenses (Journal Entry)"), "amount": -flt(cash_expense)},
		{"particular": _("Closing Cash Balance"), "amount": closing_balance},
	]

	return data


def _cost_center_filter(cost_center):
	if not cost_center:
		return "", []
	return "AND cost_center = %s", [cost_center]


def _sum_recharge_commission(report_date, company, cost_center=None):
	cc_cond, cc_params = _cost_center_filter(cost_center)
	return flt(
		frappe.db.sql(
			f"""
			SELECT COALESCE(SUM(commission_amount), 0)
			FROM `tabMobile Recharge Entry`
			WHERE docstatus = 1 AND company = %s AND date = %s AND payment_mode = 'Cash'
				{cc_cond}
			""",
			tuple([company, report_date, *cc_params]),
		)[0][0]
	)


def _sum_recharge_cash(report_date, company, cost_center=None):
	cc_cond, cc_params = _cost_center_filter(cost_center)
	return flt(
		frappe.db.sql(
			f"""
			SELECT COALESCE(SUM(amount), 0)
			FROM `tabMobile Recharge Entry`
			WHERE docstatus = 1 AND company = %s AND date = %s AND payment_mode = 'Cash'
				{cc_cond}
			""",
			tuple([company, report_date, *cc_params]),
		)[0][0]
	)


def _sum_wallet_amount(report_date, company, service_type, cost_center=None):
	cc_cond, cc_params = _cost_center_filter(cost_center)
	return flt(
		frappe.db.sql(
			f"""
			SELECT COALESCE(SUM(amount), 0)
			FROM `tabWallet Transaction`
			WHERE docstatus = 1 AND company = %s AND date = %s AND service_type = %s
				{cc_cond}
			""",
			tuple([company, report_date, service_type, *cc_params]),
		)[0][0]
	)


def _sum_wallet_profit(report_date, company, service_type, cost_center=None):
	cc_cond, cc_params = _cost_center_filter(cost_center)
	return flt(
		frappe.db.sql(
			f"""
			SELECT COALESCE(SUM(profit), 0)
			FROM `tabWallet Transaction`
			WHERE docstatus = 1 AND company = %s AND date = %s AND service_type = %s
				{cc_cond}
			""",
			tuple([company, report_date, service_type, *cc_params]),
		)[0][0]
	)


def _sum_balance_purchase_cash(report_date, company, cash_account):
	return flt(
		frappe.db.sql(
			"""
			SELECT COALESCE(SUM(jea.credit_in_account_currency), 0)
			FROM `tabJournal Entry Account` jea
			INNER JOIN `tabJournal Entry` je ON je.name = jea.parent
			WHERE je.docstatus = 1
				AND je.company = %s
				AND je.posting_date = %s
				AND jea.account = %s
				AND je.user_remark LIKE %s
			""",
			(company, report_date, cash_account, "%balance purchase%"),
		)[0][0]
	)


def _sum_cash_expenses(report_date, company, cash_account, settings):
	expense_accounts = [
		settings.salary_expense_account,
		settings.rent_expense_account,
		settings.electricity_expense_account,
		settings.internet_expense_account,
		settings.recharge_expense_account,
	]
	expense_accounts = [a for a in expense_accounts if a]

	if not expense_accounts:
		return 0

	return flt(
		frappe.db.sql(
			"""
			SELECT COALESCE(SUM(jea.credit_in_account_currency), 0)
			FROM `tabJournal Entry Account` jea
			INNER JOIN `tabJournal Entry` je ON je.name = jea.parent
			WHERE je.docstatus = 1
				AND je.company = %s
				AND je.posting_date = %s
				AND jea.account = %s
				AND jea.reference_type IS NULL
				AND je.user_remark NOT LIKE %s
			""",
			(company, report_date, cash_account, "%balance purchase%"),
		)[0][0]
	)
