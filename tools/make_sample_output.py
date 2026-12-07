"""Regenerates docs/sample-output.svg from this repository's own code and synthetic data (no network, no randomness)."""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tools.brand_svg import sample_output  # noqa: E402

import collections
import csv


def data():
    with open(ROOT / "data/sample-delivery-format.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    ind = collections.Counter(r["industry"] for r in rows)
    verified = sum(1 for r in rows if r["email_verification_status"].strip().lower() == "verified")
    notchk = sum(1 for r in rows if r["email_verification_status"].strip().lower() == "not checked")
    return dict(title="Delivery sample at a glance", source_note="from data/sample-delivery-format.csv",
                stats=[("Records", len(rows)), ("Industries", len(ind)), ("Emails marked verified", verified), ("Marked not checked", notchk)],
                bars=sorted(ind.items(), key=lambda kv: (-kv[1], kv[0])), bars_title="Records by industry")


def build():
    return sample_output(**data())


if __name__ == "__main__":
    (ROOT / "docs" / "sample-output.svg").write_text(build(), encoding="utf-8")
    print("wrote docs/sample-output.svg")
