frappe.pages["recharge-dashboard"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Recharge Dashboard"),
		single_column: true,
	});

	page.add_button(__("Refresh"), () => load_dashboard(page), { icon: "es-line-refresh" });

	inject_styles();

	const $main = $(page.main);
	$main.html(`
		<div class="rd-wrap">
			<div class="rd-toolbar">
				<div class="rd-toolbar-field" id="rd-branch-field"></div>
				<div class="rd-date-badge" id="rd-date-badge"></div>
			</div>

			<div class="rd-section">
				<div class="rd-section-title">${__("Today Summary")}</div>
				<div class="rd-summary-grid" id="rd-summary-grid"></div>
			</div>

			<div class="rd-section">
				<div class="rd-section-title">${__("Service Balance")}</div>
				<div class="rd-table-card">
					<table class="rd-table">
						<thead>
							<tr>
								<th>${__("Service")}</th>
								<th class="rd-num">${__("Balance")}</th>
							</tr>
						</thead>
						<tbody id="rd-service-body"></tbody>
					</table>
				</div>
			</div>
		</div>
	`);

	page.cost_center_field = frappe.ui.form.make_control({
		parent: $("#rd-branch-field"),
		df: {
			fieldtype: "Link",
			options: "Cost Center",
			label: __("Branch"),
			change() {
				load_dashboard(page);
			},
		},
		render_input: true,
	});

	frappe.call({
		method: "recharge_app.recharge_app.page.recharge_dashboard.recharge_dashboard.get_branch_options",
		callback(r) {
			const centers = r.message || [];
			const main =
				centers.find((c) => c.cost_center_name === "Main Branch") || centers[0];
			if (main) {
				page.cost_center_field.set_value(main.name);
			}
			load_dashboard(page);
		},
	});
};

function load_dashboard(page) {
	const cost_center = page.cost_center_field?.get_value();

	frappe.call({
		method: "recharge_app.recharge_app.page.recharge_dashboard.recharge_dashboard.get_dashboard_data",
		args: { cost_center },
		freeze: true,
		callback(r) {
			if (!r.message) return;
			render_dashboard(r.message);
		},
	});
}

function render_dashboard(data) {
	const fmt = (value) => format_currency(value, data.currency);

	$("#rd-date-badge").text(
		`${__("Today")}: ${frappe.datetime.str_to_user(data.date)}`
	);

	const summary_cards = [
		{ label: __("Total Recharge"), value: data.summary.total_recharge, accent: "blue" },
		{ label: __("Total Cash In"), value: data.summary.total_cash_in, accent: "green" },
		{ label: __("Total Cash Out"), value: data.summary.total_cash_out, accent: "orange" },
		{ label: __("Total Send Money"), value: data.summary.total_send_money, accent: "purple" },
		{ label: __("Total Profit"), value: data.summary.total_profit, accent: "teal" },
		{ label: __("Cash Balance"), value: data.summary.cash_balance, accent: "indigo" },
		{ label: __("Wallet Balance"), value: data.summary.wallet_balance, accent: "pink" },
	];

	$("#rd-summary-grid").html(
		summary_cards
			.map(
				(card) => `
			<div class="rd-card rd-card-${card.accent}">
				<div class="rd-card-label">${card.label}</div>
				<div class="rd-card-value">${fmt(card.value)}</div>
			</div>
		`
			)
			.join("")
	);

	$("#rd-service-body").html(
		(data.service_balances || [])
			.map(
				(row) => `
			<tr>
				<td>${frappe.utils.escape_html(row.service)}</td>
				<td class="rd-num rd-balance">${fmt(row.balance)}</td>
			</tr>
		`
			)
			.join("")
	);
}

function inject_styles() {
	if (document.getElementById("rd-dashboard-style")) return;

	$("head").append(`
		<style id="rd-dashboard-style">
			.rd-wrap { padding: 8px 0 24px; }
			.rd-toolbar {
				display: flex;
				flex-wrap: wrap;
				align-items: flex-end;
				justify-content: space-between;
				gap: 12px;
				margin-bottom: 18px;
			}
			.rd-toolbar-field { min-width: 220px; flex: 0 1 280px; }
			.rd-date-badge {
				font-size: 12px;
				color: #64748b;
				background: #f8fafc;
				border: 1px solid #e2e8f0;
				border-radius: 8px;
				padding: 8px 12px;
			}
			.rd-section { margin-bottom: 22px; }
			.rd-section-title {
				font-size: 13px;
				font-weight: 700;
				text-transform: uppercase;
				letter-spacing: .5px;
				color: #475569;
				margin-bottom: 12px;
			}
			.rd-summary-grid {
				display: grid;
				grid-template-columns: repeat(auto-fill, minmax(170px, 1fr));
				gap: 12px;
			}
			.rd-card {
				background: #fff;
				border: 1px solid #e2e8f0;
				border-radius: 12px;
				padding: 14px 16px;
				box-shadow: 0 1px 3px rgba(15, 23, 42, .06);
			}
			.rd-card-label {
				font-size: 11px;
				color: #64748b;
				text-transform: uppercase;
				letter-spacing: .4px;
				margin-bottom: 6px;
			}
			.rd-card-value {
				font-size: 18px;
				font-weight: 700;
				color: #0f172a;
			}
			.rd-card-blue { border-left: 4px solid #2563eb; }
			.rd-card-green { border-left: 4px solid #16a34a; }
			.rd-card-orange { border-left: 4px solid #ea580c; }
			.rd-card-purple { border-left: 4px solid #7c3aed; }
			.rd-card-teal { border-left: 4px solid #0d9488; }
			.rd-card-indigo { border-left: 4px solid #4f46e5; }
			.rd-card-pink { border-left: 4px solid #db2777; }
			.rd-table-card {
				background: #fff;
				border: 1px solid #e2e8f0;
				border-radius: 12px;
				overflow: hidden;
				box-shadow: 0 1px 3px rgba(15, 23, 42, .06);
			}
			.rd-table {
				width: 100%;
				border-collapse: collapse;
				font-size: 13px;
			}
			.rd-table thead th {
				background: #f8fafc;
				color: #475569;
				font-size: 11px;
				text-transform: uppercase;
				letter-spacing: .4px;
				padding: 12px 16px;
				border-bottom: 1px solid #e2e8f0;
			}
			.rd-table tbody td {
				padding: 14px 16px;
				border-bottom: 1px solid #f1f5f9;
				color: #0f172a;
			}
			.rd-table tbody tr:last-child td { border-bottom: none; }
			.rd-table tbody tr:hover { background: #f8fafc; }
			.rd-num { text-align: right; }
			.rd-balance { font-weight: 700; color: #1d4ed8; }
		</style>
	`);
}
