"""
requirement_parser.py
Autonomous Campus Shuttle Requirements Lab

Parses YAML requirement files into structured Python objects.
Supports stakeholder needs, system requirements, and subsystem requirements.
"""

from __future__ import annotations

import csv
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import yaml


# ── Data Classes ──────────────────────────────────────────────────────────────


@dataclass
class StakeholderNeed:
    id: str
    title: str
    text: str
    rationale: str
    source_stakeholder: list[str]
    priority: str
    category: str

    def __post_init__(self) -> None:
        self.text = self.text.strip()
        self.rationale = self.rationale.strip()


@dataclass
class SystemRequirement:
    id: str
    title: str
    text: str
    rationale: str
    traces_to: list[str]
    verification_method: str
    priority: str
    allocated_to: list[str]
    acceptance_criteria: str = ""

    def __post_init__(self) -> None:
        self.text = self.text.strip()
        self.rationale = self.rationale.strip()
        self.acceptance_criteria = self.acceptance_criteria.strip()
        # Normalize allocated_to to always be a list
        if isinstance(self.allocated_to, str):
            self.allocated_to = [self.allocated_to]


@dataclass
class SubsystemRequirement:
    id: str
    title: str
    subsystem: str
    text: str
    rationale: str
    traces_to: list[str]
    verification_method: str
    priority: str
    allocated_to: str
    acceptance_criteria: str = ""

    def __post_init__(self) -> None:
        self.text = self.text.strip()
        self.rationale = self.rationale.strip()
        self.acceptance_criteria = self.acceptance_criteria.strip()


