# Copyright (c) 2026, test and contributors
# For license information, please see license.txt

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import flt


class TestWalletTransaction(IntegrationTestCase):
	def test_cash_out_calculation(self):
		doc = frappe.get_doc(
			{
				"doctype": "Wallet Transaction",
				"naming_series": "WT-.YYYY.-",
				"date": "2026-06-07",
				"provider": "BK",
				"service_type": "Cash Out",
				"amount": 5000,
				"rate_percent": 1.85,
			}
		)
		doc.validate()

		self.assertEqual(flt(doc.profit), 92.5)
		self.assertEqual(flt(doc.customer_paid), 5092.5)

	def test_cash_in_calculation(self):
		doc = frappe.get_doc(
			{
				"doctype": "Wallet Transaction",
				"naming_series": "WT-.YYYY.-",
				"date": "2026-06-07",
				"provider": "BK",
				"service_type": "Cash In",
				"amount": 10000,
				"rate_percent": 0.4,
			}
		)
		doc.validate()

		self.assertEqual(flt(doc.profit), 40)
