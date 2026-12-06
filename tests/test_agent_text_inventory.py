"""Locks for the agent-text inventory and the pre-registered prune rule."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import agent_text_inventory as inventory


def _git(args: list[str], *, text: bool = True) -> str | bytes:
    output = subprocess.check_output(["git", *args], cwd=ROOT, text=text)
    if isinstance(output, str):
        return output.strip()
    return output


class PruneRuleTests(unittest.TestCase):
    def test_margin_keeps_only_a_two_point_win(self) -> None:
        self.assertEqual(inventory.MARGIN, 2)
        self.assertTrue(inventory.keep_larger_text_set(8, 6))
        self.assertTrue(inventory.keep_larger_text_set(10, 8))
        self.assertTrue(inventory.keep_larger_text_set(2, 0))
        self.assertFalse(inventory.keep_larger_text_set(8, 7))
        self.assertFalse(inventory.keep_larger_text_set(8, 8))
        self.assertFalse(inventory.keep_larger_text_set(1, 0))

    def test_missing_scores_do_not_keep_the_larger_set(self) -> None:
        self.assertFalse(inventory.keep_larger_text_set(None, None))
        self.assertFalse(inventory.keep_larger_text_set(None, 5))
        self.assertFalse(inventory.keep_larger_text_set(5, None))

    def test_off_scale_scores_are_rejected(self) -> None:
        for larger, smaller in ((11, 8), (-1, 0), (True, 0), (8, False)):
            with self.assertRaises(ValueError):
                inventory.keep_larger_text_set(larger, smaller)  # type: ignore[arg-type]


class InventoryTests(unittest.TestCase):
    def test_repository_matches_the_ledger(self) -> None:
        self.assertEqual(inventory.validate(ROOT), [])

    def test_every_sentence_is_classified(self) -> None:
        for rel, record in inventory.LEDGER.items():
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertEqual(
                inventory.prose_sentences(rel, text),
                [unit.excerpt for unit in record.units],
                rel,
            )

    def test_claim_totals(self) -> None:
        totals = {name: 0 for name in inventory.CLAIM_CLASSES}
        for record in inventory.LEDGER.values():
            for name, count in inventory.class_counts(record).items():
                totals[name] += count
        self.assertEqual(
            totals,
            {
                "restates_code": 0,
                "mechanically_enforceable": 0,
                "irreducible_judgment": 1,
            },
        )

    def test_baseline_tree_is_only_the_readme(self) -> None:
        tree = _git(["rev-parse", f"{inventory.BASELINE_COMMIT}^{{tree}}"])
        self.assertEqual(tree, inventory.BASELINE_TREE)
        files = _git(["ls-tree", "-r", "--name-only", inventory.BASELINE_COMMIT])
        self.assertEqual(files.split(), ["README.md"])
        blob = _git(["rev-parse", f"{inventory.BASELINE_COMMIT}:README.md"])
        self.assertEqual(blob, inventory.README_BLOB)
        self.assertEqual((ROOT / "README.md").read_bytes(), _git(["cat-file", "blob", inventory.README_BLOB], text=False))

    def test_bytes_before_follow_the_baseline_commit(self) -> None:
        for rel, record in inventory.LEDGER.items():
            spec = f"{inventory.BASELINE_COMMIT}:{rel}"
            exists = subprocess.run(
                ["git", "cat-file", "-e", spec],
                cwd=ROOT,
                capture_output=True,
                check=False,
            )
            if exists.returncode == 0:
                blob = _git(["cat-file", "blob", spec], text=False)
                self.assertEqual(record.bytes_before, len(blob))
                self.assertEqual((ROOT / rel).read_bytes(), blob)
            else:
                self.assertEqual(record.bytes_before, 0, rel)

    def test_scorecard_and_eval_record_assign_no_scores(self) -> None:
        text = (ROOT / inventory.REPORT_REL).read_text(encoding="utf-8")
        scorecard = inventory.extract_region(text, "scorecard")
        self.assertEqual(scorecard, inventory.render_scorecard())
        for line in scorecard.splitlines():
            if not line.startswith("|") or "condition" in line or "---" in line:
                continue
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            self.assertIn(cells[0], {"A", "B", "C"})
            self.assertEqual(cells[1:], ["not_run", "not_run", "not_run", "not_run"])

        raw = inventory.extract_region(text, "eval-record")
        self.assertTrue(raw.startswith("```json\n"))
        record = json.loads(raw.removeprefix("```json\n").removesuffix("\n```"))
        self.assertEqual(record["eval_status"], "not_run")
        self.assertIsNone(record["scores"])
        self.assertEqual(record["replicates_completed"], 0)
        self.assertEqual(record["replicates_planned"], 3)
        self.assertEqual(record["agent_sessions_started"], 0)
        self.assertFalse(record["probe_tests_written"])
        self.assertFalse(record["rubric_written"])
        self.assertFalse(record["judge_model_invoked"])
        self.assertTrue(record["condition_trees_identical"])
        self.assertEqual(record["baseline_files"], ["README.md"])
        self.assertEqual(record["cli_found"], [])
        self.assertEqual(record["leak_audit"]["status"], "not_applicable")
        self.assertIsNone(record["leak_audit"]["saw_other_condition_text"])
        self.assertIsNone(record["leak_audit"]["saw_rubric"])
        self.assertIsNone(record["leak_audit"]["saw_probe_tests"])
        self.assertIsNone(record["leak_audit"]["files_opened_by_eval_agents"])
        for label in ("A", "B", "C"):
            condition = record["conditions"][label]
            self.assertEqual(condition["commit"], inventory.BASELINE_COMMIT)
            self.assertEqual(condition["tree"], inventory.BASELINE_TREE)
            self.assertEqual(condition["instruction_files"], [])

    def test_preregistration_commit_has_no_report_when_present(self) -> None:
        sha = inventory.PREREGISTRATION_COMMIT
        exists = subprocess.run(
            ["git", "cat-file", "-e", sha],
            cwd=ROOT,
            capture_output=True,
            check=False,
        )
        if exists.returncode != 0:
            return
        files = _git(["ls-tree", "-r", "--name-only", sha]).split()
        self.assertIn("docs/agent-text-prune-rule.md", files)
        self.assertNotIn(inventory.REPORT_REL, files)
        blob = _git(["show", f"{sha}:docs/agent-text-prune-rule.md"])
        self.assertIn(inventory.PRUNE_RULE_TEXT, blob)

    def test_workflow_runs_the_inventory_tests(self) -> None:
        workflow = (ROOT / ".github/workflows/agent-text.yml").read_text(encoding="utf-8")
        self.assertIn("python3 -m unittest discover -s tests -v", workflow)
        self.assertIn("fetch-depth: 0", workflow)


if __name__ == "__main__":
    unittest.main()
