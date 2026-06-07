import frappe
from frappe import _

OPERATOR_PARENT = "Mobile Operator Accounts"
WALLET_PARENT = "Wallet Provider Accounts"
LIABILITIES_PARENT = "Recharge Liabilities"
EXPENSES_PARENT = "Recharge Expenses"
RECHARGE_COMMISSION = "Recharge Commission"
RECHARGE_EXPENSE = "Recharge Expense"
RECHARGE_SALES = "Recharge Sales"
CUSTOMER_DUE = "Customer Due"
SUPPLIER_DUE = "Supplier Due"
MFS_COMMISSION_FALLBACK = "MFS Commission Income"
BKASH_COMMISSION = "bKash Commission"
NAGAD_COMMISSION = "Nagad Commission"
ROCKET_COMMISSION = "Rocket Commission"
SALARY = "Salary"
RENT = "Rent"
ELECTRICITY = "Electricity"
INTERNET = "Internet"

ASSET_PARENT_NAMES = ["Current Assets", "Application of Funds (Assets)"]
INCOME_PARENT_NAMES = ["Direct Income", "Income"]
LIABILITY_PARENT_NAMES = ["Current Liabilities", "Loans (Liabilities)", "Liabilities"]
EXPENSE_PARENT_NAMES = ["Direct Expenses", "Expenses", "Indirect Expenses"]

WALLET_COMMISSION_MAP = {
	"BK": BKASH_COMMISSION,
	"NG": NAGAD_COMMISSION,
	"RK": ROCKET_COMMISSION,
}

from recharge_app.utils.cost_center import setup_cost_centers


def get_companies_for_setup():
	default = frappe.defaults.get_user_default("Company") or frappe.db.get_single_value(
		"Global Defaults", "default_company"
	)
	companies = [row.name for row in frappe.get_all("Company", fields=["name"])]
	if not companies:
		return []
	if default and default in companies:
		return [default] + [company for company in companies if company != default]
	return companies


def setup_chart_of_accounts(company=None):
	companies = [company] if company else get_companies_for_setup()
	for current_company in companies:
		if current_company:
			_setup_chart_of_accounts_for_company(current_company)


def _setup_chart_of_accounts_for_company(company):
	current_assets = resolve_parent_account(company, ASSET_PARENT_NAMES, "Asset", "Recharge Assets")
	direct_income = resolve_parent_account(company, INCOME_PARENT_NAMES, "Income", "Recharge Income")
	current_liabilities = resolve_parent_account(
		company, LIABILITY_PARENT_NAMES, "Liability", "Recharge Liabilities"
	)
	direct_expenses = resolve_parent_account(company, EXPENSE_PARENT_NAMES, "Expense", "Recharge Expenses")
	cash_account = resolve_cash_account(company)
	bank_account = frappe.db.get_value(
		"Account",
		{"company": company, "account_type": "Bank", "is_group": 0},
		"name",
	)

	operator_parent = ensure_account(OPERATOR_PARENT, company, current_assets, is_group=1)
	wallet_parent = ensure_account(WALLET_PARENT, company, current_assets, is_group=1)
	liabilities_parent = ensure_account(LIABILITIES_PARENT, company, current_liabilities, is_group=1)
	expenses_parent = ensure_account(EXPENSES_PARENT, company, direct_expenses, is_group=1)

	recharge_commission = ensure_account(RECHARGE_COMMISSION, company, direct_income)
	recharge_expense = ensure_account(RECHARGE_EXPENSE, company, expenses_parent)
	recharge_sales = ensure_account(RECHARGE_SALES, company, direct_income)
	customer_due = ensure_account(CUSTOMER_DUE, company, liabilities_parent)
	supplier_due = ensure_account(SUPPLIER_DUE, company, liabilities_parent)
	mfs_fallback = ensure_account(MFS_COMMISSION_FALLBACK, company, direct_income)
	bkash_commission = ensure_account(BKASH_COMMISSION, company, direct_income)
	nagad_commission = ensure_account(NAGAD_COMMISSION, company, direct_income)
	rocket_commission = ensure_account(ROCKET_COMMISSION, company, direct_income)
	salary = ensure_account(SALARY, company, expenses_parent)
	rent = ensure_account(RENT, company, expenses_parent)
	electricity = ensure_account(ELECTRICITY, company, expenses_parent)
	internet = ensure_account(INTERNET, company, expenses_parent)

	settings = frappe.get_single("Recharge App Settings")
	_migrate_legacy_settings(settings, company)
	settings.company = company
	if cash_account:
		settings.cash_account = cash_account
	if bank_account:
		settings.bank_account = bank_account
	settings.recharge_expense_account = recharge_expense
	settings.recharge_commission_account = recharge_commission
	settings.recharge_sales_account = recharge_sales
	settings.customer_due_account = customer_due
	settings.supplier_due_account = supplier_due
	settings.mfs_commission_income_account = mfs_fallback
	settings.salary_expense_account = salary
	settings.rent_expense_account = rent
	settings.electricity_expense_account = electricity
	settings.internet_expense_account = internet
	settings.operator_accounts_parent = operator_parent
	settings.wallet_accounts_parent = wallet_parent
	settings.liabilities_parent = liabilities_parent
	settings.expenses_parent = expenses_parent
	settings.flags.ignore_permissions = True
	settings.save()

	link_operator_accounts(company, operator_parent)
	link_wallet_accounts(company, wallet_parent)
	_link_wallet_commission_accounts()
	setup_cost_centers(company)
	frappe.db.commit()


