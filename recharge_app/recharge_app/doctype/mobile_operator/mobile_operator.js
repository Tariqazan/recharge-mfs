// Copyright (c) 2026, test and contributors
// For license information, please see license.txt

frappe.ui.form.on("Mobile Operator", {
	refresh(frm) {
		if (frm.is_new()) {
			return;
		}

		frm.add_custom_button(__("Balance Purchase"), () => {
			open_balance_purchase_dialog(frm);
		});

		if (frm.doc.asset_account) {
			frm.add_custom_button(__("Refresh Balance"), () => {
				refresh_balance(frm);
			});
		}
	},
});

function refresh_balance(frm) {
	frappe.call({
		method: "recharge_app.recharge_app.doctype.mobile_operator.mobile_operator.get_balance",
		args: { operator: frm.doc.name, company: frm.doc.company },
		callback(r) {
			if (r.message) {
				frm.set_value("current_balance", r.message.balance);
			}
		},
	});
}

function open_balance_purchase_dialog(frm) {
	if (!frm.doc.asset_account) {
		frappe.msgprint(__("Asset account is not set. Run Recharge App setup first."));
		return;
	}

	const dialog = new frappe.ui.Dialog({
		title: __("Operator Balance Purchase"),
		fields: [
			{
				fieldname: "cost_center",
				fieldtype: "Link",
				label: __("Branch"),
				options: "Cost Center",
				reqd: 1,
			},
			{
				fieldname: "posting_date",
				fieldtype: "Date",
				label: __("Date"),
				default: frappe.datetime.get_today(),
				reqd: 1,
			},
			{
				fieldname: "amount",
				fieldtype: "Currency",
				label: __("Amount"),
				reqd: 1,
			},
			{
				fieldname: "payment_mode",
				fieldtype: "Select",
				label: __("Payment Mode"),
				options: "Cash\nSupplier Credit",
				default: "Cash",
				reqd: 1,
			},
			{
				fieldname: "supplier",
				fieldtype: "Link",
				label: __("Supplier"),
				options: "Supplier",
				depends_on: "eval:doc.payment_mode=='Supplier Credit'",
				mandatory_depends_on: "eval:doc.payment_mode=='Supplier Credit'",
			},
		],
		primary_action_label: __("Submit"),
		primary_action(values) {
			frappe.call({
				method: "recharge_app.recharge_app.doctype.mobile_operator.mobile_operator.add_balance",
				args: {
					operator: frm.doc.name,
					amount: values.amount,
					posting_date: values.posting_date,
					company: frm.doc.company,
					payment_mode: values.payment_mode,
					supplier: values.supplier,
					cost_center: values.cost_center,
				},
				freeze: true,
				callback(r) {
					if (!r.exc) {
						dialog.hide();
						frm.set_value("current_balance", r.message.balance);
						frappe.show_alert({
							message: __("Journal Entry {0} created", [r.message.journal_entry]),
							indicator: "green",
						});
					}
				},
			});
		},
	});

	dialog.show();
	recharge_app.cost_center.set_dialog_default(dialog, frm.doc.company);
}
