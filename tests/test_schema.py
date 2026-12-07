import csv
import tempfile
import unittest
from pathlib import Path

from leadschema.convert import convert_file, convert_rows
from leadschema.validate import evaluate, load_schema, validate_file, validate_rows

try:  # optional independent cross-check; CI installs it
    import jsonschema
except ImportError:  # pragma: no cover
    jsonschema = None

ROOT = Path(__file__).resolve().parent.parent
LEGACY = ROOT / "data" / "sample-prospect-list.csv"
DELIVERY = ROOT / "data" / "sample-delivery-format.csv"
SCHEMA = load_schema()
COLUMNS = list(SCHEMA["properties"])


def blank():
    return {c: "" for c in COLUMNS}


def researched(**kw):
    r = blank()
    r.update(record_id="TS-001", data_origin="Researched", company_name="Testco", website="testco-demo.org",
             industry="Software", employee_range="50-99", city="Austin", state="TX", country="United States",
             contact_first_name="Test", contact_last_name="Person", job_title="VP of Operations",
             contact_source_type="Company website", contact_source_url="https://testco-demo.org/team",
             contact_source_date="2026-12-01", business_email="test.person@testco-demo.org",
             email_source_type="Company website", email_source_date="2026-12-01",
             email_verification_status="Verified", email_verification_tool="ExampleTool",
             email_verification_date="2026-12-02")
    r.update(kw)
    return r


