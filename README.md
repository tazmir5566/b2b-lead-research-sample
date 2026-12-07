# B2B Lead Research Sample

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
