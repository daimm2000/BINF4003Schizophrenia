> Current active protocol: neutral-input-v1. Existing v0.2 inputs were revised in place; earlier inputs/results are backed up. See [current revision and run instructions](</path/to/project/code/llm_judge_pilot/PROMPT_REVISION_NOTES.md>). Any description below of separate case catalogs or earlier run names is historical.

# Pilot v0.2: 10 definitions, 10 relations and 10 case paragraphs

This is a new frozen development sample. It preserves the original pilot, configuration and results. No API request was made to prepare it.

| Task | Unit | Prepared requests |
|---|---|---:|
| A | 10 definitions, five positive-related and five negative-related | 10 |
| B | 10 typed relations: seven is_a, two has_indicator and one member_of | 10 |
| C | 10 focal paragraphs from 10 publications, two conditions each | 20 |
| All | | **40** |

The two C conditions review original HPO candidate annotations and local-only candidate annotations separately. They do not implement an automatic HPO-plus-extension system. The HPO candidate catalog is a retrieved shortlist; the local catalog contains the 61 concepts, so specificity results remain conditional on catalog availability.

The definition sample adds Asociality, Reduced speech quantity, Referential experience and Externally controlled feelings to the six earlier definition targets. The relation sample adds social-behavior placement, an asociality indicator link and two subtype counterexample challenges. Prior relation decisions are not sent to the judge. These are calibration cases, not ten known-valid hierarchy edges.

The paragraph sample covers positive/negative findings, historical/current context, uncertainty and explicit absence. It is selected using scope/assertion diversity and a fixed seed, not prior mapping grades. All publications remain development/exposed sources. The original v0.1 sample is not replaced or relabeled.

## IDs are version-specific

- `A-001` to `A-010`: ten definition packets.
- `B-001` to `B-010`: ten relation packets.
- `C-001-V1` / `C-001-V2` through `C-010-V1` / `C-010-V2`: ten paragraphs, two candidate bundles each.

Always identify an item together with its prepared version. A reused item ID in v0.1 and v0.2 does not guarantee identical input. Do not copy old scores into the new dataset or combine the two versions' statistics. Overlapping definitions or paragraphs may require another request under the new frozen protocol.

## Run separately

Use the terminal in which your active `OPENAI_API_KEY` is exported. The wrapper fixes the model to **gpt-6.2-sol**, reasoning effort **medium**, the new prepared dataset and one shared run name. It does not read a `.env` file or display the key.

**A — 10 definitions:**

```bash
bash "/path/to/project/code/llm_judge_pilot/run_pilot10.sh" A --execute
```

**B — 10 relations:**

```bash
bash "/path/to/project/code/llm_judge_pilot/run_pilot10.sh" B --execute
```

**C — 10 paragraphs, 20 requests:**

```bash
bash "/path/to/project/code/llm_judge_pilot/run_pilot10.sh" C --execute
```

## Run all three

```bash
bash "/path/to/project/code/llm_judge_pilot/run_pilot10.sh" all --execute
```

This runs the same 40 prepared inputs; it does not create a second sample. Previously completed valid items in this new run are skipped. Individual tasks can be interrupted and resumed, but editing the runner, prompt or model settings requires a new run configuration.

Remove `--execute` from any command to preview without network access or API key access. Requests made with `--execute` can incur API charges; transient retries may add attempts.

For a smaller first check, run a specific definition:

```bash
bash "/path/to/project/code/llm_judge_pilot/run_pilot10.sh" A --item-id A-001 --execute
```

For a specific paired paragraph:

```bash
bash "/path/to/project/code/llm_judge_pilot/run_pilot10.sh" C --item-id C-001-V1 --item-id C-001-V2 --execute
```

## Summarize

```bash
bash "/path/to/project/code/llm_judge_pilot/run_pilot10.sh" summary
```

Results are saved in:

`/path/to/project/code/outputs/llm_judge_pilot_v02/runs/sol_medium_10A10B10C_neutral01/`

Successful individual results use `.result.json`. `summary.md` is the readable summary; `scores.jsonl` and `summary.json` support later analysis. Old error records can coexist with a later successful result; the validated `.result.json` is authoritative. Agreement/kappa requires independently completed human scores; the program does not invent them.

Prepared inputs and paragraph previews are listed in [the v0.2 overview](</path/to/project/code/outputs/llm_judge_pilot_v02/PILOT_OVERVIEW.md>). The earlier detailed method and API guide remains in [README](</path/to/project/code/llm_judge_pilot/README.md>).
