"""Convert the original 15-record sample layout to the v1 delivery layout.

Only demo rows are converted. A legacy row that claims any verification result is
rejected, so a conversion can never upgrade 'not verified' data to 'verified'.
"""

from __future__ import annotations

import csv
from pathlib import Path

from .validate import DEFAULT_SCHEMA, load_schema

LEGACY_STATUS = "Demo — not verified"
LEGACY_SOURCE = "Synthetic record — no real source"
NOTICE = ("SYNTHETIC: fictional company and person on a reserved .example domain. "
          "Not researched, not verified, not client work.")


def convert_rows(legacy: list[dict]) -> list[dict]:
    columns = list(load_schema(DEFAULT_SCHEMA)["properties"])
    out = []
    for r in legacy:
        if r["email_status"] != LEGACY_STATUS or r["source_reference"] != LEGACY_SOURCE:
            raise ValueError(f"{r['record_id']}: only demo rows can be converted "
                             f"(found email_status={r['email_status']!r}).")
        row = {c: "" for c in columns}
        row.update({
            "record_id": r["record_id"], "data_origin": "Synthetic", "synthetic_notice": NOTICE,
            "company_name": r["company_name"], "website": r["website"], "industry": r["industry"],
            "employee_range": r["employee_range"], "city": r["city"], "state": r["state"],
            "country": r["country"], "contact_first_name": r["contact_first_name"],
            "contact_last_name": r["contact_last_name"], "job_title": r["job_title"],
            "business_email": r["business_email"], "email_verification_status": "Not checked",
            "research_notes": r["research_notes"],
        })
        out.append(row)
    return out


def convert_file(src: Path, dest: Path) -> int:
    with open(src, encoding="utf-8-sig", newline="") as fh:
        legacy = list(csv.DictReader(fh))
    rows = convert_rows(legacy)
    columns = list(load_schema(DEFAULT_SCHEMA)["properties"])
    with open(dest, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=columns, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return len(rows)