def resolve_parent_account(company, preferred_names, root_type, fallback_name):
	parent = resolve_account_name(company, preferred_names, is_group=1)
	if parent:
		return parent

	root = frappe.db.get_value(
		"Account",
		{"company": company, "root_type": root_type, "is_group": 1},
		"name",
		order_by="lft asc",
	)
	if not root:
		frappe.throw(
			_("No {0} account group found for company {1}. Please set up a Chart of Accounts first.").format(
				root_type, company
			)
		)

	return ensure_account(fallback_name, company, root, is_group=1)


def resolve_account_name(company, preferred_names, is_group=1, account_type=None):
	abbr = frappe.get_cached_value("Company", company, "abbr")

	for name in preferred_names:
		candidate = f"{name} - {abbr}"
		if frappe.db.exists("Account", {"name": candidate, "company": company}):
			return candidate

	for name in preferred_names:
		account = frappe.db.get_value(
			"Account",
			{
				"company": company,
				"account_name": name,
				"is_group": is_group,
				**({"account_type": account_type} if account_type else {}),
			},
			"name",
		)
		if account:
			return account

	return None


def resolve_cash_account(company):
	cash = frappe.get_cached_value("Company", company, "default_cash_account")
	if cash and frappe.db.exists("Account", cash):
		return cash

	abbr = frappe.get_cached_value("Company", company, "abbr")
	for name in [f"Cash - {abbr}", "Cash"]:
		if frappe.db.exists("Account", {"name": name, "company": company}):
			return name

	return frappe.db.get_value(
		"Account",
		{"company": company, "account_type": "Cash", "is_group": 0},
		"name",
	)


def ensure_account(account_name, company, parent_account, is_group=0, account_type=None):
	existing = frappe.db.get_value("Account", {"account_name": account_name, "company": company}, "name")
	if existing:
		return existing

	doc = frappe.new_doc("Account")
	doc.account_name = account_name
	doc.company = company
	doc.parent_account = parent_account
	doc.is_group = is_group
	if account_type:
		doc.account_type = account_type
	doc.flags.ignore_permissions = True
	doc.insert()
	return doc.name


def link_operator_accounts(company, operator_parent):
	for operator in frappe.get_all("Mobile Operator", fields=["name", "operator_name", "asset_account"]):
		if operator.asset_account and frappe.db.exists("Account", operator.asset_account):
			continue

		account = ensure_account(f"{operator.operator_name} Recharge Balance", company, operator_parent)
		frappe.db.set_value("Mobile Operator", operator.name, "asset_account", account, update_modified=False)


def link_wallet_accounts(company, wallet_parent):
	for provider in frappe.get_all("Wallet Provider", fields=["name", "provider_name", "asset_account"]):
		if provider.asset_account and frappe.db.exists("Account", provider.asset_account):
			continue

		label = f"{provider.provider_name} Balance"
		account = ensure_account(label, company, wallet_parent)
		frappe.db.set_value("Wallet Provider", provider.name, "asset_account", account, update_modified=False)


def _migrate_legacy_settings(settings, company):
	old_income = frappe.db.sql(
		"""
		SELECT value FROM `tabSingles`
		WHERE doctype = 'Recharge App Settings' AND field = 'recharge_income_account'
		""",
	)
	if old_income and old_income[0][0] and not settings.get("recharge_commission_account"):
		settings.recharge_commission_account = old_income[0][0]


def _link_wallet_commission_accounts():
	company = frappe.db.get_single_value("Recharge App Settings", "company")
	if not company:
		return

	for short_code, account_name in WALLET_COMMISSION_MAP.items():
		if not frappe.db.exists("Wallet Provider", short_code):
			continue
		account = frappe.db.get_value("Account", {"account_name": account_name, "company": company}, "name")
		if account:
			frappe.db.set_value("Wallet Provider", short_code, "commission_account", account, update_modified=False)
