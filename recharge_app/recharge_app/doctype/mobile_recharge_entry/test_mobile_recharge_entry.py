# Copyright (c) 2026, test and contributors
# For license information, please see license.txt

import frappe
from frappe.tests import IntegrationTestCase


class TestMobileRechargeEntry(IntegrationTestCase):
	def test_commission_calculation(self):
		if not frappe.db.exists("Mobile Operator", "GP"):
			frappe.get_doc(
				{
					"doctype": "Mobile Operator",
					"operator_name": "Grameenphone",
					"short_code": "GP",
					"default_commission_percent": 3,
				}
			).insert()

		doc = frappe.get_doc(
			{
				"doctype": "Mobile Recharge Entry",
				"naming_series": "MR-.YYYY.-",
				"date": "2026-06-07",
				"mobile_number": "01712345678",
				"operator": "GP",
				"amount": 1000,
				"commission_percent": 3,
			}
		)
		doc.validate()

		self.assertEqual(doc.commission_amount, 30)
