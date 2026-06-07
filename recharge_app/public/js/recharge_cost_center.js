frappe.provide("recharge_app.cost_center");

recharge_app.cost_center.set_default = function (frm) {
	if (frm.doc.docstatus !== 0 || frm.doc.cost_center) {
		return;
	}

	const company = frm.doc.company || frappe.defaults.get_user_default("Company");
	frappe.call({
		method: "recharge_app.utils.cost_center.get_default_cost_center",
		args: { company },
		callback(r) {
			if (r.message) {
				frm.set_value("cost_center", r.message);
			}
		},
	});
};

recharge_app.cost_center.set_dialog_default = function (dialog, company) {
	frappe.call({
		method: "recharge_app.utils.cost_center.get_default_cost_center",
		args: { company },
		callback(r) {
			if (r.message) {
				dialog.set_value("cost_center", r.message);
			}
		},
	});
};

["Mobile Recharge Entry", "Wallet Transaction"].forEach((doctype) => {
	frappe.ui.form.on(doctype, {
		refresh(frm) {
			recharge_app.cost_center.set_default(frm);
		},
	});
});
