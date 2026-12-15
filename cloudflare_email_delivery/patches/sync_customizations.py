# Copyright (c) 2026, Avunu LLC and contributors
# For license information, please see license.txt

from frappe.modules.utils import sync_customizations


def execute() -> None:
	sync_customizations(app="cloudflare_email_delivery")
