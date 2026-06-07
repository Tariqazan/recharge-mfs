import frappe
from frappe import _
from frappe.utils import flt

from recharge_app.utils.report_helpers import get_cost_center_condition, get_date_condition, parse_report_filters


def execute(filters=None):
	columns = get_columns()
	data = get_data(filters)
	return columns, data


def get_columns():
	return [
		{"label": _("Operator"), "fieldname": "operator", "fieldtype": "Link", "options": "Mobile Operator", "width": 160},
		{"label": _("Operator Name"), "fieldname": "operator_name", "fieldtype": "Data", "width": 160},
		{"label": _("Transactions"), "fieldname": "transaction_count", "fieldtype": "Int", "width": 110},
		{"label": _("Total Amount"), "fieldname": "amount", "fieldtype": "Currency", "width": 140},
		{"label": _("Commission"), "fieldname": "commission", "fieldtype": "Currency", "width": 140},
	]


def get_data(filters):
	filters = parse_report_filters(filters)
	cc_cond, cc_params = get_cost_center_condition(filters.cost_center)
	date_cond, date_params = get_date_condition(filters.from_date, filters.to_date)
	operator_cond = ""
	operator_params = []

	if filters.operator:
		operator_cond = "AND operator = %s"
		operator_params = [filters.operator]

	operators = frappe.get_all(
		"Mobile Operator",
		fields=["name", "operator_name"],
		filters={"name": filters.operator} if filters.operator else {},
		order_by="operator_name asc",
	)

	summary = {
		row.operator: row
		for row in frappe.db.sql(
			f"""
			SELECT
				operator,
				COUNT(*) AS transaction_count,
				COALESCE(SUM(amount), 0) AS amount,
				COALESCE(SUM(commission_amount), 0) AS commission
			FROM `tabMobile Recharge Entry`
			WHERE docstatus = 1
				AND company = %s
				{cc_cond}
				{date_cond}
				{operator_cond}
			GROUP BY operator
			""",
			tuple([filters.company, *cc_params, *date_params, *operator_params]),
			as_dict=True,
		)
	}

	data = []
	for operator in operators:
		row = summary.get(operator.name, {})
		data.append(
			{
				"operator": operator.name,
				"operator_name": operator.operator_name,
				"transaction_count": row.get("transaction_count") or 0,
				"amount": flt(row.get("amount")),
				"commission": flt(row.get("commission")),
			}
		)

	return data
