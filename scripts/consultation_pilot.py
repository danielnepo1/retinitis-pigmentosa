"""Check anonymous group totals for a single Retina Lab usability pilot."""

import argparse
import csv
import re
import sys
from pathlib import Path

GROUPS = ("families", "clinicians", "specialists")
HEADER = ["group", "assessed", "succeeded", "critical"]
SIZE = 10
TARGET = 8


def read_totals(stream):
    rows = csv.reader(stream, strict=True)
    if next(rows, None) != HEADER:
        raise ValueError("Use the exact template header.")
    totals = {}
    for row in rows:
        if len(row) != len(HEADER) or row[0] not in GROUPS or row[0] in totals:
            raise ValueError("Use one four-column row per group, with no extra data.")
        values = row[1:]
        if values == ["", "", ""]:
            totals[row[0]] = (0, 0, 0)
            continue
        if any(not re.fullmatch(r"0|[1-9][0-9]?", n) for n in values):
            raise ValueError("Enter all three whole-number totals or leave all three blank.")
        assessed, succeeded, critical = map(int, values)
        if assessed > SIZE or succeeded + critical > assessed:
            raise ValueError("Inconsistent counts. Check the group size and exclusive outcomes.")
        totals[row[0]] = assessed, succeeded, critical
    if len(totals) != len(GROUPS):
        raise ValueError("Include every group, even if assessment has yet to start.")
    return totals


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--template", action="store_true", help="Print an empty CSV")
    action.add_argument("--check", type=Path, metavar="CSV", help="Check group totals locally")
    args = parser.parse_args(argv)
    if args.template:
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(HEADER)
        for group in GROUPS:
            writer.writerow([group, "", "", ""])
        return 0
    try:
        with args.check.open(encoding="utf-8-sig", newline="") as stream:
            totals = read_totals(stream)
    except (OSError, UnicodeError, csv.Error):
        parser.error("Cannot read a UTF-8 CSV in the template format.")
    except ValueError as error:
        parser.error(str(error))

    print("Usability pilot only. These totals cannot establish clinical validity.")
    for group in GROUPS:
        assessed, succeeded, critical = totals[group]
        print(f"{group}: {assessed} assessed, {succeeded} succeeded, {critical} critical")
    if any(critical for _, _, critical in totals.values()):
        print("STOP. Review the clinical misunderstanding before another session.")
    elif any(assessed == SIZE and succeeded < TARGET for assessed, succeeded, _ in totals.values()):
        print("REVIEW. At least one completed group missed its target.")
    elif any(assessed < SIZE for assessed, _, _ in totals.values()):
        print("INCOMPLETE. No conclusion across all three groups.")
    else:
        print("Usability target met in each group. Check accessibility and safety separately.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
