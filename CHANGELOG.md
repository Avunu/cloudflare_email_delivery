# Changelog

## [16.4.0](https://github.com/Avunu/cloudflare_email_delivery/compare/v16.3.0...v16.4.0) (2027-01-01)


### Features

* send through the email relay with the webhook secret ([#157](https://github.com/Avunu/cloudflare_email_delivery/issues/157)) ([a2f24c8](https://github.com/Avunu/cloudflare_email_delivery/commit/a2f24c87557f66ce6d5b6992d2d0c7b6c8b3f55c))
* send through the email relay with the webhook secret ([#162](https://github.com/Avunu/cloudflare_email_delivery/issues/162)) ([a2f24c8](https://github.com/Avunu/cloudflare_email_delivery/commit/a2f24c87557f66ce6d5b6992d2d0c7b6c8b3f55c))


### Bug Fixes

* **patches:** sync the new fields before splitting the directions ([#160](https://github.com/Avunu/cloudflare_email_delivery/issues/160)) ([7c2b4b0](https://github.com/Avunu/cloudflare_email_delivery/commit/7c2b4b0815d438607886d06c0dd099b36d3ba73f))
* **patches:** sync the new fields before splitting the directions ([#161](https://github.com/Avunu/cloudflare_email_delivery/issues/161)) ([7c2b4b0](https://github.com/Avunu/cloudflare_email_delivery/commit/7c2b4b0815d438607886d06c0dd099b36d3ba73f))

## [16.3.0](https://github.com/Avunu/cloudflare_email_delivery/compare/v16.2.3...v16.3.0) (2026-12-31)


### Features

* split Cloudflare sending and receiving on Email Domain ([#150](https://github.com/Avunu/cloudflare_email_delivery/issues/150)) ([368ad02](https://github.com/Avunu/cloudflare_email_delivery/commit/368ad02cd86e1b27beb97e01ab43837f344a9bd4))
* split Cloudflare sending and receiving on Email Domain ([#151](https://github.com/Avunu/cloudflare_email_delivery/issues/151)) ([368ad02](https://github.com/Avunu/cloudflare_email_delivery/commit/368ad02cd86e1b27beb97e01ab43837f344a9bd4))


### Bug Fixes

* **deps:** bump Avunu/site-docs/.github/workflows/check-docs.yml ([5ea4284](https://github.com/Avunu/cloudflare_email_delivery/commit/5ea4284467d17cb2f91e29e01897d5ea5869f086))
* **deps:** bump Avunu/site-docs/.github/workflows/check-docs.yml from 0.4.2 to 0.8.0 in the actions group ([#155](https://github.com/Avunu/cloudflare_email_delivery/issues/155)) ([5ea4284](https://github.com/Avunu/cloudflare_email_delivery/commit/5ea4284467d17cb2f91e29e01897d5ea5869f086))

## [16.2.3](https://github.com/Avunu/cloudflare_email_delivery/compare/v16.2.2...v16.2.3) (2026-12-30)


### Bug Fixes

* **deps:** bump https://github.com/agritheory/test_utils ([1109dff](https://github.com/Avunu/cloudflare_email_delivery/commit/1109dff7fec177104eff1b8c94b268e70f2530ae))
* **deps:** bump https://github.com/agritheory/test_utils from v1.31.1 to 1.31.2 in the test-utils group ([#138](https://github.com/Avunu/cloudflare_email_delivery/issues/138)) ([1109dff](https://github.com/Avunu/cloudflare_email_delivery/commit/1109dff7fec177104eff1b8c94b268e70f2530ae))

## [16.2.2](https://github.com/Avunu/cloudflare_email_delivery/compare/v16.2.1...v16.2.2) (2026-12-26)


### Bug Fixes

* move new relay users off the reserved .invalid domain ([#132](https://github.com/Avunu/cloudflare_email_delivery/issues/132)) ([b380c22](https://github.com/Avunu/cloudflare_email_delivery/commit/b380c22bf376af2b2a7cb2bf3262b0925972debd))

## [16.2.1](https://github.com/Avunu/cloudflare_email_delivery/compare/v16.2.0...v16.2.1) (2026-12-15)


### Bug Fixes

* **patches:** sync the custom fields before remove_account_webhook_fields ([#118](https://github.com/Avunu/cloudflare_email_delivery/issues/118)) ([c662c6a](https://github.com/Avunu/cloudflare_email_delivery/commit/c662c6a0035e0adfb2f4d8b197412bfa6a2c5911))

## [16.2.0](https://github.com/Avunu/cloudflare_email_delivery/compare/v16.1.0...v16.2.0) (2026-12-11)


### Features

* **inbound:** move the relay webhook from Email Account to Email Domain ([#111](https://github.com/Avunu/cloudflare_email_delivery/issues/111)) ([6f655ba](https://github.com/Avunu/cloudflare_email_delivery/commit/6f655ba83d82c63a38577c25408e3dee9aa87c7c))

## [16.1.0](https://github.com/Avunu/cloudflare_email_delivery/compare/v16.0.0...v16.1.0) (2026-11-20)


### Features

* show the app's logo in the About dialog, on frappe-nix 2.4.0 ([#73](https://github.com/Avunu/cloudflare_email_delivery/issues/73)) ([7dac98a](https://github.com/Avunu/cloudflare_email_delivery/commit/7dac98aaaf9dec651c8d2f21b43d5a9a42ce802e))


### Bug Fixes

* **email-domain:** accept account-owned API tokens in the token check ([#71](https://github.com/Avunu/cloudflare_email_delivery/issues/71)) ([ecbccb1](https://github.com/Avunu/cloudflare_email_delivery/commit/ecbccb13fc3306e88efab13acd136aad0e74c7de))

## [16.0.0](https://github.com/Avunu/cloudflare_email_delivery/compare/v0.1.0...v16.0.0) (2026-10-30)


### Features

* conditionally decode message prior to sending ([ce59c71](https://github.com/Avunu/cloudflare_email_delivery/commit/ce59c71909edc66db9f4212f86b1a9557bd33fc3))
* hide the ougoing email settings when sending via cloudflare ([5674734](https://github.com/Avunu/cloudflare_email_delivery/commit/5674734cf86e34f78c7babb86a5a3ccbd99bc7d3))
* override password requirement on email accounts ([aa922a9](https://github.com/Avunu/cloudflare_email_delivery/commit/aa922a95685795af9aab8e6ded9be23f98a7fdaf))
* receive mail from the Cloudflare email relay, and fix the send path ([c280c48](https://github.com/Avunu/cloudflare_email_delivery/commit/c280c48e2702de803e555aaa8b8b4872f94fcd93))


### Bug Fixes

* **api:** process relayed mail as a least-privilege user ([#14](https://github.com/Avunu/cloudflare_email_delivery/issues/14)) ([1017509](https://github.com/Avunu/cloudflare_email_delivery/commit/1017509aa8f00e1ba7d1a55ecf8b447814b44aa2))
* don't require auth for associated email accounts ([c0eb5c9](https://github.com/Avunu/cloudflare_email_delivery/commit/c0eb5c96c5ffce927a078ca6ed40f3a756511942))
* don't require imap settings on cloudflare domains ([3231752](https://github.com/Avunu/cloudflare_email_delivery/commit/3231752583cb76d2d4dfe76813cadc8f6dd3c907))
* **email-account:** list the webhook answers the endpoint really gives ([#26](https://github.com/Avunu/cloudflare_email_delivery/issues/26)) ([68ac65d](https://github.com/Avunu/cloudflare_email_delivery/commit/68ac65d9eda0349a9c4d00ae587a0e908843f305))
* isolate email account from sender on account detection ([a44bae9](https://github.com/Avunu/cloudflare_email_delivery/commit/a44bae948e9b5d6f9972ce628d79da33b36301a3))


### Continuous Integration

* adopt the shared CI gates ([a40220f](https://github.com/Avunu/cloudflare_email_delivery/commit/a40220f4d4c15cdb14b3d0181703c4e355996d23))
