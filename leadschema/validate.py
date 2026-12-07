"""Minimal JSON Schema evaluator (only the keywords used by lead-record.schema.json)
plus list-level checks the schema cannot express (unique IDs, reserved domains).

Unsupported keywords raise an error instead of being ignored, so the schema can
never silently stop being enforced.
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SCHEMA = ROOT / "schema" / "lead-record.schema.json"

ANNOTATIONS = {"$schema", "$id", "title", "description"}
SUPPORTED = ANNOTATIONS | {"type", "enum", "const", "pattern", "minLength", "required", "properties",
                           "additionalProperties", "allOf", "if", "then", "else"}
RESERVED_TLDS = {"example", "test", "invalid", "localhost"}


def load_schema(path: Path = DEFAULT_SCHEMA) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def evaluate(schema: dict, inst, path: str = "") -> list[str]:
    unknown = set(schema) - SUPPORTED
    if unknown:
        raise NotImplementedError(f"Unsupported schema keyword(s): {sorted(unknown)}")
    errs: list[str] = []
    where = path or "record"
    t = schema.get("type")
    if t == "string" and not isinstance(inst, str):
        return [f"{where}: expected string"]
    if t == "object" and not isinstance(inst, dict):
        return [f"{where}: expected object"]
    if "const" in schema and inst != schema["const"]:
        errs.append(f"{where}: must be {schema['const']!r}, found {inst!r}")
    if "enum" in schema and inst not in schema["enum"]:
        errs.append(f"{where}: {inst!r} is not one of {schema['enum']}")
    if isinstance(inst, str):
        if "minLength" in schema and len(inst) < schema["minLength"]:
            errs.append(f"{where}: must not be empty here")
        if "pattern" in schema and not re.search(schema["pattern"], inst):
            errs.append(f"{where}: {inst!r} does not match the expected format")
    if isinstance(inst, dict):
        for r in schema.get("required", []):
            if r not in inst:
                errs.append(f"{r}: required column missing")
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for k in inst:
                if k not in props:
                    errs.append(f"{k}: unknown column")
        for k, sub in props.items():
            if k in inst:
                errs += evaluate(sub, inst[k], k)
    for sub in schema.get("allOf", []):
        errs += evaluate(sub, inst, path)
    if "if" in schema:
        branch = "then" if not evaluate(schema["if"], inst, path) else "else"
        if branch in schema:
            errs += evaluate(schema[branch], inst, path)
    return errs


def _domain_of_email(email: str) -> str:
    return email.rsplit("@", 1)[-1].lower() if "@" in email else ""


def _reserved(domain: str) -> bool:
    return domain.rsplit(".", 1)[-1] in RESERVED_TLDS


def validate_rows(rows: list[dict], schema: dict | None = None) -> tuple[list[str], list[str]]:
    """Return (errors, warnings). Errors make a file invalid."""
    schema = schema or load_schema()
    errors, warnings = [], []
    seen_ids: dict[str, int] = {}
    seen_emails: dict[str, int] = {}
    for n, row in enumerate(rows, start=2):  # line 1 is the header
        label = f"line {n} ({row.get('record_id', '?')})"
        for e in evaluate(schema, row):
            errors.append(f"{label}: {e}")
        rid = row.get("record_id", "")
        if rid in seen_ids:
            errors.append(f"{label}: duplicate record_id (first on line {seen_ids[rid]})")
        seen_ids.setdefault(rid, n)
        email = row.get("business_email", "").lower()
        if email:
            if email in seen_emails:
                errors.append(f"{label}: duplicate email (first on line {seen_emails[email]})")
            seen_emails.setdefault(email, n)
        site, edom = row.get("website", ""), _domain_of_email(email)
        if row.get("data_origin") == "Synthetic":
            if site and not _reserved(site):
                errors.append(f"{label}: synthetic record uses a non-reserved website domain {site!r}")
            if edom and not _reserved(edom):
                errors.append(f"{label}: synthetic record uses a non-reserved email domain {edom!r}")
        else:
            if site and _reserved(site):
                errors.append(f"{label}: real record uses reserved test domain {site!r}")
            if edom and site and edom != site and not edom.endswith("." + site):
                warnings.append(f"{label}: email domain {edom!r} differs from website {site!r}")
    return errors, warnings


def read_csv(path: Path) -> tuple[list[str], list[dict]]:
    with open(path, encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        header = list(reader.fieldnames or [])
        return header, [dict(r) for r in reader]


def validate_file(path: Path, schema: dict | None = None) -> tuple[list[str], list[str], int]:
    schema = schema or load_schema()
    header, rows = read_csv(path)
    errors = []
    expected = list(schema["properties"])
    if header != expected:
        errors.append("header: columns must be exactly, in order: " + ", ".join(expected))
        return errors, [], len(rows)
    e, w = validate_rows(rows, schema)
    return errors + e, w, len(rows)
