import argparse
import sys
from pathlib import Path

from . import __version__
from .convert import convert_file
from .validate import load_schema, validate_file


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="leadschema", description="Validate lead-list CSVs against the v1 delivery schema.")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate", help="Validate a CSV")
    v.add_argument("csv")
    v.add_argument("--schema")
    c = sub.add_parser("convert-legacy", help="Convert the original sample layout to the v1 layout")
    c.add_argument("src")
    c.add_argument("dest")
    a = p.parse_args(argv)
    if a.cmd == "validate":
        schema = load_schema(Path(a.schema)) if a.schema else None
        errors, warnings, n = validate_file(Path(a.csv), schema)
        for w in warnings:
            print("warning:", w)
        for e in errors:
            print("error:", e)
        print(f"{n} record(s): {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1 if errors else 0
    n = convert_file(Path(a.src), Path(a.dest))
    print(f"Converted {n} record(s) to {a.dest}")
    return 0


sys.exit(main())
