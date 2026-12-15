from frappe.modules.utils import sync_customizations


def execute() -> None:
	sync_customizations(app="cloudflare_email_delivery")
