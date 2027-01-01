<!-- Copyright (c) 2026, Avunu LLC and contributors
For license information, please see license.txt-->

<!-- frappe-nix:begin header -->

<div align="center">

<img src="cloudflare_email_delivery/public/images/cloudflare_email_delivery-logo.svg" width="80" alt="">

# Cloudflare Email Delivery

Send and receive Frappe email through Cloudflare, with no SMTP or IMAP server

[![CI](https://github.com/Avunu/cloudflare_email_delivery/actions/workflows/ci.yml/badge.svg?branch=version-16-hotfix)](https://github.com/Avunu/cloudflare_email_delivery/actions/workflows/ci.yml)
[![Latest release](https://img.shields.io/github/v/release/Avunu/cloudflare_email_delivery)](https://github.com/Avunu/cloudflare_email_delivery/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](license.txt)
[![Frappe v16](https://img.shields.io/badge/Frappe-v16-blue)](https://github.com/frappe/frappe/tree/version-16)
[![Documentation](https://img.shields.io/badge/docs-docs.avunu.net-blue)](https://docs.avunu.net/cloudflare-email-delivery/)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/webhook-dark.webp">
  <img src="docs/screenshots/webhook-light.webp" alt="An Email Account on a Cloudflare domain: its Incoming tab shows the Webhook URL, key and secret for the relay, and the Cloudflare Webhook buttons">
</picture>

</div>

<!-- frappe-nix:end header -->

## Overview

Running e-mail for a Frappe or ERPNext site usually means SMTP credentials, IMAP polling and a mail provider in between. This app replaces both for sites whose domains are on Cloudflare. Outgoing mail goes from Frappe's `override_email_send` hook to **Cloudflare Email Sending**, through the email relay or straight to the REST API. Incoming mail arrives from the [Cloudflare email relay](https://github.com/Avunu/cloudflare-email-relay), a Worker that pushes each message to the site over a signed HTTPS webhook, and is handed to Frappe's own `InboundMail`, the same path IMAP polling uses. _Append To_, auto-replies, attachments, notifications and reply threading behave as they do for a mailbox.

It is the Frappe adapter of Avunu's [Cloudflare Email suite](https://github.com/Avunu/cloudflare-email), beside the relay, the Odoo module [`mail_cloudflare`](https://github.com/Avunu/mail-addons/tree/18.0/mail_cloudflare) and the [WordPress plugin](https://github.com/Avunu/wordpress-cloudflare-email). The suite's documentation, at [docs.avunu.net/cloudflare-email/](https://docs.avunu.net/cloudflare-email/), covers deploying the relay and the inbound contract.

Full documentation: [docs.avunu.net/cloudflare-email-delivery/docs/](https://docs.avunu.net/cloudflare-email-delivery/docs/).

## Features

- **No SMTP to manage.** An Email Domain with **Send via Cloudflare** holds the email relay's address, or a Cloudflare account ID and API token, instead of SMTP settings, and saving it verifies the connection. Through the relay, the secret that signs incoming mail signs outgoing mail too, and the site holds no API token.
- **No IMAP polling.** The domain gets one **Webhook URL** and **Webhook Secret** when it is saved, for every address on it. The relay posts every message to the URL; the app checks the HMAC signature and the recipient domain, hands the message to the Email Account that owns the address, then creates the Communication (and the _Append To_ document) as Frappe does for a mailbox.
- **Threading that survives Cloudflare.** Cloudflare replaces the `Message-ID` of every message it sends. Frappe's own id is added to `References`, and inbound replies are matched on `References` as well as `In-Reply-To`, so a reply lands on the right document.
- Attachments, inline images (by `Content-ID`), `Reply-To` and the headers Cloudflare allows (`In-Reply-To`, `References`, `X-*`, `Precedence` and others) are sent.
- Rate limits and transient errors are retried briefly; an invalid token fails the rest of the batch at once; recipients Cloudflare bounces or suppresses up front fail the Email Queue entry with the reason.
- Copy and regenerate buttons for the webhook credentials on the Email Domain form. Only a System Manager can see or regenerate the secret.
- Mixed setups work: accounts on other domains keep using SMTP or Frappe Mail.
- The webhook processes mail as a disabled, least-privilege user, never as Administrator.

<!-- frappe-nix:begin compatibility -->

## Compatibility

| Frappe | Branch       |
| ------ | ------------ |
| v16    | `version-16` |

<!-- frappe-nix:end compatibility -->

<!-- frappe-nix:begin installation -->

## Installation

```bash
bench get-app https://github.com/Avunu/cloudflare_email_delivery --branch version-16
bench --site <site> install-app cloudflare_email_delivery
```

<!-- frappe-nix:end installation -->

Until the first release creates the `version-16` branch, install from `develop` instead: `bench get-app https://github.com/Avunu/cloudflare_email_delivery --branch develop`.

## Configuration

You need a Cloudflare account on the Workers Paid plan, with the domain onboarded for **Email Sending** and **Email Routing** enabled on its zone. To send without the relay you also need an API token with _Email Sending: Edit_, account-owned (_Manage account → Account API tokens_) or personal (_My Profile → API Tokens_). For incoming mail the site must be reachable over https with `host_name` set in its site config (the webhook URL is built from it), and the relay needs a tenant entry for the site.

1. On the **Email Domain**, tick **Send via Cloudflare** and fill in **Cloudflare Account ID** and **Cloudflare API Token**. Saving verifies the token.
2. On the **Email Account**, link the domain, set the address and tick **Enable Outgoing**. There is no password and no SMTP server to fill in.
3. To receive, tick **Enable Incoming** on the account, choose **Append To** and save. On the **Email Domain**, tick **Receive via Cloudflare** and save, then copy the **Webhook URL** and, as a System Manager, the **Webhook Secret** from the **Cloudflare Webhook** buttons into the relay's tenant entry, and route the addresses to the relay Worker in the zone's **Email Routing**. Mail goes to the account that owns the address, or to the domain's **Catch-all Account**.

Every setting is described in [docs/configuration.md](docs/configuration.md); the steps are in [docs/sending.md](docs/sending.md) and [docs/receiving.md](docs/receiving.md).

## How It Works

- `extend_doctype_class` stacks the app's controllers on **Email Domain** and **Email Account**; each one calls the stock controller for anything that is not on a Cloudflare domain. For each direction a domain takes through Cloudflare, the Email Domain skips Frappe's check: for sending it verifies the relay or the API token, and for receiving it generates the webhook key and secret once and builds the webhook URL. The Email Account clears the server fields of those directions, and on a domain that receives through Cloudflare its scheduler pull becomes a no-op.
- The `override_email_send` hook receives each recipient's copy of an Email Queue entry. For an account on a Cloudflare domain it posts the message to the relay or the Email Sending API; for any other account it sends through Frappe Mail or SMTP, as core would.
- `cloudflare_email_delivery.api.inbound` is the webhook: a guest, POST-only endpoint that verifies the relay's HMAC signature, checks the recipient domain, picks the Email Account by recipient address and passes the raw message to `InboundMail`, run as a disabled, least-privilege user. Each status code tells the relay whether to retry; [docs/webhook.md](docs/webhook.md) lists them.

The design is described in [docs/development/architecture.md](docs/development/architecture.md).

## Limitations

- Asynchronous bounces never reach Frappe: the `Return-Path` is Cloudflare's, and bounces go to its own `cf-bounce` subdomain. Only the recipients Cloudflare rejects at send time are reported.
- Reply matching after Cloudflare's `Message-ID` rewrite relies on the replying client carrying `References`, which every mainstream client does.
- Cloudflare's sending limits apply: 5 MiB per message, and at most 20 custom headers of 2 KB each and 16 KB in all. Headers outside Cloudflare's allow-list (`Disposition-Notification-To` and others) are dropped. Its 50-recipient limit does not come into play, because Frappe sends each recipient a copy of its own.
- Incoming messages are limited by the site's request size: `max_file_size` in the site config, 25 MiB when it is not set.
- Frappe calls only the first `override_email_send` hook of the installed apps, so another app installed earlier that registers it replaces this app's sending.

- Bcc recipients get their copy but are not listed anywhere in the delivered message, because Frappe sends each recipient a copy of its own.

More in [docs/troubleshooting.md](docs/troubleshooting.md).

<!-- frappe-nix:begin support -->

## Support

- Documentation: [docs.avunu.net/cloudflare-email-delivery/](https://docs.avunu.net/cloudflare-email-delivery/)
- Bug reports and questions: [GitHub issues](https://github.com/Avunu/cloudflare_email_delivery/issues)
- E-mail: <mail@avu.nu>

<!-- frappe-nix:end support -->

<!-- frappe-nix:begin development -->

## Development

```bash
nix develop        # or: direnv allow
prek install       # the git hooks CI runs
frappe-test        # the tests, the way CI runs them
```

The managed files, checks and release flow are described in the [app standards documentation](https://docs.avunu.net/frappe-nix/docs/app-standards/).

<!-- frappe-nix:end development -->

The tests, the mail guard, CI and releases are described in [docs/development/README.md](docs/development/README.md).

<!-- frappe-nix:begin license -->

## License

MIT, Copyright (c) 2026–present Avunu LLC → [license.txt](license.txt)

<!-- frappe-nix:end license -->

`cloudflare_email_delivery/cloudflare_api.py` derives from the AGPL-3.0 Odoo module of the same author and is relicensed here under MIT by its copyright holder, Avunu LLC.
