# B2B Lead Research Sample

<!-- brand:cover -->
![Cover graphic for B2B Lead Research Sample: navy background, the B2B Lead Warriors name in teal and a small network of connected points](docs/cover.svg)
<!-- /brand:cover -->


A demonstration of how a targeted B2B prospect list is structured, documented and quality-checked before delivery.

> **Synthetic data notice:** Except for `data/public-company-sample.csv`, every company, person, website and email in this repository is fictional. Domains use the reserved `.example` top-level domain, so none of them can receive mail. This is a demonstration project, not paid client work, and no record has been verified.

## Example brief

| Criteria | Sample value |
| --- | --- |
| Market | Software for logistics, supply chain, warehousing and trade compliance (including logistics analytics) |
| Geography | United States |
| Company size | 50–499 employees |
| Target roles | VP of Operations, VP of Sales, Head of Revenue Operations, Director of Sales Operations |
| Records | 15 (one decision-maker per company) |

## What you can inspect

| File | What it shows |
| --- | --- |
| [`data/sample-prospect-list.csv`](data/sample-prospect-list.csv) | The 15-record sample list in a CRM-ready layout |
| [`docs/data-dictionary.md`](docs/data-dictionary.md) | What each column means and the expected format |
| [`docs/quality-checklist.md`](docs/quality-checklist.md) | Checks run before a list is delivered |
| [`docs/schema.md`](docs/schema.md) | Delivery layout with separate source, date and verification fields, plus CRM field mappings |
| [`schema/lead-record.schema.json`](schema/lead-record.schema.json) | The same layout as a JSON Schema |
| [`data/public-company-sample.csv`](data/public-company-sample.csv) | Five real companies, company-level facts only, each with its source page and date. The only non-synthetic file here (see [`docs/public-sample.md`](docs/public-sample.md)) |
| [`data/sample-delivery-format.csv`](data/sample-delivery-format.csv) | The 15 fictional records in the delivery layout, with a synthetic notice on every row |

## How a real list differs

In client work, the `email_status` and `source_reference` columns hold real values: the verification tool result and the date checked, and where each detail was found. In this sample they read **"Demo — not verified"** and **"Synthetic record — no real source"** on purpose, so that nothing here can be mistaken for real research evidence.

In the delivery layout ([`docs/schema.md`](docs/schema.md)) these become separate fields: where a detail was found, the date it was seen, and the verification result with its tool and date.

A verification result shows how an email checked on a given date. It does not guarantee the address will stay deliverable later.

## Checks

`python -m leadschema validate data/sample-delivery-format.csv` validates a file against the schema, and `python -m unittest discover -s tests -t .` runs the tests. A GitHub Actions workflow runs both on every push. They check structure and rules only; nothing here verifies an email address.

---

Prepared by [Tazmir Hossain](https://github.com/tazmir5566) · B2B Lead Warriors

<!-- brand:start -->
## Business problem

Prospect lists often arrive without sources, dates or a clear verification status, so a team cannot tell which details were researched and which were guessed.

## Approach

A delivery format where every contact, email and phone carries its own source, date and verification fields, plus CRM field mappings and a validator that rejects records claiming more than they can show.

## Sample output (demo)

![Demo output chart for B2B Lead Research Sample on synthetic data: delivery sample at a glance, with the figures listed in the table below](docs/sample-output.svg)

The same figures as text (demo, synthetic data; produced by this repository's code, from data/sample-delivery-format.csv):

| Measure | Value |
| --- | --- |
| Records | 15 |
| Industries | 5 |
| Emails marked verified | 0 |
| Marked not checked | 15 |
| Records by industry: Logistics Software | 7 |
| Records by industry: Supply Chain Software | 3 |
| Records by industry: Logistics Analytics | 2 |
| Records by industry: Warehouse Software | 2 |
| Records by industry: Trade Compliance Software | 1 |

Regenerate the image with `python -m tools.make_sample_output`; a test fails if the committed image no longer matches what the code produces.

## Features

- Delivery schema v1 with separate source, date and verification fields
- Validator CLI (`python -m leadschema validate`)
- Field mappings for HubSpot, Salesforce Lead, GoHighLevel and Airtable (names checked against vendor docs, not tested on a live CRM)
- 15 clearly marked synthetic records plus a small public company-level sample taken from official websites

## Test evidence

- Command: `python -m unittest discover -s tests -t . -v`
- 28 automated tests, all passing in a local run on December 8, 2026. The same command runs in GitHub Actions on every push.
- Included: tests that check the sample-output image is reproducible from the code, the cover is accessible, and the README keeps its business links.
- Limitation: No record in the main sample is researched or verified. CRM mappings were not tested on a live CRM.

## Client benefits

- See at a glance what is sourced, when it was checked and what is still unverified
- Lists map to CRM fields without guesswork
- A validator catches overclaiming before delivery

These describe what the method provides on a sample, not results achieved for any client.

## Work with me

Need lead research, data cleaning or CRM-ready enrichment done carefully? [B2B Lead Warriors](https://www.b2bleadwarriors.com/) · [Contact](https://www.b2bleadwarriors.com/contact/) · [Upwork profile](https://www.upwork.com/freelancers/tazmirleadgenerationdatamining)

Upwork figures as of December 8, 2026, from an account screenshot provided by Tazmir Hossain: Top Rated Plus, 99% Job Success, $200K+ earned, 680+ total jobs (all contracts, not only completed ones), 17,500+ hours. This repository is a demonstration on synthetic data, not client work.
<!-- /brand:end -->
