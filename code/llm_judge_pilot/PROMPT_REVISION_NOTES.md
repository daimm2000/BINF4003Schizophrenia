# In-place prompt revision: neutral-input-v1

The existing active files and `outputs/llm_judge_pilot_v02/` were updated in place at the user's request. Earlier prepared inputs, code and results were backed up first in:

`/path/to/project/code/outputs/llm_judge_prompt_backups/before_neutral_001/`

The original v0.1 prepared dataset remains untouched. Existing v0.2 run directories are retained. Do not combine earlier scores with the new prompt protocol. To summarize old scores against old packets, supply the backed-up `prepared_v02` directory as `--out` and the original run name.

## Changes to judge-visible material

1. Removed all author-written `boundary` and `coding_note` fields from definition, edge and case catalogs. These included conclusions about particular proposed parents. Definitions remain the submitted objects; their wording has not been rewritten to obtain different scores.
2. Removed the independent-clinical-source target field that could predispose a particular definition to abstention. Source authority, fidelity and clinical corroboration are now distinguished without specifying an expected item result.
3. Removed symptom-specific inference examples and representation-gain expectations from the reviewer instructions. Retained generic evidence, scope and context rules that apply equally to either candidate.
4. Split the instruction bundle into common rules and task-specific A/B/C sections. Each API request sends only common rules plus its own task section. Both API adapters use the same selector.
5. Removed the requirement to always suggest a change. Empty issue lists, no counterexample and no revision are valid when supported; high and low scores have no preferred frequency.
6. Both annotations for a case paragraph now receive exactly the same shared comparison catalog, fields and ordering. The catalog is the union of the supplied HPO candidates and the 61 local definitions. Author coding notes are absent. Existing official HPO definitions and missing definitions are preserved.
7. Kept the same 10 definition targets, 10 relation candidates, 10 article paragraphs, source passages, proposed annotations and condition-ID mapping. No item was selected or removed because a model scored it poorly.

## Interpretation of case scores changed

C2/C4 now assess the candidate annotation bundles against shared comparison material. The shared catalog is neither an adjudicated gold standard nor the list of concepts the originating system was allowed to output. It can contain definitions that need correction. These scores must not be described as each original ontology's intrinsic coverage, an automatic mapping system's performance, or a causal hierarchy benefit. Removing asymmetric input catalogs controls one identified confound; it does not prove unbiased model judgments.

## Relation-sample interpretation remains

B still contains the same seven previously retained candidates and three previously rejected challenge candidates. That sampling history is private metadata, not supplied to either judge. Previous decisions are hypotheses under review, not clinical ground truth. For reports, describe the pilot sample composition and separate these cohorts; do not use the mixture as the average quality of retained hierarchy edges.

## Current files

- Active instructions: [instructions.txt](</path/to/project/code/llm_judge_pilot/instructions.txt>)
- Active inputs and previews: [PILOT_OVERVIEW.md](</path/to/project/code/outputs/llm_judge_pilot_v02/PILOT_OVERVIEW.md>)
- Original code and inputs: [backup](</path/to/project/code/outputs/llm_judge_prompt_backups/before_neutral_001/>)

The full instruction bundle is stored in the prepared folder for provenance. To inspect the actual system text of a particular API request, read its saved `.request.json`, which contains the selected task-specific text and no API key.

## Run commands

OpenAI GPT-6.2 Sol medium, 40 inputs:

```bash
bash "/path/to/project/code/llm_judge_pilot/run_pilot10.sh" all --execute
```

Claude Sonnet 5.5 medium, the same 40 inputs:

```bash
bash "/path/to/project/code/llm_judge_pilot/run_claude_pilot10.sh" all --execute
```

Replace `all` with `A`, `B` or `C` to run separately. Remove `--execute` for an offline preview. Completed items are skipped only within the matching new run; old results are not reused as new-prompt scores. Executed requests may incur charges.

The new run names are:

- `sol_medium_10A10B10C_neutral01`
- `sonnet55_medium_10A10B10C_neutral01`

Both live under `outputs/llm_judge_pilot_v02/runs/`. The unchanged `summary` wrapper commands now target these new run names. API credentials must be set in the launching terminal; none have been read or used during this revision.

## Checks and limitations

Regression checks cover the absence of identified editorial/verdict fields and parent-placement hints, paired catalog equality, task-isolated instructions, valid scoring, citation checking, resume behavior and compatibility of both providers. This is an input-leakage audit, not empirical proof of zero bias. Source selection, definition construction, model training and judge preferences remain potential influences. Independent human calibration and a later evaluation sample are still needed.
