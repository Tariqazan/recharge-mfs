// Copyright (c) 2026, test and contributors
// For license information, please see license.txt

frappe.query_reports["profit-report"] = {
	filters: [
		{
			fieldname: "period_type",
			label: __("Period"),
			fieldtype: "Select",
			options: "Daily\nWeekly\nMonthly\nYearly",
			default: "Daily",
			reqd: 1,
		},
		{
			fieldname: "from_date",
			label: __("From Date"),
			fieldtype: "Date",
			default: frappe.datetime.get_today(),
			reqd: 1,
		},
		{
			fieldname: "to_date",
			label: __("To Date"),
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
