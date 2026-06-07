import frappe

from recharge_app.utils.cost_center import get_default_cost_center, set_company_cost_center_default
from recharge_app.utils.chart_of_accounts import (
	link_operator_accounts,
	link_wallet_accounts,
	setup_chart_of_accounts,
)

DOCTYPE_NAMES = [
	"recharge_app_settings",
	"wallet_service_rate",
	"wallet_provider",
	"wallet_transaction",
	"mobile_operator",
	"mobile_recharge_entry",
]

REPORT_NAMES = [
	"daily_cash_book",
	"recharge_report",
	"bkash_report",
	"nagad_report",
	"rocket_report",
	"profit_report",
	"commission_report",
]

WORKSPACE_NAMES = ["recharge_app"]
PAGE_NAMES = ["recharge_dashboard"]
MODULE_NAME = "Recharge App"

REPORT_DETAILS = {
	"daily_cash_book": ("daily-cash-book", "Journal Entry"),
	"recharge_report": ("recharge-report", "Mobile Recharge Entry"),
	"bkash_report": ("bkash-report", "Wallet Transaction"),
	"nagad_report": ("nagad-report", "Wallet Transaction"),
	"rocket_report": ("rocket-report", "Wallet Transaction"),
	"profit_report": ("profit-report", "Mobile Recharge Entry"),
	"commission_report": ("commission-report", "Mobile Recharge Entry"),
}

LEGACY_REPORT_NAMES = {
	"Daily Cash Book": "daily-cash-book",
	"Recharge Report": "recharge-report",
	"bKash Report": "bkash-report",
	"Nagad Report": "nagad-report",
	"Rocket Report": "rocket-report",
	"Profit Report": "profit-report",
	"Commission Report": "commission-report",
}

OPERATORS = [
	("Grameenphone", "GP", 3),
	("Robi", "Robi", 2.5),
	("Airtel", "Airtel", 2.5),
	("Banglalink", "BL", 2.5),
	("Teletalk", "TT", 2),
]

WALLET_PROVIDERS = [
	(
		"bKash",
		"BK",
		[
			("Cash In", 0.4),
			("Cash Out", 1.85),
			("Send Money", 0),
			("Payment", 0),
		],
	),
	(
		"Nagad",
		"NG",
		[
			("Cash In", 0.4),
			("Cash Out", 1.85),
			("Send Money", 0),
			("Payment", 0),
		],
	),
	(
		"Rocket",
		"RK",
		[
			("Cash In", 0.4),
			("Cash Out", 1.85),
			("Send Money", 0),
			("Payment", 0),
		],
	),
]


def sync_schema():
	for doctype in DOCTYPE_NAMES:
		frappe.reload_doc(MODULE_NAME, "doctype", doctype, force=True)

	for report in REPORT_NAMES:
		frappe.reload_doc(MODULE_NAME, "report", report, force=True)

	for workspace in WORKSPACE_NAMES:
		frappe.reload_doc(MODULE_NAME, "workspace", workspace, force=True)

	for page in PAGE_NAMES:
		frappe.reload_doc(MODULE_NAME, "page", page, force=True)

	ensure_reports()


def ensure_reports():
	for folder, (report_name, ref_doctype) in REPORT_DETAILS.items():
		frappe.reload_doc(MODULE_NAME, "report", folder, force=True)
		if not frappe.db.exists("Report", report_name):
			continue
		if not frappe.db.get_value("Report", report_name, "ref_doctype"):
			frappe.db.set_value("Report", report_name, "ref_doctype", ref_doctype, update_modified=False)

	for old_name, new_name in LEGACY_REPORT_NAMES.items():
		if old_name == new_name or not frappe.db.exists("Report", old_name):
			continue
		if frappe.db.exists("Report", new_name):
			frappe.delete_doc("Report", old_name, force=True, ignore_permissions=True)
			continue
		frappe.rename_doc("Report", old_name, new_name, force=True, merge=True)


