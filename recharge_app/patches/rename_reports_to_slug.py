import frappe

REPORT_RENAMES = {
	"Daily Cash Book": "daily-cash-book",
	"Recharge Report": "recharge-report",
	"bKash Report": "bkash-report",
	"Nagad Report": "nagad-report",
	"Rocket Report": "rocket-report",
	"Profit Report": "profit-report",
	"Commission Report": "commission-report",
}


def execute():
	for old_name, new_name in REPORT_RENAMES.items():
		if not frappe.db.exists("Report", old_name):
			continue
		if frappe.db.exists("Report", new_name):
			frappe.delete_doc("Report", old_name, force=True, ignore_permissions=True)
			continue
		frappe.rename_doc("Report", old_name, new_name, force=True, merge=True)
