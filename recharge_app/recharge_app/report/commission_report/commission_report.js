// Copyright (c) 2026, test and contributors
// For license information, please see license.txt

frappe.query_reports["commission-report"] = {
	filters: [
		{
			fieldname: "report_view",
			label: __("View"),
			fieldtype: "Select",
			options: "Operator Wise\nService Wise",
			default: "Operator Wise",
			reqd: 1,
		},
		{
			fieldname: "from_date",
			label: __("From Date"),
			fieldtype: "Date",
			default: frappe.datetime.get_today(),
		},
		{
			fieldname: "to_date",
			label: __("To Date"),
			fieldtype: "Date",
			default: frappe.datetime.get_today(),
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
