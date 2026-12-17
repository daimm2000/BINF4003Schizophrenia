> **Revised C extension comparison:** Use [the new C run instructions](../outputs/llm_judge_extension_v03/RUN_INSTRUCTIONS.md) for HPO-only versus HPO-plus-extension. The earlier local-only C comparison below is historical; A/B are unchanged.

> Current active protocol: neutral-input-v1. Existing v0.2 inputs were revised in place; earlier inputs/results are backed up. See [current revision and run instructions](</path/to/project/code/llm_judge_pilot/PROMPT_REVISION_NOTES.md>). Any description below of separate case catalogs or earlier run names is historical.

# Source-linked LLM judge pilot

Prepared for the schizophrenia taxonomy project, 2 December 2026. English judge prompts and outputs; no API calls have been made during preparation.

The purpose of this pilot is to calibrate the rubric and the judge before a larger case-study review. It is not a clinical validation, held-out benchmark, or a test of treatment efficacy.

## What is sampled

| Task | Input unit | Default sample | Criteria |
|---|---|---:|---|
| A: definitions | One v0.4 definition, its boundary note, actual source excerpts and neighboring concepts | 6 | A1–A3 |
| B: relations | One typed edge, endpoint definitions, source excerpts and the provisional 78-node catalog | 6 | B1–B3; B1/B3 N/A for non-is_a |
| C: case annotations | One focal article paragraph, necessary verbatim supporting/context paragraphs, and the proposed annotation bundle | 12 paragraphs from 6 publications, two separate conditions = 24 requests | C1–C4 |
| Total | Independent requests, without conversational history | **36 requests** | Five-point anchors, plus explicit abstention |

Definitions are deliberately small: Delusion, Delusional perception, Delusion of special mission, Alogia, Blunted affect and Reduced facial emotional expression. They cover positive/negative findings, a component definition, a composed subtype and an ontology-assisted definition. This is a calibration challenge sample, not an unbiased estimate of all 78 nodes.

The edge sample includes ordinary is_a, composed-subtype and counterexample candidates, has_indicator and member_of. Old accepted/rejected decisions are excluded from judge-visible inputs. Do not assume all sampled edges are accepted hierarchy edges.

The case sampler fixes a seed and selects six publications with coverage of positive/negative, historical, absent and uncertain findings, then adds paragraphs in a publication-balanced fashion. It never selects according to old mapping grade, extension gain or judge score. Molnar is deliberately included as exposed development material. The selected articles are not held-out.

## Article and paragraph provenance

The original source ledger contains 20 publications and 326 extracted evidence records. Seventeen publications have usable XML and paragraph caches. Three—SCZ20-06, SCZ20-17 and SCZ20-18—have only CAPTCHA HTML and prior web-reading/paraphrase records, so they are excluded until verbatim case text is obtained.

Every case packet contains the publication title, PMID, full-text URL, paragraph IDs, section labels, exact cached paragraph text, text hashes, the focal paragraph and supporting/context labels. Article text uses the original XML extraction with whitespace normalized; cached paragraphs are independently checked against a reconstruction from that XML. Abstract A001 is reconstructed from the original XML using the same extraction convention as the old ledger; only explicitly case-specific assertions are eligible. Generic background, reviews, other patients and aggregate tables are not index-patient evidence.

For each focal paragraph, all existing positive/negative-related evidence records citing it are collected. All passages cited by those records are included. One neighboring paragraph in the same section is included when available. The judge can challenge the old extraction and the proposed patient, time or assertion assignment. It is not given the earlier evidence paraphrase or mapping rationale as evidence.

The old mapping records sometimes combine several time points into one record. They are preserved for review, not silently corrected. C3 is expected to identify whether those context assignments are justified. Context outside the focal paragraph supports interpretation; it does not enlarge C4's completeness denominator.

## What the two case conditions mean

The initial pilot separately reviews:

1. **Original HPO candidate annotations**, using the frozen 2026-09-01 official definitions, including genuinely missing definitions.
2. **Local-only candidate annotations**, using the corresponding local concept IDs and the revised v0.4 definitions.

