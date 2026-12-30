---
title: Configuration
description: Every setting Cloudflare Email Delivery reads, the site config keys it depends on, who may do what, and everything the app adds to a site.
nav_title: Configuration
order: 2
updated: 2026-12-30
---

The app has no settings page of its own. It is configured on two documents you already use, Email Domain and Email Account, plus a few keys of the site config. This page lists them, then lists everything the app adds to your site.

## Email Domain

The **Cloudflare Email Sending** section and, below it, the **Cloudflare Email Receiving** section sit at the end of the Email Domain form. Sending and receiving are separate: a domain can send through Cloudflare and receive over IMAP, receive from the relay and send over SMTP, or do both.

| Field                      | What it does                                                                                                                                                                                                                | Default                                           |
| -------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------- |
| **Send via Cloudflare**    | Sends the mail of every Email Account on this domain through the Cloudflare Email Sending API. Saving the domain then checks the token instead of connecting to the outgoing SMTP server.                                   | Unticked                                          |
| **Cloudflare Account ID**  | The ID of the Cloudflare account that owns the domain's Email Sending. Required when **Send via Cloudflare** is ticked.                                                                                                     | Empty                                             |
| **Cloudflare API Token**   | An account-owned or personal API token with the _Email Sending: Edit_ permission, stored encrypted. Required when **Send via Cloudflare** is ticked.                                                                        | Empty                                             |
| **Receive via Cloudflare** | Takes the mail the Cloudflare email relay posts to the **Webhook URL**, for the Email Accounts on this domain. Saving the domain then does not connect to an incoming IMAP or POP server.                                   | Unticked                                          |
| **Webhook URL**            | Where the relay posts this domain's mail: `https://<HOST_NAME>/api/method/cloudflare_email_delivery.api.inbound?key=<WEBHOOK_KEY>`. Read-only. Rebuilt on every save, and shown while **Receive via Cloudflare** is ticked. | Built on save                                     |
| **Webhook Key**            | The random part of the URL that identifies the domain. Read-only, and never changed once set.                                                                                                                               | 43 random characters, generated on the first save |
| **Webhook Secret**         | The secret the relay signs every delivery with, stored encrypted. Read-only; change it with **Regenerate Webhook Secret**.                                                                                                  | 43 random characters, generated on the first save |
| **Catch-all Account**      | The Email Account that takes mail for addresses on this domain that no account owns. It must be on this domain, with **Enable Incoming** ticked. Without one, such mail is refused.                                         | Empty                                             |

While **Send via Cloudflare** is ticked, the domain's outgoing fields are hidden: **Outgoing Server**, **Use TLS**, **Port**, **Use SSL** and the certificate check for outgoing mail. While **Receive via Cloudflare** is ticked, its incoming fields are hidden: **Incoming Server**, **Use IMAP**, **Use SSL**, **Use STARTTLS**, the incoming **Port**, the certificate check and the sent-folder options. **Attachment Limit (MB)** stays visible, because it limits the attachments of mail received through Cloudflare too.

Saving an Email Domain also re-saves every Email Account linked to it; that is Frappe's behaviour. Unticking **Receive via Cloudflare** hides the **Webhook URL** but keeps the key and secret, so ticking it again does not change what the relay holds.

## Email Account

An Email Account sends through Cloudflare when its **Domain** is an Email Domain with **Send via Cloudflare** ticked, and receives through Cloudflare when that domain has **Receive via Cloudflare** ticked. You do not tick anything on the account for that: saving it sets the hidden **Cloudflare Sending** and **Cloudflare Receiving** checks from the domain.

For each direction that goes through Cloudflare, saving clears that direction's server fields (**Incoming Server**, **Use IMAP** and **Use STARTTLS** for receiving; **Outgoing Server** for sending) and skips Frappe's connection test for it. The other direction keeps Frappe's checks. **Awaiting password** is cleared only when both directions go through Cloudflare. An account that receives through Cloudflare never polls a mailbox. It has no webhook of its own: with **Enable Incoming** ticked, it receives the mail the domain's webhook routes to its **Email Address**.

