# Agent-facing text audit

No rubric scores were assigned. This report records the inventory, the classification of every examined claim, and the measurements that could be run on this repository.

## Inventory

<!-- inventory:start -->
| path | bytes before | bytes after | restates code | mechanically enforceable | irreducible judgment |
| --- | --- | --- | --- | --- | --- |
| README.md | 18 | 18 | 0 | 0 | 0 |
| docs/agent-text-audit-report.md | 0 | 15252 | 0 | 0 | 0 |
| docs/agent-text-prune-rule.md | 0 | 304 | 0 | 0 | 1 |
| TOTAL | 18 | 15574 | 0 | 0 | 1 |
<!-- inventory:end -->

`bytes before` is the size in the baseline commit named by the eval record. Files added by this audit have `bytes before` 0. `bytes after` is the size of the file on disk. The inventory lists every markdown file and every rule or skill file. Known instruction paths (`AGENTS.md`, `CLAUDE.md`, `SKILL.md`, `.cursorrules`, `.cursor/`, `.claude/`) fail the inventory tests if they appear.

## Classification

<!-- classification:start -->
| path | unit | class | excerpt | reason |
| --- | --- | --- | --- | --- |
| README.md | repository-title | not_agent_instruction | # seeker-dapp-ten | Repository title. It does not tell an agent how to change the product. |
| docs/agent-text-audit-report.md | no-scores | not_agent_instruction | No rubric scores were assigned. | Records that the scorecard has no scores. |
| docs/agent-text-audit-report.md | report-scope | not_agent_instruction | This report records the inventory, the classification of every examined claim, and the measurements that could be run on this repository. | States the scope of this audit record. |
| docs/agent-text-audit-report.md | bytes-before-defined | not_agent_instruction | `bytes before` is the size in the baseline commit named by the eval record. | Defines the bytes before column. |
| docs/agent-text-audit-report.md | bytes-before-zero | not_agent_instruction | Files added by this audit have `bytes before` 0. | Defines bytes before for files that were not in the baseline. |
| docs/agent-text-audit-report.md | bytes-after-defined | not_agent_instruction | `bytes after` is the size of the file on disk. | Defines the bytes after column. |
| docs/agent-text-audit-report.md | inventory-coverage | not_agent_instruction | The inventory lists every markdown file and every rule or skill file. | States which files the inventory includes. |
| docs/agent-text-audit-report.md | forbidden-paths | not_agent_instruction | Known instruction paths (`AGENTS.md`, `CLAUDE.md`, `SKILL.md`, `.cursorrules`, `.cursor/`, `.claude/`) fail the inventory tests if they appear. | Describes the lint that rejects new instruction files. |
| docs/agent-text-audit-report.md | three-classes | not_agent_instruction | Counts in the inventory cover three classes: `restates_code`, `mechanically_enforceable`, and `irreducible_judgment`. | Names the three claim classes. |
| docs/agent-text-audit-report.md | other-class | not_agent_instruction | Units classed `not_agent_instruction` were examined and do not instruct product work. | Defines the class used for text that is not a product instruction. |
| docs/agent-text-audit-report.md | judgment-cap | not_agent_instruction | A kept `irreducible_judgment` excerpt longer than 400 characters fails the inventory tests. | States the length cap enforced for a kept judgment. |
| docs/agent-text-audit-report.md | comparison-function | not_agent_instruction | The two-point comparison is `keep_larger_text_set` in `scripts/agent_text_inventory.py`. | Points at the executable form of the prune comparison. |
| docs/agent-text-audit-report.md | why-sentence-stays | not_agent_instruction | The sentence in `docs/agent-text-prune-rule.md` stays because that file was committed before any ablation measurement. | Records why the pre-registered sentence was not deleted. |
| docs/agent-text-audit-report.md | prereg-pointer | not_agent_instruction | The eval record names that commit. | Points at the pre-registration commit in the eval record. |
| docs/agent-text-audit-report.md | ci-command | not_agent_instruction | `.github/workflows/agent-text.yml` runs `python3 -m unittest discover -s tests -v`. | Names the CI command that runs these checks. |
| docs/agent-text-audit-report.md | tests-rebuild | not_agent_instruction | Those tests rebuild the generated regions below from `scripts/agent_text_inventory.py` and from git. | States that the generated regions are checked against the script and git. |
| docs/agent-text-audit-report.md | tests-reject | not_agent_instruction | They reject an unclassified markdown, rule, or skill file, a surviving `restates_code` or `mechanically_enforceable` claim, and any rubric score in the scorecard. | States which failures the inventory tests reject. |
| docs/agent-text-audit-report.md | no-product-source | not_agent_instruction | The baseline tree had no product source to fix. | Records that there was no product code to repair. |
| docs/agent-text-audit-report.md | identity-pointer | not_agent_instruction | Baseline commit, tree, files, and condition identity are in the eval record. | Points at the eval record for the baseline identity. |
| docs/agent-text-audit-report.md | conditions-same-commit | not_agent_instruction | Conditions A (full pre-audit instructions and skills), B (domain-only instructions), and C (minimal root instructions) are that commit. | Records that A, B, and C share the baseline commit. |
| docs/agent-text-audit-report.md | no-diff | not_agent_instruction | There is no instruction-text diff to ablate. | Records that conditions A, B, and C are one tree. |
| docs/agent-text-audit-report.md | no-task | not_agent_instruction | No representative task was available in git history or the GitHub issue and pull-request lists on 2026-12-06. | Records why no task was selected. |
| docs/agent-text-audit-report.md | history-one-commit | not_agent_instruction | History is the one baseline commit. | Records the git history that was searched. |
| docs/agent-text-audit-report.md | issues-empty | not_agent_instruction | The issue list was empty. | Records the GitHub issue search on 2026-12-06. |
| docs/agent-text-audit-report.md | pulls-empty | not_agent_instruction | The pull-request list was empty. | Records the GitHub pull-request search on 2026-12-06. |
| docs/agent-text-audit-report.md | wiki-absent | not_agent_instruction | The repository wiki endpoint returned 404 on 2026-12-06. | Records that the wiki held no extra docs at audit time. |
| docs/agent-text-audit-report.md | no-probes | not_agent_instruction | No rubric and no probe tests were written. | Records that probes were not invented for a missing task. |
| docs/agent-text-audit-report.md | no-session | not_agent_instruction | No headless coding-agent session was started. | Records that eval sessions were not started. |
| docs/agent-text-audit-report.md | cli-search | not_agent_instruction | The commands `cursor-agent`, `claude`, `codex`, `aider`, `gemini`, `agent`, and `grok` were not on `PATH` in this environment on 2026-12-06. | Records the CLI search on this environment. |
| docs/agent-text-audit-report.md | session-needs | not_agent_instruction | A session would also have needed a task and a difference between A, B, and C. | Records why a session was not a substitute measurement. |
| docs/agent-text-audit-report.md | no-judge | not_agent_instruction | A separate judge model was not asked to grade diffs. | Records that blinded judging did not run. |
| docs/agent-text-audit-report.md | no-invented-scores | not_agent_instruction | Scores were not invented to fill the gap. | Records that missing scores were left empty. |
| docs/agent-text-audit-report.md | no-transcript | not_agent_instruction | No transcript exists, so no leak audit of opened files applies. | Records that a leak audit had no transcripts. |
| docs/agent-text-audit-report.md | no-leak-events | not_agent_instruction | No run opened an instruction file, saw another condition's text, saw a rubric, or saw a probe test. | Records the leak-audit consequence of having no sessions. |
| docs/agent-text-audit-report.md | nothing-removed | not_agent_instruction | The pre-audit instruction set was empty, so the rule removed no file. | Records the prune decision for an empty instruction set. |
| docs/agent-text-audit-report.md | missing-median | not_agent_instruction | With either median missing, `keep_larger_text_set` returns false, which would drop a larger set. | Records how a missing median applies the prune rule. |
| docs/agent-text-audit-report.md | no-larger-set | not_agent_instruction | There was no larger set. | Records that the false result had no larger instruction set to drop. |
| docs/agent-text-audit-report.md | readme-outside | not_agent_instruction | `README.md` is a repository title, not an instruction set, and its blob is unchanged. | Records that README.md was outside the instruction set. |
| docs/agent-text-audit-report.md | nothing-earned | not_agent_instruction | No pre-audit file earned a context window as agent instruction text. | Records the empirical result of an empty instruction set. |
| docs/agent-text-audit-report.md | docs-unopened | not_agent_instruction | Docs and skills were not opened by an eval agent, because no eval agent ran. | Records that no eval agent opened docs or skills. |
| docs/agent-text-audit-report.md | kept-judgment | not_agent_instruction | The prune rule is the one kept judgment, as the pre-registered audit record and as `keep_larger_text_set`. | Records the status of the one kept judgment. |
| docs/agent-text-audit-report.md | rule-not-scored | not_agent_instruction | It was not an ablation condition and it has no rubric score. | Records that the kept judgment was not scored by an ablation. |
| docs/agent-text-prune-rule.md | preregistration-status | not_agent_instruction | Committed before any ablation run, against baseline `1e428b4ffdcf3066edac5b7af8e0a2633972b169`. | Records that the rule was committed against the baseline before measurement. |
| docs/agent-text-prune-rule.md | audit-record-scope | not_agent_instruction | This file is an audit record, not product guidance. | Scopes the file as an audit record. |
| docs/agent-text-prune-rule.md | prune-threshold | irreducible_judgment | Rule: drop the larger text set unless its median rubric score beats the smaller set by at least 2 points on a 10-point scale. | The two-point margin is the pre-registered decision. keep_larger_text_set implements the comparison; the sentence stays so the rule cannot be rewritten after a run. |
<!-- classification:end -->

