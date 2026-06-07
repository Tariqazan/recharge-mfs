import frappe
from frappe import _
from frappe.utils import flt

from recharge_app.utils.report_helpers import get_period_buckets, parse_report_filters


def execute(filters=None):
	columns = get_columns()
	data = get_data(filters)
	return columns, data


def get_columns():
	return [
		{"label": _("Period"), "fieldname": "period", "fieldtype": "Data", "width": 200},
		{"label": _("Recharge Profit"), "fieldname": "recharge_profit", "fieldtype": "Currency", "width": 150},
		{"label": _("Wallet Profit"), "fieldname": "wallet_profit", "fieldtype": "Currency", "width": 150},
		{"label": _("Total Profit"), "fieldname": "total_profit", "fieldtype": "Currency", "width": 150},
	]


def get_data(filters):
	filters = parse_report_filters(filters)

	if not filters.from_date or not filters.to_date:
		frappe.throw(_("From Date and To Date are required"))

	cc_cond = ""
	cc_params = []
	if filters.cost_center:
		cc_cond = "AND cost_center = %s"
		cc_params = [filters.cost_center]

	buckets = get_period_buckets(filters.period_type, filters.from_date, filters.to_date)
	data = []

	for bucket in buckets:
		recharge_profit = _sum_recharge_profit(
			filters.company,
			bucket["from_date"],
			bucket["to_date"],
			cc_cond,
			cc_params,
		)
		wallet_profit = _sum_wallet_profit(
			filters.company,
			bucket["from_date"],
			bucket["to_date"],
			cc_cond,
			cc_params,
		)
		total_profit = flt(recharge_profit) + flt(wallet_profit)

		data.append(
			{
				"period": bucket["label"],
				"recharge_profit": recharge_profit,
				"wallet_profit": wallet_profit,
				"total_profit": total_profit,
			}
		)

	return data


def _sum_recharge_profit(company, from_date, to_date, cc_cond, cc_params):
	return flt(
		frappe.db.sql(
			f"""
			SELECT COALESCE(SUM(commission_amount), 0)
			FROM `tabMobile Recharge Entry`
			WHERE docstatus = 1
				AND company = %s
				AND date BETWEEN %s AND %s
				{cc_cond}
			""",
			tuple([company, from_date, to_date, *cc_params]),
		)[0][0]
	)


def _sum_wallet_profit(company, from_date, to_date, cc_cond, cc_params):
	return flt(
		frappe.db.sql(
			f"""
			SELECT COALESCE(SUM(profit), 0)
			FROM `tabWallet Transaction`
			WHERE docstatus = 1
				AND company = %s
				AND date BETWEEN %s AND %s
				{cc_cond}
			""",
			tuple([company, from_date, to_date, *cc_params]),
		)[0][0]
	)
