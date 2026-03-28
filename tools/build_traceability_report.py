#!/usr/bin/env python3
"""
build_traceability_report.py
============================
Parses ACSS .sdoc requirement files and produces a structured traceability
and coverage report in Markdown format.

Usage:
    python tools/build_traceability_report.py
    python tools/build_traceability_report.py --output examples/generated-traceability-report.md
    python tools/build_traceability_report.py --req-dir requirements/

Dependencies: Python 3.8+ standard library only.

Output sections:
    1. Requirements counts by type and status
    2. Traceability summary (parent-child links)
    3. Missing-link warnings (SYS without SNE parent; subsystem without SYS parent)
    4. Verification coverage (SYS requirements with/without test cases in matrix)
    5. Full requirement index
"""

import argparse
import csv
import os
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

class Requirement:
    """Represents a single parsed requirement block from a .sdoc file."""

    KNOWN_PREFIXES = ("SNE", "SYS", "NAV", "SAF", "PIF", "FLT")

    def __init__(self):
        self.uid: str = ""
        self.title: str = ""
        self.statement: str = ""
        self.rationale: str = ""
        self.source: str = ""
        self.verification: str = ""
        self.status: str = ""
        self.priority: str = ""
        self.allocation: str = ""
        self.parent: str = ""
        self.source_file: str = ""

    @property
    def prefix(self) -> str:
        """Return the UID prefix (e.g. 'SYS', 'SNE', 'NAV')."""
        if "-" in self.uid:
            return self.uid.split("-")[0]
        return "UNKNOWN"

    @property
    def req_type(self) -> str:
        mapping = {
            "SNE": "Stakeholder Need",
            "SYS": "System Requirement",
            "NAV": "Subsystem Requirement (Navigation)",
            "SAF": "Subsystem Requirement (Safety)",
            "PIF": "Subsystem Requirement (Passenger Interface)",
            "FLT": "Subsystem Requirement (Fleet Management)",
        }
        return mapping.get(self.prefix, "Unknown")

    def is_subsystem(self) -> bool:
        return self.prefix in ("NAV", "SAF", "PIF", "FLT")

    def __repr__(self) -> str:
        return f"Requirement({self.uid!r})"


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