def read(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


class ShippedFiles(unittest.TestCase):
    def test_delivery_sample_is_valid(self):
        errors, warnings, n = validate_file(DELIVERY)
        self.assertEqual((errors, warnings, n), ([], [], 15))

    def test_every_sample_record_is_marked_synthetic_and_unverified(self):
        for r in read(DELIVERY):
            self.assertEqual(r["data_origin"], "Synthetic")
            self.assertTrue(r["synthetic_notice"])
            self.assertEqual(r["email_verification_status"], "Not checked")
            self.assertEqual((r["email_verification_tool"], r["email_verification_date"], r["phone"]), ("", "", ""))

    def test_committed_delivery_file_matches_converter_output(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "out.csv"
            convert_file(LEGACY, out)
            self.assertEqual(out.read_bytes(), DELIVERY.read_bytes())

    def test_legacy_sample_matches_its_brief(self):
        rows = read(LEGACY)
        roles = {"VP of Operations", "VP of Sales", "Head of Revenue Operations", "Director of Sales Operations"}
        self.assertEqual(len(rows), 15)
        self.assertEqual(len({r["record_id"] for r in rows}), 15)
        self.assertEqual(len({r["website"] for r in rows}), 15)
        for r in rows:
            self.assertIn(r["job_title"], roles, r["record_id"])
            self.assertIn(r["employee_range"], {"50-99", "100-249", "250-499"}, r["record_id"])
            self.assertEqual(r["country"], "United States")
            self.assertRegex(r["state"], r"^[A-Z]{2}$")
            self.assertTrue(r["website"].endswith(".example"))
            self.assertEqual(r["business_email"].split("@")[1], r["website"])
            self.assertEqual(r["email_status"], "Demo — not verified")

    def test_converter_refuses_to_upgrade_verification_claims(self):
        bad = dict(read(LEGACY)[0], email_status="Valid")
        with self.assertRaises(ValueError):
            convert_rows([bad])


NEGATIVE = {
    "researched row without contact source date": (researched(contact_source_date=""), "contact_source_date"),
    "researched row without contact source type": (researched(contact_source_type=""), "contact_source_type"),
    "verified without tool": (researched(email_verification_tool=""), "email_verification_tool"),
    "verified without date": (researched(email_verification_date=""), "email_verification_date"),
    "verified but no email": (researched(business_email=""), "business_email"),
    "email without source date": (researched(email_source_date=""), "email_source_date"),
    "email without source type": (researched(email_source_type=""), "email_source_type"),
    "phone without status": (researched(phone="+1 555 0100", phone_source_type="Company website", phone_source_date="2026-12-01"), "phone_status"),
    "phone without source date": (researched(phone="+1 555 0100", phone_status="Sourced", phone_source_type="Company website"), "phone_source_date"),
    "unknown verification status": (researched(email_verification_status="Deliverable"), "email_verification_status"),
    "old label 'Valid' no longer accepted": (researched(email_verification_status="Valid"), "email_verification_status"),
    "bad date format": (researched(contact_source_date="01/12/2026"), "contact_source_date"),
    "state spelled out": (researched(state="Texas"), "state"),
    "website with protocol": (researched(website="https://testco-demo.org"), "website"),
    "source url without scheme": (researched(contact_source_url="testco-demo.org/team"), "contact_source_url"),
    "researched row with synthetic notice": (researched(synthetic_notice="SYNTHETIC"), "synthetic_notice"),
    "bad record id": (researched(record_id="1"), "record_id"),
    "bad data origin": (researched(data_origin="Scraped"), "data_origin"),
    "bad employee range": (researched(employee_range="lots"), "employee_range"),
    "unknown column": (dict(researched(), extra="x"), "extra"),
}


class SchemaRules(unittest.TestCase):
    def test_baseline_researched_row_is_valid(self):
        self.assertEqual(evaluate(SCHEMA, researched()), [])
        self.assertEqual(validate_rows([researched()]), ([], []))

    def test_negative_cases_fail_for_the_right_reason(self):
        for name, (row, column) in NEGATIVE.items():
            with self.subTest(name):
                errs = evaluate(SCHEMA, row)
                self.assertTrue(errs, "expected a schema error")
                self.assertTrue(any(column in e for e in errs), errs)

    def test_synthetic_rules(self):
        syn = blank()
        syn.update(record_id="TS-002", data_origin="Synthetic", synthetic_notice="SYNTHETIC", company_name="Fakeco",
                   website="fakeco.example", email_verification_status="Not checked", business_email="a.b@fakeco.example")
        self.assertEqual(evaluate(SCHEMA, syn), [])
        for field, value in (("synthetic_notice", ""), ("email_verification_tool", "T"), ("phone", "+1 555 0100")):
            with self.subTest(field):
                self.assertTrue(evaluate(SCHEMA, dict(syn, **{field: value})))
        # A synthetic row may not claim verification even when tool and date are filled in.
        claimed = dict(syn, email_verification_status="Verified", email_verification_tool="T",
                       email_verification_date="2026-12-02")
        self.assertTrue(any("email_verification_status" in e for e in evaluate(SCHEMA, claimed)))
        errors, _ = validate_rows([dict(syn, website="realsite.com")])
        self.assertTrue(any("non-reserved website" in e for e in errors))
        errors, _ = validate_rows([dict(syn, business_email="a.b@realsite.com")])
        self.assertTrue(any("non-reserved email" in e for e in errors))

    def test_real_rows_cannot_use_reserved_domains(self):
        errors, _ = validate_rows([researched(website="testco.example", business_email="t@testco.example")])
        self.assertTrue(any("reserved test domain" in e for e in errors))

    def test_duplicates_detected(self):
        errors, _ = validate_rows([researched(), researched()])
        self.assertTrue(any("duplicate record_id" in e for e in errors))
        self.assertTrue(any("duplicate email" in e for e in errors))

    def test_email_domain_mismatch_is_a_warning_not_an_error(self):
        errors, warnings = validate_rows([researched(business_email="t@other-demo.org", email_verification_status="Not checked",
                                                     email_verification_tool="", email_verification_date="")])
        self.assertEqual(errors, [])
        self.assertTrue(any("differs from website" in w for w in warnings))

    def test_wrong_header_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.csv"
            p.write_text("record_id,company_name\nLR-1,X\n", encoding="utf-8")
            errors, _, _ = validate_file(p)
            self.assertTrue(errors and errors[0].startswith("header:"))

    def test_unsupported_schema_keywords_are_not_silently_ignored(self):
        with self.assertRaises(NotImplementedError):
            evaluate({"type": "object", "oneOf": []}, {})


@unittest.skipIf(jsonschema is None, "jsonschema not installed")
class AgainstReferenceImplementation(unittest.TestCase):
    """Our small evaluator must agree with the real `jsonschema` library."""

    def test_schema_is_itself_valid(self):
        jsonschema.Draft202012Validator.check_schema(SCHEMA)

    def test_agrees_on_every_case(self):
        v = jsonschema.Draft202012Validator(SCHEMA)
        cases = [researched()] + [row for row, _ in NEGATIVE.values()] + read(DELIVERY)
        for i, row in enumerate(cases):
            with self.subTest(i=i):
                self.assertEqual(not list(v.iter_errors(row)), not evaluate(SCHEMA, row))


if __name__ == "__main__":
    unittest.main()
