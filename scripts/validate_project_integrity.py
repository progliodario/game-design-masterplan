#!/usr/bin/env python3
"""Check repository document links and published reference-simulation test counts.

Run from any working directory with:
    python scripts/validate_project_integrity.py
"""

from __future__ import annotations

import ast
import csv
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

from content_manifest import FIELDS, ID, PLATFORMS, SOURCE_TYPES, STATUSES, validate_manifest

ROOT = Path(__file__).resolve().parents[1]


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def read_text(relative_path: str) -> str:
    path = ROOT / relative_path
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read {relative_path}: {exc}")


def validate_local_markdown_links(relative_paths: list[str]) -> int:
    checked = 0
    root = ROOT.resolve()
    for relative_path in relative_paths:
        source = ROOT / relative_path
        body = read_text(relative_path)
        for raw_target in re.findall(r"\]\(([^)]+)\)", body):
            try:
                target = urlsplit(raw_target.strip("<>"))
            except ValueError as exc:
                fail(f"malformed Markdown link in {relative_path}: {raw_target}: {exc}")
            if target.scheme or target.netloc or not target.path:
                continue
            destination = (source.parent / unquote(target.path)).resolve()
            try:
                destination.relative_to(root)
            except ValueError:
                fail(f"local Markdown link escapes repository in {relative_path}: {raw_target}")
            if not destination.exists():
                fail(f"broken local Markdown link in {relative_path}: {raw_target}")
            checked += 1
    return checked



def validate_content_schema_contract(schema: object) -> None:
    """Keep the JSON Schema shape and core enums aligned with the Python validator."""
    if not isinstance(schema, dict) or schema.get("type") != "object":
        fail("content manifest schema must define an object at the root")

    properties = schema.get("properties")
    required = schema.get("required")
    if not isinstance(properties, dict) or set(properties) != {"schema_version", "assets"}:
        fail("content manifest schema root properties must be schema_version and assets")
    if schema.get("additionalProperties") is not False:
        fail("content manifest schema must reject unknown root fields")
    if (
        not isinstance(required, list)
        or any(not isinstance(value, str) for value in required)
        or set(required) != {"schema_version", "assets"}
    ):
        fail("content manifest schema must require schema_version and assets")

    version_schema = properties.get("schema_version")
    if not isinstance(version_schema, dict) or version_schema.get("const") != 1:
        fail("content manifest schema contract is missing or unsupported")

    assets_schema = properties.get("assets")
    if not isinstance(assets_schema, dict) or assets_schema.get("type") != "array":
        fail("content manifest schema assets must be an array")
    item_schema = assets_schema.get("items")
    if (
        not isinstance(item_schema, dict)
        or item_schema.get("type") != "object"
        or item_schema.get("additionalProperties") is not False
    ):
        fail("content manifest asset records must be closed objects")

    item_properties = item_schema.get("properties")
    item_required = item_schema.get("required")
    if not isinstance(item_properties, dict) or set(item_properties) != FIELDS:
        fail("content manifest schema fields do not match the Python validator")
    if (
        not isinstance(item_required, list)
        or any(not isinstance(value, str) for value in item_required)
        or set(item_required) != FIELDS
    ):
        fail("content manifest schema required fields do not match the Python validator")

    id_schema = item_properties.get("id")
    source_type_schema = item_properties.get("source_type")
    status_schema = item_properties.get("status")
    if not isinstance(id_schema, dict) or id_schema.get("pattern") != ID.pattern:
        fail("content manifest schema ID pattern does not match the Python validator")
    if (
        not isinstance(source_type_schema, dict)
        or not isinstance(source_type_schema.get("enum"), list)
        or any(not isinstance(value, str) for value in source_type_schema["enum"])
        or set(source_type_schema["enum"]) != SOURCE_TYPES
    ):
        fail("content manifest schema source_type values do not match the Python validator")
    if (
        not isinstance(status_schema, dict)
        or not isinstance(status_schema.get("enum"), list)
        or any(not isinstance(value, str) for value in status_schema["enum"])
        or set(status_schema["enum"]) != STATUSES
    ):
        fail("content manifest schema status values do not match the Python validator")

    platforms = item_properties.get("platforms")
    platform_items = platforms.get("items") if isinstance(platforms, dict) else None
    if (
        not isinstance(platforms, dict)
        or platforms.get("type") != "array"
        or platforms.get("minItems") != 1
        or platforms.get("uniqueItems") is not True
        or not isinstance(platform_items, dict)
        or not isinstance(platform_items.get("enum"), list)
        or any(not isinstance(value, str) for value in platform_items["enum"])
        or set(platform_items["enum"]) != PLATFORMS
    ):
        fail("content manifest schema platform constraints do not match the Python validator")

    dependencies = item_properties.get("dependencies")
    dependency_items = dependencies.get("items") if isinstance(dependencies, dict) else None
    if (
        not isinstance(dependencies, dict)
        or dependencies.get("type") != "array"
        or dependencies.get("uniqueItems") is not True
        or not isinstance(dependency_items, dict)
        or dependency_items.get("type") != "string"
    ):
        fail("content manifest schema dependency constraints are incomplete")


