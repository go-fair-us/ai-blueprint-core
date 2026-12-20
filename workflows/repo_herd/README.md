# Repository herd

Run a 23-check agent-access facet review (and optional competency-answerability runs) for a single public domain via `--url`, or for every repository in a CSV. Each job runs as a fresh local Pi process with built-in concurrency—**no Herdr daemon and no Blueprint MCP server are required**.

The facet review builds on the November 2026 webinar pass in [`docs/metabolomics-workplan/repoAssessment.md`](../../docs/metabolomics-workplan/repoAssessment.md): **Be reachable**, **Be readable**, **Be callable**, and **Be meaningful** — 23 checks (the original 19 plus `fair-signposting`, `rights-and-license`, `citation`, and `provenance-lineage`), one Pi process per repository. Each process passes `--no-mcp` and reads its procedures, skills, and local validators directly from this repository checkout.

Competency answerability uses the single-host runs in [`compQuestions/answerability_runs.md`](../../compQuestions/answerability_runs.md). One Pi process takes one run of at most three questions. The answer key stays in `key.md` for the grader.

## Quick start (evaluate any domain)

Clone the repository, sync Python dependencies (`uv sync`), confirm Pi credentials, then run from either the repo root or inside `workflows/repo_herd/`:

```bash
cd workflows/repo_herd

# 1. Check Pi credentials for the default model (or your own provider/model)
pi auth check --provider nrp --model deepseek-v4-flash

# 2. Evaluate a single domain and build all JSON, YAML, Markdown, and PDF reports
./example_run.sh https://example.org/ "Example Repo"

# Or run only the 23-check facet review (Markdown + summary.md)
./run-repo-herd.sh --url https://example.org/ --name "Example Repo" --only facet
```

No background servers need to be started first.

## Prerequisites

- `pi` and `python3` (or `uv`) on `PATH`.
- Valid Pi model credentials. Default is `pi --provider nrp --model deepseek-v4-flash` (override with flags after `--`).
- `bwrap` (bubblewrap) is used by default to hide `compQuestions/` and the run stamp directory from the agent's bash. Pass `--no-sandbox` if `bwrap` is not installed and you accept that bash can read local workspace files.

## Commands

Run from `workflows/repo_herd/` (or prefix with `workflows/repo_herd/` from the repository root):

```bash
./run-repo-herd.sh --dry-run
./run-repo-herd.sh --url https://example.org/ --only facet
./run-repo-herd.sh --url https://example.org/ \
  --name "Example Repo" \
  --hint https://example.org/datasets/123 \
  --hint https://example.org/api/docs \
  --only facet
./run-repo-herd.sh --repos immport,iedb --concurrency 2
./run-repo-herd.sh --only facet
./run-repo-herd.sh --only answerability --no-sandbox
./run-repo-herd.sh -- --provider openai --model gpt-4o-mini
```

Every job runs `pi --no-mcp --provider nrp --model deepseek-v4-flash` unless flags after `--` include `--provider`, `--model`, or `--models`. Those flags replace the default pair. Other Pi flags after `--` are added and the default model stays.

- `--repos` is a comma-separated list of case-insensitive substrings matched against the CSV `Name` column.
- `--concurrency` sets the maximum number of simultaneous Pi processes (default `3`). At most one job runs per host at a time, so a facet review and an answerability run for the same site take turns while different hosts run in parallel.
- `--facet-timeout` defaults to `2700` seconds; `--answerability-timeout` defaults to `1200` seconds.
- `--dry-run` writes the stamp directory (`manifest.json`, `prompt.txt`, `run.sh`, `command.txt`) and stops before starting Pi.
- The default CSV is [`docs/NIAID_RepostoryList.csv`](../../docs/NIAID_RepostoryList.csv). `--csv` selects another file with the same columns.

To evaluate a single domain without writing a CSV, pass `--url <url-or-domain>` (cannot be combined with `--csv` or `--repos`). Optional companion flags:

