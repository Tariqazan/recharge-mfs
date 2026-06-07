import frappe
from frappe import _
from frappe.utils import flt

from recharge_app.utils.report_helpers import get_cost_center_condition, get_date_condition, parse_report_filters


def execute(filters=None):
	filters = parse_report_filters(filters)
	if filters.report_view == "Service Wise":
		return get_service_columns(), get_service_data(filters)
	return get_operator_columns(), get_operator_data(filters)


def get_operator_columns():
	return [
		{"label": _("Operator"), "fieldname": "operator", "fieldtype": "Link", "options": "Mobile Operator", "width": 140},
		{"label": _("Operator Name"), "fieldname": "operator_name", "fieldtype": "Data", "width": 160},
		{"label": _("Transactions"), "fieldname": "transaction_count", "fieldtype": "Int", "width": 110},
		{"label": _("Commission"), "fieldname": "commission", "fieldtype": "Currency", "width": 140},
	]


def get_service_columns():
	return [
		{"label": _("Provider"), "fieldname": "provider", "fieldtype": "Link", "options": "Wallet Provider", "width": 120},
		{"label": _("Service Type"), "fieldname": "service_type", "fieldtype": "Data", "width": 140},
		{"label": _("Transactions"), "fieldname": "transaction_count", "fieldtype": "Int", "width": 110},
		{"label": _("Commission"), "fieldname": "commission", "fieldtype": "Currency", "width": 140},
	]


def get_operator_data(filters):
	cc_cond, cc_params = get_cost_center_condition(filters.cost_center, "mre")
	date_cond, date_params = get_date_condition(filters.from_date, filters.to_date, "mre")

	rows = frappe.db.sql(
		f"""
		SELECT
			mre.operator,
			mo.operator_name,
			COUNT(*) AS transaction_count,
			COALESCE(SUM(mre.commission_amount), 0) AS commission
		FROM `tabMobile Recharge Entry` mre
		LEFT JOIN `tabMobile Operator` mo ON mo.name = mre.operator
		WHERE mre.docstatus = 1
			AND mre.company = %s
			{cc_cond}
			{date_cond}
		GROUP BY mre.operator, mo.operator_name
		ORDER BY mo.operator_name
		""",
		tuple([filters.company, *cc_params, *date_params]),
		as_dict=True,
	)

	return [
		{
			"operator": row.operator,
			"operator_name": row.operator_name,
			"transaction_count": row.transaction_count,
			"commission": flt(row.commission),
		}
		for row in rows
	]


def get_service_data(filters):
	cc_cond, cc_params = get_cost_center_condition(filters.cost_center)
	date_cond, date_params = get_date_condition(filters.from_date, filters.to_date)

	rows = frappe.db.sql(
		f"""
		SELECT
			provider,
			service_type,
			COUNT(*) AS transaction_count,
			COALESCE(SUM(profit), 0) AS commission
		FROM `tabWallet Transaction`
		WHERE docstatus = 1
			AND company = %s
			{cc_cond}
			{date_cond}
		GROUP BY provider, service_type
		ORDER BY provider, service_type
		""",
		tuple([filters.company, *cc_params, *date_params]),
		as_dict=True,
	)

	return [
		{
			"provider": row.provider,
			"service_type": row.service_type,
			"transaction_count": row.transaction_count,
			"commission": flt(row.commission),
		}
		for row in rows
	]
