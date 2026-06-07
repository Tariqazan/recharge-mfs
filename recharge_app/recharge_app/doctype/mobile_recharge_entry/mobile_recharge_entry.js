// Copyright (c) 2026, test and contributors
// For license information, please see license.txt

frappe.ui.form.on("Mobile Recharge Entry", {
	after_submit(frm) {
		frm.reload_doc();
	},

	refresh(frm) {
		frm.trigger("calculate_commission");
		if (frm.doc.docstatus === 0 && frm.doc.operator) {
			frm.trigger("fetch_operator_balance");
		}
	},

	cost_center(frm) {
		if (frm.doc.docstatus === 0 && frm.doc.operator) {
			frm.trigger("fetch_operator_balance");
		}
	},

	operator(frm) {
		if (!frm.doc.operator) {
			if (frm.doc.docstatus === 0) {
				frm.set_value("operator_balance", 0);
			}
			return;
		}

		frappe.db.get_value(
			"Mobile Operator",
			frm.doc.operator,
			"default_commission_percent",
			(r) => {
				if (r?.default_commission_percent != null) {
					frm.set_value("commission_percent", r.default_commission_percent);
				}
			},
		);

		if (frm.doc.docstatus === 0) {
			frm.trigger("fetch_operator_balance");
		}
	},

	amount(frm) {
		frm.trigger("calculate_commission");
	},

	commission_percent(frm) {
		frm.trigger("calculate_commission");
	},

	calculate_commission(frm) {
		const profit =
			(flt(frm.doc.amount) || 0) * (flt(frm.doc.commission_percent) || 0) / 100;
		frm.set_value("commission_amount", profit);
	},

	fetch_operator_balance(frm) {
		if (frm.doc.docstatus !== 0 || !frm.doc.operator) {
			return;
		}

		frappe.call({
			method: "recharge_app.recharge_app.doctype.mobile_operator.mobile_operator.get_balance",
			args: {
				operator: frm.doc.operator,
				company: frm.doc.company,
				cost_center: frm.doc.cost_center,
			},
			callback(r) {
				if (r.message) {
					frm.set_value("operator_balance", r.message.balance);
				}
			},
		});
	},
});
