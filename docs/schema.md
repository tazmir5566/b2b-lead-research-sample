# Delivery schema (v1)

The original sample file ([`data/sample-prospect-list.csv`](../data/sample-prospect-list.csv)) has one `email_status` column and one `source_reference` column. That is fine for a demo, but in real work "where did this come from", "when was it seen" and "was it verified, by what, and when" are three different questions. The v1 layout keeps them in separate columns so each can be checked on its own.

- Machine-readable definition: [`schema/lead-record.schema.json`](../schema/lead-record.schema.json) (JSON Schema, draft 2020-12)
- Example in this layout: [`data/sample-delivery-format.csv`](../data/sample-delivery-format.csv), the same 15 fictional records, converted by script

> **Synthetic data notice:** every record in `sample-delivery-format.csv` is fictional, uses a reserved `.example` domain, and carries `data_origin = Synthetic`. No email has been verified and no source exists. Do not treat any of it as research.

## Columns

| Group | Column | Notes |
| --- | --- | --- |
| Record | `record_id` | Unique, e.g. `LR-001` |
| | `data_origin` | `Synthetic`, `Researched` or `Client-provided` |
| | `synthetic_notice` | Required text for synthetic rows, empty otherwise |
| Company | `company_name`, `website`, `industry`, `employee_range`, `city`, `state`, `country` | `website` is a bare lowercase domain. `employee_range` is a band as found and is never turned into a single number. `state` is a two-letter US code |
| Contact | `contact_first_name`, `contact_last_name`, `job_title` | |
| Contact provenance | `contact_source_type`, `contact_source_url`, `contact_source_date` | Where the name and title were seen, and the date they were seen |
| Email | `business_email` | |
| Email provenance | `email_source_type`, `email_source_url`, `email_source_date` | Where the address was found, and when. Separate from verification |
| Email verification | `email_verification_status`, `email_verification_tool`, `email_verification_date` | Result, which tool produced it, and when |
| Phone | `phone`, `phone_status` | `phone_status` is `Sourced` or `Checked` |
| Phone provenance | `phone_source_type`, `phone_source_url`, `phone_source_date` | |
| Notes | `research_notes` | |

Dates are `YYYY-MM-DD`. Source URLs, when present, start with `http://` or `https://`. Empty means "not provided", never "unknown value guessed".

## Rules the schema enforces

| If | Then |
| --- | --- |
| `data_origin` is `Synthetic` | `synthetic_notice` is filled; verification status is `Not checked` with no tool or date; no phone; website and email domains must be reserved test domains |
| `data_origin` is `Researched` or `Client-provided` | `synthetic_notice` is empty; `contact_source_type` and `contact_source_date` are filled; reserved test domains are not allowed |
| A real row has an email | `email_source_type` and `email_source_date` are filled |
| Verification status is `Verified`, `Catch-all / Uncertain` or `Invalid` | The tool, the date and an email are all present |
| A phone number is present | `phone_status`, `phone_source_type` and `phone_source_date` are filled |

Across the file: `record_id` and `business_email` must be unique. An email domain that differs from the company website is reported as a warning, not an error, because companies often use a different mail domain.

## Email verification status labels

| Label | Meaning |
| --- | --- |
| Verified | Passed a verification tool's check on the stated date |
| Catch-all / Uncertain | The server accepts any address, or the tool could not decide. Never presented as verified |
| Invalid | Failed the check. Not recommended for sending |
| Not found | No email was found for this contact |
| Not checked | Sourced but no verification result recorded |

A result describes one tool's check on one date. It is not a guarantee that the address is or will stay deliverable. Phone numbers are `Sourced` unless a separate check is recorded, and neither label says the line is active.

## CRM mapping

Provenance fields have no standard home in a CRM. Create custom fields for them first, or leave those columns out of the import. Field names below were checked against Salesforce's Lead object reference and HubSpot's default contact property list. They were not tested in a live account, and GoHighLevel and Airtable entries are suggestions.

| Column | HubSpot (Contact) | Salesforce (Lead) | GoHighLevel (Contact) | Airtable |
| --- | --- | --- | --- | --- |
| `contact_first_name` | First Name | FirstName | First Name | First Name |
| `contact_last_name` | Last Name | LastName (required) | Last Name | Last Name |
| `job_title` | Job Title | Title | custom field | Job Title |
| `business_email` | Email (primary identifier) | Email | Email | Email |
| `phone` | Phone Number | Phone | Phone | Phone |
| `company_name` | Company Name | Company (required) | Company Name | Company |
| `website` | Website URL | Website | Website | Website |
| `city`, `state`, `country` | City, State/Region, Country/Region | City, State, Country | City, State, Country | same names |
| `industry` | Industry (company record) | Industry (picklist: value must match an existing option) | custom field | Industry |
| `employee_range` | custom text property | custom text field. `NumberOfEmployees` is a number, so do not paste a band into it | custom field | Employee Range |
| `email_verification_status`, `_tool`, `_date` | custom properties | custom fields (`..__c`) | custom fields | columns |
| `*_source_type`, `*_source_url`, `*_source_date` | custom properties | custom fields | custom fields | columns |
| `data_origin` | custom property | custom field. Use it to keep synthetic rows out of real accounts | custom field | column |

The companion tool in [data-cleaning-quality-check](https://github.com/tazmir5566/data-cleaning-quality-check) writes CRM import files from cleaned lists.

## Checking a file

```bash
python -m leadschema validate data/sample-delivery-format.csv
python -m leadschema convert-legacy data/sample-prospect-list.csv data/sample-delivery-format.csv
python -m unittest discover -s tests -t .
```

The validator is plain Python (standard library). It implements only the JSON Schema keywords this schema uses and stops with an error on any other keyword, so a schema change can never be silently ignored. The tests also compare its verdicts with the `jsonschema` library when that library is installed.
