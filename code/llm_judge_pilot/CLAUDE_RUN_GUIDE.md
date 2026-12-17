> Current active protocol: neutral-input-v1. Existing v0.2 inputs were revised in place; earlier inputs/results are backed up. See [current revision and run instructions](</path/to/project/code/llm_judge_pilot/PROMPT_REVISION_NOTES.md>). Any description below of separate case catalogs or earlier run names is historical.

# Claude Sonnet 5.5 medium judge adapter

This adapter reuses the exact frozen v0.2 judge packets and instructions used by the OpenAI pilot. It does not alter `judge.py`, the OpenAI wrapper, previous results, clinical definitions, or the sample. Preparation and offline tests have made no Claude API generation requests. Account authentication and actual model output remain untested until you supply your API key and execute a request.

## Configuration

| Setting | Value |
|---|---|
| Provider | Anthropic direct Claude API |
| Endpoint | `https://api.anthropic.com/v1/messages` |
| API version | `2026-10-21` |
| Model | `claude-sonnet-5-5` |
| Effort | `output_config.effort: medium` |
| Thinking | `adaptive` |
| Default maximum total output tokens | 5,000, including thinking where applicable |
| Credential | `ANTHROPIC_API_KEY`; OpenAI key is not used |
| Prepared dataset | `outputs/llm_judge_pilot_v02` |
| Run name | `sonnet55_medium_10A10B10C` |
| Tasks | A = 10 requests; B = 10; C = 10 paired paragraphs / 20 requests |

Same-named effort levels are provider-specific controls, not equal reasoning budgets. This is a descriptive cross-model comparison; agreement between two LLMs is not expert clinical validation. Sampling is development/exposed, not held-out.

Claude's JSON schema grammar does not support `minimum`/`maximum`. This adapter uses explicit `anyOf` branches: an integer with enum `[1,2,3,4,5]`, or null. Other nullable fields use separate typed branches too. It retains the same local score/citation/applicability validator. This avoids the provider rejecting mixed integer/null enums on type arrays. The frozen natural-language rubric, evidence passages and system instructions are unchanged. Both the wire schema hash and shared validator hash are recorded. No temperature, top_p or top_k is sent, because Sonnet 5.5 rejects those settings. No browsing/tools or shared conversation state is supplied.

## Create a Claude API key

Open [Claude Platform API keys](https://platform.claude.com/settings/keys), then create a **Developer API key** with access to the relevant workspace and check that API usage is enabled for that account. Prefer a key scoped to a specific workspace for this pilot. Do not use an Admin key, an OpenAI key, a chat session token or an API key sent through chat.

For an organization-scoped key, the API requires a workspace selection. This adapter accepts `ANTHROPIC_WORKSPACE_ID` and sends it as `anthropic-workspace-id`; set it to the workspace identifier supplied by Claude Platform if your key requires it. A workspace-scoped key generally needs no additional environment variable.

In macOS Terminal / zsh, enter:

```zsh
read -s "ANTHROPIC_API_KEY?Paste Claude API key and press Enter: "
export ANTHROPIC_API_KEY
```

The input is hidden. Keep using the same terminal. The runner does not automatically source `.zshrc`, load `.env`, or use Claude Code/CLI login credentials. No credential is put in a command argument or saved in request files.

## Optional model-access check

```bash
bash "/path/to/project/code/llm_judge_pilot/run_claude_pilot10.sh" check-auth --execute
```

This sends an authenticated GET to the model metadata endpoint and does not request model generation. It tests authentication plus access to the model metadata endpoint, not generation credit availability. A key restricted to Messages but without model-metadata permission can fail this check while still permitting generation.

The runner uses the already configured verified public CA bundle for HTTPS. It never disables certificate or hostname validation.

## First scored request

```bash
bash "/path/to/project/code/llm_judge_pilot/run_claude_pilot10.sh" A --item-id A-001 --execute
```

This is one actual model call and may incur API charges. Inspect the returned score/citations before running all tasks.

## Run A, B and C separately

```bash
bash "/path/to/project/code/llm_judge_pilot/run_claude_pilot10.sh" A --execute
```

```bash
bash "/path/to/project/code/llm_judge_pilot/run_claude_pilot10.sh" B --execute
```

```bash
bash "/path/to/project/code/llm_judge_pilot/run_claude_pilot10.sh" C --execute
```

Or run all 40 prepared inputs:

```bash
bash "/path/to/project/code/llm_judge_pilot/run_claude_pilot10.sh" all --execute
```

Remove `--execute` for an offline preview that does not access the API key. The `--max-items` and `--item-id` filters work like the OpenAI runner. Case pairs should be requested together, e.g. `C --item-id C-001-V1 --item-id C-001-V2 --execute`.

Successful valid items are skipped on resume. Authentication/permission or certificate failures stop the batch. Incomplete output, refusal, invalid scores and invalid citations never become scores. If the 5,000-token budget truncates a response, use a larger `--max-output-tokens` with a **new run name**; changing settings under the same name is rejected. HTTP 429/5xx/529 can be retried, so planned input counts are not a guarantee of billable attempt counts.

## Results and summary

Claude results are separate from OpenAI results:

`/path/to/project/code/outputs/llm_judge_pilot_v02/runs/sonnet55_medium_10A10B10C_neutral01/`

The adapter saves `.request.json`, `.raw.json`, `.result.json`, `.error.json`, returned model, request ID, raw provider usage and the run configuration. Authorization headers are not saved. Provider error messages can echo secrets, so the runner retains a restricted error type/status and a bounded, credential-redacted provider message, never the complete remote error body. HTTP 400 now stops the batch so the cause can be inspected before more inputs are attempted.

Generate a summary:

```bash
bash "/path/to/project/code/llm_judge_pilot/run_claude_pilot10.sh" summary
```

This reuses the original summary format: `summary.md`, `summary.json` and `scores.jsonl`. Human agreement requires independently completed `--human /absolute/path.jsonl` ratings; scores are not invented when a run does not exist. Retention behavior is governed by your Anthropic account/API terms; the OpenAI `store` parameter is not applicable and is not sent.

## Official references checked

- [Sonnet 5.5 model and model ID](https://platform.claude.com/docs/en/models/sonnet-5-5/overview)
- [Effort parameter](https://platform.claude.com/docs/en/build-with-claude/effort)
- [Structured outputs and supported schema constraints](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)
- [Messages request and authentication headers](https://platform.claude.com/docs/en/api/http/messages/create)
- [Create a Developer API key, workspace scope and environment variable](https://platform.claude.com/docs/en/get-api-key)

A diagnostics-only adapter update may resume a wholly failed run when prompts, model, effort, schema and all other scoring settings are unchanged. The previous runner configuration is appended to `run_config_history.jsonl`. Once any valid result exists, configuration changes still require a new run name.

The known wire-schema compatibility repair may resume a wholly failed run when no valid result exists and all prompts, model settings and local score semantics are unchanged. The previous malformed schema hash and runner configuration are archived. Successful scored runs cannot silently change schema.

### Criterion-completeness repair

Claude now receives a task-specific required-key object: `A1/A2/A3`, `B1/B2/B3`, or `C1/C2/C3/C4`. The parser converts it to the original list format without changing scores. Missing keys remain errors; no score or abstention is fabricated. Retried failed requests/raw responses/error records are archived under `attempts/<item_id>/<attempt_number>/` before replacement. The known previous array-schema version can be repaired in a wholly failed run, with its old configuration archived.
