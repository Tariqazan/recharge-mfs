import frappe
from frappe import _
from frappe.utils import flt, getdate

BRANCH_COST_CENTERS = [
	("Main Branch", 1),
	("Branch 1", 0),
	("Branch 2", 0),
]


def setup_cost_centers(company=None):
	company = company or frappe.defaults.get_user_default("Company") or frappe.db.get_single_value(
		"Global Defaults", "default_company"
	)
	if not company:
		return

	parent = frappe.db.get_value(
		"Cost Center",
		{"company": company, "is_group": 1, "parent_cost_center": ("is", "not set")},
		"name",
	)
	if not parent:
		company_cc = frappe.db.get_value("Company", company, "cost_center")
		if company_cc:
			parent = frappe.db.get_value("Cost Center", company_cc, "parent_cost_center")
	if not parent:
		return

	for center_name, _is_main in BRANCH_COST_CENTERS:
		ensure_cost_center(center_name, company, parent)


def ensure_cost_center(center_name, company, parent):
	existing = frappe.db.get_value(
		"Cost Center",
		{"cost_center_name": center_name, "company": company},
		"name",
	)
	if existing:
		return existing

	doc = frappe.new_doc("Cost Center")
	doc.cost_center_name = center_name
	doc.company = company
	doc.parent_cost_center = parent
	doc.flags.ignore_permissions = True
	doc.insert()
	return doc.name


@frappe.whitelist()
def get_default_cost_center(company=None):
	if not company:
		company = frappe.defaults.get_user_default("Company")

	center = frappe.db.get_value(
		"Cost Center",
		{"company": company, "cost_center_name": "Main Branch"},
		"name",
	)
	if center:
		return center

	return frappe.db.get_value("Cost Center", {"company": company}, "name", order_by="creation asc")


def set_company_cost_center_default(company=None):
	company = company or frappe.db.get_single_value("Recharge App Settings", "company")
	main_cc = get_default_cost_center(company)
	if not company or not main_cc:
		return

	frappe.defaults.set_default("cost_center", main_cc, company)


def resolve_cost_center(cost_center=None, company=None):
	return cost_center or get_default_cost_center(company)


def get_cost_centers(company=None):
	company = company or frappe.defaults.get_user_default("Company")
	names = [name for name, _ in BRANCH_COST_CENTERS]
	return frappe.get_all(
		"Cost Center",
		filters={"company": company, "cost_center_name": ("in", names)},
		fields=["name", "cost_center_name"],
		order_by="cost_center_name asc",
	)


def get_profit_for_cost_center(cost_center, company, from_date, to_date):
	params = [company, getdate(from_date), getdate(to_date)]
	cc_filter = ""
	if cost_center:
		cc_filter = "AND cost_center = %s"
		params.append(cost_center)

	recharge_profit = flt(
		frappe.db.sql(
			f"""
			SELECT COALESCE(SUM(commission_amount), 0)
			FROM `tabMobile Recharge Entry`
			WHERE docstatus = 1 AND company = %s AND date BETWEEN %s AND %s {cc_filter}
			""",
			tuple(params),
		)[0][0]
	)

	wallet_profit = flt(
		frappe.db.sql(
			f"""
			SELECT COALESCE(SUM(profit), 0)
			FROM `tabWallet Transaction`
			WHERE docstatus = 1 AND company = %s AND date BETWEEN %s AND %s {cc_filter}
			""",
			tuple(params),
		)[0][0]
	)

	return recharge_profit + wallet_profit
