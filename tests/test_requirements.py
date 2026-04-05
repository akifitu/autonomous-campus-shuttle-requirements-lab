"""
test_requirements.py
Autonomous Campus Shuttle Requirements Lab

Pytest test suite validating:
  - Requirements parse without errors
  - ID conventions and uniqueness
  - Traceability completeness
  - Quality check behavior (smoke tests)
  - Traceability matrix integrity
  - Test case validity
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import pytest
import yaml

# Ensure src/ is on the path
SRC_DIR = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(SRC_DIR))

REPO_ROOT = Path(__file__).parent.parent
REQ_DIR = REPO_ROOT / "requirements"
VER_DIR = REPO_ROOT / "verification"

from quality_checker import QualityChecker
from requirement_parser import RequirementParser, RequirementsDatabase
from traceability_builder import TraceabilityBuilder


# ── Fixtures ──────────────────────────────────────────────────────────────────


@pytest.fixture(scope="session")
def parser() -> RequirementParser:
    return RequirementParser(REQ_DIR)


@pytest.fixture(scope="session")
def db(parser: RequirementParser) -> RequirementsDatabase:
    return parser.parse_all()


@pytest.fixture(scope="session")
def quality_report(db: RequirementsDatabase):
    checker = QualityChecker(db)
    return checker.run_all_checks()


@pytest.fixture(scope="session")
def traceability_matrix(db: RequirementsDatabase):
    builder = TraceabilityBuilder(db, VER_DIR / "test_cases.yaml")
    return builder.build()


@pytest.fixture(scope="session")
def trace_builder(db: RequirementsDatabase):
    return TraceabilityBuilder(db, VER_DIR / "test_cases.yaml")


# ── Test: YAML File Existence ─────────────────────────────────────────────────


class TestFileExistence:
    """Verify all required files are present."""

    def test_stakeholder_needs_file_exists(self):
        assert (REQ_DIR / "stakeholder_needs.yaml").exists(), \
            "stakeholder_needs.yaml not found in requirements/"

    def test_system_requirements_file_exists(self):
        assert (REQ_DIR / "system_requirements.yaml").exists(), \
            "system_requirements.yaml not found in requirements/"

    def test_subsystem_requirements_file_exists(self):
        assert (REQ_DIR / "subsystem_requirements.yaml").exists(), \
            "subsystem_requirements.yaml not found in requirements/"

    def test_requirement_index_csv_exists(self):
        assert (REQ_DIR / "requirement_index.csv").exists(), \
            "requirement_index.csv not found in requirements/"

    def test_test_cases_file_exists(self):
        assert (VER_DIR / "test_cases.yaml").exists(), \
            "test_cases.yaml not found in verification/"

    def test_traceability_matrix_csv_exists(self):
        assert (VER_DIR / "traceability_matrix.csv").exists(), \
            "traceability_matrix.csv not found in verification/"


# ── Test: Parsing ─────────────────────────────────────────────────────────────


class TestParsing:
    """Verify requirements parse without errors."""

    def test_no_parse_errors(self, parser: RequirementParser, db: RequirementsDatabase):
        assert parser.parse_errors == [], \
            f"Parser produced errors:\n" + "\n".join(parser.parse_errors)

    def test_stakeholder_needs_count(self, db: RequirementsDatabase):
        assert len(db.stakeholder_needs) == 10, \
            f"Expected 10 stakeholder needs, got {len(db.stakeholder_needs)}"

    def test_system_requirements_count(self, db: RequirementsDatabase):
        assert len(db.system_requirements) == 20, \
            f"Expected 20 system requirements, got {len(db.system_requirements)}"

    def test_subsystem_requirements_count(self, db: RequirementsDatabase):
        assert len(db.subsystem_requirements) == 18, \
            f"Expected 18 subsystem requirements, got {len(db.subsystem_requirements)}"

    def test_total_requirements_count(self, db: RequirementsDatabase):
        assert db.total_count == 48, \
            f"Expected 48 total requirements, got {db.total_count}"

    def test_all_sn_have_ids(self, db: RequirementsDatabase):
        for sn in db.stakeholder_needs:
            assert sn.id, f"Stakeholder need missing id: {sn}"

    def test_all_sr_have_ids(self, db: RequirementsDatabase):
        for sr in db.system_requirements:
            assert sr.id, f"System requirement missing id: {sr}"

    def test_all_sub_have_ids(self, db: RequirementsDatabase):
        for sub in db.subsystem_requirements:
            assert sub.id, f"Subsystem requirement missing id: {sub}"


# ── Test: ID Conventions ──────────────────────────────────────────────────────


class TestIDConventions:
    """Verify requirement IDs follow defined naming conventions."""

    def test_sn_ids_follow_convention(self, db: RequirementsDatabase):
        for sn in db.stakeholder_needs:
            assert sn.id.startswith("SN-"), \
                f"Stakeholder need ID '{sn.id}' does not start with 'SN-'"
            numeric = sn.id.split("-")[1]
            assert numeric.isdigit(), f"Non-numeric suffix in SN ID: {sn.id}"

    def test_sr_ids_follow_convention(self, db: RequirementsDatabase):
        for sr in db.system_requirements:
            assert sr.id.startswith("SR-"), \
                f"System requirement ID '{sr.id}' does not start with 'SR-'"
            numeric = sr.id.split("-")[1]
            assert numeric.isdigit(), f"Non-numeric suffix in SR ID: {sr.id}"

    def test_sub_ids_follow_convention(self, db: RequirementsDatabase):
        for sub in db.subsystem_requirements:
            assert sub.id.startswith("SUB-"), \
                f"Subsystem requirement ID '{sub.id}' does not start with 'SUB-'"
            numeric = sub.id.split("-")[1]
            assert numeric.isdigit(), f"Non-numeric suffix in SUB ID: {sub.id}"

    def test_sn_ids_are_unique(self, db: RequirementsDatabase):
        ids = [sn.id for sn in db.stakeholder_needs]
        assert len(ids) == len(set(ids)), \
            f"Duplicate SN IDs found: {[i for i in ids if ids.count(i) > 1]}"

    def test_sr_ids_are_unique(self, db: RequirementsDatabase):
        ids = [sr.id for sr in db.system_requirements]
        assert len(ids) == len(set(ids)), \
            f"Duplicate SR IDs found: {[i for i in ids if ids.count(i) > 1]}"

    def test_sub_ids_are_unique(self, db: RequirementsDatabase):
        ids = [sub.id for sub in db.subsystem_requirements]
        assert len(ids) == len(set(ids)), \
            f"Duplicate SUB IDs found: {[i for i in ids if ids.count(i) > 1]}"

    def test_all_ids_globally_unique(self, db: RequirementsDatabase):
        all_ids = [req.id for req in db.all_requirements]
        assert len(all_ids) == len(set(all_ids)), \
            f"Global duplicate requirement IDs: {[i for i in all_ids if all_ids.count(i) > 1]}"


# ── Test: Priority Values ─────────────────────────────────────────────────────


class TestPriorityValues:
    """Verify all requirements have valid priority values."""

    VALID_PRIORITIES = {"Critical", "High", "Medium", "Low"}

    def test_sr_priorities_valid(self, db: RequirementsDatabase):
        for sr in db.system_requirements:
            assert sr.priority in self.VALID_PRIORITIES, \
                f"[{sr.id}] Invalid priority: '{sr.priority}'"

    def test_sub_priorities_valid(self, db: RequirementsDatabase):
        for sub in db.subsystem_requirements:
            assert sub.priority in self.VALID_PRIORITIES, \
                f"[{sub.id}] Invalid priority: '{sub.priority}'"

    def test_sn_priorities_valid(self, db: RequirementsDatabase):
        for sn in db.stakeholder_needs:
            assert sn.priority in self.VALID_PRIORITIES, \
                f"[{sn.id}] Invalid priority: '{sn.priority}'"


# ── Test: Verification Methods ────────────────────────────────────────────────


class TestVerificationMethods:
    """Verify all requirements have valid verification methods."""

    VALID_METHODS = {"Test", "Demonstration", "Inspection", "Analysis"}

    def test_all_sr_have_verification_method(self, db: RequirementsDatabase):
        for sr in db.system_requirements:
            assert sr.verification_method and sr.verification_method != "Unknown", \
                f"[{sr.id}] Missing or unknown verification method"

    def test_all_sub_have_verification_method(self, db: RequirementsDatabase):
        for sub in db.subsystem_requirements:
            assert sub.verification_method and sub.verification_method != "Unknown", \
                f"[{sub.id}] Missing or unknown verification method"

    def test_sr_verification_methods_are_valid(self, db: RequirementsDatabase):
        for sr in db.system_requirements:
            assert sr.verification_method in self.VALID_METHODS, \
                f"[{sr.id}] Invalid verification method: '{sr.verification_method}'"

    def test_sub_verification_methods_are_valid(self, db: RequirementsDatabase):
        for sub in db.subsystem_requirements:
            assert sub.verification_method in self.VALID_METHODS, \
                f"[{sub.id}] Invalid verification method: '{sub.verification_method}'"


# ── Test: Traceability ────────────────────────────────────────────────────────


class TestTraceability:
    """Verify upward traceability is complete."""

    def test_all_sr_trace_to_sn(self, db: RequirementsDatabase):
        sn_ids = {sn.id for sn in db.stakeholder_needs}
        for sr in db.system_requirements:
            assert sr.traces_to, f"[{sr.id}] has no traces_to entries"
            valid_traces = [t for t in sr.traces_to if t in sn_ids]
            assert valid_traces, \
                f"[{sr.id}] traces_to {sr.traces_to} but none of these SN IDs exist in stakeholder_needs.yaml"

    def test_all_sub_trace_to_sr(self, db: RequirementsDatabase):
        sr_ids = {sr.id for sr in db.system_requirements}
        for sub in db.subsystem_requirements:
            assert sub.traces_to, f"[{sub.id}] has no traces_to entries"
            valid_traces = [t for t in sub.traces_to if t in sr_ids]
            assert valid_traces, \
                f"[{sub.id}] traces_to {sub.traces_to} but none of these SR IDs exist in system_requirements.yaml"

    def test_every_sn_has_at_least_one_sr(self, db: RequirementsDatabase):
        """Every stakeholder need must be addressed by at least one system requirement."""
        sn_ids_with_sr: set[str] = set()
        for sr in db.system_requirements:
            for sn_id in sr.traces_to:
                sn_ids_with_sr.add(sn_id)
        for sn in db.stakeholder_needs:
            assert sn.id in sn_ids_with_sr, \
                f"[{sn.id}] '{sn.title}' has no system requirements allocated to it"

    def test_every_sr_has_at_least_one_sub_or_is_allocated(self, db: RequirementsDatabase):
        """Every system requirement should have either a subsystem requirement or direct allocation."""
        sr_ids_with_sub: set[str] = set()
        for sub in db.subsystem_requirements:
            for sr_id in sub.traces_to:
                sr_ids_with_sub.add(sr_id)
        # Some SRs may be directly verifiable without subsystem allocation
        # Just check that allocated_to is non-empty for those without sub reqs
        for sr in db.system_requirements:
            if sr.id not in sr_ids_with_sub:
                assert sr.allocated_to, \
                    f"[{sr.id}] has no subsystem requirements and no allocation"


# ── Test: Traceability Matrix Builder ─────────────────────────────────────────


class TestTraceabilityMatrix:
    """Verify the traceability matrix builder produces correct outputs."""

    def test_matrix_builds_without_warnings(
        self, traceability_matrix, trace_builder: TraceabilityBuilder
    ):
        # Some warnings about untested requirements are acceptable;
        # but unknown requirement references in test cases are not
        unknown = traceability_matrix.unknown_tc_reqs
        assert unknown == [], \
            f"Test cases reference unknown requirement IDs: {unknown}"

    def test_all_critical_sr_have_test_coverage(
        self, db: RequirementsDatabase, traceability_matrix
    ):
        """All Critical-priority system requirements must have at least one test case or
        use Inspection/Analysis verification (which don't require test cases)."""
        for sr in db.system_requirements:
            if sr.priority == "Critical":
                has_tc = sr.id in traceability_matrix.sr_to_tc
                is_inspection_or_analysis = sr.verification_method in {"Inspection", "Analysis"}
                assert has_tc or is_inspection_or_analysis, \
                    f"[{sr.id}] is Critical priority with method '{sr.verification_method}' but has no test cases"

    def test_sn_to_sr_map_covers_all_sn(
        self, db: RequirementsDatabase, traceability_matrix
    ):
        for sn in db.stakeholder_needs:
            assert sn.id in traceability_matrix.sn_to_sr, \
                f"Stakeholder need {sn.id} has no system requirements in forward trace map"

    def test_no_orphaned_system_requirements(self, traceability_matrix):
        assert traceability_matrix.orphaned_sr == [], \
            f"Orphaned system requirements found: {traceability_matrix.orphaned_sr}"

    def test_no_orphaned_subsystem_requirements(self, traceability_matrix):
        assert traceability_matrix.orphaned_sub == [], \
            f"Orphaned subsystem requirements found: {traceability_matrix.orphaned_sub}"


# ── Test: Quality Checker ─────────────────────────────────────────────────────


class TestQualityChecker:
    """Verify quality checker behavior and that critical requirements pass checks."""

    def test_quality_check_runs_without_exception(self, quality_report):
        assert quality_report is not None

    def test_no_missing_verification_methods(self, quality_report):
        missing_vm_errors = [
            i for i in quality_report.errors
            if i.issue_type == "MISSING_VERIFICATION_METHOD"
        ]
        assert missing_vm_errors == [], \
            f"Requirements with missing verification methods:\n" + \
            "\n".join(str(i) for i in missing_vm_errors)

    def test_no_missing_parent_traces(self, quality_report):
        missing_trace_errors = [
            i for i in quality_report.errors
            if i.issue_type == "MISSING_PARENT_TRACE"
        ]
        assert missing_trace_errors == [], \
            f"Requirements with missing parent traces:\n" + \
            "\n".join(str(i) for i in missing_trace_errors)

    def test_quality_check_passes_overall(self, quality_report):
        """The quality check should pass (zero errors)."""
        assert quality_report.passed, \
            f"Quality check failed with {len(quality_report.errors)} error(s):\n" + \
            "\n".join(str(e) for e in quality_report.errors)

    def test_ambiguous_language_detection(self, db: RequirementsDatabase):
        """Verify quality checker correctly detects known ambiguous terms."""
        from requirement_parser import SystemRequirement
        from quality_checker import QualityChecker

        # Create a synthetic requirement with ambiguous language
        synthetic_db_mock = type('DB', (), {
            'stakeholder_needs': [],
            'system_requirements': [
                SystemRequirement(
                    id="SR-TEST-AMBI",
                    title="Synthetic Ambiguous Requirement",
                    text="The system shall provide adequate response time and sufficient bandwidth.",
                    rationale="Test rationale for ambiguity detection.",
                    traces_to=["SN-001"],
                    verification_method="Test",
                    priority="High",
                    allocated_to=["Navigation"],
                    acceptance_criteria="The system shall be verified.",
                )
            ],
            'subsystem_requirements': [],
            'all_requirements': [],
        })()
        synthetic_db_mock.all_requirements = (
            synthetic_db_mock.system_requirements + synthetic_db_mock.subsystem_requirements
        )

        checker = QualityChecker(synthetic_db_mock)
        report = checker.run_all_checks()
        ambiguous_issues = [i for i in report.issues if i.issue_type == "AMBIGUOUS_LANGUAGE"]
        assert len(ambiguous_issues) >= 2, \
            f"Expected at least 2 AMBIGUOUS_LANGUAGE issues for 'adequate' and 'sufficient', got {len(ambiguous_issues)}"

    def test_compound_requirement_detection(self, db: RequirementsDatabase):
        """Verify quality checker correctly detects compound requirements."""
        from requirement_parser import SystemRequirement
        from quality_checker import QualityChecker

        synthetic_db_mock = type('DB', (), {
            'stakeholder_needs': [],
            'system_requirements': [
                SystemRequirement(
                    id="SR-TEST-COMP",
                    title="Synthetic Compound Requirement",
                    text="The system shall detect obstacles and shall stop the vehicle and shall notify the operator.",
                    rationale="Test rationale for compound detection.",
                    traces_to=["SN-001"],
                    verification_method="Test",
                    priority="High",
                    allocated_to=["Safety_Monitor"],
                    acceptance_criteria="Vehicle stops within 5 m.",
                )
            ],
            'subsystem_requirements': [],
            'all_requirements': [],
        })()
        synthetic_db_mock.all_requirements = (
            synthetic_db_mock.system_requirements + synthetic_db_mock.subsystem_requirements
        )

        checker = QualityChecker(synthetic_db_mock)
        report = checker.run_all_checks()
        compound_issues = [i for i in report.issues if i.issue_type == "COMPOUND_REQUIREMENT"]
        assert len(compound_issues) >= 1, \
            f"Expected at least 1 COMPOUND_REQUIREMENT issue, got {len(compound_issues)}"


# ── Test: Test Cases ──────────────────────────────────────────────────────────


class TestTestCases:
    """Verify test case file validity."""

    @pytest.fixture(scope="class")
    def raw_test_cases(self):
        tc_file = VER_DIR / "test_cases.yaml"
        with open(tc_file, encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return data.get("test_cases", [])

    def test_test_cases_file_has_entries(self, raw_test_cases):
        assert len(raw_test_cases) > 0, "test_cases.yaml has no test case entries"

    def test_all_test_cases_have_ids(self, raw_test_cases):
        for tc in raw_test_cases:
            assert "id" in tc and tc["id"], f"Test case missing id: {tc}"

    def test_all_test_cases_have_requirement_ids(self, raw_test_cases):
        for tc in raw_test_cases:
            assert "requirement_ids" in tc and tc["requirement_ids"], \
                f"Test case {tc.get('id', '?')} missing requirement_ids"

    def test_test_case_ids_are_unique(self, raw_test_cases):
        ids = [tc["id"] for tc in raw_test_cases]
        assert len(ids) == len(set(ids)), \
            f"Duplicate test case IDs: {[i for i in ids if ids.count(i) > 1]}"

    def test_all_test_cases_have_procedures(self, raw_test_cases):
        for tc in raw_test_cases:
            assert "procedure" in tc and len(tc["procedure"]) > 0, \
                f"Test case {tc.get('id', '?')} has no procedure steps"

    def test_test_cases_reference_known_requirements(
        self, raw_test_cases, db: RequirementsDatabase
    ):
        all_req_ids = {req.id for req in db.all_requirements}
        for tc in raw_test_cases:
            for req_id in tc.get("requirement_ids", []):
                assert req_id in all_req_ids, \
                    f"Test case {tc['id']} references unknown requirement ID: {req_id}"


# ── Test: Index CSV ───────────────────────────────────────────────────────────


class TestIndexCSV:
    """Verify the requirement_index.csv is complete and consistent."""

    @pytest.fixture(scope="class")
    def index_rows(self):
        csv_path = REQ_DIR / "requirement_index.csv"
        rows = []
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append({k: v.strip() for k, v in row.items()})
        return rows

    def test_index_has_required_columns(self, index_rows):
        required_columns = {"id", "type", "title", "priority", "verification_method"}
        if index_rows:
            actual_columns = set(index_rows[0].keys())
            missing = required_columns - actual_columns
            assert not missing, f"Index CSV missing columns: {missing}"

    def test_index_row_count_matches_requirements(
        self, index_rows, db: RequirementsDatabase
    ):
        assert len(index_rows) == db.total_count, \
            f"Index CSV has {len(index_rows)} rows but db has {db.total_count} requirements"

    def test_index_ids_match_parsed_requirements(
        self, index_rows, db: RequirementsDatabase
    ):
        csv_ids = {row["id"] for row in index_rows}
        db_ids = {req.id for req in db.all_requirements}
        missing_from_csv = db_ids - csv_ids
        extra_in_csv = csv_ids - db_ids
        assert not missing_from_csv, f"IDs in YAML but missing from index CSV: {missing_from_csv}"
        assert not extra_in_csv, f"IDs in index CSV but missing from YAML: {extra_in_csv}"