Counts in the inventory cover three classes: `restates_code`, `mechanically_enforceable`, and `irreducible_judgment`. Units classed `not_agent_instruction` were examined and do not instruct product work. A kept `irreducible_judgment` excerpt longer than 400 characters fails the inventory tests.

The two-point comparison is `keep_larger_text_set` in `scripts/agent_text_inventory.py`. The sentence in `docs/agent-text-prune-rule.md` stays because that file was committed before any ablation measurement. The eval record names that commit.

## Checks

`.github/workflows/agent-text.yml` runs `python3 -m unittest discover -s tests -v`. Those tests rebuild the generated regions below from `scripts/agent_text_inventory.py` and from git. They reject an unclassified markdown, rule, or skill file, a surviving `restates_code` or `mechanically_enforceable` claim, and any rubric score in the scorecard. The baseline tree had no product source to fix.

## What was measured

Baseline commit, tree, files, and condition identity are in the eval record. Conditions A (full pre-audit instructions and skills), B (domain-only instructions), and C (minimal root instructions) are that commit. There is no instruction-text diff to ablate.

No representative task was available in git history or the GitHub issue and pull-request lists on 2026-12-06. History is the one baseline commit. The issue list was empty. The pull-request list was empty. The repository wiki endpoint returned 404 on 2026-12-06. No rubric and no probe tests were written.

