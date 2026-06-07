// Copyright (c) 2026, test and contributors
// For license information, please see license.txt

frappe.query_reports["daily-cash-book"] = {
	filters: [
		{
			fieldname: "date",
			label: __("Date"),
			fieldtype: "Date",
			default: frappe.datetime.get_today(),
			reqd: 1,
		},
		{
			fieldname: "company",
			label: __("Company"),
			fieldtype: "Link",
			options: "Company",
			default: frappe.defaults.get_user_default("Company"),
		},
		{
			fieldname: "cost_center",
			label: __("Branch"),
			fieldtype: "Link",
			options: "Cost Center",
		},
	],
};
