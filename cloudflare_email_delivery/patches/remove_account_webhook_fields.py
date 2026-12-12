# Copyright (c) 2026, Avunu LLC and contributors
# For license information, please see license.txt
"""The webhook key, secret and URL moved from Email Account to Email Domain: remove the
account-level custom fields and the secrets stored for them, and give each Cloudflare
domain its own credentials.

The accounts' values are not carried over. A relay tenant configured with an account's old
webhook URL keeps getting 401s until it is given the domain's URL and secret."""

import frappe

FIELDS = (
	"cf_receiving_section",
	"cf_webhook_url",
	"cf_webhook_key",
	"cf_column_break_wh",
	"cf_webhook_secret",
	"cf_webhook_help",
)


def execute():
	for name in frappe.get_all(
		"Custom Field", {"dt": "Email Account", "fieldname": ("in", FIELDS)}, pluck="name"
	):
		frappe.delete_doc("Custom Field", name, force=True, ignore_permissions=True)
	frappe.db.delete("__Auth", {"doctype": "Email Account", "fieldname": "cf_webhook_secret"})
	frappe.clear_cache(doctype="Email Account")

	# Saving a domain generates its key and secret and builds its URL. A site whose host_name
	# is not https yet fails that check; it must not stop the migration, so the domain is
	# left for its next save and the error is logged.
	for name in frappe.get_all(
		"Email Domain", {"send_via_cloudflare": 1, "cf_webhook_key": ("is", "not set")}, pluck="name"
	):
		try:
			frappe.get_doc("Email Domain", name).save(ignore_permissions=True)
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="Cloudflare Email Delivery: webhook credentials")