def count_test_functions(relative_path: str) -> int:
    path = ROOT / relative_path
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (OSError, SyntaxError) as exc:
        fail(f"cannot parse test module {relative_path}: {exc}")
    return sum(
        isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name.startswith("test_")
        for node in ast.walk(tree)
    )


def main() -> None:
    readme = read_text("README.md")
    prototype_readme = read_text("prototype/reference_sim/README.md")
    new_chat_prompt = read_text("NEW_CHAT_PROMPT.md")
    session_start = read_text("SESSION_START.md")
    report = read_text("docs/36_REFERENCE_PROTOTYPE_TEST_REPORT.md")
    workflow = read_text(".github/workflows/reference-simulation-tests.yml")
    fast_workflow = read_text(".github/workflows/fast-targeted-validation.yml")
    gitignore = read_text(".gitignore")
    gitattributes = read_text(".gitattributes")
    codeql_workflow = read_text(".github/workflows/codeql.yml")
    continuation = read_text("CONTINUATION.md")
    agent_instructions = read_text("AGENTS.md")
    try:
        project_state = json.loads(read_text("project-state.json"))
    except json.JSONDecodeError as exc:
        fail(f"project-state.json is invalid: {exc}")

    required_ignore_patterns = (
        "__pycache__/", "*.py[cod]", ".venv/", "venv/",
        ".pytest_cache/", ".mypy_cache/", ".ruff_cache/",
        ".coverage", "htmlcov/", "build/", "dist/",
        "**/Binaries/", "**/DerivedDataCache/", "**/Intermediate/", "**/Saved/",
        ".DS_Store", "Thumbs.db",
    )
    if any(pattern not in gitignore.splitlines() for pattern in required_ignore_patterns):
        fail("gitignore is missing required Python, generated-build or OS-artifact exclusions")
    required_line_ending_rules = (
        "* text=auto", "*.py text eol=lf", "*.yml text eol=lf",
        "*.yaml text eol=lf", "*.json text eol=lf", "*.md text eol=lf",
        "*.csv text eol=lf", "*.sh text eol=lf",
    )
    if any(rule not in gitattributes.splitlines() for rule in required_line_ending_rules):
        fail("gitattributes is missing required cross-platform text normalization rules")

    # The repository must remain independently resumable without chat history.
    required_state_paths = (
        "project", "current_status", "verified_reference_tests", "automation",
        "implemented_reference_systems", "not_yet_complete",
        "next_priorities", "resume_protocol", "source_of_truth_order",
    )
    if any(key not in project_state for key in required_state_paths):
        fail("project-state.json is missing a required continuity section")
    if project_state.get("schema_version") != 1:
        fail("unsupported project-state.json schema_version")
    if project_state["project"].get("default_branch") != "main":
        fail("project state must declare main as the default branch")
    if project_state["project"].get("branch_policy") != "main-only":
        fail("project state must declare the main-only branch policy")
    if "SESSION_START.md" not in readme or "CONTINUATION.md" not in readme or "AGENTS.md" not in readme or "project-state.json" not in readme or "NEW_CHAT_PROMPT.md" not in readme:
        fail("README must link the complete project continuation entry point and evergreen new-chat prompt")
    if "SESSION_START.md" not in continuation or "NEW_CHAT_PROMPT.md" not in continuation:
        fail("CONTINUATION.md must point new chats to the reusable prompt")
    prompt_lower = new_chat_prompt.casefold()
    required_prompt_terms = ("continuation.md", "agents.md", "project-state.json", "readme.md", "decision log", "main", "proposed", "approved", "sha", "cronologia della chat", "politica dei branch", "motore", "budget", "piattaforme", "github actions")
    if any(term not in prompt_lower for term in required_prompt_terms):
        fail("NEW_CHAT_PROMPT.md is missing an evergreen repository, decision-state or verification instruction")
    if re.search(r"\b(?:run|workflow)\s*#\s*\d+\b|\b20\d{2}-\d{2}-\d{2}\b|\b[a-f0-9]{40}\b", new_chat_prompt, re.IGNORECASE):
        fail("NEW_CHAT_PROMPT.md must not freeze run numbers, calendar dates or commit SHA values")
    if ("chat history" not in continuation.lower() and "conversazioni precedenti" not in continuation.lower()) or "direttamente su main" not in continuation.lower():
        fail("CONTINUATION.md must explain repository-only handoff and direct-main workflow")
    if "Do not rely on chat history" not in agent_instructions:
        fail("AGENTS.md must state that the repository is the durable project memory")
    engine_state = project_state["current_status"].get("engine", {})
    if engine_state.get("status") not in {"OPEN", "APPROVED"}:
        fail("engine status must be OPEN or APPROVED after the delegated benchmark decision")
    if engine_state.get("status") == "OPEN" and engine_state.get("candidate_status") != "PROPOSED only; not selected or approved":
        fail("an open engine decision must keep its candidate explicitly proposed")
    if engine_state.get("status") == "APPROVED" and not str(engine_state.get("candidate_status", "")).startswith("APPROVED"):
        fail("an autonomously selected engine must record its approved status")
    delegation = project_state.get("delegated_authority", {})
    if delegation.get("decision_id") != "DEC-038" or delegation.get("no_owner_approval_gates") is not True:
        fail("project state must preserve the owner's standing autonomous-decision delegation")

    doc_dir = ROOT / "docs"
    numbered_docs = {
        f"docs/{path.name}"
        for path in doc_dir.iterdir()
        if path.is_file() and re.fullmatch(r"\d+_.+\.md", path.name)
    }

    # Enforce unique, sequential top-level section numbering in every design document.
    for relative_path in sorted(numbered_docs):
        section_numbers = re.findall(
            r"(?m)^##\s+(\d+)\.",
            read_text(relative_path),
        )
        expected_numbers = [str(number) for number in range(1, len(section_numbers) + 1)]
        if section_numbers != expected_numbers:
            fail(
                f"numbered sections in {relative_path} must be unique and sequential; "
                f"found {section_numbers}"
            )

    # Discover the numbered design set once; every document must be indexed
    # and every local Markdown link inside that set must resolve.
    local_links_checked = validate_local_markdown_links(
        [
            "README.md",
            "PROJECT_COMPASS.md",
            "CONTINUATION.md",
            "NEW_CHAT_PROMPT.md",
            "SESSION_START.md",
            "benchmarks/README.md",
            "benchmarks/REPORT_TEMPLATE.md",
            "prototype/reference_sim/README.md",
            "content/README.md",
        ]
        + sorted(numbered_docs)
    )

    # Validate content provenance and license metadata before any content is considered for release.
    try:
        content_manifest = json.loads(read_text("content/manifest.json"))
        content_schema = json.loads(read_text("content/manifest.schema.json"))
    except json.JSONDecodeError as exc:
        fail(f"content manifest/schema JSON is invalid: {exc}")
    validate_content_schema_contract(content_schema)
    content_errors = validate_manifest(content_manifest)
    if content_errors:
        fail("content manifest validation failed: " + "; ".join(content_errors))

    # Keep the machine-readable benchmark manifest template aligned with its schema.
    try:
        manifest = json.loads(read_text("benchmarks/templates/manifest.template.json"))
        manifest_schema = json.loads(read_text("benchmarks/templates/manifest.schema.json"))
    except json.JSONDecodeError as exc:
        fail(f"benchmark manifest JSON is invalid: {exc}")
    manifest_keys = set(manifest)
    schema_keys = set(manifest_schema.get("properties", {}))
    if manifest_keys != schema_keys:
        fail("benchmark manifest template keys do not match manifest schema properties")
    if manifest.get("schema_version") != manifest_schema["properties"]["schema_version"].get("const"):
        fail("benchmark manifest schema_version does not match schema")
    for section, values in manifest.items():
        if isinstance(values, dict):
            section_schema = manifest_schema["properties"].get(section, {}).get("properties", {})
            if set(values) != set(section_schema):
                fail(f"benchmark manifest section {section} does not match schema properties")
    csv_templates = [
        "benchmarks/templates/frame-times.csv",
        "benchmarks/templates/memory.csv",
        "benchmarks/templates/simulation.csv",
        "benchmarks/templates/android-thermal.csv",
    ]
    for csv_path in csv_templates:
        try:
            headers = next(csv.reader([read_text(csv_path).splitlines()[0]]))
        except (IndexError, StopIteration, csv.Error):
            fail(f"benchmark CSV template has no valid header: {csv_path}")
        if not headers or len(headers) != len(set(headers)) or any(not item for item in headers):
            fail(f"benchmark CSV template has empty or duplicate columns: {csv_path}")

    # Every numbered design document must appear exactly once in the README index.
    readme_links = re.findall(r"\]\((docs/[^)#]+\.md)(?:#[^)]+)?\)", readme)
    linked_docs = set(readme_links)
    duplicate_links = sorted({link for link in readme_links if readme_links.count(link) > 1})
    missing_files = sorted(link for link in linked_docs if not (ROOT / link).is_file())
    unindexed_docs = sorted(numbered_docs - linked_docs)
    non_numbered_links = sorted(link for link in linked_docs if link not in numbered_docs)
    if duplicate_links:
        fail(f"README repeats numbered-document links: {duplicate_links}")
    if missing_files:
        fail(f"README links to missing documents: {missing_files}")
    if unindexed_docs:
        fail(f"numbered documents missing from README index: {unindexed_docs}")
    if non_numbered_links:
        fail(f"README links outside the numbered-document set: {non_numbered_links}")

    # Derive the test total from Python syntax, not from copied counters.
    modules = {
        "kernel": "prototype/reference_sim/tests/test_kernel.py",
        "save-store": "prototype/reference_sim/tests/test_save_store.py",
        "scenario": "prototype/reference_sim/tests/test_scenarios.py",
    }
    discovered_test_modules = {
        path.relative_to(ROOT).as_posix()
        for path in (ROOT / "prototype/reference_sim/tests").glob("test_*.py")
    }
    if discovered_test_modules != set(modules.values()):
        fail(
            "reference test-module set changed; update the explicit test-category registry "
            f"before changing published counters: found {sorted(discovered_test_modules)}"
        )
    counts = {name: count_test_functions(path) for name, path in modules.items()}
    total = sum(counts.values())

    # Keep the machine-readable handoff test baseline aligned with the actual suite.
    state_tests = project_state["verified_reference_tests"]
    if state_tests.get("total") != total:
        fail(f"project-state test total {state_tests.get('total')} does not match actual {total}")
    state_modules = state_tests.get("modules", {})
    if any(state_modules.get(name) != count for name, count in counts.items()):
        fail(f"project-state module counts {state_modules} do not match actual {counts}")
    latest_ci = state_tests.get("latest_verified_run", {})
    verified_total = latest_ci.get("test_total", total)
    if not isinstance(verified_total, int) or isinstance(verified_total, bool) or not 1 <= verified_total <= total:
        fail("project-state verified test total is invalid")
    if state_tests.get("ubuntu", {}).get("passed") != verified_total:
        fail("project-state Ubuntu result does not match its verified run")
    windows_state = state_tests.get("windows", {})
    if windows_state.get("passed") != verified_total - 1 or windows_state.get("skipped") != 1:
        fail("project-state Windows result must document the single platform-specific skip")
    if latest_ci.get("conclusion") != "success" or not latest_ci.get("url") or not latest_ci.get("evidence_commit"):
        fail("project-state latest verified CI evidence is incomplete")

    # A recorded baseline is useful only when CI and CodeQL prove the same exact source commit.
    latest_codeql = project_state["automation"].get("security_analysis", {}).get("last_verified_run", {})
    if (
        latest_codeql.get("conclusion") != "success"
        or latest_codeql.get("evidence_commit") != latest_ci.get("evidence_commit")
        or not latest_codeql.get("url")
    ):
        fail("latest verified CI and CodeQL baselines must both succeed on the same exact commit")

    # Keep every prominent current-status summary synchronized with the machine-readable baseline.
    verification_sha = latest_ci["evidence_commit"]
    verification_markers = (
        f"#{latest_ci['run_number']}",
        f"#{latest_codeql['run_number']}",
        verification_sha,
    )
    readme_status = readme.split("## Current executable status", 1)[1].split("\n## ", 1)[0]
    prototype_status = prototype_readme.split("## Test status", 1)[1].split("\n## ", 1)[0]
    report_header = "\n".join(report.splitlines()[:4])
    for label, section in (
        ("README current executable status", readme_status),
        ("prototype README test status", prototype_status),
        ("test report verification header", report_header),
    ):
        if any(marker not in section for marker in verification_markers):
            fail(f"{label} is stale relative to the project-state exact-SHA baseline")

    report_match = re.search(
        r"\*\*(\d+) test cases\*\* \((\d+) kernel tests, (\d+) save-store tests and (\d+) scenario tests\)",
        report,
    )
    if not report_match:
        fail("test report does not contain the expected machine-checkable test breakdown")
    reported = tuple(map(int, report_match.groups()))
    expected = (total, counts["kernel"], counts["save-store"], counts["scenario"])
    if reported != expected:
        fail(f"test report count {reported} does not match actual test functions {expected}")

    readme_match = re.search(
        r"\*\*(\d+) test cases in the current suite; CI expects (\d+) Ubuntu passes and (\d+) Windows passes plus one platform-appropriate skip\*\*",
        readme,
    )
    prototype_match = re.search(
        r"\*\*(\d+) test cases in the current suite; CI expects (\d+) Ubuntu passes and (\d+) Windows passes plus one intentional case-filesystem skip on Windows\*\*",
        prototype_readme,
    )
    if not readme_match or not prototype_match:
        fail("README or prototype README is missing the machine-checkable cross-platform test summary")
    # `total` is the current source inventory; platform pass counts belong to the exact latest full-matrix run.
    expected_platform_counts = (total, verified_total, verified_total - 1)
    if tuple(map(int, readme_match.groups())) != expected_platform_counts:
        fail(f"README test summary must be {expected_platform_counts}")
    if tuple(map(int, prototype_match.groups())) != expected_platform_counts:
        fail(f"prototype README test summary must be {expected_platform_counts}")

    required_workflow_fragments = {
        "push validation on main": "  push:\n    branches: [main]",
        "pull-request validation": "  pull_request:",
        "high-risk simulation push filter": 'paths:\n      - "prototype/reference_sim/src/lifesim/**"',
        "reference test changes trigger full matrix": '      - "prototype/reference_sim/tests/**"\n      - "scripts/tests/**"',
        "manual validation": "  workflow_dispatch:",
        "weekly validation": '  schedule:\n    - cron: "17 4 * * 1"',
        "read-only repository permissions": "permissions:\n  contents: read",
        "concurrency cancellation": "cancel-in-progress: true",
        "bounded CI runtime": "timeout-minutes: 20",
        "Ubuntu and Windows matrix": "os: [ubuntu-latest, windows-latest]",
        "supported Python compatibility matrix": 'python-version: ["3.11", "3.12", "3.13", "3.14", "3.15"]',
        "checkout credential hardening": "persist-credentials: false",
        "Node 24 compatible checkout action": "uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1",
        "Node 24 compatible Python setup action": "uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0",
        "full Python syntax compilation": "python -m compileall -q scripts prototype/reference_sim/src prototype/reference_sim/tests prototype/reference_sim/run_demo.py",
        "session snapshot freshness check": "python scripts/project_snapshot.py --check",
        "repository integrity validation": "python scripts/validate_project_integrity.py",
        "complete reference test suite": "python -m unittest discover -s tests -v",
        "sample district smoke test": "python run_demo.py",
    }
    automation = project_state["automation"]
    ci_state = automation.get("continuous_integration", {})
    security_state = automation.get("security_analysis", {})
    expected_os = ["ubuntu-latest", "windows-latest"]
    if ci_state.get("matrix", {}).get("operating_systems") != expected_os:
        fail("project-state CI operating-system matrix does not match the required Ubuntu/Windows coverage")
    if ci_state.get("matrix", {}).get("python_versions") != ["3.11", "3.12", "3.13", "3.14", "3.15"]:
        fail("project-state CI Python matrix must cover supported CPython 3.11 through 3.15")
    if ci_state.get("schedule_utc") != "17 4 * * 1" or ci_state.get("permissions") != {"contents": "read"}:
        fail("project-state CI schedule or least-privilege permissions are inconsistent")
    if ci_state.get("action_versions") != {"checkout": "v7.0.1@3d3c42e5aac5ba805825da76410c181273ba90b1", "setup_python": "v7.1.0@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0"}:
        fail("project-state CI action pins are inconsistent")
    if security_state.get("checkout_action") != "v7.0.1@3d3c42e5aac5ba805825da76410c181273ba90b1":
        fail("project-state CodeQL checkout action pin is inconsistent")
    if security_state.get("languages") != ["actions", "python"] or security_state.get("codeql_action_major") != "v4":
        fail("project-state CodeQL language coverage or action major is inconsistent")
    if security_state.get("schedule_utc") != "43 5 * * 1":
        fail("project-state CodeQL schedule is inconsistent")

    required_quick_fragments = (
        "  push:\n    branches: [main]",
        "permissions:\n  contents: read",
        "timeout-minutes: 12",
        "os: [ubuntu-latest, windows-latest]",
        'python-version: "3.13"',
        "python scripts/project_snapshot.py --check",
        "python scripts/validate_project_integrity.py",
        "python scripts/run_targeted_tests.py --base",
        "python run_demo.py",
    )
    if any(fragment not in fast_workflow for fragment in required_quick_fragments):
        fail("fast targeted validation workflow is missing its bounded cross-platform checks")

    missing_workflow_features = [
        label for label, fragment in required_workflow_fragments.items()
        if fragment not in workflow
    ]
    if missing_workflow_features:
        fail(f"reference-simulation workflow is missing required safeguards: {missing_workflow_features}")

    permissions_match = re.search(
        r"(?ms)^permissions:\n(?P<body>(?:[ ]{2,}[^\n]*\n)+)",
        workflow,
    )
    if not permissions_match or [line.strip() for line in permissions_match.group("body").splitlines() if line.strip()] != ["contents: read"]:
        fail("reference-simulation workflow must keep least-privilege contents: read permissions")

    required_codeql_fragments = (
        "  push:\n    branches: [main]",
        "  pull_request:",
        "  workflow_dispatch:",
        '  schedule:\n    - cron: "43 5 * * 1"',
        "cancel-in-progress: true",
        "security-events: write",
        "language: [actions, python]",
        "github/codeql-action/init@v4",
        "github/codeql-action/analyze@v4",
        "build-mode: none",
        "persist-credentials: false",
        "uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1",
        "github.event.pull_request.head.repo.full_name == github.repository",
    )
    if any(fragment not in codeql_workflow for fragment in required_codeql_fragments):
        fail("CodeQL workflow is missing a required trigger, language, security permission or fork-safety safeguard")

    codeql_permissions_match = re.search(
        r"(?ms)^permissions:\n(?P<body>(?:[ ]{2,}[^\n]*\n)+)",
        codeql_workflow,
    )
    if not codeql_permissions_match or [line.strip() for line in codeql_permissions_match.group("body").splitlines() if line.strip()] != ["contents: read"]:
        fail("CodeQL workflow top-level permissions must remain contents: read")
    if "timeout-minutes: 30" not in codeql_workflow:
        fail("CodeQL workflow must have a bounded 30-minute job timeout")

    print(
        "Project integrity OK: "
        f"{len(numbered_docs)} numbered documents indexed; section numbering sequential; "
        f"{total} tests ({counts['kernel']} kernel, {counts['save-store']} save-store, "
        f"{counts['scenario']} scenario); {local_links_checked} local Markdown links verified; "
        f"content manifest/schema contract valid ({len(content_manifest['assets'])} assets); "
        "benchmark manifest/schema and CSV headers consistent; Linux/Windows summaries in sync; "
        "risk-based fast/full CI tiers and CodeQL workflow contracts verified."
    )


if __name__ == "__main__":
    main()
