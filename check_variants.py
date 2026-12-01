"""Compare variant identity in two small Shopify-style catalogue snapshots."""
import argparse
import csv
import json
from pathlib import Path

HANDLE = "URL handle"
SKU = "SKU"
OPTION_COLUMNS = [f"Option{index} {part}" for index in range(1, 4) for part in ("name", "value")]
REQUIRED = {HANDLE, SKU, "Option1 name", "Option1 value"}
LEGACY_HEADERS = {
    "Handle": HANDLE,
    "Variant SKU": SKU,
    **{column.title(): column for column in OPTION_COLUMNS},
}


def load(path):
    variants = {}
    findings = []
    option_names = {}
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        headers = [LEGACY_HEADERS.get(header, header) for header in reader.fieldnames or []]
        if len(headers) != len(set(headers)) or not REQUIRED.issubset(headers):
            raise ValueError(f"{path.name}: expected unique headers including {sorted(REQUIRED)}")
        reader.fieldnames = headers
        for record, row in enumerate(reader, 2):
            if None in row or any(value is None for value in row.values()):
                findings.append({"record": record, "issue": "column_count"})
                continue
            sku = row[SKU].strip()
            options = tuple(row.get(column, "").strip() for column in OPTION_COLUMNS)
            if not sku and not any(options):
                continue
            handle = row[HANDLE].strip()
            names = option_names.get(handle, ("", "", ""))
            pairs = [
                (name or (names[index] if value else ""), value)
                for index, (name, value) in enumerate(zip(options[::2], options[1::2]))
            ]
            if not handle or not all(pairs[0]) or any(bool(name) != bool(value) for name, value in pairs):
                findings.append({"record": record, "issue": "incomplete_variant"})
                continue
            option_names[handle] = tuple(name for name, _ in pairs)
            key = (handle, tuple(pairs))
            if key in variants:
                findings.append({"record": record, "issue": "duplicate_variant"})
                continue
            variants[key] = (record, sku)
    return variants, findings


def compare(before, after):
    old, old_findings = load(before)
    new, new_findings = load(after)
    return {
        "baseline_findings": old_findings,
        "candidate_findings": new_findings,
        "missing_baseline_records": sorted(old[key][0] for key in old.keys() - new.keys()),
        "added_candidate_records": sorted(new[key][0] for key in new.keys() - old.keys()),
        "changed_sku_candidate_records": sorted(new[key][0] for key in old.keys() & new.keys() if old[key][1] != new[key][1]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    try:
        report = compare(args.baseline, args.candidate)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(report, indent=2))
    return int(any(report.values()))


if __name__ == "__main__":
    raise SystemExit(main())
