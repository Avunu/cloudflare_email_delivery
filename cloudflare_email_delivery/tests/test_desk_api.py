# Copyright (c) 2026, Avunu LLC and contributors
# For license information, please see license.txt
"""The Email Domain form's webhook helpers: System Manager only, and regenerating the
secret keeps the key (and so the webhook URL)."""

from typing import cast

import frappe
from frappe.tests import IntegrationTestCase

from cloudflare_email_delivery import api
from cloudflare_email_delivery.cloudflare_email_delivery.custom.email_domain import CloudflareEmailDomain
from cloudflare_email_delivery.tests import fixtures
from cloudflare_email_delivery.tests.fixtures import DOMAIN

SMTP_DOMAIN = "smtp-test.example"
OTHER_DOMAIN = "cf-desk-other.example"
RESTRICTED_USER = "cf-desk-restricted@example.com"


def get_domain(name: str = DOMAIN) -> CloudflareEmailDomain:
	return cast(CloudflareEmailDomain, frappe.get_doc("Email Domain", name))


def make_plain_domain(name: str) -> None:
	"""An Email Domain that does not send via Cloudflare (rolled back with the test)."""
	frappe.get_doc(
		{
			"doctype": "Email Domain",
			"domain_name": name,
			"email_server": "localhost",
			"smtp_server": "localhost",
		}
	).insert(ignore_permissions=True)


class TestDeskApi(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		fixtures.ensure_fixtures()
		cls.addClassCleanup(fixtures.remove_fixtures)

	def setUp(self):
		super().setUp()
		frappe.set_user("Administrator")
		self.addCleanup(frappe.set_user, "Administrator")

	def tearDown(self):
		frappe.db.rollback()
		super().tearDown()

	def test_get_webhook_secret(self):
		domain = get_domain()
		self.assertEqual(api.get_webhook_secret(DOMAIN), domain.get_password("cf_webhook_secret"))

	def test_only_a_system_manager(self):
		frappe.set_user("Guest")
		with self.assertRaises(frappe.PermissionError):
			api.get_webhook_secret(DOMAIN)
		with self.assertRaises(frappe.PermissionError):
			api.regenerate_webhook_secret(DOMAIN)

	def test_a_system_manager_needs_write_on_the_domain(self):
		"""Past the System Manager gate, the domain's own write permission still applies:
		a User Permission that limits this user to another domain denies this one."""
		make_plain_domain(OTHER_DOMAIN)
		user = frappe.get_doc(
			{
				"doctype": "User",
				"email": RESTRICTED_USER,
				"first_name": "CF Desk",
				"send_welcome_email": 0,
				"roles": [{"role": "System Manager"}],
			}
		).insert(ignore_permissions=True)
		frappe.get_doc(
			{
				"doctype": "User Permission",
				"user": user.name,
				"allow": "Email Domain",
				"for_value": OTHER_DOMAIN,
			}
		).insert(ignore_permissions=True)
		frappe.set_user(str(user.name))
		with self.assertRaises(frappe.PermissionError):
			api.get_webhook_secret(DOMAIN)
		with self.assertRaises(frappe.PermissionError):
			api.regenerate_webhook_secret(DOMAIN)

	def test_regenerate_webhook_secret(self):
		before = get_domain()
		old_secret = before.get_password("cf_webhook_secret")
		frappe.clear_messages()
		api.regenerate_webhook_secret(DOMAIN)
		after = get_domain()
		new_secret = after.get_password("cf_webhook_secret")
		self.assertNotEqual(new_secret, old_secret)
		self.assertEqual(len(new_secret), 43)
		self.assertEqual(after.cf_webhook_key, before.cf_webhook_key)
		self.assertEqual(after.cf_webhook_url, before.cf_webhook_url)
		self.assertEqual(after.cf_webhook_secret, "*" * len(new_secret))
		self.assertEqual(api.get_webhook_secret(DOMAIN), new_secret)
		self.assertTrue(frappe.message_log)

	def test_regenerate_for_a_domain_that_only_sends_through_the_relay(self):
		frappe.db.set_value("Email Domain", DOMAIN, {"receive_via_cloudflare": 0, "cf_relay_url": ""})
		with self.assertRaises(frappe.ValidationError):
			api.regenerate_webhook_secret(DOMAIN)
		frappe.db.set_value("Email Domain", DOMAIN, "cf_relay_url", "https://relay.example.com/send/acme")
		old_secret = api.get_webhook_secret(DOMAIN)
		api.regenerate_webhook_secret(DOMAIN)
		self.assertNotEqual(api.get_webhook_secret(DOMAIN), old_secret)

	def test_regenerate_refuses_a_domain_that_is_not_ours(self):
		make_plain_domain(SMTP_DOMAIN)
		with self.assertRaises(frappe.ValidationError):
			api.regenerate_webhook_secret(SMTP_DOMAIN)