The standard Email Account fields keep their meaning and stay visible on a Cloudflare account, including **Enable Outgoing** and **Enable Incoming**: **Append To**, **Attachment Limit (MB)**, **Create Contacts from Incoming Emails**, **Enable Automatic Linking in Documents**, **Notify if unreplied**, **Enable Auto Reply**, **Default Incoming** and **Default Outgoing**. The **Pull Emails** button is removed from an account that receives through Cloudflare, because the relay pushes mail and there is nothing to pull.

## Site config

| Key              | What it does                                                                                                                                                                                                                                      |
| ---------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `host_name`      | The site's public address, with its scheme: `https://erp.example.com`. The **Webhook URL** is built from it through Frappe's `get_url`, which falls back to the request's host when it is not set. A value without a scheme is read as `http://`. |
| `developer_mode` | When set, the **Webhook URL** may be plain `http`. Otherwise it must be `https`, except on `localhost`, `127.0.0.1` and `::1`.                                                                                                                    |
| `max_file_size`  | Frappe's limit, in bytes, on the size of any request other than a file upload, 25 MiB when not set. A message larger than that is refused by Frappe before the app sees it. The app adds its own limit of 26 MiB.                                 |

## Roles and permissions

| Who                                              | What they can do                                                                                                                                                       |
| ------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Anyone who can open the Email Domain             | Sees the **Webhook URL** and **Webhook Key**, and uses **Copy Webhook URL**.                                                                                           |
| A System Manager with write access to the domain | Also sees **Copy Webhook Secret** and **Regenerate Webhook Secret**. The server checks both the role and the write permission.                                         |
| The relay (a guest request)                      | Posts mail to the webhook. It is let in by the signature, not by a login, and the message is then processed as the relay user.                                         |
| `cloudflare-email-relay@relay.example`           | The disabled user the webhook processes mail as. Its only role, **Cloudflare Email Relay**, has no desk access and may read and write only the Communications it owns. |

## What the app adds to your site

This is the complete list, so you can see what installing or migrating changes.

### Custom fields

| Document      | Field (fieldname, type)                                                                                                                | Notes                                                      |
| ------------- | -------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------- |
| Email Domain  | **Cloudflare Email Sending** (`cloudflare_email_section`, Section Break)                                                               | After **Sent Folder Name**                                 |
| Email Domain  | **Send via Cloudflare** (`send_via_cloudflare`, Check)                                                                                 |                                                            |
| Email Domain  | **Cloudflare Account ID** (`cf_account_id`, Data)                                                                                      | Shown and required when **Send via Cloudflare** is ticked  |
| Email Domain  | **Cloudflare API Token** (`cf_api_token`, Password)                                                                                    | Shown and required when **Send via Cloudflare** is ticked  |
| Email Domain  | **Cloudflare Email Receiving** (`cf_receiving_section`, Section Break)                                                                 | Always shown                                               |
| Email Domain  | **Receive via Cloudflare** (`receive_via_cloudflare`, Check)                                                                           | First in **Cloudflare Email Receiving**                    |
| Email Domain  | **Webhook URL** (`cf_webhook_url`, Data), **Webhook Key** (`cf_webhook_key`, Data), **Webhook Secret** (`cf_webhook_secret`, Password) | Read-only, shown when **Receive via Cloudflare** is ticked |
| Email Domain  | **Catch-all Account** (`cf_catch_all_account`, Link to Email Account)                                                                  | Shown when **Receive via Cloudflare** is ticked            |
| Email Domain  | An HTML field (`cf_webhook_help`) that summarises the webhook's headers and answers                                                    | Shown when **Receive via Cloudflare** is ticked            |
| Email Account | **Cloudflare Sending** (`cf_send_enabled`, Check)                                                                                      | Hidden, read-only, after **Domain**                        |
| Email Account | **Cloudflare Receiving** (`cf_receive_enabled`, Check)                                                                                 | Hidden, read-only, after **Cloudflare Sending**            |
| Communication | **Relay Id** (`cf_relay_id`, Data)                                                                                                     | Hidden, read-only, after `uid`                             |

