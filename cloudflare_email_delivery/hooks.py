# Copyright (c) 2026, Avunu LLC and contributors
# For license information, please see license.txt

from . import __version__

app_description = "Send and receive Frappe email through Cloudflare, with no SMTP or IMAP server"
app_email = "mail@avunu.net"
app_license = "MIT"
app_name = "cloudflare_email_delivery"
app_publisher = "Avunu LLC"
app_title = "Cloudflare Email Delivery"

# Frappe's About dialog takes the logo from here. not_listed keeps the app off the apps screen.
# app_logo_url would change the site's own logo.
add_to_apps_screen = [
	{
		"name": "cloudflare_email_delivery",
		"logo": "/assets/cloudflare_email_delivery/images/cloudflare_email_delivery-logo.svg",
		"title": "Cloudflare Email Delivery",
		"route": "/desk",
		"has_permission": "cloudflare_email_delivery.apps_screen.not_listed",
	}
]
app_version = __version__
# Extensions, not overrides: each class subclasses the stock controller and calls super(),
# so it stacks with any other app that extends or overrides the same DocType.
extend_doctype_class = {
	"Email Domain": [
		"cloudflare_email_delivery.cloudflare_email_delivery.custom.email_domain.CloudflareEmailDomain"
	],
	"Email Account": [
		"cloudflare_email_delivery.cloudflare_email_delivery.custom.email_account.CloudflareEmailAccount"
	],
}
override_email_send = ["cloudflare_email_delivery.cloudflare_email_delivery.custom.email_domain.send"]
doctype_js = {
	"Email Account": "public/js/email_account.js",
	"Email Domain": "public/js/email_domain.js",
}
# The least-privilege user the relay webhook processes mail as (relay_user.py).
after_install = "cloudflare_email_delivery.relay_user.ensure_relay_user"
after_migrate = "cloudflare_email_delivery.relay_user.ensure_relay_user"
before_uninstall = "cloudflare_email_delivery.relay_user.remove_relay_user"