def parse_sdoc_file(filepath: Path) -> list[Requirement]:
    """
    Parse a StrictDoc-style .sdoc file and return a list of Requirement objects.

    Supported block format:
        [REQUIREMENT]
        UID: XXX-NNN
        TITLE: ...
        STATEMENT: ...
        RATIONALE: ...
        SOURCE: ...
        VERIFICATION: ...
        STATUS: ...
        PRIORITY: ...
        ALLOCATION: ...
        PARENT: XXX-NNN
    """
    requirements = []
    current: Requirement | None = None
    current_field: str = ""
    buffer: list[str] = []

    def flush_field():
        nonlocal current_field, buffer
        if current is not None and current_field:
            value = " ".join(line.strip() for line in buffer if line.strip())
            setattr(current, current_field.lower(), value)
        current_field = ""
        buffer = []

    single_line_fields = {
        "UID", "TITLE", "SOURCE", "VERIFICATION",
        "STATUS", "PRIORITY", "ALLOCATION", "PARENT"
    }
    multi_line_fields = {"STATEMENT", "RATIONALE"}

    with open(filepath, encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.rstrip("\n")

            if line.strip().startswith("[REQUIREMENT]"):
                flush_field()
                if current is not None:
                    requirements.append(current)
                current = Requirement()
                current.source_file = filepath.name
                current_field = ""
                buffer = []
                continue

            if line.strip().startswith("[DOCUMENT]") or line.strip().startswith("[TEXT]"):
                flush_field()
                current_field = ""
                buffer = []
                continue

            # Detect a new field tag on this line
            field_match = re.match(r"^([A-Z_]+):\s*(.*)", line)
            if field_match and current is not None:
                field_name = field_match.group(1)
                field_value = field_match.group(2).strip()
                if field_name in single_line_fields or field_name in multi_line_fields:
                    flush_field()
                    current_field = field_name
                    buffer = [field_value] if field_value else []
                    continue

            # Continuation line for multi-line fields
            if current_field in multi_line_fields and current is not None:
                buffer.append(line)

    # Flush last field and last requirement
    flush_field()
    if current is not None and current.uid:
        requirements.append(current)

    return requirements


def load_all_requirements(req_dir: Path) -> list[Requirement]:
    """Load and return all requirements from all .sdoc files in req_dir."""
    all_reqs = []
    for sdoc_file in sorted(req_dir.glob("*.sdoc")):
        reqs = parse_sdoc_file(sdoc_file)
        all_reqs.extend(reqs)
    return all_reqs


# ---------------------------------------------------------------------------
# Verification matrix loader
# ---------------------------------------------------------------------------

def load_verification_matrix(matrix_path: Path) -> dict[str, dict]:
    """
    Load the verification matrix CSV.
    Returns a dict keyed by UID with columns as sub-keys.
    """
    matrix = {}
    if not matrix_path.exists():
        return matrix
    with open(matrix_path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            uid = row.get("UID", "").strip()
            if uid:
                matrix[uid] = {k: v.strip() for k, v in row.items()}
    return matrix


# ---------------------------------------------------------------------------
# Analysis functions
# ---------------------------------------------------------------------------

def count_by_type_and_status(reqs: list[Requirement]) -> dict:
    """Return counts grouped by req_type and status."""
    counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for req in reqs:
        counts[req.req_type][req.status] += 1
    return dict(counts)


def build_parent_map(reqs: list[Requirement]) -> dict[str, list[str]]:
    """Return dict: parent_uid -> [child_uid, ...]"""
    parent_map: dict[str, list[str]] = defaultdict(list)
    for req in reqs:
        if req.parent:
            parent_map[req.parent].append(req.uid)
    return dict(parent_map)


def check_missing_links(reqs: list[Requirement], uid_set: set[str]) -> list[str]:
    """
    Return a list of warning strings for broken or missing parent links.
    Rules:
    - SYS requirements must have a PARENT pointing to a valid SNE.
    - Subsystem requirements must have a PARENT pointing to a valid SYS.
    - SNE requirements should not have a PARENT (they are the top level).
    """
    warnings = []
    for req in reqs:
        if req.prefix == "SYS":
            if not req.parent:
                warnings.append(f"MISSING PARENT: {req.uid} (SYS requirement has no SNE parent)")
            elif not req.parent.startswith("SNE"):
                warnings.append(
                    f"WRONG PARENT PREFIX: {req.uid} parent is '{req.parent}' — expected SNE-XXX"
                )
            elif req.parent not in uid_set:
                warnings.append(
                    f"BROKEN LINK: {req.uid} parent '{req.parent}' does not exist in the baseline"
                )
        elif req.is_subsystem():
            if not req.parent:
                warnings.append(
                    f"MISSING PARENT: {req.uid} (subsystem requirement has no SYS parent)"
                )
            elif not req.parent.startswith("SYS"):
                warnings.append(
                    f"WRONG PARENT PREFIX: {req.uid} parent is '{req.parent}' — expected SYS-XXX"
                )
            elif req.parent not in uid_set:
                warnings.append(
                    f"BROKEN LINK: {req.uid} parent '{req.parent}' does not exist in the baseline"
                )
    return warnings


def coverage_report(
    reqs: list[Requirement],
    matrix: dict[str, dict],
    parent_map: dict[str, list[str]],
) -> dict:
    """
    For each SYS requirement, report:
    - Whether it has a subsystem allocation (child subsystem requirement)
    - Whether it appears in the verification matrix
    - The verification method and status from the matrix
    """
    report = {}
    sys_reqs = [r for r in reqs if r.prefix == "SYS"]
    for req in sys_reqs:
        children = parent_map.get(req.uid, [])
        subsystem_children = [c for c in children if any(
            c.startswith(p) for p in ("NAV", "SAF", "PIF", "FLT")
        )]
        in_matrix = req.uid in matrix
        matrix_row = matrix.get(req.uid, {})
        report[req.uid] = {
            "title": req.title,
            "priority": req.priority,
            "has_subsystem_allocation": bool(subsystem_children),
            "subsystem_children": subsystem_children,
            "in_verification_matrix": in_matrix,
            "verification_method": matrix_row.get("Verification_Method", "—"),
            "verification_status": matrix_row.get("Status", "—"),
            "test_case_ids": matrix_row.get("Test_Case_IDs", "—"),
        }
    return report


# ---------------------------------------------------------------------------
# Report renderer
# ---------------------------------------------------------------------------

def render_report(
    reqs: list[Requirement],
    matrix: dict[str, dict],
    warnings: list[str],
    type_counts: dict,
    parent_map: dict[str, list[str]],
    cov: dict,
) -> str:
    lines = []
    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")

    lines.append("# ACSS Traceability and Coverage Report")
    lines.append(f"\n_Generated: {now}_\n")
    lines.append("---\n")

    # ── Section 1: Counts ──────────────────────────────────────────────────
    lines.append("## 1. Requirements Count by Type and Status\n")
    total = 0
    for req_type, statuses in sorted(type_counts.items()):
        lines.append(f"### {req_type}")
        lines.append("| Status | Count |")
        lines.append("|---|---|")
        for status, count in sorted(statuses.items()):
            lines.append(f"| {status} | {count} |")
            total += count
        lines.append("")

    lines.append(f"**Total requirements in baseline: {total}**\n")
    lines.append("---\n")

    # ── Section 2: Traceability Summary ────────────────────────────────────
    lines.append("## 2. Traceability Summary\n")
    lines.append("### SNE → SYS Traceability\n")
    lines.append("| SNE UID | Title | Derived SYS Requirements |")
    lines.append("|---|---|---|")
    sne_reqs = [r for r in reqs if r.prefix == "SNE"]
    for sne in sorted(sne_reqs, key=lambda r: r.uid):
        children = parent_map.get(sne.uid, [])
        sys_children = [c for c in children if c.startswith("SYS")]
        child_str = ", ".join(sorted(sys_children)) if sys_children else "_None_"
        lines.append(f"| {sne.uid} | {sne.title} | {child_str} |")
    lines.append("")

    lines.append("### SYS → Subsystem Traceability\n")
    lines.append("| SYS UID | Title | Subsystem Requirements |")
    lines.append("|---|---|---|")
    sys_reqs = [r for r in reqs if r.prefix == "SYS"]
    for sys_req in sorted(sys_reqs, key=lambda r: r.uid):
        children = parent_map.get(sys_req.uid, [])
        sub_children = [c for c in children if any(
            c.startswith(p) for p in ("NAV", "SAF", "PIF", "FLT")
        )]
        child_str = ", ".join(sorted(sub_children)) if sub_children else "_None_"
        lines.append(f"| {sys_req.uid} | {sys_req.title} | {child_str} |")
    lines.append("")
    lines.append("---\n")

    # ── Section 3: Missing-Link Warnings ──────────────────────────────────
    lines.append("## 3. Missing-Link Warnings\n")
    if warnings:
        lines.append(f"**{len(warnings)} warning(s) found:**\n")
        for w in warnings:
            lines.append(f"- {w}")
    else:
        lines.append("**No missing or broken links detected.** All traceability links are valid.\n")
    lines.append("")
    lines.append("---\n")

    # ── Section 4: Verification Coverage ──────────────────────────────────
    lines.append("## 4. Verification Coverage Report\n")
    lines.append(
        "| SYS UID | Title | Priority | Subsystem Allocated | In Matrix | Method | Status | Test Cases |"
    )
    lines.append("|---|---|---|---|---|---|---|---|")

    uncovered = 0
    unallocated = 0
    for uid, data in sorted(cov.items()):
        allocated = "Yes" if data["has_subsystem_allocation"] else "**NO**"
        in_matrix = "Yes" if data["in_verification_matrix"] else "**NO**"
        if not data["has_subsystem_allocation"]:
            unallocated += 1
        if not data["in_verification_matrix"]:
            uncovered += 1
        lines.append(
            f"| {uid} | {data['title']} | {data['priority']} | {allocated} | "
            f"{in_matrix} | {data['verification_method']} | "
            f"{data['verification_status']} | {data['test_case_ids']} |"
        )

    lines.append("")
    lines.append(f"**SYS requirements without subsystem allocation: {unallocated}**")
    lines.append(f"**SYS requirements not in verification matrix: {uncovered}**\n")
    lines.append("---\n")

    # ── Section 5: Full Requirement Index ─────────────────────────────────
    lines.append("## 5. Full Requirement Index\n")
    lines.append("| UID | Type | Title | Status | Priority | Parent | Verification |")
    lines.append("|---|---|---|---|---|---|---|")
    for req in sorted(reqs, key=lambda r: (r.prefix, r.uid)):
        lines.append(
            f"| {req.uid} | {req.prefix} | {req.title} | "
            f"{req.status} | {req.priority or '—'} | "
            f"{req.parent or '—'} | {req.verification or '—'} |"
        )
    lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Build ACSS traceability and coverage report from .sdoc files."
    )
    parser.add_argument(
        "--req-dir",
        default="requirements",
        help="Directory containing .sdoc files (default: requirements/)",
    )
    parser.add_argument(
        "--matrix",
        default="verification/verification-matrix.csv",
        help="Path to verification matrix CSV (default: verification/verification-matrix.csv)",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Write report to this file instead of stdout",
    )
    args = parser.parse_args()

    # Resolve paths relative to script location or CWD
    script_dir = Path(__file__).parent.parent  # repo root
    req_dir = script_dir / args.req_dir
    matrix_path = script_dir / args.matrix

    if not req_dir.exists():
        print(f"ERROR: requirements directory not found: {req_dir}", file=sys.stderr)
        sys.exit(1)

    # Load data
    reqs = load_all_requirements(req_dir)
    if not reqs:
        print("ERROR: No requirements found. Check .sdoc files in the requirements directory.",
              file=sys.stderr)
        sys.exit(1)

    matrix = load_verification_matrix(matrix_path)
    uid_set = {r.uid for r in reqs}

    # Analyse
    type_counts = count_by_type_and_status(reqs)
    parent_map = build_parent_map(reqs)
    warnings = check_missing_links(reqs, uid_set)
    cov = coverage_report(reqs, matrix, parent_map)

    # Render
    report = render_report(reqs, matrix, warnings, type_counts, parent_map, cov)

    if args.output:
        output_path = script_dir / args.output
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"Report written to: {output_path}")
    else:
        print(report)


if __name__ == "__main__":
    main()
