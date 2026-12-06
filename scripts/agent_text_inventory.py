"""Inventory agent-facing text and apply the pre-registered prune rule.

The markdown inventory is generated from this module. Tests compare the
committed report to these functions so the table cannot drift from the tree.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

BASELINE_COMMIT = "1e428b4ffdcf3066edac5b7af8e0a2633972b169"
BASELINE_TREE = "a5337af5d1ae6b1452a25bfb84b69934c4e01696"
README_BLOB = "0b7c4830b043840f367dec6e842e4b912bcedbe6"
PREREGISTRATION_COMMIT = "d3ccba611175e694aa13ee79fb89001bd9ebe4e2"

PRUNE_RULE_TEXT = (
    "drop the larger text set unless its median rubric score beats the "
    "smaller set by at least 2 points on a 10-point scale"
)
MARGIN = 2
MAX_JUDGMENT_EXCERPT_CHARS = 400

CLAIM_CLASSES = (
    "restates_code",
    "mechanically_enforceable",
    "irreducible_judgment",
)
OTHER_CLASS = "not_agent_instruction"
ALLOWED_CLASSES = set(CLAIM_CLASSES) | {OTHER_CLASS}

FORBIDDEN_NAMES = frozenset({"AGENTS.md", "CLAUDE.md", "SKILL.md", ".cursorrules"})
FORBIDDEN_PREFIXES = (".cursor/", ".claude/")
AUDIT_RECORDS = frozenset(
    {
        "docs/agent-text-prune-rule.md",
        "docs/agent-text-audit-report.md",
    }
)
REPORT_REL = "docs/agent-text-audit-report.md"
README_TEXT = "# seeker-dapp-ten\n"

CLI_SEARCHED = (
    "cursor-agent",
    "claude",
    "codex",
    "aider",
    "gemini",
    "agent",
    "grok",
)
MEASURED_ON = "2026-12-06"


@dataclass(frozen=True)
class Unit:
    unit_id: str
    excerpt: str
    classification: str
    reason: str


@dataclass(frozen=True)
class FileRecord:
    bytes_before: int
    role: str
    units: tuple[Unit, ...]


def _finding(unit_id: str, excerpt: str, reason: str) -> Unit:
    return Unit(unit_id, excerpt, OTHER_CLASS, reason)


def _report_units() -> tuple[Unit, ...]:
    return (
        _finding(
            "no-scores",
            "No rubric scores were assigned.",
            "Records that the scorecard has no scores.",
        ),
        _finding(
            "report-scope",
            "This report records the inventory, the classification of every examined claim, and the measurements that could be run on this repository.",
            "States the scope of this audit record.",
        ),
        _finding(
            "bytes-before-defined",
            "`bytes before` is the size in the baseline commit named by the eval record.",
            "Defines the bytes before column.",
        ),
        _finding(
            "bytes-before-zero",
            "Files added by this audit have `bytes before` 0.",
            "Defines bytes before for files that were not in the baseline.",
        ),
        _finding(
            "bytes-after-defined",
            "`bytes after` is the size of the file on disk.",
            "Defines the bytes after column.",
        ),
        _finding(
            "inventory-coverage",
            "The inventory lists every markdown file and every rule or skill file.",
            "States which files the inventory includes.",
        ),
        _finding(
            "forbidden-paths",
            "Known instruction paths (`AGENTS.md`, `CLAUDE.md`, `SKILL.md`, `.cursorrules`, `.cursor/`, `.claude/`) fail the inventory tests if they appear.",
            "Describes the lint that rejects new instruction files.",
        ),
        _finding(
            "three-classes",
            "Counts in the inventory cover three classes: `restates_code`, `mechanically_enforceable`, and `irreducible_judgment`.",
            "Names the three claim classes.",
        ),
        _finding(
            "other-class",
            "Units classed `not_agent_instruction` were examined and do not instruct product work.",
            "Defines the class used for text that is not a product instruction.",
        ),
        _finding(
            "judgment-cap",
            "A kept `irreducible_judgment` excerpt longer than 400 characters fails the inventory tests.",
            "States the length cap enforced for a kept judgment.",
        ),
        _finding(
            "comparison-function",
            "The two-point comparison is `keep_larger_text_set` in `scripts/agent_text_inventory.py`.",
            "Points at the executable form of the prune comparison.",
        ),
        _finding(
            "why-sentence-stays",
            "The sentence in `docs/agent-text-prune-rule.md` stays because that file was committed before any ablation measurement.",
            "Records why the pre-registered sentence was not deleted.",
        ),
        _finding(
            "prereg-pointer",
            "The eval record names that commit.",
            "Points at the pre-registration commit in the eval record.",
        ),
        _finding(
            "ci-command",
            "`.github/workflows/agent-text.yml` runs `python3 -m unittest discover -s tests -v`.",
            "Names the CI command that runs these checks.",
        ),
        _finding(
            "tests-rebuild",
            "Those tests rebuild the generated regions below from `scripts/agent_text_inventory.py` and from git.",
            "States that the generated regions are checked against the script and git.",
        ),
        _finding(
            "tests-reject",
            "They reject an unclassified markdown, rule, or skill file, a surviving `restates_code` or `mechanically_enforceable` claim, and any rubric score in the scorecard.",
            "States which failures the inventory tests reject.",
        ),
        _finding(
            "no-product-source",
            "The baseline tree had no product source to fix.",
            "Records that there was no product code to repair.",
        ),
        _finding(
            "identity-pointer",
            "Baseline commit, tree, files, and condition identity are in the eval record.",
            "Points at the eval record for the baseline identity.",
        ),
        _finding(
            "conditions-same-commit",
            "Conditions A (full pre-audit instructions and skills), B (domain-only instructions), and C (minimal root instructions) are that commit.",
            "Records that A, B, and C share the baseline commit.",
        ),
        _finding(
            "no-diff",
            "There is no instruction-text diff to ablate.",
            "Records that conditions A, B, and C are one tree.",
        ),
        _finding(
            "no-task",
            "No representative task was available in git history or the GitHub issue and pull-request lists on 2026-12-06.",
            "Records why no task was selected.",
        ),
        _finding(
            "history-one-commit",
            "History is the one baseline commit.",
            "Records the git history that was searched.",
        ),
        _finding(
            "issues-empty",
            "The issue list was empty.",
            "Records the GitHub issue search on 2026-12-06.",
        ),
        _finding(
            "pulls-empty",
            "The pull-request list was empty.",
            "Records the GitHub pull-request search on 2026-12-06.",
        ),
        _finding(
            "wiki-absent",
            "The repository wiki endpoint returned 404 on 2026-12-06.",
            "Records that the wiki held no extra docs at audit time.",
        ),
        _finding(
            "no-probes",
            "No rubric and no probe tests were written.",
            "Records that probes were not invented for a missing task.",
        ),
        _finding(
            "no-session",
            "No headless coding-agent session was started.",
            "Records that eval sessions were not started.",
        ),
        _finding(
            "cli-search",
            "The commands `cursor-agent`, `claude`, `codex`, `aider`, `gemini`, `agent`, and `grok` were not on `PATH` in this environment on 2026-12-06.",
            "Records the CLI search on this environment.",
        ),
        _finding(
            "session-needs",
            "A session would also have needed a task and a difference between A, B, and C.",
            "Records why a session was not a substitute measurement.",
        ),
        _finding(
            "no-judge",
            "A separate judge model was not asked to grade diffs.",
            "Records that blinded judging did not run.",
        ),
        _finding(
            "no-invented-scores",
            "Scores were not invented to fill the gap.",
            "Records that missing scores were left empty.",
        ),
        _finding(
            "no-transcript",
            "No transcript exists, so no leak audit of opened files applies.",
            "Records that a leak audit had no transcripts.",
        ),
        _finding(
            "no-leak-events",
            "No run opened an instruction file, saw another condition's text, saw a rubric, or saw a probe test.",
            "Records the leak-audit consequence of having no sessions.",
        ),
        _finding(
            "nothing-removed",
            "The pre-audit instruction set was empty, so the rule removed no file.",
            "Records the prune decision for an empty instruction set.",
        ),
        _finding(
            "missing-median",
            "With either median missing, `keep_larger_text_set` returns false, which would drop a larger set.",
            "Records how a missing median applies the prune rule.",
        ),
        _finding(
            "no-larger-set",
            "There was no larger set.",
            "Records that the false result had no larger instruction set to drop.",
        ),
        _finding(
            "readme-outside",
            "`README.md` is a repository title, not an instruction set, and its blob is unchanged.",
            "Records that README.md was outside the instruction set.",
        ),
        _finding(
            "nothing-earned",
            "No pre-audit file earned a context window as agent instruction text.",
            "Records the empirical result of an empty instruction set.",
        ),
        _finding(
            "docs-unopened",
            "Docs and skills were not opened by an eval agent, because no eval agent ran.",
            "Records that no eval agent opened docs or skills.",
        ),
        _finding(
            "kept-judgment",
            "The prune rule is the one kept judgment, as the pre-registered audit record and as `keep_larger_text_set`.",
            "Records the status of the one kept judgment.",
        ),
        _finding(
            "rule-not-scored",
            "It was not an ablation condition and it has no rubric score.",
            "Records that the kept judgment was not scored by an ablation.",
        ),
    )


LEDGER: dict[str, FileRecord] = {
    "README.md": FileRecord(
        bytes_before=18,
        role="human_title",
        units=(
            Unit(
                unit_id="repository-title",
                excerpt="# seeker-dapp-ten",
                classification=OTHER_CLASS,
                reason=(
                    "Repository title. It does not tell an agent how to "
                    "change the product."
                ),
            ),
        ),
    ),
    "docs/agent-text-prune-rule.md": FileRecord(
        bytes_before=0,
        role="audit_record",
        units=(
            Unit(
                unit_id="preregistration-status",
                excerpt=(
                    "Committed before any ablation run, against baseline "
                    "`1e428b4ffdcf3066edac5b7af8e0a2633972b169`."
                ),
                classification=OTHER_CLASS,
                reason="Records that the rule was committed against the baseline before measurement.",
            ),
            Unit(
                unit_id="audit-record-scope",
                excerpt="This file is an audit record, not product guidance.",
                classification=OTHER_CLASS,
                reason="Scopes the file as an audit record.",
            ),
            Unit(
                unit_id="prune-threshold",
                excerpt=f"Rule: {PRUNE_RULE_TEXT}.",
                classification="irreducible_judgment",
                reason=(
                    "The two-point margin is the pre-registered decision. "
                    "keep_larger_text_set implements the comparison; the "
                    "sentence stays so the rule cannot be rewritten after a run."
                ),
            ),
        ),
    ),
    REPORT_REL: FileRecord(
        bytes_before=0,
        role="audit_record",
        units=_report_units(),
    ),
}


def keep_larger_text_set(
    median_larger: int | None, median_smaller: int | None
) -> bool:
    """Return whether the larger text set clears the pre-registered margin.

    Missing medians do not clear it. Values outside 0 through 10 are rejected.
    """

    if median_larger is None or median_smaller is None:
        return False
    if not _on_scale(median_larger) or not _on_scale(median_smaller):
        raise ValueError("rubric medians must be integers from 0 through 10")
    return median_larger - median_smaller >= MARGIN


def _on_scale(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= 10


def discover(root: Path) -> list[str]:
    found: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [name for name in dirnames if name not in {".git", "node_modules"}]
        for name in filenames:
            rel = Path(dirpath, name).relative_to(root).as_posix()
            parts = rel.split("/")
            under_agent_dir = any(part in {".cursor", ".claude"} for part in parts)
            if (
                name in FORBIDDEN_NAMES
                or Path(name).suffix in {".md", ".mdc"}
                or under_agent_dir
            ):
                found.append(rel)
    return sorted(found)


def class_counts(record: FileRecord) -> dict[str, int]:
    counts = {name: 0 for name in CLAIM_CLASSES}
    for unit in record.units:
        if unit.classification in counts:
            counts[unit.classification] += 1
    return counts


def markdown_table(headers: list[str], rows: list[list[str]]) -> str:
    head = "| " + " | ".join(headers) + " |"
    rule = "| " + " | ".join("---" for _ in headers) + " |"
    body = ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join([head, rule, *body])


def render_inventory_table(sizes: dict[str, int]) -> str:
    headers = [
        "path",
        "bytes before",
        "bytes after",
        "restates code",
        "mechanically enforceable",
        "irreducible judgment",
    ]
    rows: list[list[str]] = []
    totals = [0, 0, 0, 0, 0]
    for rel in sorted(LEDGER):
        record = LEDGER[rel]
        counts = class_counts(record)
        values = [
            record.bytes_before,
            sizes[rel],
            counts["restates_code"],
            counts["mechanically_enforceable"],
            counts["irreducible_judgment"],
        ]
        rows.append([rel, *[str(value) for value in values]])
        for index, value in enumerate(values):
            totals[index] += value
    rows.append(["TOTAL", *[str(value) for value in totals]])
    return markdown_table(headers, rows)


def render_classification_table() -> str:
    headers = ["path", "unit", "class", "excerpt", "reason"]
    rows: list[list[str]] = []
    for rel in sorted(LEDGER):
        for unit in LEDGER[rel].units:
            rows.append(
                [rel, unit.unit_id, unit.classification, unit.excerpt, unit.reason]
            )
    return markdown_table(headers, rows)


def prose_sentences(rel: str, text: str) -> list[str]:
    if rel == REPORT_REL:
        for name in ("inventory", "classification", "scorecard", "eval-record"):
            text = replace_region(text, name, "")
    sentences: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("<!--"):
            continue
        if stripped.startswith("#") and rel != "README.md":
            continue
        for part in _split_sentences(stripped):
            sentences.append(part)
    return sentences


def _split_sentences(line: str) -> list[str]:
    return [part.strip() for part in re.split(r"(?<=\.)\s+", line) if part.strip()]


def render_scorecard() -> str:
    headers = ["condition", "replicate 1", "replicate 2", "replicate 3", "median"]
    rows = [
        [label, "not_run", "not_run", "not_run", "not_run"]
        for label in ("A", "B", "C")
    ]
    return markdown_table(headers, rows)


def render_eval_record(root: Path) -> dict[str, object]:
    tree = _git(root, ["rev-parse", f"{BASELINE_COMMIT}^{{tree}}"])
    baseline_files = _git_lines(root, ["ls-tree", "-r", "--name-only", BASELINE_COMMIT])
    instruction_files = [
        rel for rel in baseline_files if _is_instruction_path(rel)
    ]
    conditions = {
        label: {
            "commit": BASELINE_COMMIT,
            "instruction_files": instruction_files,
            "label": description,
            "tree": tree,
        }
        for label, description in (
            ("A", "full pre-audit instructions and skills"),
            ("B", "domain-only instructions"),
            ("C", "minimal root instructions"),
        )
    }
    trees = {item["tree"] for item in conditions.values()}
    return {
        "agent_sessions_started": 0,
        "baseline_commit": BASELINE_COMMIT,
        "baseline_files": baseline_files,
        "baseline_tree": tree,
        "cli_found": [],
        "cli_searched": list(CLI_SEARCHED),
        "condition_trees_identical": len(trees) == 1,
        "conditions": conditions,
        "eval_status": "not_run",
        "judge_model_invoked": False,
        "leak_audit": {
            "files_opened_by_eval_agents": None,
            "reason": "no sessions",
            "saw_other_condition_text": None,
            "saw_probe_tests": None,
            "saw_rubric": None,
            "status": "not_applicable",
        },
        "measured_on": MEASURED_ON,
        "preregistration_commit": PREREGISTRATION_COMMIT,
        "probe_tests_written": False,
        "replicates_completed": 0,
        "replicates_planned": 3,
        "rubric_written": False,
        "scores": None,
    }


def render_eval_block(root: Path) -> str:
    payload = json.dumps(render_eval_record(root), indent=2, sort_keys=True)
    return f"```json\n{payload}\n```"


def extract_region(text: str, name: str) -> str:
    start = f"<!-- {name}:start -->"
    end = f"<!-- {name}:end -->"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f"region {name} markers must appear once")
    _pre, rest = text.split(start, 1)
    body, _post = rest.split(end, 1)
    return body.strip("\n")


def replace_region(text: str, name: str, body: str) -> str:
    start = f"<!-- {name}:start -->"
    end = f"<!-- {name}:end -->"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f"region {name} markers must appear once")
    pre, rest = text.split(start, 1)
    _mid, post = rest.split(end, 1)
    return f"{pre}{start}\n{body.rstrip()}\n{end}{post}"


def splice(text: str, sizes: dict[str, int], root: Path) -> str:
    text = replace_region(text, "inventory", render_inventory_table(sizes))
    text = replace_region(text, "classification", render_classification_table())
    text = replace_region(text, "scorecard", render_scorecard())
    text = replace_region(text, "eval-record", render_eval_block(root))
    return text


def disk_sizes(root: Path) -> dict[str, int]:
    return {rel: (root / rel).stat().st_size for rel in LEDGER}


def write_report(root: Path = ROOT) -> None:
    path = root / REPORT_REL
    text = path.read_text(encoding="utf-8")
    for _ in range(12):
        sizes = disk_sizes(root)
        sizes[REPORT_REL] = len(text.encode("utf-8"))
        updated = splice(text, sizes, root)
        if updated == text:
            path.write_text(updated, encoding="utf-8")
            if path.stat().st_size != len(updated.encode("utf-8")):
                raise RuntimeError("written report size does not match its bytes")
            return
        text = updated
    raise RuntimeError("inventory table did not converge")


def validate(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    found = discover(root)
    known = sorted(LEDGER)
    if found != known:
        errors.append(f"discovered files {found} != ledger {known}")
    for rel in found:
        if _is_instruction_path(rel):
            errors.append(f"instruction path is present: {rel}")
    for rel, record in LEDGER.items():
        path = root / rel
        if not path.is_file():
            errors.append(f"missing ledger file: {rel}")
            continue
        text = path.read_text(encoding="utf-8")
        if record.role == "human_title":
            if rel != "README.md" or text != README_TEXT:
                errors.append(f"{rel} is not the unchanged repository title")
        elif record.role == "audit_record":
            if rel not in AUDIT_RECORDS:
                errors.append(f"{rel} is not an allowed audit record")
        else:
            errors.append(f"{rel} has role {record.role}")
        if not record.units:
            errors.append(f"{rel} has no examined units")
        try:
            sentences = prose_sentences(rel, text)
        except ValueError as exc:
            errors.append(str(exc))
            sentences = []
        excerpts = [unit.excerpt for unit in record.units]
        if sentences != excerpts:
            errors.append(
                f"{rel} sentences != examined units ({len(sentences)} vs {len(excerpts)})"
            )
        for unit in record.units:
            if unit.classification not in ALLOWED_CLASSES:
                errors.append(f"{rel} {unit.unit_id} has unknown class")
            if unit.classification in {"restates_code", "mechanically_enforceable"}:
                errors.append(
                    f"{rel} still contains {unit.classification}: {unit.unit_id}"
                )
            if not unit.excerpt or unit.excerpt not in text:
                errors.append(f"{rel} missing excerpt for {unit.unit_id}")
            if "|" in unit.excerpt or "\n" in unit.excerpt:
                errors.append(f"{rel} excerpt for {unit.unit_id} is not a single table cell")
            if not unit.reason or "|" in unit.reason or "\n" in unit.reason:
                errors.append(f"{rel} reason for {unit.unit_id} is empty or multi-line")
            if (
                unit.classification == "irreducible_judgment"
                and len(unit.excerpt) > MAX_JUDGMENT_EXCERPT_CHARS
            ):
                errors.append(f"{rel} judgment {unit.unit_id} exceeds {MAX_JUDGMENT_EXCERPT_CHARS}")
    report = root / REPORT_REL
    if report.is_file():
        text = report.read_text(encoding="utf-8")
        sizes = disk_sizes(root)
        regions = {
            "inventory": render_inventory_table(sizes),
            "classification": render_classification_table(),
            "scorecard": render_scorecard(),
            "eval-record": render_eval_block(root),
        }
        for name, expected in regions.items():
            try:
                actual = extract_region(text, name)
            except ValueError as exc:
                errors.append(str(exc))
                continue
            if actual != expected:
                errors.append(f"report region {name} does not match the generator")
        for command in CLI_SEARCHED:
            if command not in text:
                errors.append(f"report omits searched CLI {command}")
        if PRUNE_RULE_TEXT not in (root / "docs/agent-text-prune-rule.md").read_text(
            encoding="utf-8"
        ):
            errors.append("prune rule file lost the pre-registered sentence")
    return errors


def _is_instruction_path(rel: str) -> bool:
    name = rel.split("/")[-1]
    return name in FORBIDDEN_NAMES or rel.startswith(FORBIDDEN_PREFIXES)


def _git(root: Path, args: list[str]) -> str:
    return subprocess.check_output(["git", *args], cwd=root, text=True).strip()


def _git_lines(root: Path, args: list[str]) -> list[str]:
    text = subprocess.check_output(["git", *args], cwd=root, text=True)
    return [line for line in text.splitlines() if line]


def main(argv: list[str]) -> int:
    if "--write" in argv:
        write_report(ROOT)
    errors = validate(ROOT)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    if "--check" in argv or "--write" in argv:
        return 0
    sizes = disk_sizes(ROOT)
    json.dump(
        {
            "inventory": render_inventory_table(sizes),
            "eval": render_eval_record(ROOT),
        },
        sys.stdout,
        indent=2,
        sort_keys=True,
    )
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
