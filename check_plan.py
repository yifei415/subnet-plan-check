"""Check a CSV of subnet allocations for conflicts within each routing domain."""
import argparse
import csv
import ipaddress
import json
from pathlib import Path


def audit(source):
    reader = csv.DictReader(source)
    required = {"domain", "name", "cidr"}
    if not required.issubset(reader.fieldnames or []):
        raise ValueError("CSV header must include domain, name and cidr")

    groups = {}
    issues = []
    for row in reader:
        line = reader.line_num
        domain, name, cidr = ((row[key] or "").strip() for key in ("domain", "name", "cidr"))
        if not all((domain, name, cidr)) or None in row:
            issues.append({"line": line, "kind": "invalid_row", "detail": "check CSV fields"})
            continue
        try:
            if "/" not in cidr:
                raise ValueError("explicit prefix length required")
            net = ipaddress.ip_network(cidr, strict=True)
        except ValueError as exc:
            issues.append({"line": line, "kind": "invalid_prefix", "detail": str(exc)})
            continue
        previous = groups.setdefault((domain, net.version), [])
        for other_line, other_name, other in previous:
            if net.overlaps(other):
                issues.append({"line": line, "other_line": other_line,
                               "kind": "duplicate" if net == other else "overlap",
                               "detail": f"{domain}: {name} ({net}) / {other_name} ({other})"})
        previous.append((line, name, net))
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--json", action="store_true", help="emit a JSON array")
    args = parser.parse_args()
    try:
        with args.plan.open(encoding="utf-8-sig", newline="") as source:
            issues = audit(source)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f"Cannot read plan: {exc}\n")

    if args.json:
        print(json.dumps(issues, indent=2))
    else:
        for issue in issues:
            print(f"Line {issue['line']} [{issue['kind']}] {issue['detail']}")
        print(f"{len(issues)} issue(s)")
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