These are proposed annotation bundles, not validated system outputs. Candidate IDs are included regardless of the old F/P/N grade. Empty selections stay empty; no candidate is invented. Old grades, extension gains, previous rationales and human judgments are withheld. Case condition order is shuffled and concept identifiers use neutral per-paragraph IDs; the decoding key is a separate local file. Clinical labels may still reveal ontology origins, so do not claim complete blinding.

The HPO available catalog is an explicit retrieved candidate shortlist. The local catalog contains all 61 clinical concepts. C2 and representability judgments are therefore conditional on different catalog availability, not evidence that either condition is globally more specific. The candidate retrieval limit is recorded in config.json.

**This pilot does not evaluate an automatically selected HPO-plus-extension output.** The previous report's best-of-old-grades union is not used. A later extension-system comparison requires a prespecified routing/selection rule, frozen outputs and a new paired run. Do not claim hierarchy benefit from definition or annotation quality scores.

C4 checks preservation of in-scope distinctions in the focal paragraph. The judge separates loss of available information, unrepresentable distinctions and possible omitted findings. Suggested omissions need independent review before use in any precision/recall reference set.

## Files

- `judge.py`: offline preparation, guarded API runner, validation and summary.
- `config.json`: source paths, seed, sample sizes and prespecified definition/edge samples.
- `rubrics.json`: all ten criteria with separate 1–5 anchors.
- `instructions.txt`: reviewer rules, scope, abstention and typed-edge applicability.
- `test_judge.py`: offline tests; synthetic scores never become study results.
- `requirements.txt`: optional PDF extraction dependency; the prepared default pilot runs with standard-library Python.

Prepared data live in `/path/to/project/code/outputs/llm_judge_pilot_v01/`:

- `PILOT_OVERVIEW.md`: selected publications/paragraphs and clickable previews.
- `judge_inputs.jsonl`: exactly what will be sent as user content, including the relevant rubric.
- `previews/`: readable copies of individual inputs.
- `private_key_DO_NOT_SEND.jsonl`: condition decoding, original IDs and prior judgments; never sent by the runner.
- `human_scores_blank.jsonl`: one blank row per item/criterion; fill a copy before viewing judge results.
- `manifest.json`: hashes, source readiness, selected sample and study limitations.

Input documents and original workbooks/JSON remain unchanged. Preparation refuses to overwrite an existing pilot. To modify the rubric, sample or data, prepare a new output directory and keep it separate.

## Start without an API key

Run from any directory:

```bash
python3 "/path/to/project/code/llm_judge_pilot/judge.py" run
```

This is a dry run: it reads no API key, opens no network connection and creates no model scores. Add `--task A`, `--task B` or `--task C` to inspect the planned request count for a rubric group.

The prepared pilot already exists. A new offline preparation can use:

```bash
python3 "/path/to/project/code/llm_judge_pilot/judge.py" prepare --out "/path/to/project/code/outputs/llm_judge_pilot_v02"
```

## After API setup

Set `OPENAI_API_KEY` in the environment of the terminal/process that launches the runner. A key saved in a different desktop application does not necessarily reach that process. Never put the key in this chat, the configuration, source code, judge packets, or a tracked file. The runner does not load `.env` files automatically.

Select an available OpenAI Responses API model supporting structured outputs, preferably a fixed snapshot when offered. Replace `YOUR_AVAILABLE_MODEL_OR_SNAPSHOT` below. No model is silently chosen. The first real run should be a **paired two-request smoke test**, not all 36 requests:

```bash
python3 "/path/to/project/code/llm_judge_pilot/judge.py" run --task C --item-id C-001-V1 --item-id C-001-V2 --model "YOUR_AVAILABLE_MODEL_OR_SNAPSHOT" --run-name pilot01 --execute
```

Then run a single definition, inspect its source citations and abstention behavior, and only afterward expand:

```bash
python3 "/path/to/project/code/llm_judge_pilot/judge.py" run --task A --max-items 1 --model "YOUR_AVAILABLE_MODEL_OR_SNAPSHOT" --run-name pilot01 --execute
```