def after_install():
	sync_schema()
	setup_operators()
	setup_wallet_providers()
	setup_chart_of_accounts()
	backfill_cost_center()
	set_company_cost_center_default()
	frappe.db.commit()


def after_migrate():
	sync_schema()
	setup_operators()
	setup_wallet_providers()
	setup_chart_of_accounts()
	backfill_cost_center()
	set_company_cost_center_default()
	frappe.db.commit()


def backfill_cost_center():
	default_cc = get_default_cost_center()
	if not default_cc:
		return

	for doctype in ("Mobile Recharge Entry", "Wallet Transaction"):
		if frappe.db.has_column(doctype, "branch"):
			rows = frappe.db.sql(
				f"""
				SELECT name, branch
				FROM `tab{doctype}`
				WHERE IFNULL(cost_center, '') = '' AND IFNULL(branch, '') != ''
				""",
				as_dict=True,
			)
			for row in rows:
				cc = frappe.db.get_value(
					"Cost Center", {"cost_center_name": row.branch}, "name"
				) or default_cc
				frappe.db.set_value(doctype, row.name, "cost_center", cc, update_modified=False)

		frappe.db.sql(
			f"""
			UPDATE `tab{doctype}`
			SET cost_center = %s
			WHERE IFNULL(cost_center, '') = ''
			""",
			default_cc,
		)


def setup_operators():
	company = frappe.defaults.get_user_default("Company") or frappe.db.get_single_value(
		"Global Defaults", "default_company"
	)

	operator_meta = frappe.get_meta("Mobile Operator")
	has_company_field = operator_meta.has_field("company")

	for operator_name, short_code, commission in OPERATORS:
		if frappe.db.exists("Mobile Operator", short_code):
			if company and has_company_field:
				frappe.db.set_value(
					"Mobile Operator",
					short_code,
					"company",
					company,
					update_modified=False,
				)
			continue

		frappe.get_doc(
			{
				"doctype": "Mobile Operator",
				"operator_name": operator_name,
				"short_code": short_code,
				"default_commission_percent": commission,
				"company": company,
			}
		).insert(ignore_permissions=True)

	settings = frappe.get_single("Recharge App Settings")
	if settings.operator_accounts_parent:
		link_operator_accounts(settings.company, settings.operator_accounts_parent)


def setup_wallet_providers():
	company = frappe.defaults.get_user_default("Company") or frappe.db.get_single_value(
		"Global Defaults", "default_company"
	)

	for provider_name, short_code, rates in WALLET_PROVIDERS:
		if frappe.db.exists("Wallet Provider", short_code):
			if company:
				frappe.db.set_value(
					"Wallet Provider",
					short_code,
					"company",
					company,
					update_modified=False,
				)
			_ensure_wallet_rates(short_code, rates)
			continue

		doc = frappe.get_doc(
			{
				"doctype": "Wallet Provider",
				"provider_name": provider_name,
				"short_code": short_code,
				"company": company,
				"service_rates": [
					{"service_type": service_type, "default_rate_percent": rate}
					for service_type, rate in rates
				],
			}
		)
		doc.insert(ignore_permissions=True)

	settings = frappe.get_single("Recharge App Settings")
	if settings.wallet_accounts_parent:
		link_wallet_accounts(settings.company, settings.wallet_accounts_parent)


def _ensure_wallet_rates(provider, rates):
	existing = {
		row.service_type
		for row in frappe.get_all(
			"Wallet Service Rate",
			filters={"parent": provider, "parenttype": "Wallet Provider"},
			fields=["service_type"],
		)
	}

	doc = frappe.get_doc("Wallet Provider", provider)
	updated = False
	for service_type, rate in rates:
		if service_type in existing:
			continue
		doc.append("service_rates", {"service_type": service_type, "default_rate_percent": rate})
		updated = True

	if updated:
		doc.flags.ignore_permissions = True
		doc.save()
