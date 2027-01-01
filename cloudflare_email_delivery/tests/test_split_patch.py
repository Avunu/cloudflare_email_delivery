# Copyright (c) 2026, Avunu LLC and contributors
# For license information, please see license.txt
"""The migration that split sending from receiving: a domain that sent via Cloudflare keeps
receiving through its webhook, and a domain that did not send is left alone."""

from typing import cast

import frappe
from frappe.modules.utils import sync_customizations
from frappe.tests import IntegrationTestCase
from frappe.utils.redis_wrapper import ClientCache

from cloudflare_email_delivery.patches import split_cloudflare_directions
from cloudflare_email_delivery.tests import fixtures


class TestSplitCloudflareDirections(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		fixtures.ensure_fixtures()
		cls.addClassCleanup(fixtures.remove_fixtures)

	def tearDown(self):
		frappe.db.rollback()
		super().tearDown()

	def test_a_domain_that_sent_via_cloudflare_keeps_receiving(self):
		frappe.db.set_value("Email Domain", fixtures.DOMAIN, "receive_via_cloudflare", 0)
		split_cloudflare_directions.execute()
		self.assertEqual(frappe.db.get_value("Email Domain", fixtures.DOMAIN, "receive_via_cloudflare"), 1)

	def test_a_site_from_before_the_split_gets_the_new_fields_first(self):
		frappe.delete_doc("Custom Field", "Email Domain-receive_via_cloudflare", force=True)
		frappe.db.sql_ddl("alter table `tabEmail Domain` drop column `receive_via_cloudflare`")
		cast(ClientCache, frappe.client_cache).delete_value("table_columns::tabEmail Domain")
		# The dropped column is committed at once, so a failing patch must not leave it missing.
		self.addCleanup(sync_customizations, app="cloudflare_email_delivery")

		split_cloudflare_directions.execute()

		self.assertTrue(frappe.db.exists("Custom Field", "Email Domain-receive_via_cloudflare"))
		self.assertEqual(frappe.db.get_value("Email Domain", fixtures.DOMAIN, "receive_via_cloudflare"), 1)

	def test_a_domain_that_did_not_send_is_left_alone(self):
		frappe.db.set_value("Email Domain", fixtures.DOMAIN, "send_via_cloudflare", 0)
		frappe.db.set_value("Email Domain", fixtures.DOMAIN, "receive_via_cloudflare", 0)
		split_cloudflare_directions.execute()
		self.assertEqual(frappe.db.get_value("Email Domain", fixtures.DOMAIN, "receive_via_cloudflare"), 0)

	def test_the_receiving_section_stops_depending_on_sending(self):
		name = "Email Domain-cf_receiving_section"
		self.assertTrue(frappe.db.exists("Custom Field", name))
		frappe.db.set_value("Custom Field", name, "depends_on", "eval:doc.send_via_cloudflare")
		split_cloudflare_directions.execute()
		self.assertFalse(frappe.db.get_value("Custom Field", name, "depends_on"))
