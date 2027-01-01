# Copyright (c) 2026, Avunu LLC and contributors
# For license information, please see license.txt
"""Email Domain: the Cloudflare account behind a domain, the webhook the Cloudflare email
relay delivers its mail to, and the ``override_email_send`` hook that routes an Email Queue
entry through Cloudflare Email Sending: by way of the relay, signed with the webhook's own
secret, or by calling the API with a token."""

import email
import email.policy
import secrets
from email.utils import parseaddr
from typing import TYPE_CHECKING, cast
from urllib.parse import urlsplit

import frappe
from frappe import _, safe_encode
from frappe.email.doctype.email_domain.email_domain import (
	EmailDomain as BaseEmailDomain,
)
from frappe.types import DF
from frappe.utils import get_url

from cloudflare_email_delivery import cloudflare_api
from cloudflare_email_delivery.cloudflare_api import (
	CloudflareEmailError,
	CloudflareSendingSession,
	RelaySendingSession,
)

# Hosts on which a plain-http site URL is accepted for the webhook URL: the local
# `wrangler dev` + bench loop has no TLS. Anything else must be https, because the
# URL carries the key and the body carries customer mail.
LOOPBACK_HOSTS = ("localhost", "127.0.0.1", "::1")
INBOUND_METHOD = "cloudflare_email_delivery.api.inbound"


def new_token() -> str:
	"""32 random bytes -> 43 URL-safe characters; the same shape the Odoo module uses."""
	return secrets.token_urlsafe(32)


class CloudflareEmailDomain(BaseEmailDomain):
	"""Registered with ``extend_doctype_class``. Sending and receiving are separate: a
	direction the domain does not take through Cloudflare runs core's check through ``super()``."""

	if TYPE_CHECKING:
		cf_account_id: DF.Data
		cf_api_token: DF.Password
		cf_catch_all_account: DF.Link | None
		cf_relay_url: DF.Data | None
		cf_webhook_key: DF.Data | None
		cf_webhook_secret: DF.Password | None
		cf_webhook_url: DF.Data | None
		receive_via_cloudflare: DF.Check
		send_via_cloudflare: DF.Check

	def validate(self):
		"""Core's connection checks (skipped for each direction that goes through Cloudflare,
		see below), then the
		webhook: one key, secret and URL per domain, whatever number of accounts receive on it."""
		self.set_relay_url()
		super().validate()
		if self.sends_via_relay():
			self.ensure_webhook_credentials()
		if not self.receive_via_cloudflare:
			# Keep the key and secret, so turning receiving back on does not orphan the relay.
			self.cf_webhook_url = None
			return
		self.ensure_webhook_credentials()
		self.validate_webhook_key_unique()
		self.validate_catch_all_account()
		self.set_webhook_url()

	def sends_via_relay(self) -> bool:
		"""Whether outgoing mail goes through the relay rather than straight to the API."""
		return bool(self.send_via_cloudflare and self.cf_relay_url)

	def set_relay_url(self):
		if not self.sends_via_relay():
			return
		try:
			self.cf_relay_url = cloudflare_api.check_relay_url(self.cf_relay_url)
		except CloudflareEmailError as error:
			frappe.throw(str(error), title=_("Relay Send URL"))

	def ensure_webhook_credentials(self):
		"""Generate the key and secret once. Never rotate here: the relay was deployed
		with these values."""
		if not self.cf_webhook_key:
			self.cf_webhook_key = new_token()
		if not self.get_password("cf_webhook_secret", raise_exception=False):
			# Encrypted into __Auth by _save_passwords() on save.
			self.cf_webhook_secret = new_token()

	def validate_webhook_key_unique(self):
		clash = frappe.db.exists(
			"Email Domain", {"cf_webhook_key": self.cf_webhook_key, "name": ("!=", self.name)}
		)
		if clash:
			frappe.throw(_("Webhook key already in use by Email Domain {0}").format(clash))

	def validate_catch_all_account(self):
		"""The account that takes mail for addresses no account owns must itself receive
		mail, and on this domain."""
		if not self.cf_catch_all_account:
			return
		account = frappe.db.get_value(
			"Email Account", self.cf_catch_all_account, ["domain", "enable_incoming"], as_dict=True
		)
		if not account or account.domain != self.name or not account.enable_incoming:
			frappe.throw(
				_(
					"Catch-all Account {0} must be an Email Account on this domain with Enable Incoming ticked."
				).format(self.cf_catch_all_account)
			)

	def get_webhook_url(self) -> str | None:
		if not self.cf_webhook_key:
			return None
		return f"{get_url().rstrip('/')}/api/method/{INBOUND_METHOD}?key={self.cf_webhook_key}"

	def set_webhook_url(self):
		self.cf_webhook_url = self.get_webhook_url()
		self.validate_webhook_url_scheme()

	def validate_webhook_url_scheme(self):
		parts = urlsplit(self.cf_webhook_url or "")
		if parts.scheme == "https" or (parts.scheme == "http" and parts.hostname in LOOPBACK_HOSTS):
			return
		if frappe.conf.developer_mode or frappe.in_test:
			return
		frappe.throw(
			_(
				"The webhook URL ({0}) must be https: set <code>host_name</code> in the site config to the site's public https address."
			).format(self.cf_webhook_url)
		)

	def validate_incoming_server_conn(self):
		"""No IMAP/POP server: inbound mail arrives from the Cloudflare email relay."""
		if not self.receive_via_cloudflare:
			return super().validate_incoming_server_conn()

	def validate_outgoing_server_conn(self):
		"""Verify the relay or the Cloudflare API token instead of attempting an SMTP connection."""
		if not self.send_via_cloudflare:
			return super().validate_outgoing_server_conn()
		if self.sends_via_relay():
			return self.validate_relay_conn()

		api_token = self.get_password("cf_api_token", raise_exception=False)
		if not self.cf_account_id or not api_token:
			frappe.throw(
				_("Cloudflare Account ID and API Token are required when Send via Cloudflare is enabled.")
			)
		try:
			cloudflare_api.verify_token(api_token, account_id=self.cf_account_id)
		except CloudflareEmailError as error:
			frappe.throw(
				_("Cloudflare API token validation failed: {0}").format(str(error)),
				title=_("Outgoing email account not correct"),
			)

	def validate_relay_conn(self):
		"""Ask the relay whether it knows this domain's secret. A domain that has no secret yet
		gets one on this save, which the relay cannot know: say so instead of refusing."""
		secret = self.get_password("cf_webhook_secret", raise_exception=False)
		if not secret:
			frappe.msgprint(
				_(
					"A webhook secret was generated. Give it to the relay as this tenant's secret, then save again to check the connection."
				),
				indicator="orange",
			)
			return
		try:
			cloudflare_api.verify_relay(self.cf_relay_url, secret)
		except CloudflareEmailError as error:
			frappe.throw(
				_("Email relay validation failed: {0}").format(str(error)),
				title=_("Outgoing email account not correct"),
			)


