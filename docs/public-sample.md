# Public company-level sample

[`data/public-company-sample.csv`](../data/public-company-sample.csv) holds five **real** companies, taken only from each company's own website. It is the one dataset in this repository that is not synthetic.

## What it is and is not

- Company-level facts only. No people, no emails, no phone numbers.
- Each row links the exact page it came from, with that page's title and the date it was read.
- `hq_as_stated` is filled only when the page itself says so. Blank means the page did not state it, not that it is unknown to the world.
- `category_as_stated` is a short paraphrase of how the page describes the company.
- `date_checked` is the retrieval date reported by the fetch tool. For four rows the tool labelled the content a stored copy from 2026-12-07, so that is the date used rather than the day the file was written.
- `verification_status` is deliberately modest: each page was read once, and no second source was used. Treat the rows as pointers to the cited pages, not as verified profiles.

Pages change. Re-check the source before relying on a row.

## Not included

Headcount, revenue, funding and contacts. None of these were stated on the pages read, and this sample does not fill gaps from memory or third-party databases.

## Checks

`tests/test_public_sample.py` confirms every row has an https source URL on the company's own domain, a plausible date, no email addresses or phone numbers, and an honest verification label.
