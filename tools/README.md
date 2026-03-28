# Tools — ACSS Requirements Tooling

## Overview

This directory contains the lightweight Python tooling used to process the ACSS requirements baseline and produce traceability and coverage artefacts.

## build_traceability_report.py

### Purpose

Parses all `.sdoc` files in the `requirements/` directory and the `verification/verification-matrix.csv`, then produces a structured Markdown report covering:

1. **Requirements counts** by type (SNE / SYS / subsystem) and status.
2. **Traceability summary** — SNE → SYS and SYS → subsystem parent-child tables.
3. **Missing-link warnings** — identifies any SYS requirement without an SNE parent, or any subsystem requirement without a SYS parent, or any parent UID that does not exist in the baseline.
4. **Verification coverage** — for each SYS requirement, shows whether it has been allocated to a subsystem and whether it appears in the verification matrix.
5. **Full requirement index** — a sortable table of all requirements with key fields.

### Dependencies

**Python 3.8 or later. No third-party packages required.** All modules used (`argparse`, `csv`, `os`, `re`, `sys`, `collections`, `datetime`, `pathlib`) are part of the Python standard library.

### Usage

Run from the repository root:

```bash
# Print report to stdout
python tools/build_traceability_report.py

# Write report to file
python tools/build_traceability_report.py --output examples/generated-traceability-report.md

# Use a custom requirements directory
python tools/build_traceability_report.py --req-dir requirements/

# Use a custom verification matrix path
python tools/build_traceability_report.py --matrix verification/verification-matrix.csv
```

### Exit Codes

| Code | Meaning |
|---|---|
| 0 | Report generated successfully. |
| 1 | Requirements directory not found, or no requirements parsed. |

Note: The presence of missing-link warnings does **not** cause a non-zero exit. Warnings are reported in the output but the tool still produces the report. This allows the CI workflow to report warnings without blocking the build by default. To fail on warnings, pipe the output through a grep check in CI (see `.github/workflows/verify.yml`).

### .sdoc File Grammar

The parser recognises the following block structure. Fields are case-sensitive. Multi-line values are supported for `STATEMENT` and `RATIONALE` by continuing indented text on subsequent lines.

```
[REQUIREMENT]
UID: PREFIX-NNN
TITLE: Short title here
STATEMENT: The system shall ...
RATIONALE: Because ...
SOURCE: SNE-XXX, STK-YY
VERIFICATION: T
STATUS: Active
PRIORITY: SAFETY
ALLOCATION: Subsystem name
PARENT: PARENT-UID
```

Blocks begin with `[REQUIREMENT]` and end implicitly when the next block marker (`[REQUIREMENT]`, `[DOCUMENT]`, `[TEXT]`) is encountered, or at end of file.

### Limitations

- The parser does not validate `.sdoc` grammar beyond the fields listed above. Unknown fields are silently ignored.
- Multi-line continuation for fields other than `STATEMENT` and `RATIONALE` is not currently supported.
- The tool does not yet generate an HTML version of the report. This is a planned future improvement.
- The traceability check only validates one level of parent links (SNE → SYS, SYS → subsystem). It does not check for circular references.

### Planned Improvements

- `--fail-on-warnings` flag to exit with code 1 if missing-link warnings are found.
- HTML report output option.
- YAML configuration file for custom prefix definitions and rules.
- Integration with StrictDoc's native export if StrictDoc is installed.