@dataclass
class RequirementsDatabase:
    """Aggregated view of all parsed requirements."""

    stakeholder_needs: list[StakeholderNeed] = field(default_factory=list)
    system_requirements: list[SystemRequirement] = field(default_factory=list)
    subsystem_requirements: list[SubsystemRequirement] = field(default_factory=list)

    # Lookup indices built after loading
    _sn_index: dict[str, StakeholderNeed] = field(default_factory=dict, repr=False)
    _sr_index: dict[str, SystemRequirement] = field(default_factory=dict, repr=False)
    _sub_index: dict[str, SubsystemRequirement] = field(default_factory=dict, repr=False)

    def build_indices(self) -> None:
        """Build id → requirement lookup dictionaries."""
        self._sn_index = {sn.id: sn for sn in self.stakeholder_needs}
        self._sr_index = {sr.id: sr for sr in self.system_requirements}
        self._sub_index = {sub.id: sub for sub in self.subsystem_requirements}

    def get_by_id(self, req_id: str) -> Optional[StakeholderNeed | SystemRequirement | SubsystemRequirement]:
        return (
            self._sn_index.get(req_id)
            or self._sr_index.get(req_id)
            or self._sub_index.get(req_id)
        )

    @property
    def all_requirements(self) -> list:
        return self.stakeholder_needs + self.system_requirements + self.subsystem_requirements

    @property
    def total_count(self) -> int:
        return len(self.all_requirements)

    def summary(self) -> dict:
        return {
            "stakeholder_needs": len(self.stakeholder_needs),
            "system_requirements": len(self.system_requirements),
            "subsystem_requirements": len(self.subsystem_requirements),
            "total": self.total_count,
            "by_priority": self._count_by_priority(),
            "by_verification_method": self._count_by_verification_method(),
            "by_subsystem": self._count_by_subsystem(),
        }

    def _count_by_priority(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for req in self.system_requirements + self.subsystem_requirements:
            priority = getattr(req, "priority", "Unknown")
            counts[priority] = counts.get(priority, 0) + 1
        return counts

    def _count_by_verification_method(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for req in self.system_requirements + self.subsystem_requirements:
            method = getattr(req, "verification_method", "Unknown")
            counts[method] = counts.get(method, 0) + 1
        return counts

    def _count_by_subsystem(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for sub in self.subsystem_requirements:
            subsystem = sub.subsystem
            counts[subsystem] = counts.get(subsystem, 0) + 1
        return counts


# ── Parser ────────────────────────────────────────────────────────────────────


class RequirementParser:
    """
    Parses YAML requirement files for the Autonomous Campus Shuttle System.

    Usage:
        parser = RequirementParser(requirements_dir="requirements/")
        db = parser.parse_all()
    """

    VALID_PRIORITIES = {"Critical", "High", "Medium", "Low"}
    VALID_VERIFICATION_METHODS = {"Test", "Demonstration", "Inspection", "Analysis"}

    def __init__(self, requirements_dir: str | Path) -> None:
        self.requirements_dir = Path(requirements_dir)
        self._parse_errors: list[str] = []
        self._parse_warnings: list[str] = []

    # ── Public API ────────────────────────────────────────────────────────────

    def parse_all(self) -> RequirementsDatabase:
        """Parse all three requirement YAML files and return an aggregated database."""
        db = RequirementsDatabase()

        sn_file = self.requirements_dir / "stakeholder_needs.yaml"
        sr_file = self.requirements_dir / "system_requirements.yaml"
        sub_file = self.requirements_dir / "subsystem_requirements.yaml"

        if sn_file.exists():
            db.stakeholder_needs = self._parse_stakeholder_needs(sn_file)
        else:
            self._parse_errors.append(f"Stakeholder needs file not found: {sn_file}")

        if sr_file.exists():
            db.system_requirements = self._parse_system_requirements(sr_file)
        else:
            self._parse_errors.append(f"System requirements file not found: {sr_file}")

        if sub_file.exists():
            db.subsystem_requirements = self._parse_subsystem_requirements(sub_file)
        else:
            self._parse_errors.append(f"Subsystem requirements file not found: {sub_file}")

        db.build_indices()
        return db

    def parse_index_csv(self, csv_path: str | Path) -> list[dict]:
        """Parse the requirement_index.csv file into a list of dicts."""
        csv_path = Path(csv_path)
        rows = []
        if not csv_path.exists():
            self._parse_errors.append(f"Index CSV not found: {csv_path}")
            return rows

        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Strip whitespace from all values
                rows.append({k: v.strip() for k, v in row.items()})
        return rows

    @property
    def parse_errors(self) -> list[str]:
        return list(self._parse_errors)

    @property
    def parse_warnings(self) -> list[str]:
        return list(self._parse_warnings)

    # ── Internal Parsers ──────────────────────────────────────────────────────

    def _load_yaml(self, path: Path) -> dict:
        with open(path, encoding="utf-8") as f:
            return yaml.safe_load(f)

    def _parse_stakeholder_needs(self, path: Path) -> list[StakeholderNeed]:
        data = self._load_yaml(path)
        needs = []
        for raw in data.get("stakeholder_needs", []):
            try:
                sn = StakeholderNeed(
                    id=raw["id"],
                    title=raw["title"],
                    text=raw["text"],
                    rationale=raw["rationale"],
                    source_stakeholder=self._as_list(raw.get("source_stakeholder", [])),
                    priority=raw.get("priority", "Unknown"),
                    category=raw.get("category", "Uncategorized"),
                )
                self._validate_priority(sn.id, sn.priority)
                needs.append(sn)
            except (KeyError, TypeError) as exc:
                self._parse_errors.append(f"Error parsing stakeholder need {raw.get('id', '?')}: {exc}")
        return needs

    def _parse_system_requirements(self, path: Path) -> list[SystemRequirement]:
        data = self._load_yaml(path)
        reqs = []
        for raw in data.get("system_requirements", []):
            try:
                sr = SystemRequirement(
                    id=raw["id"],
                    title=raw["title"],
                    text=raw["text"],
                    rationale=raw.get("rationale", ""),
                    traces_to=self._as_list(raw.get("traces_to", [])),
                    verification_method=raw.get("verification_method", "Unknown"),
                    priority=raw.get("priority", "Unknown"),
                    allocated_to=self._as_list(raw.get("allocated_to", [])),
                    acceptance_criteria=raw.get("acceptance_criteria", ""),
                )
                self._validate_priority(sr.id, sr.priority)
                self._validate_verification_method(sr.id, sr.verification_method)
                self._validate_traces(sr.id, sr.traces_to, prefix="SN-")
                reqs.append(sr)
            except (KeyError, TypeError) as exc:
                self._parse_errors.append(f"Error parsing system requirement {raw.get('id', '?')}: {exc}")
        return reqs

    def _parse_subsystem_requirements(self, path: Path) -> list[SubsystemRequirement]:
        data = self._load_yaml(path)
        reqs = []
        for raw in data.get("subsystem_requirements", []):
            try:
                sub = SubsystemRequirement(
                    id=raw["id"],
                    title=raw["title"],
                    subsystem=raw.get("subsystem", "Unknown"),
                    text=raw["text"],
                    rationale=raw.get("rationale", ""),
                    traces_to=self._as_list(raw.get("traces_to", [])),
                    verification_method=raw.get("verification_method", "Unknown"),
                    priority=raw.get("priority", "Unknown"),
                    allocated_to=raw.get("allocated_to", "Unknown"),
                    acceptance_criteria=raw.get("acceptance_criteria", ""),
                )
                self._validate_priority(sub.id, sub.priority)
                self._validate_verification_method(sub.id, sub.verification_method)
                self._validate_traces(sub.id, sub.traces_to, prefix="SR-")
                reqs.append(sub)
            except (KeyError, TypeError) as exc:
                self._parse_errors.append(
                    f"Error parsing subsystem requirement {raw.get('id', '?')}: {exc}"
                )
        return reqs

    # ── Validation Helpers ────────────────────────────────────────────────────

    def _validate_priority(self, req_id: str, priority: str) -> None:
        if priority not in self.VALID_PRIORITIES:
            self._parse_warnings.append(
                f"[{req_id}] Unexpected priority value: '{priority}'. "
                f"Expected one of {sorted(self.VALID_PRIORITIES)}"
            )

    def _validate_verification_method(self, req_id: str, method: str) -> None:
        if method not in self.VALID_VERIFICATION_METHODS:
            self._parse_warnings.append(
                f"[{req_id}] Unexpected verification method: '{method}'. "
                f"Expected one of {sorted(self.VALID_VERIFICATION_METHODS)}"
            )

    def _validate_traces(self, req_id: str, traces: list[str], prefix: str) -> None:
        if not traces:
            self._parse_warnings.append(
                f"[{req_id}] No traces_to entries found. Requirement may be orphaned."
            )
        for trace in traces:
            if not trace.startswith(prefix):
                self._parse_warnings.append(
                    f"[{req_id}] Trace '{trace}' does not start with expected prefix '{prefix}'."
                )

    @staticmethod
    def _as_list(value) -> list:
        """Normalize a YAML value to a Python list."""
        if isinstance(value, list):
            return value
        if isinstance(value, str):
            return [v.strip() for v in value.split(",") if v.strip()]
        return []


# ── CLI Entry Point ───────────────────────────────────────────────────────────


def main() -> None:
    import json

    repo_root = Path(__file__).parent.parent
    requirements_dir = repo_root / "requirements"

    print("Autonomous Campus Shuttle — Requirement Parser")
    print("=" * 60)

    parser = RequirementParser(requirements_dir)
    db = parser.parse_all()

    # Print summary
    summary = db.summary()
    print(f"\nRequirement Counts:")
    print(f"  Stakeholder Needs  : {summary['stakeholder_needs']}")
    print(f"  System Requirements: {summary['system_requirements']}")
    print(f"  Subsystem Reqs     : {summary['subsystem_requirements']}")
    print(f"  Total              : {summary['total']}")

    print(f"\nBy Priority:")
    for priority, count in sorted(summary["by_priority"].items()):
        print(f"  {priority:10}: {count}")

    print(f"\nBy Verification Method:")
    for method, count in sorted(summary["by_verification_method"].items()):
        print(f"  {method:15}: {count}")

    print(f"\nBy Subsystem:")
    for subsystem, count in sorted(summary["by_subsystem"].items()):
        print(f"  {subsystem:25}: {count}")

    # Report errors and warnings
    if parser.parse_errors:
        print(f"\nErrors ({len(parser.parse_errors)}):")
        for err in parser.parse_errors:
            print(f"  ERROR: {err}")

    if parser.parse_warnings:
        print(f"\nWarnings ({len(parser.parse_warnings)}):")
        for warn in parser.parse_warnings:
            print(f"  WARN:  {warn}")

    if not parser.parse_errors and not parser.parse_warnings:
        print("\nAll requirements parsed successfully with no errors or warnings.")


if __name__ == "__main__":
    main()