- `--name <label>` sets the display name used in the report and slug (defaults to the host name).
- `--hint <url>` (repeatable) passes starting-point URLs—such as a sample dataset landing page or API docs page—into the facet prompt's hint list so the agent can confirm them directly instead of discovering a record from scratch. Any non-root path on `--url` itself is also added as a hint automatically.

If the domain has no entry in `compQuestions/answerability_runs.md`, answerability is skipped cleanly (`skipped-answerability.md`) and only the facet job runs (or pass `--only facet` explicitly).

## Full pipeline wrapper (`example_run.sh`)

`./example_run.sh [DOMAIN] [NAME] [-- <pi-args>...]` runs all four stages under one UTC stamp:

1. `./run-repo-herd.sh` (23-check facet review)
2. `workflows/report-template/` (landscape agent-access review YAML + PDF)
3. `workflows/impactQuadrants/impact.py all` (extracted gap JSON + effort-vs.-impact quadrant PDF)
4. `workflows/impactQuadrants/gap_detail.py` (per-repository detailed gap findings PDF)

Optional environment variables: `HINTS="https://... https://..."`, `IMPACT_BACKEND=stub` (skip LLM quadrant placement), and `IMPACT_CONFIG=...` (defaults to `workflows/impactQuadrants/impact-absent-partial.yaml`).

## What each CSV row becomes

The origin is the CSV URL reduced to scheme and host. A path on that URL, and every URL in Additional Reference URL, is a hint page. `repo.json` keeps the Notes column. The prompt omits it. The agent confirms hint pages with a live response and discovers one public record when none of the hints is a record.

Six repositories have single-host question runs: AccessClinicalData@NIAID, TB Portals, IEDB, ImmPort, BV-BRC, and VEuPathDB. VEuPathDB is the alias in `aliases.json`. The facet review uses `https://veupathdb.org/`. The questions use `https://plasmodb.org/`, which is the origin already written in those YAML blocks. The summary states both hosts.

MWCCS, ACTG, ITN Trialshare, immunspace, CEIRR, and ClinEpiDB have no single-host test set. They still get a facet review, including `prompts/evals/competency-questions.md`. `skipped-answerability.md` records that no external run was on file. The herd invents no questions.

ACD-4 and TB-4 need two repository hosts, so they are not jobs. Metabolomics Workbench is not a row in the default CSV. Its driver remains `compQuestions/metabolomics/run-metabolomics-answerability.sh`. A row in a CSV is how that site would enter this herd. When the origin host is `www.metabolomicsworkbench.org`, the facet prompt includes the October 2026 compatibility note.

## Output

Runs are written under `workflows/repo_herd/runs/<UTC stamp>/`, which is gitignored.

```text
manifest.json
summary.md
<slug>/repo.json
<slug>/facet/prompt.txt command.txt run.sh report.md stderr.txt meta.txt
<slug>/answerability/run-a/input.yaml prompt.txt key.md report.md stderr.txt meta.txt
<slug>/answerability/score.md
<slug>/skipped-answerability.md
```

`summary.md` has one table per repository: property, evaluation, verdict, evidence URL. A check that is missing from the facet report is `not-observable`, and the table says the report did not include it.

`score.md` lines up `checks[].answer` with the key table in question order. A row is `match` or `miss` only when the whole Check cell is one of these:

- a `contains` list joined by `AND`
- an exact token that also appears in the expected answer
- a numeric floor written as `accept >= N`

Every other Check cell is `ungraded`, with the expected text and the agent's answer side by side. Volatile rows stay marked volatile. A Pi exit of 0 means the process finished. It does not mean the answer matched. The script's own exit code is 1 when a Pi process exits non-zero or a job never writes `meta.txt`.

## Tests

```bash
uv run --with pytest pytest workflows/repo_herd/tests
```

The tests read the real CSV and `compQuestions/answerability_runs.md`, plus run synthetic local jobs. They do not call Pi or the network.
