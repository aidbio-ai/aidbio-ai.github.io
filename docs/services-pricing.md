# Services & Pricing catalogue

Implemented and reviewed locally on 23 November 2026. The owner approved the final layout and requested commit, push and live deployment verification. Prices and package scopes follow the supplied catalogue.

## Content and generation

`assets/data/services.json` is the canonical source for 33 records, independent BRL/USD prices, EN/PT copy, capability mappings and references for both service areas. Thirteen records are shared; they are rendered in both tables. There are 21 field rows and 25 laboratory rows. Hourly entries form a labeled final block in each table.

Run `python3 scripts/build-services.py` to regenerate `services.html` and `assets/i18n/services.js`. The generator uses the existing shared chrome renderer. Edit navigation in `assets/partials/`, run `python3 scripts/build-chrome.py`, then regenerate the catalogue if needed. Do not edit generated catalogue HTML or its generated dictionary directly.

The page loads the shared/home dictionary followed by its generated catalogue dictionary, then the existing localization controller. Only the homepage and catalogue expose language controls. Other pages retain English copy. The canonical records contain complete translated descriptions, not only translated service names. Currency amounts are independent lists with language-specific grouping, never exchange-rate conversions.

## Navigation and inquiries

The homepage retains the four detailed capability cards, followed by one Explore services and pricing button linking to `services.html`, plus the later pricing invitation. There are no price amounts or per-card catalogue links on the homepage. The compact duplicate service strip is removed. Shared navigation links to `services.html`. The catalogue proceeds directly to one table per service area; there is no capability grouping.

Package quote actions select a service and area, navigate to the catalogue contact section and focus the email action. Language changes preserve and translate that selection. An area quote action clears any previous package selection. The email remains an editable draft in the visitor's mail application; the website does not send, store or upload inquiries. Plain guidance and the contact address are visible for visitors without a mail application. Without JavaScript, each package link contains an English prefilled email including its name and the relevant scoping prompts. The original homepage Discuss a project flow remains available.

## Local review

Serve with `python3 -m http.server 8000` and visit `/services.html` or `/index.html#pricing`.

Checks:

```bash
python3 scripts/build-services.py --check
python3 scripts/check-services.py
python3 scripts/build-chrome.py --check
python3 scripts/check-site.py
python3 scripts/build-application-cards.py --check
node scripts/theme.test.cjs
node --check assets/js/theme.js
node --check assets/js/app.js
node --check assets/js/i18n.js
node --check assets/js/services.js
node --check assets/i18n/services.js
git diff --check
```

The owner approved publication after reviewing the commercial catalogue, email inquiry flow and final layout. Scientific scope qualifications distinguish research predictions, regulatory hypotheses, public weather grids and separately arranged laboratory execution. This change makes no new client, result or application-readiness claims.
