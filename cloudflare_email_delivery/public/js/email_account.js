// Copyright (c) 2026, Avunu LLC and contributors
// For license information, please see license.txt

// Core's "Pull Emails" button is meaningless on an Email Account whose domain receives via Cloudflare:
// the relay pushes mail to the domain's webhook (see email_domain.js), nothing polls.
//
// Type-checked with checkJs: `frm.doc` is the Email Account from types/doctypes.d.ts
// (frappe-types gen-registry), custom fields included.

/** @type {frappe.ui.form.FormEvents<"Email Account">} */
const email_account_events = {
	/** @param {frappe.ui.form.Form<"Email Account">} frm */
	refresh(frm) {
		if (frm.doc.cf_receive_enabled && frm.doc.enable_incoming && !frm.is_new()) {
			frm.remove_custom_button(__("Pull Emails"));
		}
	},
};

frappe.ui.form.on("Email Account", email_account_events);
