# Subnet plan checker

Review a proposed address plan before configuring VLANs or routes. This Python CLI reads a local CSV and finds duplicate and overlapping prefixes within the same routing domain. It checks IPv4 and IPv6 separately and flags host addresses entered as network prefixes. All checks run offline using the Python standard library.

## Try it

```bash
python check_plan.py example.csv
python check_plan.py example.csv --json
python -m unittest -v
```

The example intentionally returns exit code 1. The guest prefix falls inside the staff allocation in the office domain. The lab can reuse the same address range because it has an independent routing domain.

```text
Line 3 [overlap] office: guest (192.0.2.64/26) / staff (192.0.2.0/25)
1 issue(s)
```

Use one row per allocation with columns `domain,name,cidr`. A domain represents an independent routing table, such as a VRF. Enter leaf allocations that are intended to be disjoint. Including an aggregate and its children will produce overlap findings.

For automation, `--json` returns the finding type, CSV line and details. Exit codes are 0 for a clean plan, 1 for findings, and 2 for a file or header error. The checker compares each prefix with earlier prefixes in its domain and address family, making it suitable for small plans reviewed by hand.