## What was not run

No headless coding-agent session was started. The commands `cursor-agent`, `claude`, `codex`, `aider`, `gemini`, `agent`, and `grok` were not on `PATH` in this environment on 2026-12-06. A session would also have needed a task and a difference between A, B, and C. A separate judge model was not asked to grade diffs. Scores were not invented to fill the gap.

No transcript exists, so no leak audit of opened files applies. No run opened an instruction file, saw another condition's text, saw a rubric, or saw a probe test.

### Scorecard

<!-- scorecard:start -->
| condition | replicate 1 | replicate 2 | replicate 3 | median |
| --- | --- | --- | --- | --- |
| A | not_run | not_run | not_run | not_run |
| B | not_run | not_run | not_run | not_run |
| C | not_run | not_run | not_run | not_run |
<!-- scorecard:end -->

<!-- eval-record:start -->
```json
{
  "agent_sessions_started": 0,
  "baseline_commit": "1e428b4ffdcf3066edac5b7af8e0a2633972b169",
  "baseline_files": [
    "README.md"
  ],
  "baseline_tree": "a5337af5d1ae6b1452a25bfb84b69934c4e01696",
  "cli_found": [],
  "cli_searched": [
    "cursor-agent",
    "claude",
    "codex",
    "aider",
    "gemini",
    "agent",
    "grok"
  ],
  "condition_trees_identical": true,
  "conditions": {
    "A": {
      "commit": "1e428b4ffdcf3066edac5b7af8e0a2633972b169",
      "instruction_files": [],
      "label": "full pre-audit instructions and skills",
      "tree": "a5337af5d1ae6b1452a25bfb84b69934c4e01696"
    },
    "B": {
      "commit": "1e428b4ffdcf3066edac5b7af8e0a2633972b169",
      "instruction_files": [],
      "label": "domain-only instructions",
      "tree": "a5337af5d1ae6b1452a25bfb84b69934c4e01696"
    },
    "C": {
      "commit": "1e428b4ffdcf3066edac5b7af8e0a2633972b169",
      "instruction_files": [],
      "label": "minimal root instructions",
      "tree": "a5337af5d1ae6b1452a25bfb84b69934c4e01696"
    }
  },
  "eval_status": "not_run",
  "judge_model_invoked": false,
  "leak_audit": {
    "files_opened_by_eval_agents": null,
    "reason": "no sessions",
    "saw_other_condition_text": null,
    "saw_probe_tests": null,
    "saw_rubric": null,
    "status": "not_applicable"
  },
  "measured_on": "2026-12-06",
  "preregistration_commit": "d3ccba611175e694aa13ee79fb89001bd9ebe4e2",
  "probe_tests_written": false,
  "replicates_completed": 0,
  "replicates_planned": 3,
  "rubric_written": false,
  "scores": null
}
```
<!-- eval-record:end -->

## Prune outcome

The pre-audit instruction set was empty, so the rule removed no file. With either median missing, `keep_larger_text_set` returns false, which would drop a larger set. There was no larger set. `README.md` is a repository title, not an instruction set, and its blob is unchanged.

No pre-audit file earned a context window as agent instruction text. Docs and skills were not opened by an eval agent, because no eval agent ran. The prune rule is the one kept judgment, as the pre-registered audit record and as `keep_larger_text_set`. It was not an ablation condition and it has no rubric score.
