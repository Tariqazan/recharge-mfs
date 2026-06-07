// Copyright (c) 2026, test and contributors
// For license information, please see license.txt

frappe.ui.form.on("Wallet Transaction", {
	after_submit(frm) {
		frm.reload_doc();
	},

	refresh(frm) {
		frm.trigger("calculate_amounts");
		if (frm.doc.docstatus === 0 && frm.doc.provider) {
			frm.trigger("fetch_provider_balance");
		}
	},

	cost_center(frm) {
		if (frm.doc.docstatus === 0 && frm.doc.provider) {
			frm.trigger("fetch_provider_balance");
		}
	},

	provider(frm) {
		if (!frm.doc.provider) {
			if (frm.doc.docstatus === 0) {
				frm.set_value("provider_balance", 0);
			}
			return;
		}
		if (frm.doc.docstatus === 0) {
			frm.trigger("fetch_provider_balance");
		}
		if (frm.doc.service_type) {
			frm.trigger("service_type");
		}
	},

	service_type(frm) {
		if (!frm.doc.provider || !frm.doc.service_type) {
			return;
		}

		if (frm.doc.service_type === "Send Money") {
			frm.trigger("calculate_amounts");
			return;
		}

		frappe.call({
			method: "recharge_app.recharge_app.doctype.wallet_provider.wallet_provider.get_service_rate",
			args: {
				provider: frm.doc.provider,
				service_type: frm.doc.service_type,
			},
			callback(r) {
				if (r.message?.default_rate_percent != null) {
					frm.set_value("rate_percent", r.message.default_rate_percent);
				}
				frm.trigger("calculate_amounts");
			},
		});
	},

	amount(frm) {
		frm.trigger("calculate_amounts");
	},

	rate_percent(frm) {
		frm.trigger("calculate_amounts");
	},

	cost(frm) {
		frm.trigger("calculate_amounts");
	},

	calculate_amounts(frm) {
		const amount = flt(frm.doc.amount) || 0;
		const rate = flt(frm.doc.rate_percent) || 0;
		const cost = flt(frm.doc.cost) || 0;
		let profit = 0;
		let customer_paid = 0;

		if (frm.doc.service_type === "Cash In") {
			profit = (amount * rate) / 100;
		} else if (frm.doc.service_type === "Cash Out") {
			profit = (amount * rate) / 100;
			customer_paid = amount + profit;
		} else if (frm.doc.service_type === "Send Money") {
			profit = cost;
			customer_paid = amount + cost;
		} else if (frm.doc.service_type === "Payment") {
			profit = (amount * rate) / 100;
		}

		frm.set_value("profit", profit);
		frm.set_value("customer_paid", customer_paid);
	},

	fetch_provider_balance(frm) {
		if (frm.doc.docstatus !== 0 || !frm.doc.provider) {
			return;
		}

		frappe.call({
			method: "recharge_app.recharge_app.doctype.wallet_provider.wallet_provider.get_balance",
			args: {
				provider: frm.doc.provider,
				company: frm.doc.company,
				cost_center: frm.doc.cost_center,
			},
			callback(r) {
				if (r.message) {
					frm.set_value("provider_balance", r.message.balance);
				}
			},
		});
	},
});