# Unpickling shim: Email Domain documents cached in Redis before the switch to
# ``extend_doctype_class`` were pickled by reference to this module's ``EmailDomain``.
# Remove in a later release, once every site has cleared its cache.
EmailDomain = CloudflareEmailDomain


def get_cloudflare_settings(email_account) -> dict | None:
	"""``{"relay_url", "secret"}`` when the account's domain sends through the relay,
	``{"account_id", "api_token"}`` when it calls the Cloudflare API itself, else
	``None``. Never raises for an account that simply is not ours."""
	if email_account is None or not email_account.domain:
		return None
	domain = cast(CloudflareEmailDomain, frappe.get_cached_doc("Email Domain", email_account.domain))
	if not domain.send_via_cloudflare:
		return None
	if domain.sends_via_relay():
		secret = domain.get_password("cf_webhook_secret", raise_exception=False)
		if not secret:
			frappe.throw(
				_("Email Domain {0} has no webhook secret to send with. Save it to generate one.").format(
					domain.name
				)
			)
		return {"relay_url": domain.cf_relay_url, "secret": secret}
	account_id = domain.cf_account_id
	api_token = domain.get_password("cf_api_token", raise_exception=False)
	if not account_id or not api_token:
		frappe.throw(
			_("Cloudflare Account ID and API Token must be configured on Email Domain {0}.").format(
				domain.name
			)
		)
	return {"account_id": account_id, "api_token": api_token}


def get_sending_session(settings: dict) -> CloudflareSendingSession:
	"""One session per relay URL or Cloudflare account per request/job, so a batch shares a
	connection pool and a fatal error (401/403) fails the rest of the batch fast."""
	sessions = frappe.local.flags.setdefault("cloudflare_sending_sessions", {})
	key = settings.get("relay_url") or settings["account_id"]
	session = sessions.get(key)
	if session is None:
		if settings.get("relay_url"):
			session = RelaySendingSession(settings["relay_url"], settings["secret"])
		else:
			session = CloudflareSendingSession(settings["account_id"], settings["api_token"])
		sessions[key] = session
	return session


def send_via_fallback(email_queue_doc, email_account, sender: str, recipient: str, message: bytes | str):
	"""What core would have done without the hook: Frappe Mail or SMTP."""
	if email_account.service == "Frappe Mail":
		email_account.get_frappe_mail_client().send_raw(
			sender=sender,
			recipients=recipient,
			message=message,
			is_newsletter=email_queue_doc.reference_doctype == "Newsletter",
		)
		return
	smtp_server = email_account.get_smtp_server()
	if smtp_server is None:
		frappe.throw(_("No SMTP server is configured for Email Account {0}.").format(email_account.name))
	smtp_server.session.sendmail(from_addr=sender, to_addrs=recipient, msg=safe_encode(message))


def send(email_queue_doc, sender: str, recipient: str, message: bytes | str):
	"""Frappe's ``override_email_send`` hook: one call per recipient of an Email Queue
	entry, with the complete RFC 5322 message core built for that recipient.

	Registered hooks receive every outgoing mail, so accounts that do not send
	via Cloudflare fall back to the transport core would have used.
	"""
	if frappe.in_test and not frappe.flags.testing_email:
		# Exactly what core does on its own path: nothing leaves a test run.
		frappe.flags.sent_mail = message
		return
	email_account = email_queue_doc.get_email_account(raise_error=True)
	settings = get_cloudflare_settings(email_account)
	if not settings:
		return send_via_fallback(email_queue_doc, email_account, sender, recipient, message)
	msg = email.message_from_bytes(safe_encode(message), policy=email.policy.default)
	# Frappe keeps the display name on the envelope recipient ("Bob <bob@example.com>");
	# the envelope wants the bare address, the header supplies the name.
	address = parseaddr(recipient)[1] or recipient
	send_id = cloudflare_api.make_send_id(email_queue_doc.name, recipient)
	get_sending_session(settings).send_message(msg, sender, [address], send_id=send_id)
