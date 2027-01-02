// Copyright (c) 2026, Avunu LLC and contributors
// For license information, please see license.txt

// Webhook credentials on a Cloudflare Email Domain: copy the URL (anyone who can see the form),
// copy or regenerate the secret (System Manager). One URL and secret serve every address on the
// domain; the webhook picks the Email Account from the recipient. A domain that sends through the
// relay signs with the same secret, so it has the secret's buttons even when it does not receive.
//
// Type-checked with checkJs: `frm.doc` is the Email Domain from types/doctypes.d.ts
// (frappe-types gen-registry), custom fields included.

/** @type {frappe.ui.form.FormEvents<"Email Domain">} */
const email_domain_events = {
	/** @param {frappe.ui.form.Form<"Email Domain">} frm */
	refresh(frm) {
		const receives = Boolean(frm.doc.receive_via_cloudflare);
		const sends_via_relay = Boolean(frm.doc.send_via_cloudflare && frm.doc.cf_relay_url);
		if (frm.is_new() || !(receives || sends_via_relay)) {
			return;
		}
		const group = __("Cloudflare Webhook");
		if (receives) {
			frm.add_custom_button(
				__("Copy Webhook URL"),
				() => frappe.utils.copy_to_clipboard(frm.doc.cf_webhook_url ?? ""),
				group,
			);
		}
		if (!frappe.user.has_role("System Manager")) {
			return;
		}
		frm.add_custom_button(
			__("Copy Webhook Secret"),
			() =>
				frappe
					.call({
						method: "cloudflare_email_delivery.api.get_webhook_secret",
						args: { email_domain: frm.doc.name },
					})
					.then((/** @type {import("frappe-types").FrappeResponse<string>} */ r) =>
						frappe.utils.copy_to_clipboard(r.message ?? ""),
					),
			group,
		);
		frm.add_custom_button(
			__("Regenerate Webhook Secret"),
			() =>
				frappe.confirm(
					__(
						"Requests signed with the current secret will be rejected until the relay's tenant secret is updated. Continue?",
					),
					() =>
						frappe
							.call({
								method: "cloudflare_email_delivery.api.regenerate_webhook_secret",
								args: { email_domain: frm.doc.name },
							})
							.then(() => frm.reload_doc()),
				),
			group,
		);
	},
};

frappe.ui.form.on("Email Domain", email_domain_events);
