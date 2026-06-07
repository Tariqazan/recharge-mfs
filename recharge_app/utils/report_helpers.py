import frappe
from frappe import _
from frappe.utils import add_days, flt, get_first_day, get_last_day, getdate, today


def parse_report_filters(filters):
	filters = frappe._dict(filters or {})
	company = filters.company or frappe.db.get_single_value("Recharge App Settings", "company")
	if not company:
		frappe.throw(_("Company is required"))

	from_date = getdate(filters.from_date) if filters.get("from_date") else None
	to_date = getdate(filters.to_date) if filters.get("to_date") else None

	if from_date and to_date and from_date > to_date:
		frappe.throw(_("From Date cannot be after To Date"))

	return frappe._dict(
		{
			"company": company,
			"cost_center": filters.get("cost_center"),
			"from_date": from_date,
			"to_date": to_date,
			"operator": filters.get("operator"),
			"provider": filters.get("provider"),
			"service_type": filters.get("service_type"),
			"period_type": filters.get("period_type") or "Daily",
			"report_view": filters.get("report_view") or "Operator Wise",
		}
	)


def get_cost_center_condition(cost_center, table_alias=""):
	if not cost_center:
		return "", []

	column = f"{table_alias}.cost_center" if table_alias else "cost_center"
	return f"AND {column} = %s", [cost_center]


def get_date_condition(from_date, to_date, table_alias=""):
	parts = []
	params = []
	column = f"{table_alias}.date" if table_alias else "date"

	if from_date:
		parts.append(f"{column} >= %s")
		params.append(from_date)
	if to_date:
		parts.append(f"{column} <= %s")
		params.append(to_date)

	if not parts:
		return "", []

	return "AND " + " AND ".join(parts), params


def get_period_buckets(period_type, from_date, to_date):
	from_date = getdate(from_date)
	to_date = getdate(to_date)
	buckets = []
	cursor = from_date

	while cursor <= to_date:
		if period_type == "Daily":
			start = cursor
			end = cursor
			label = start.strftime("%Y-%m-%d")
			cursor = add_days(cursor, 1)
		elif period_type == "Weekly":
			start = cursor
			end = min(add_days(start, 6), to_date)
			label = f"{start.strftime('%Y-%m-%d')} — {end.strftime('%Y-%m-%d')}"
			cursor = add_days(end, 1)
		elif period_type == "Monthly":
			start = get_first_day(cursor)
			end = min(get_last_day(cursor), to_date)
			label = start.strftime("%B %Y")
			cursor = add_days(end, 1)
		elif period_type == "Yearly":
			start = getdate(f"{cursor.year}-01-01")
			end = min(getdate(f"{cursor.year}-12-31"), to_date)
			label = str(cursor.year)
			cursor = getdate(f"{cursor.year + 1}-01-01")
		else:
			frappe.throw(_("Unsupported period type: {0}").format(period_type))

		buckets.append({"label": label, "from_date": start, "to_date": end})

	return buckets
