from recharge_app.utils.wallet_report import execute_wallet_provider_report


def execute(filters=None):
	return execute_wallet_provider_report(filters, "BK")
