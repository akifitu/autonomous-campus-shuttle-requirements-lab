"""
report_generator.py
Autonomous Campus Shuttle Requirements Lab

Generates a comprehensive HTML requirements report from parsed requirements,
quality check results, and traceability data.

Uses Jinja2 for templating to produce a self-contained, styled HTML file.
"""

from __future__ import annotations

import json
import re
import sys
from datetime import datetime
from pathlib import Path

import jinja2

from quality_checker import QualityChecker, QualityReport
from requirement_parser import RequirementParser, RequirementsDatabase
from traceability_builder import TraceabilityBuilder, TraceabilityMatrix


# ── HTML Template ─────────────────────────────────────────────────────────────


HTML_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{{ title }}</title>
<style>
  :root {
    --primary:   #1a3a5c;
    --secondary: #2d6ca2;
    --accent:    #4a9eda;
    --success:   #2e7d32;
    --warning:   #e65100;
    --danger:    #b71c1c;
    --light:     #f0f4f8;
    --text:      #1a1a2e;
    --border:    #ccd6e0;
  }

  * { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    font-size: 14px;
    color: var(--text);
    background: #f7f9fc;
    line-height: 1.5;
  }

  header {
    background: var(--primary);
    color: #fff;
    padding: 24px 32px;
  }
  header h1 { font-size: 1.6rem; font-weight: 700; margin-bottom: 4px; }
  header .meta { font-size: 0.85rem; opacity: 0.8; }

  nav {
    background: var(--secondary);
    padding: 0 32px;
    display: flex;
    gap: 4px;
  }
  nav a {
    color: rgba(255,255,255,0.85);
    text-decoration: none;
    padding: 10px 14px;
    font-size: 0.85rem;
    border-bottom: 3px solid transparent;
    display: inline-block;
  }
  nav a:hover { color: #fff; border-bottom-color: var(--accent); }

  main { max-width: 1400px; margin: 0 auto; padding: 32px 24px; }

  section { margin-bottom: 48px; }
  section h2 {
    font-size: 1.2rem;
    color: var(--primary);
    border-bottom: 2px solid var(--accent);
    padding-bottom: 6px;
    margin-bottom: 20px;
  }
  section h3 { font-size: 1rem; color: var(--secondary); margin: 16px 0 8px; }

  /* Metric Cards */
  .metric-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 16px;
    margin-bottom: 24px;
  }
  .metric-card {
    background: #fff;
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 16px;
    text-align: center;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06);
  }
  .metric-card .value { font-size: 2rem; font-weight: 700; color: var(--secondary); }
  .metric-card .label { font-size: 0.78rem; color: #555; margin-top: 4px; text-transform: uppercase; letter-spacing: 0.04em; }
  .metric-card.critical .value { color: var(--danger); }
  .metric-card.success .value { color: var(--success); }
  .metric-card.warning .value { color: var(--warning); }

  /* Status Badges */
  .badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 12px;
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.03em;
  }
  .badge-critical  { background: #fce4ec; color: var(--danger); }
  .badge-high      { background: #fff3e0; color: #bf360c; }
  .badge-medium    { background: #e8f5e9; color: #1b5e20; }
  .badge-low       { background: #e3f2fd; color: #0d47a1; }
  .badge-test      { background: #e8eaf6; color: #283593; }
  .badge-demo      { background: #e0f2f1; color: #004d40; }
  .badge-insp      { background: #fff8e1; color: #f57f17; }
  .badge-analysis  { background: #f3e5f5; color: #4a148c; }
  .badge-pass      { background: #e8f5e9; color: var(--success); }
  .badge-fail      { background: #fce4ec; color: var(--danger); }
  .badge-error     { background: #fce4ec; color: var(--danger); }
  .badge-warning   { background: #fff3e0; color: var(--warning); }
  .badge-info      { background: #e3f2fd; color: #1565c0; }

  /* Tables */
  .table-wrap { overflow-x: auto; }
  table {
    width: 100%;
    border-collapse: collapse;
    background: #fff;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06);
    font-size: 0.83rem;
  }
  th {
    background: var(--primary);
    color: #fff;
    text-align: left;
    padding: 10px 12px;
    font-weight: 600;
    white-space: nowrap;
  }
  td { padding: 9px 12px; border-bottom: 1px solid var(--border); vertical-align: top; }
  tr:last-child td { border-bottom: none; }
  tr:hover td { background: var(--light); }

  /* Requirement Cards */
  .req-card {
    background: #fff;
    border: 1px solid var(--border);
    border-left: 4px solid var(--accent);
    border-radius: 6px;
    padding: 16px;
    margin-bottom: 12px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
  }
  .req-card.critical-border { border-left-color: var(--danger); }
  .req-card.high-border     { border-left-color: var(--warning); }
  .req-card.medium-border   { border-left-color: #43a047; }

  .req-header {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 8px;
    flex-wrap: wrap;
  }
  .req-id { font-weight: 700; color: var(--primary); font-size: 0.9rem; }
  .req-title { font-weight: 600; color: var(--text); }
  .req-text { color: #333; margin-bottom: 8px; line-height: 1.6; }
  .req-meta { display: flex; gap: 12px; flex-wrap: wrap; font-size: 0.8rem; color: #555; margin-top: 6px; }
  .req-traces { font-size: 0.8rem; color: var(--secondary); margin-top: 4px; }

  .req-details { margin-top: 10px; border-top: 1px solid var(--border); padding-top: 10px; }
  .req-details summary { cursor: pointer; font-size: 0.82rem; color: var(--secondary); font-weight: 600; }
  .req-details-body { margin-top: 8px; font-size: 0.82rem; color: #333; }
  .req-details-body p { margin-bottom: 6px; }
  .req-details-body strong { color: var(--primary); }

  /* Quality Issues */
  .issue-row-error td { background: #fff5f5; }
  .issue-row-warning td { background: #fffdf0; }

  /* Progress Bars */
  .progress-wrap { background: #e0e0e0; border-radius: 99px; height: 10px; overflow: hidden; margin: 4px 0; }
  .progress-bar  { height: 100%; border-radius: 99px; transition: width 0.3s ease; }
  .progress-good { background: var(--success); }
  .progress-warn { background: var(--warning); }
  .progress-bad  { background: var(--danger); }

  /* Traceability chains */
  .trace-chain { font-size: 0.82rem; color: #333; }
  .trace-chain .arrow { color: var(--accent); margin: 0 4px; }
  .trace-node { background: var(--light); border: 1px solid var(--border); border-radius: 4px; padding: 2px 8px; display: inline-block; margin: 2px; }
  .trace-node.sn  { border-color: #388e3c; color: #1b5e20; background: #f1f8e9; }
  .trace-node.sr  { border-color: #1565c0; color: #0d47a1; background: #e8eaf6; }
  .trace-node.sub { border-color: #6a1b9a; color: #4a148c; background: #f3e5f5; }
  .trace-node.tc  { border-color: #00695c; color: #004d40; background: #e0f2f1; }

  footer {
    text-align: center;
    padding: 24px;
    font-size: 0.8rem;
    color: #888;
    border-top: 1px solid var(--border);
    margin-top: 48px;
  }

  @media print {
    nav { display: none; }
    .req-details[open] { display: block; }
  }
</style>
</head>
<body>

<header>
  <h1>{{ title }}</h1>
  <div class="meta">
    Generated: {{ generated_at }} &nbsp;|&nbsp;
    Revision: {{ revision }} &nbsp;|&nbsp;
    Status: <strong>{{ status }}</strong>
  </div>
</header>

<nav>
  <a href="#overview">Overview</a>
  <a href="#stakeholder-needs">Stakeholder Needs</a>
  <a href="#system-requirements">System Requirements</a>
  <a href="#subsystem-requirements">Subsystem Requirements</a>
  <a href="#quality">Quality Analysis</a>
  <a href="#traceability">Traceability</a>
  <a href="#test-coverage">Test Coverage</a>
</nav>

<main>

<!-- ── OVERVIEW ─────────────────────────────────────────────────────────── -->
<section id="overview">
  <h2>Overview</h2>

  <div class="metric-grid">
    <div class="metric-card">
      <div class="value">{{ db_summary.stakeholder_needs }}</div>
      <div class="label">Stakeholder Needs</div>
    </div>
    <div class="metric-card">
      <div class="value">{{ db_summary.system_requirements }}</div>
      <div class="label">System Requirements</div>
    </div>
    <div class="metric-card">
      <div class="value">{{ db_summary.subsystem_requirements }}</div>
      <div class="label">Subsystem Requirements</div>
    </div>
    <div class="metric-card">
      <div class="value">{{ db_summary.total }}</div>
      <div class="label">Total Requirements</div>
    </div>
    <div class="metric-card {{ 'success' if quality_summary.passed else 'critical' }}">
      <div class="value">{{ quality_summary.errors }}</div>
      <div class="label">Quality Errors</div>
    </div>
    <div class="metric-card {{ 'warning' if quality_summary.warnings > 0 else 'success' }}">
      <div class="value">{{ quality_summary.warnings }}</div>
      <div class="label">Quality Warnings</div>
    </div>
    <div class="metric-card {{ 'success' if sr_coverage >= 80 else 'warning' }}">
      <div class="value">{{ "%.0f"|format(sr_coverage) }}%</div>
      <div class="label">SR Test Coverage</div>
    </div>
    <div class="metric-card {{ 'success' if sub_coverage >= 80 else 'warning' }}">
      <div class="value">{{ "%.0f"|format(sub_coverage) }}%</div>
      <div class="label">SUB Test Coverage</div>
    </div>
  </div>

  <h3>Requirements by Priority</h3>
  <div class="table-wrap">
  <table>
    <tr><th>Priority</th><th>Count</th><th>Distribution</th></tr>
    {% for priority, count in db_summary.by_priority.items() | sort %}
    <tr>
      <td><span class="badge badge-{{ priority | lower }}">{{ priority }}</span></td>
      <td>{{ count }}</td>
      <td>
        <div class="progress-wrap">
          <div class="progress-bar {{ 'progress-bad' if priority == 'Critical' else 'progress-warn' if priority == 'High' else 'progress-good' }}"
               style="width: {{ (count / (db_summary.system_requirements + db_summary.subsystem_requirements) * 100) | round(0) }}%"></div>
        </div>
      </td>
    </tr>
    {% endfor %}
  </table>
  </div>

  <h3 style="margin-top:20px">Requirements by Verification Method</h3>
  <div class="table-wrap">
  <table>
    <tr><th>Method</th><th>Count</th><th>Distribution</th></tr>
    {% for method, count in db_summary.by_verification_method.items() | sort %}
    <tr>
      <td><span class="badge badge-{{ method | lower | truncate(4, false, '') }}">{{ method }}</span></td>
      <td>{{ count }}</td>
      <td>
        <div class="progress-wrap">
          <div class="progress-bar progress-good"
               style="width: {{ (count / (db_summary.system_requirements + db_summary.subsystem_requirements) * 100) | round(0) }}%"></div>
        </div>
      </td>
    </tr>
    {% endfor %}
  </table>
  </div>
</section>

<!-- ── STAKEHOLDER NEEDS ─────────────────────────────────────────────────── -->
<section id="stakeholder-needs">
  <h2>Stakeholder Needs ({{ db.stakeholder_needs | length }})</h2>
  {% for sn in db.stakeholder_needs %}
  <div class="req-card">
    <div class="req-header">
      <span class="req-id">{{ sn.id }}</span>
      <span class="req-title">{{ sn.title }}</span>
      <span class="badge badge-{{ sn.priority | lower }}">{{ sn.priority }}</span>
      <span class="badge" style="background:#e8f5e9;color:#1b5e20;">{{ sn.category }}</span>
    </div>
    <div class="req-text">{{ sn.text }}</div>
    <div class="req-meta">
      <span>Stakeholders: {{ sn.source_stakeholder | join(", ") }}</span>
    </div>
    <details class="req-details">
      <summary>Rationale &amp; Traceability</summary>
      <div class="req-details-body">
        <p><strong>Rationale:</strong> {{ sn.rationale }}</p>
        <p><strong>Derived System Requirements:</strong>
          {% set traces = trace_data.forward_traces.sn_to_sr.get(sn.id, []) %}
          {% if traces %}
            {% for sr_id in traces %}<span class="trace-node sr">{{ sr_id }}</span>{% endfor %}
          {% else %}
            <em style="color:#b71c1c">No system requirements trace to this need</em>
          {% endif %}
        </p>
      </div>
    </details>
  </div>
  {% endfor %}
</section>

<!-- ── SYSTEM REQUIREMENTS ───────────────────────────────────────────────── -->
<section id="system-requirements">
  <h2>System Requirements ({{ db.system_requirements | length }})</h2>
  {% for sr in db.system_requirements %}
  {% set border_class = sr.priority | lower + '-border' %}
  <div class="req-card {{ border_class }}">
    <div class="req-header">
      <span class="req-id">{{ sr.id }}</span>
      <span class="req-title">{{ sr.title }}</span>
      <span class="badge badge-{{ sr.priority | lower }}">{{ sr.priority }}</span>
      <span class="badge badge-{{ sr.verification_method | lower | truncate(4, false, '') }}">{{ sr.verification_method }}</span>
    </div>
    <div class="req-text">{{ sr.text }}</div>
    <div class="req-meta">
      <span>Allocated to: {{ sr.allocated_to | join(", ") }}</span>
      <span>Traces to: {{ sr.traces_to | join(", ") }}</span>
    </div>
    <details class="req-details">
      <summary>Rationale, Acceptance Criteria &amp; Traceability</summary>
      <div class="req-details-body">
        <p><strong>Rationale:</strong> {{ sr.rationale }}</p>
        <p><strong>Acceptance Criteria:</strong> {{ sr.acceptance_criteria if sr.acceptance_criteria else "Not defined" }}</p>
        <p><strong>Subsystem Requirements:</strong>
          {% set sub_traces = trace_data.forward_traces.sr_to_sub.get(sr.id, []) %}
          {% if sub_traces %}
            {% for sub_id in sub_traces %}<span class="trace-node sub">{{ sub_id }}</span>{% endfor %}
          {% else %}
            <em>No subsystem requirements allocated</em>
          {% endif %}
        </p>
        <p><strong>Test Cases:</strong>
          {% set tc_traces = trace_data.forward_traces.sr_to_tc.get(sr.id, []) %}
          {% if tc_traces %}
            {% for tc_id in tc_traces %}<span class="trace-node tc">{{ tc_id }}</span>{% endfor %}
          {% else %}
            <em style="color:#b71c1c">No test cases defined</em>
          {% endif %}
        </p>
      </div>
    </details>
  </div>
  {% endfor %}
</section>

<!-- ── SUBSYSTEM REQUIREMENTS ────────────────────────────────────────────── -->
<section id="subsystem-requirements">
  <h2>Subsystem Requirements ({{ db.subsystem_requirements | length }})</h2>

  {% set subsystems = db.subsystem_requirements | map(attribute='subsystem') | unique | list | sort %}
  {% for subsystem in subsystems %}
  <h3>{{ subsystem }}</h3>
  {% for sub in db.subsystem_requirements if sub.subsystem == subsystem %}
  {% set border_class = sub.priority | lower + '-border' %}
  <div class="req-card {{ border_class }}">
    <div class="req-header">
      <span class="req-id">{{ sub.id }}</span>
      <span class="req-title">{{ sub.title }}</span>
      <span class="badge badge-{{ sub.priority | lower }}">{{ sub.priority }}</span>
      <span class="badge badge-{{ sub.verification_method | lower | truncate(4, false, '') }}">{{ sub.verification_method }}</span>
    </div>
    <div class="req-text">{{ sub.text }}</div>
    <div class="req-meta">
      <span>Traces to: {{ sub.traces_to | join(", ") }}</span>
    </div>
    <details class="req-details">
      <summary>Rationale, Acceptance Criteria &amp; Test Cases</summary>
      <div class="req-details-body">
        <p><strong>Rationale:</strong> {{ sub.rationale }}</p>
        <p><strong>Acceptance Criteria:</strong> {{ sub.acceptance_criteria if sub.acceptance_criteria else "Not defined" }}</p>
        <p><strong>Test Cases:</strong>
          {% set tc_traces = trace_data.forward_traces.sub_to_tc.get(sub.id, []) %}
          {% if tc_traces %}
            {% for tc_id in tc_traces %}<span class="trace-node tc">{{ tc_id }}</span>{% endfor %}
          {% else %}
            <em style="color:#b71c1c">No test cases defined</em>
          {% endif %}
        </p>
      </div>
    </details>
  </div>
  {% endfor %}
  {% endfor %}
</section>

<!-- ── QUALITY ANALYSIS ──────────────────────────────────────────────────── -->
<section id="quality">
  <h2>Quality Analysis</h2>

  <div class="metric-grid">
    <div class="metric-card {{ 'success' if quality_summary.passed else 'critical' }}">
      <div class="value">{{ 'PASS' if quality_summary.passed else 'FAIL' }}</div>
      <div class="label">Overall Status</div>
    </div>
    <div class="metric-card critical">
      <div class="value">{{ quality_summary.errors }}</div>
      <div class="label">Errors</div>
    </div>
    <div class="metric-card warning">
      <div class="value">{{ quality_summary.warnings }}</div>
      <div class="label">Warnings</div>
    </div>
    <div class="metric-card">
      <div class="value">{{ quality_summary.infos }}</div>
      <div class="label">Informational</div>
    </div>
    <div class="metric-card">
      <div class="value">{{ quality_summary.affected_requirements }}</div>
      <div class="label">Affected Requirements</div>
    </div>
  </div>

  {% if quality_issues %}
  <div class="table-wrap">
  <table>
    <tr>
      <th>Req ID</th>
      <th>Severity</th>
      <th>Issue Type</th>
      <th>Description</th>
      <th>Offending Text</th>
    </tr>
    {% for issue in quality_issues %}
    <tr class="issue-row-{{ issue.severity | lower }}">
      <td><strong>{{ issue.requirement_id }}</strong></td>
      <td><span class="badge badge-{{ issue.severity | lower }}">{{ issue.severity }}</span></td>
      <td>{{ issue.issue_type }}</td>
      <td>{{ issue.description }}</td>
      <td><code>{{ issue.offending_text }}</code></td>
    </tr>
    {% endfor %}
  </table>
  </div>
  {% else %}
  <p style="color: var(--success); font-weight: 600;">No quality issues found.</p>
  {% endif %}
</section>

<!-- ── TRACEABILITY ──────────────────────────────────────────────────────── -->
<section id="traceability">
  <h2>Traceability Matrix</h2>

  {% set issues = trace_data.coverage_issues %}
  {% if issues.orphaned_system_requirements or issues.orphaned_subsystem_requirements
        or issues.untested_system_requirements or issues.untested_subsystem_requirements %}
  <div style="background:#fff5f5;border:1px solid #ef9a9a;border-radius:6px;padding:16px;margin-bottom:20px;">
    <strong style="color:var(--danger)">Coverage Issues Detected</strong>
    {% if issues.orphaned_system_requirements %}
    <p style="margin-top:8px">Orphaned SRs (no parent SN): {{ issues.orphaned_system_requirements | join(", ") }}</p>
    {% endif %}
    {% if issues.orphaned_subsystem_requirements %}
    <p style="margin-top:4px">Orphaned SUBs (no parent SR): {{ issues.orphaned_subsystem_requirements | join(", ") }}</p>
    {% endif %}
    {% if issues.untested_system_requirements %}
    <p style="margin-top:4px">Untested SRs: {{ issues.untested_system_requirements | join(", ") }}</p>
    {% endif %}
    {% if issues.untested_subsystem_requirements %}
    <p style="margin-top:4px">Untested SUBs: {{ issues.untested_subsystem_requirements | join(", ") }}</p>
    {% endif %}
  </div>
  {% endif %}

  <div class="table-wrap">
  <table>
    <tr>
      <th>Stakeholder Need</th>
      <th>System Requirement</th>
      <th>Subsystem Requirements</th>
      <th>Test Cases</th>
      <th>Ver. Method</th>
    </tr>
    {% for sr in db.system_requirements %}
    {% set parent_sns = trace_data.backward_traces.sr_to_sn.get(sr.id, []) %}
    {% set child_subs = trace_data.forward_traces.sr_to_sub.get(sr.id, []) %}
    {% set tc_list = trace_data.forward_traces.sr_to_tc.get(sr.id, []) %}
    <tr>
      <td>
        {% for sn_id in parent_sns %}
        <span class="trace-node sn">{{ sn_id }}</span>
        {% endfor %}
        {% if not parent_sns %}<em style="color:var(--danger)">None</em>{% endif %}
      </td>
      <td>
        <span class="trace-node sr">{{ sr.id }}</span><br/>
        <small>{{ sr.title }}</small>
      </td>
      <td>
        {% for sub_id in child_subs %}
        <span class="trace-node sub">{{ sub_id }}</span>
        {% endfor %}
        {% if not child_subs %}<em>—</em>{% endif %}
      </td>
      <td>
        {% for tc_id in tc_list %}
        <span class="trace-node tc">{{ tc_id }}</span>
        {% endfor %}
        {% if not tc_list %}<em style="color:var(--danger)">None</em>{% endif %}
      </td>
      <td><span class="badge badge-{{ sr.verification_method | lower | truncate(4, false, '') }}">{{ sr.verification_method }}</span></td>
    </tr>
    {% endfor %}
  </table>
  </div>
</section>

<!-- ── TEST COVERAGE ─────────────────────────────────────────────────────── -->
<section id="test-coverage">
  <h2>Test Coverage Summary</h2>

  <div class="metric-grid">
    <div class="metric-card {{ 'success' if sr_coverage >= 80 else 'warning' }}">
      <div class="value">{{ "%.1f"|format(sr_coverage) }}%</div>
      <div class="label">SR Coverage</div>
    </div>
    <div class="metric-card {{ 'success' if sub_coverage >= 80 else 'warning' }}">
      <div class="value">{{ "%.1f"|format(sub_coverage) }}%</div>
      <div class="label">SUB Coverage</div>
    </div>
    <div class="metric-card">
      <div class="value">{{ trace_data.summary.total_test_cases }}</div>
      <div class="label">Total Test Cases</div>
    </div>
  </div>

  <div class="table-wrap">
  <table>
    <tr>
      <th>Requirement ID</th>
      <th>Title</th>
      <th>Priority</th>
      <th>Method</th>
      <th>Test Cases</th>
      <th>Status</th>
    </tr>
    {% for sr in db.system_requirements %}
    {% set tc_list = trace_data.forward_traces.sr_to_tc.get(sr.id, []) %}
    <tr>
      <td><strong>{{ sr.id }}</strong></td>
      <td>{{ sr.title }}</td>
      <td><span class="badge badge-{{ sr.priority | lower }}">{{ sr.priority }}</span></td>
      <td><span class="badge badge-{{ sr.verification_method | lower | truncate(4, false, '') }}">{{ sr.verification_method }}</span></td>
      <td>{{ tc_list | join(", ") if tc_list else "—" }}</td>
      <td>
        {% if tc_list or sr.verification_method in ['Inspection', 'Analysis'] %}
        <span class="badge badge-pass">Covered</span>
        {% else %}
        <span class="badge badge-fail">No Coverage</span>
        {% endif %}
      </td>
    </tr>
    {% endfor %}
  </table>
  </div>
</section>

</main>

<footer>
  Autonomous Campus Shuttle Requirements Lab &nbsp;&bull;&nbsp;
  Generated by report_generator.py &nbsp;&bull;&nbsp;
  {{ generated_at }}
</footer>

</body>
</html>
""".strip()


# ── Report Generator ──────────────────────────────────────────────────────────


class ReportGenerator:
    """
    Generates a self-contained HTML requirements report.

    Usage:
        generator = ReportGenerator(repo_root=".")
        generator.generate()
    """

    def __init__(self, repo_root: str | Path) -> None:
        self.repo_root = Path(repo_root)
        self.requirements_dir = self.repo_root / "requirements"
        self.test_cases_path = self.repo_root / "verification" / "test_cases.yaml"
        self.output_html = self.repo_root / "results" / "requirements_report.html"
        self.output_json = self.repo_root / "results" / "traceability_summary.json"

    def generate(self) -> None:
        print("Autonomous Campus Shuttle — Report Generator")
        print("=" * 60)

        # 1. Parse requirements
        print("Parsing requirements...")
        parser = RequirementParser(self.requirements_dir)
        db = parser.parse_all()

        if parser.parse_errors:
            print("FATAL: Parse errors prevent report generation:")
            for err in parser.parse_errors:
                print(f"  ERROR: {err}")
            sys.exit(1)

        print(f"  Loaded {db.total_count} requirements total.")

        # 2. Run quality checks
        print("Running quality checks...")
        checker = QualityChecker(db)
        quality_report = checker.run_all_checks()
        quality_summary = quality_report.summary()
        print(f"  {quality_summary['errors']} errors, {quality_summary['warnings']} warnings.")

        # 3. Build traceability
        print("Building traceability matrix...")
        builder = TraceabilityBuilder(db, self.test_cases_path)
        matrix = builder.build()
        trace_summary = builder.to_json_summary(matrix)

        sr_coverage = trace_summary["summary"]["sr_test_coverage_pct"]
        sub_coverage = trace_summary["summary"]["sub_test_coverage_pct"]
        print(f"  SR coverage: {sr_coverage:.1f}%, SUB coverage: {sub_coverage:.1f}%")

        # 4. Save JSON
        self.output_json.parent.mkdir(parents=True, exist_ok=True)
        with open(self.output_json, "w", encoding="utf-8") as f:
            json.dump(trace_summary, f, indent=2)
        print(f"  Traceability JSON saved: {self.output_json}")

        # 5. Render HTML
        print("Rendering HTML report...")
        env = jinja2.Environment(loader=jinja2.BaseLoader(), autoescape=jinja2.select_autoescape(["html"]))
        template = env.from_string(HTML_TEMPLATE)

        html = template.render(
            title="Autonomous Campus Shuttle System — Requirements Report",
            generated_at=datetime.now().strftime("%Y-%m-%d %H:%M UTC"),
            revision="1.0",
            status="Approved",
            db=db,
            db_summary=db.summary(),
            quality_summary=quality_summary,
            quality_issues=quality_report.to_dict_list(),
            trace_data=trace_summary,
            sr_coverage=sr_coverage,
            sub_coverage=sub_coverage,
        )

        with open(self.output_html, "w", encoding="utf-8") as f:
            f.write(html)

        print(f"  HTML report saved: {self.output_html}")
        print(f"\nReport generation complete.")
        print(f"  Open: {self.output_html}")


# ── CLI Entry Point ───────────────────────────────────────────────────────────


def main() -> None:
    repo_root = Path(__file__).parent.parent
    generator = ReportGenerator(repo_root)
    generator.generate()


if __name__ == "__main__":
    main()
