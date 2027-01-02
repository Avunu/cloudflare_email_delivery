# Copyright (c) 2026, Avunu LLC and contributors
# For license information, please see license.txt
"""Sending and receiving through Cloudflare are separate settings now.

A domain that sent via Cloudflare also received through its webhook, so every such domain
gets ``receive_via_cloudflare`` and keeps receiving. The Email Account's single hidden
``cf_enabled`` check is replaced by one check per direction, and the two section-level rules
that hid the account's incoming and outgoing sections (which also hid the Enable checkboxes)
are replaced by field-level rules, which the sync writes.
"""

import frappe
from frappe.modules.utils import sync_customizations


def execute() -> None:
	# A migration syncs the custom fields after all patches, and patches.sync_customizations
	# has already run on a site that had an earlier release, so it does not run again there:
	# without this, the column does not exist yet and the migration fails.
	if not frappe.db.has_column("Email Domain", "receive_via_cloudflare"):
		sync_customizations(app="cloudflare_email_delivery")

	frappe.db.set_value(
		"Email Domain", {"send_via_cloudflare": 1}, "receive_via_cloudflare", 1, update_modified=False
	)

	for name in frappe.get_all(
		"Custom Field", {"dt": "Email Account", "fieldname": "cf_enabled"}, pluck="name"
	):
		frappe.delete_doc("Custom Field", name, force=True, ignore_permissions=True)

	# The receiving section used to hang off the sending checkbox. sync_customizations leaves a
	# key that the JSON no longer has alone, so the old condition is cleared here.
	for name in frappe.get_all(
		"Custom Field", {"dt": "Email Domain", "fieldname": "cf_receiving_section"}, pluck="name"
	):
		frappe.db.set_value("Custom Field", name, "depends_on", "", update_modified=False)

	for name in frappe.get_all(
		"Property Setter",
		{
			"doc_type": "Email Account",
			"field_name": ("in", ("mailbox_settings", "outgoing_mail_settings")),
			"property": "depends_on",
			"module": "Cloudflare Email Delivery",
		},
		pluck="name",
	):
		frappe.delete_doc("Property Setter", name, force=True, ignore_permissions=True)

	frappe.clear_cache(doctype="Email Account")
	frappe.clear_cache(doctype="Email Domain")
