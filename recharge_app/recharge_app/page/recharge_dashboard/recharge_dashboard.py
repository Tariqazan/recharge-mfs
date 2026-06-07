import frappe
from frappe import _
from frappe.utils import flt, today

from recharge_app.utils.accounting import (
	get_asset_account_balance,
	get_operator_account_balance,
	get_settings,
	get_total_wallet_balance,
	get_wallet_account_balance,
)
from recharge_app.utils.cost_center import get_cost_centers, resolve_cost_center

SERVICE_BALANCE_ROWS = [
	{"key": "GP", "label": "GP Flexiload", "type": "operator"},
	{"key": "Robi", "label": "Robi Flexiload", "type": "operator"},
	{"key": "BL", "label": "Banglalink", "type": "operator"},
	{"key": "TT", "label": "Teletalk", "type": "operator"},
	{"key": "BK", "label": "bKash Agent", "type": "wallet"},
	{"key": "NG", "label": "Nagad Agent", "type": "wallet"},
	{"key": "RK", "label": "Rocket Agent", "type": "wallet"},
]


@frappe.whitelist()
def get_dashboard_data(cost_center=None, company=None):
	company = company or frappe.defaults.get_user_default("Company")
	if not company:
		frappe.throw(_("Company is not set"))

	cost_center = resolve_cost_center(cost_center, company)
	report_date = today()
	settings, _ = get_settings(company)

	summary = _get_today_summary(company, cost_center, report_date, settings.cash_account)
	service_balances = _get_service_balances(company, cost_center)

	return {
		"cost_center": cost_center,
		"company": company,
		"date": report_date,
		"currency": frappe.db.get_default("currency") or "BDT",
		"summary": summary,
		"service_balances": service_balances,
	}


@frappe.whitelist()
def get_branch_options(company=None):
	return get_cost_centers(company)


def _get_today_summary(company, cost_center, report_date, cash_account):
	cc_cond = ""
	params = [company, report_date]
	if cost_center:
		cc_cond = "AND cost_center = %s"
		params.append(cost_center)

	total_recharge = flt(
		frappe.db.sql(
			f"""
			SELECT COALESCE(SUM(amount), 0)
			FROM `tabMobile Recharge Entry`
			WHERE docstatus = 1 AND company = %s AND date = %s {cc_cond}
			""",
			tuple(params),
		)[0][0]
	)

	recharge_profit = flt(
		frappe.db.sql(
			f"""
			SELECT COALESCE(SUM(commission_amount), 0)
			FROM `tabMobile Recharge Entry`
			WHERE docstatus = 1 AND company = %s AND date = %s {cc_cond}
			""",
			tuple(params),
		)[0][0]
	)

	wallet_totals = frappe.db.sql(
		f"""
		SELECT
			service_type,
			COALESCE(SUM(amount), 0) AS amount,
			COALESCE(SUM(profit), 0) AS profit
		FROM `tabWallet Transaction`
		WHERE docstatus = 1 AND company = %s AND date = %s {cc_cond}
		GROUP BY service_type
		""",
		tuple(params),
		as_dict=True,
	)

	wallet_map = {row.service_type: row for row in wallet_totals}
	wallet_profit = sum(flt(row.profit) for row in wallet_totals)

	cash_balance = flt(get_asset_account_balance(cash_account, company, cost_center))
	wallet_balance = flt(get_total_wallet_balance(company, cost_center))

	return {
		"total_recharge": total_recharge,
		"total_cash_in": flt(wallet_map.get("Cash In", {}).get("amount")),
		"total_cash_out": flt(wallet_map.get("Cash Out", {}).get("amount")),
		"total_send_money": flt(wallet_map.get("Send Money", {}).get("amount")),
		"total_profit": recharge_profit + wallet_profit,
		"cash_balance": cash_balance,
		"wallet_balance": wallet_balance,
	}


def _get_service_balances(company, cost_center):
	rows = []
	for item in SERVICE_BALANCE_ROWS:
		if item["type"] == "operator":
			balance = get_operator_account_balance(item["key"], company, cost_center)
		else:
			balance = get_wallet_account_balance(item["key"], company, cost_center)

		rows.append(
			{
				"service": item["label"],
				"key": item["key"],
				"type": item["type"],
				"balance": flt(balance),
			}
		)
	return rows