### Property settings

| Document      | Change                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| ------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Email Domain  | **Incoming Server** is required only when **Receive via Cloudflare** is unticked, and **Outgoing Server** only when **Send via Cloudflare** is unticked. The fields of each direction are hidden while that direction is ticked, as the Email Domain section above lists.                                                                                                                                                                                                                                                                                                                                                                                                              |
| Email Account | While **Cloudflare Receiving** is set, **Incoming Server**, **Use IMAP**, incoming **Use SSL**, **Use STARTTLS**, **Validate SSL Certificate**, the incoming **Port**, **IMAP Folder**, **Email Sync Option** and **Initial Sync Count** are hidden. While **Cloudflare Sending** is set, **Outgoing Server**, the outgoing **Port**, **Use TLS**, outgoing **Use SSL** and **Disable SMTP server authentication** are hidden. **Password**, **Awaiting password** and **Use ASCII encoding for password** are hidden when every direction the account has enabled goes through Cloudflare, so an account that does not receive through Cloudflare keeps the password for its mailbox. |

### Behaviour of standard doctypes

| Where                      | Change                                                                                                                                                                                                                                                                                                                                                                                              |
| -------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Email Domain               | Extended with `extend_doctype_class`. A domain with **Send via Cloudflare** checks its API token on save instead of connecting to the outgoing SMTP server. A domain with **Receive via Cloudflare** skips the incoming IMAP or POP check, generates and keeps its webhook key and secret, and builds its **Webhook URL**. Each direction that does not go through Cloudflare runs Frappe's checks. |
| Email Domain               | `doctype_js` adds the **Cloudflare Webhook** button group (**Copy Webhook URL**, **Copy Webhook Secret**, **Regenerate Webhook Secret**) on a saved domain with **Receive via Cloudflare** ticked.                                                                                                                                                                                                  |
| Email Account              | Extended with `extend_doctype_class`. An account clears the server fields of each direction its domain takes through Cloudflare, never connects to a server for that direction, and returns nothing when the scheduler pulls mail for a domain that receives through Cloudflare. Any other direction runs Frappe's code.                                                                            |
| Email Account              | For every account on the site, Cloudflare or not: when you save an account as **Default Incoming** or **Default Outgoing**, the flag is cleared on the other accounts directly in the database. Frappe would load and save each of them, which re-runs their connection checks and fails when one of their mail servers is unreachable.                                                             |
| Email Account              | `doctype_js` removes **Pull Emails** on a saved incoming account whose domain receives through Cloudflare.                                                                                                                                                                                                                                                                                          |
| Email Queue                | The `override_email_send` hook sends every outgoing message. For an account whose domain sends through Cloudflare it calls the Cloudflare API; for any other account it sends through Frappe Mail or SMTP, as Frappe would.                                                                                                                                                                         |
| Role, User, Custom DocPerm | The relay role, user and permission rule described in [Install and upgrade](install.md#what-installing-sets-up), created on install and reset on every migrate.                                                                                                                                                                                                                                     |

### Endpoints

| Method                                                    | Who can call it                                     | What it does                                                     |
| --------------------------------------------------------- | --------------------------------------------------- | ---------------------------------------------------------------- |
| `cloudflare_email_delivery.api.inbound`                   | Anyone (POST only); the signature is the credential | The webhook. See [The webhook contract](webhook.md).             |
| `cloudflare_email_delivery.api.get_webhook_secret`        | A System Manager with write access to the domain    | Returns the domain's webhook secret, for **Copy Webhook Secret** |
| `cloudflare_email_delivery.api.regenerate_webhook_secret` | A System Manager with write access to the domain    | Replaces the webhook secret and keeps the key and URL            |

The app adds no doctypes and no scheduled jobs.
