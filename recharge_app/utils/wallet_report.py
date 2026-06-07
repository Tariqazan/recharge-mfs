import frappe
from frappe import _
from frappe.utils import flt

from recharge_app.utils.report_helpers import get_cost_center_condition, get_date_condition, parse_report_filters

PROVIDER_SERVICE_TYPES = {
	"BK": ["Cash In", "Cash Out", "Send Money"],
	"NG": ["Cash In", "Cash Out"],
	"RK": ["Cash In", "Cash Out"],
}


def get_wallet_report_columns():
	return [
		{"label": _("Service Type"), "fieldname": "service_type", "fieldtype": "Data", "width": 140},
		{"label": _("Transactions"), "fieldname": "transaction_count", "fieldtype": "Int", "width": 110},
		{"label": _("Amount"), "fieldname": "amount", "fieldtype": "Currency", "width": 140},
		{"label": _("Profit"), "fieldname": "profit", "fieldtype": "Currency", "width": 140},
	]


def execute_wallet_provider_report(filters, provider_code):
	filters = parse_report_filters(filters)
	filters.provider = provider_code

	service_types = PROVIDER_SERVICE_TYPES.get(provider_code, [])
	cc_cond, cc_params = get_cost_center_condition(filters.cost_center)
	date_cond, date_params = get_date_condition(filters.from_date, filters.to_date)

	data = []

	for service_type in service_types:
		if filters.service_type and filters.service_type != service_type:
			continue

		row = frappe.db.sql(
			f"""
			SELECT
				COUNT(*) AS transaction_count,
				COALESCE(SUM(amount), 0) AS amount,
				COALESCE(SUM(profit), 0) AS profit
			FROM `tabWallet Transaction`
			WHERE docstatus = 1
				AND company = %s
				AND provider = %s
				AND service_type = %s
				{cc_cond}
				{date_cond}
			""",
			tuple([filters.company, provider_code, service_type, *cc_params, *date_params]),
			as_dict=True,
		)[0]

		data.append(
			{
				"service_type": service_type,
				"transaction_count": row.transaction_count,
				"amount": flt(row.amount),
				"profit": flt(row.profit),
			}
		)

	return get_wallet_report_columns(), data
