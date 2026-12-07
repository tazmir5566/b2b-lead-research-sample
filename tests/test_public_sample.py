import csv
import re
import unittest
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
PATH = ROOT / "data" / "public-company-sample.csv"
COLUMNS = ["record_id", "company_name", "official_website", "source_url", "source_page_title", "date_checked",
           "hq_as_stated", "category_as_stated", "source_notes", "data_origin", "verification_status"]


def rows():
    with open(PATH, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


class PublicSample(unittest.TestCase):
    def test_header_and_count(self):
        with open(PATH, encoding="utf-8") as fh:
            self.assertEqual(next(csv.reader(fh)), COLUMNS)
        self.assertEqual(len(rows()), 5)

    def test_unique_ids_and_domains(self):
        r = rows()
        self.assertEqual(len({x["record_id"] for x in r}), len(r))
        self.assertEqual(len({x["official_website"] for x in r}), len(r))

    def test_source_is_https_on_the_companys_own_domain(self):
        for x in rows():
            u = urlparse(x["source_url"])
            self.assertEqual(u.scheme, "https", x["record_id"])
            host = u.hostname or ""
            self.assertTrue(host == x["official_website"] or host.endswith("." + x["official_website"]), x["record_id"])
            self.assertRegex(x["official_website"], r"^[a-z0-9.-]+\.[a-z]{2,}$")

    def test_dates_are_valid_and_not_in_the_future(self):
        for x in rows():
            self.assertRegex(x["date_checked"], r"^\d{4}-\d{2}-\d{2}$")
            self.assertLessEqual(date.fromisoformat(x["date_checked"]), date.today() + timedelta(days=1), x["record_id"])  # allow 1 day: dates are logged in UTC+6, CI runs in UTC

    def test_no_personal_data(self):
        for x in rows():
            blob = " ".join(v for k, v in x.items() if k != "date_checked")
            self.assertNotIn("@", blob, x["record_id"])
            self.assertNotRegex(blob, r"\+?\d[\d ()-]{8,}\d", x["record_id"])

    def test_required_fields_and_honest_labels(self):
        for x in rows():
            for c in ("company_name", "source_page_title", "category_as_stated", "source_notes"):
                self.assertTrue(x[c].strip(), (x["record_id"], c))
            self.assertEqual(x["data_origin"], "Public company website")
            self.assertIn("not cross-checked", x["verification_status"])
            self.assertNotRegex(x["verification_status"].lower(), r"^verified|deliverab")

    def test_hq_only_when_page_states_it(self):
        for x in rows():
            if not x["hq_as_stated"]:
                self.assertIn("not stated", x["source_notes"].lower(), x["record_id"])


if __name__ == "__main__":
    unittest.main()