```bash
python3 "/path/to/project/code/llm_judge_pilot/judge.py" run --model "YOUR_AVAILABLE_MODEL_OR_SNAPSHOT" --run-name pilot01 --execute
```

Completed valid items are skipped when resuming the same run. Different model, reasoning setting, prompt or input versions require a new run name or prepared directory. To measure repeated-run stability, use a new run name; restarting the same run is a resume, not a replicate.

Requests omit temperature by default because model support varies. Optional `--reasoning-effort` is passed only when explicitly requested; use a value supported by the selected model. Default maximum output is 5,000 tokens per request. Actual token usage is saved. No price or complete reproducibility guarantee is inferred from character counts or fixed settings.

The API request uses `store: false`, no shared conversation, no previous response and no browsing tools. This setting is not a claim that provider-side processing or all retention is disabled. Exact requests, raw responses, returned model, usage and request IDs are saved locally without Authorization headers. HTTPS verification remains enabled.

## Output and human calibration

Successful results are saved under the prepared directory's `runs/pilot01/`. A result contains criterion, 1–5 score or explicit abstention, short rationale, supplied evidence references and suggested revision. Critical issues, counterexamples and possible omissions are separate. There is no hidden chain-of-thought request or single overall quality score.

Invalid scores, invented citations, missing criteria, refusals and incomplete responses do not become scores. Raw responses and error records remain available for review. Retried 429/5xx responses may add API attempts; 36 is the number of planned successful item requests, not a guarantee of billable calls.

Generate a descriptive summary after real results exist:

```bash
python3 "/path/to/project/code/llm_judge_pilot/judge.py" summarize --run-name pilot01
```

For human agreement, copy `human_scores_blank.jsonl`, independently fill `status: "assessed"` plus integer `score: 1–5`, or use `not_assessable`/`not_applicable` with null, and supply its absolute path:

```bash
python3 "/path/to/project/code/llm_judge_pilot/judge.py" summarize --run-name pilot01 --human "/absolute/path/to/human_scores_completed.jsonl"
```

The summary reports score distributions, medians, missing/N/A counts, exact agreement and **linear-weighted Cohen's kappa** for comparable scored pairs. Degenerate kappa is null, not zero. It also retains publication-level summaries so nested paragraphs are visible. This small purposive sample does not support precision claims or independent-sample confidence intervals. No kappa is fabricated without independent human scores. A second LLM is not an expert clinical reviewer.

## Offline checks

### macOS Python certificate setup

If all calls fail with `CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate`, the Python installation may have no default CA bundle. The project helper can export the **public macOS system root certificates** into a project-local file, without opening private/login keychains, reading API keys, changing the Python installation, or disabling verification:

```bash
python3 "/path/to/project/code/llm_judge_pilot/setup_certificates.py"
export SSL_CERT_FILE="/path/to/project/code/outputs/llm_judge_tls/macos_system_roots.pem"
```

The repaired runner now loads this project CA bundle explicitly even when `SSL_CERT_FILE` has not reached the launching process. An explicitly supplied `SSL_CERT_FILE` still takes precedence. TLS and hostname verification remain enabled. Verify the connection without sending any API key or calling a model:

```bash
python3 "/path/to/project/code/llm_judge_pilot/judge.py" check-connection
```

`https_certificate_verified: true` with HTTP 401 is the expected successful result of this unauthenticated check. It tests networking/TLS, not model access or billing.

Then retry one failed item with the same model settings but a **new run name**, such as `sol_medium_pilot02`: the old run preserves its earlier runner fingerprint and errors. Scoring inputs and frozen prompts remain unchanged; the new runner fingerprint and public CA bundle hash are recorded in the new run configuration. TLS-handshake failures have not produced model judgments. Do not use an unverified SSL context or disable hostname checking. If an institution uses a custom HTTPS proxy, its approved trust configuration may require separate setup; do not assume public system roots cover that case.

```bash
python3 -m unittest discover -s "/path/to/project/code/llm_judge_pilot" -p test_judge.py -v
```

The actual API endpoint, key permissions and selected model remain untested until API setup. Current API compatibility references: [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs), [Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices), [API overview and versioning](https://developers.openai.com/api/reference/overview).
