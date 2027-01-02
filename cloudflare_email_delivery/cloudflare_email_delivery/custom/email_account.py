# Copyright (c) 2026, Avunu LLC and contributors
# For license information, please see license.txt

from typing import TYPE_CHECKING

import frappe
from frappe import _
from frappe.email.doctype.email_account.email_account import EmailAccount as BaseEmailAccount
from frappe.types import DF


class CloudflareEmailAccount(BaseEmailAccount):
	"""Registered with ``extend_doctype_class``: frappe stacks it on the stock (or
	another app's overriding) controller. Every method here except
	``there_must_be_only_one_default`` calls ``super()`` for a direction that does not use
	Cloudflare; that one replaces core's version for every account on the site (see its
	docstring)."""

	if TYPE_CHECKING:
		cf_receive_enabled: DF.Check
		cf_send_enabled: DF.Check

	def _cloudflare_directions(self) -> tuple[bool, bool]:
		"""``(sends, receives)``: whether the linked Email Domain sends and receives via Cloudflare."""
		if not self.domain:
			return False, False
		domain = frappe.db.get_value(
			"Email Domain", self.domain, ["send_via_cloudflare", "receive_via_cloudflare"], as_dict=True
		)
		return bool(domain and domain.send_via_cloudflare), bool(domain and domain.receive_via_cloudflare)

	# -- validation ------------------------------------------------------------

	def validate(self):
		"""A direction that goes through Cloudflare has no server: outbound goes to the Email
		Sending API, inbound arrives from the relay through its domain's webhook, which picks
		the account by recipient address. The server fields of those directions are blanked.
		Core checks a direction only while its Enable flag is set, so the flags are off for the
		Cloudflare directions while core validates; the other direction keeps its connection
		test and password rule."""
		sends, receives = self._cloudflare_directions()
		if not (sends or receives):
			super().validate()
			return
		self.cf_send_enabled = int(sends)
		self.cf_receive_enabled = int(receives)
		if receives:
			self.use_imap = 0
			self.use_starttls = 0
			self.email_server = None
		if sends:
			self.smtp_server = None
		if sends and receives:
			self.awaiting_password = 0
		enable_incoming, enable_outgoing = self.enable_incoming, self.enable_outgoing
		self.enable_incoming = int(enable_incoming and not receives)
		self.enable_outgoing = int(enable_outgoing and not sends)
		try:
			super().validate()
		finally:
			self.enable_incoming, self.enable_outgoing = enable_incoming, enable_outgoing

	# -- no SMTP -----------------------------------------------------------------

	def validate_smtp_conn(self):
		"""Skip SMTP validation when the domain sends via Cloudflare."""
		if self._cloudflare_directions()[0]:
			return
		return super().validate_smtp_conn()

	def get_smtp_server(self):
		"""No SMTPServer for a domain that sends via Cloudflare — the send hook posts to the API."""
		if self._cloudflare_directions()[0]:
			return None
		return super().get_smtp_server()

	def append_email_to_sent_folder(self, message):
		"""Nothing to append to when the domain receives via Cloudflare: there is no IMAP mailbox."""
		if self._cloudflare_directions()[1]:
			return
		return super().append_email_to_sent_folder(message)

	# -- no polling ---------------------------------------------------------------

	def get_inbound_mails(self):
		"""The scheduler's pull is a no-op when the domain receives via Cloudflare: the relay
		pushes to ``api.inbound``."""
		if self._cloudflare_directions()[1]:
			return []
		return super().get_inbound_mails()

	def get_incoming_server(self, in_receive=False, email_sync_rule="UNSEEN"):
		if self._cloudflare_directions()[1]:
			frappe.throw(
				_(
					"Email Account {0} receives mail from the Cloudflare email relay; there is no IMAP/POP server."
				).format(self.name)
			)
		return super().get_incoming_server(in_receive, email_sync_rule)

	def there_must_be_only_one_default(self):
		"""Un-default every other account with a direct database update.

		This replaces core's version on purpose, for every account on the site
		(Cloudflare or not), and does not call ``super()``. Core loads each sibling
		default account and saves it, which re-runs that sibling's validation: for
		an account that is not on a Cloudflare domain that means its SMTP/IMAP
		connection checks, so saving a new default fails whenever a sibling's mail
		server is unreachable. It also re-runs the sibling's permission checks and
		save hooks. Clearing the flag in the database avoids all of that."""
		for field in ("default_incoming", "default_outgoing"):
			if not self.get(field):
				continue
			frappe.db.set_value(
				"Email Account",
				{field: 1, "name": ["!=", self.name]},
				field,
				0,
			)


# Unpickling shim: Email Account documents cached in Redis before the switch to
# ``extend_doctype_class`` were pickled by reference to this module's ``EmailAccount``.
# Remove in a later release, once every site has cleared its cache.
EmailAccount = CloudflareEmailAccount
