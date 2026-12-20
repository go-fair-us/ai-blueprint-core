# AGENTS.md

Guidance for AI coding agents working in this repository.

## Project Purpose

`ai-blueprint-core` builds AI agent tooling to help NIAID-funded data repositories implement the **NIAID Blueprint for Digital Objects** — a FAIR data initiative by NIAID/ODSET that specifies minimal metadata schemas, persistent identifiers, API standards, and citation practices.

The repository is still **content-first**: primary deliverables are agent *skills*, *prompt personas*, an *OKF knowledge bundle*, and the November 2026 webinar materials (`docs/Webinar_Nov_2026/`, `docs/checklist/`). It also ships substantial Python tooling: an MCP knowledge server, extract/validate pipelines (schema.org via genMeta; CEDAR instances via `src/cedar/`), OKF parse/export/quality tools, DSPy prompt optimizers, batch repository reviews (`workflows/`), and a bio/NIH MCP catalog (`mcp-catalog/`). There is no single app entrypoint; each subsystem has its own CLI or server.

## How the pieces fit together

Layers from most integrated with agent harnesses to standalone scripts:

1. **Agent plugin + skills** (`niaid-blueprint/`) — installable skill bundle (`niaid-bp-*`) plus MCP client pointer. Main interactive deliverable.
2. **MCP knowledge server** (`mcp_bp/`) — serves Blueprint docs, OKF concepts/atomics, prompt personas, and the skill catalog over HTTP so any MCP client can look up, search, validate a Dataset graph, and start interviews.
3. **Prompt personas** (`prompts/`) — standalone system prompts for the “flipped interaction” pattern (paste into any LLM). Model-agnostic; used outside skill loaders too.
4. **OKF knowledge layer** (`okf/`) — Blueprint requirements as an OKF v0.2 Markdown concept bundle (atomics with source line citations) plus filled prompt examples.
5. **Python pipelines & libraries** (`src/`, `mcp_bp/`) — genMeta extract/repair, CEDAR extract, ImmPort search helper, OKF tools, GEPA/prompt optimizers, static prompt library UI.
6. **DSPy RLM script** (`secret/rv2.py`) — analyzes a directory of Markdown docs and writes a report. The whole `secret/` directory is gitignored (the script, source work-plan PDFs, and local outputs). A fresh clone will not have it.
7. **WebMCP test sites** — two local fixtures, not the MCP knowledge server: paraphrased handbook pages (`src/webmcp/`, port 8088) and an OKF bundle browser (`okf/webmcp/`, port 8089) with a tree, search chat, and Chrome `document.modelContext` tools. `src/webmcp/README.md` still shows `python webmcp/serve.py`; that path is `src/webmcp/serve.py`.
8. **Harness packaging** — `./bin/pi` loads the canonical `niaid-blueprint/skills/` bundle into [Pi](https://pi.dev). `.pi/plugins/niaid-blueprint` is a symlink to that same bundle, not a second copy. There is no `harnesses/` tree. `niaid-blueprint/skills/README.md` and `docs/Webinar_Nov_2026/supplementalInformation/evaluationPrompts.md` still link to `harnesses/hermes/fair-assessor/`; that directory is not in the repository.
9. **Batch workflows** (`workflows/`) — multi-repository Pi reviews and the PDFs built from those runs.
10. **Bio/NIH MCP catalog** (`mcp-catalog/`) — curated server list. `bio-nih-mcp.yaml` lists the plugin catalog at `niaid-blueprint/catalog.yaml` as a nested entry.

The same domain logic often appears in more than one layer (for example FAIR assessment as a skill, a prompt, and an MCP prompt). When changing assessment or intake behavior, check the parallel copies.

## Agent plugin (`niaid-blueprint/`)

Agent Plugins packaging for the NIAID Blueprint:

| File | Role |
|------|------|
| `plugin.json` | Plugin metadata (`name`: `niaid-blueprint`) |
| `mcp.json` | Points clients at the local Blueprint MCP server (`http://localhost:8000/mcp`) |
| `skills/` | The skill bundle (see below) |
| `catalog.yaml` | ARD v0.91 catalog source for the plugin and its 12 skills. Skill descriptions are copied verbatim from each `SKILL.md`; when frontmatter changes, update the entry here too |
| `ard.json` | Generated from `catalog.yaml` by `../mcp-catalog/yaml2ard.py`. Do not edit by hand |

`./bin/build_plugin_zip.sh [REF] [OUT]` builds the release archive (default `dist/niaid-blueprint.zip`) from the committed contents of `niaid-blueprint/`, excluding `catalog.yaml` and `ard.json`. `niaid-blueprint/skills/README.md` ("Catalog entry and releases") also describes a GitHub Actions workflow at `.github/workflows/niaid-blueprint-release.yml`. That workflow is not in the repository. The local script is the build that exists.

### Skills (`niaid-blueprint/skills/`)

Each skill follows the standard layout: a `SKILL.md` (frontmatter + persona + flow) plus `references/` (loaded on demand) and optional `assets/` / `scripts/` / `tests/`. Skills are **interview-driven** or procedure-driven: they ask a few questions at a time (or fetch a URL) and progressively load references rather than front-loading everything.

**Naming:** directory name = frontmatter `name` = slash command; pattern `niaid-bp-<activity>`.

| Skill | What it does |
|-------|----------------|
| **`niaid-bp-fair-assess`** | Six-phase Blueprint FAIR assessment interview → prioritized gap report. Phases in `references/interview-phases.md`; template `assets/report-template.md`. |
| **`niaid-bp-dataset-intake`** | Conversational metadata interview (identity, provenance, content, access, context) → schema.org `Dataset` JSON-LD. Guides in `references/`; skeleton in `assets/blank-dataset.jsonld`. |
| **`niaid-bp-metadata-extract`** | URL-driven extraction of Table 1 elements → JSON-LD + metadata notes. Workflow in `references/extraction-workflow.md`. See `docs/metadataGeneration.md`. |
| **`niaid-bp-citation`** | Interview for Blueprint Section 4 citation text and BibTeX. Guidelines in `references/citation-guidelines.md`; optional `scripts/save_citation.py`. |
| **`niaid-bp-model-influence`** | Model Influence Statement interview (ML disclosure). Bundles template + example; `scripts/save_statement.py` (stdlib, tested). |
| **`niaid-bp-teach`** | Multi-session teaching workspace (MISSION, HTML lessons, learning records, glossary). Hands-on steps hand off to sibling skills. |
| **`niaid-bp-validation`** | SHACL validation of `schema:Dataset` graphs via pySHACL. Shape: `assets/blueprint-required.ttl`; runner: `scripts/validate.py`. Extra: `uv sync --extra validation`. |
| **`niaid-bp-shaclrules`** | SHACL 1.2 Rules (SRL) materialization via eyeleng (Deno + `npm:eyeleng`). Script: `scripts/run_rules.ts`. Requires Deno 2+. |
| **`niaid-bp-api-assess`** | OpenAPI/Swagger or API docs → Blueprint Section 3 gap report. Script: `scripts/analyze_api.py`. |
| **`niaid-bp-sitemap`** | Check that a site publishes a sitemap (`robots.txt`, then `/sitemap.xml` and `/sitemap_index.xml`), that the XML is well formed, and that a sample of its URLs answer. Script: `scripts/check_sitemap.py` via `uv run --no-project` (`httpx` from the script header). |
| **`niaid-bp-robots`** | Check `robots.txt` groups, IETF Content-Usage, Cloudflare Content-Signal, and Crawl-delay. One homepage GET records HTTP 429, Retry-After, and a Content-Usage header. Script: `scripts/check_robots.py` via `uv run --no-project`. |
| **`niaid-bp-llms`** | Check that `llms.txt` is present and follows the v2 section order, then sample same-host file links. One homepage GET records Markdown alternate and `describedby` relations. Script: `scripts/check_llms.py` via `uv run --no-project`. |

When editing a skill, keep frontmatter (`name`, `description`, `when_to_use`) accurate — that text drives discovery — and treat mid-interview reference structure as load-bearing.

Catalog and cross-skill map: `niaid-blueprint/skills/README.md`.

> **Path note:** Skills previously lived at repo-root `skills/` (and briefly under other plugin dir names). The canonical bundle is only under `niaid-blueprint/skills/`. Pipelines such as `src/genMeta/` must use that root for extract/validate skill files. Ignore leftover `skills/` cache artifacts if they appear.

## Pi harness (`bin/pi`, `extensions/`)

Optional [Pi](https://pi.dev) launcher. It does not copy skills and it does not install into `~/.pi` or a project `.pi/` config. `./bin/pi` cds to the repo root and runs `pi --no-skills -e extensions/load-skills.ts`. The extension contributes `niaid-blueprint/skills/` and registers the MCP servers in `niaid-blueprint/mcp.json` (the local knowledge server at `http://localhost:8000/mcp`). Start that server separately with `./bin/run_mcp.sh` when you want its tools. Extra Pi args pass through.

```bash
./bin/pi
```

User-facing install steps (Pi, uv, model credentials, Windows notes) are in `HARNESS_QUICKSTART.md`.

`.pi/` is a separate project config. Its `mcp.json` points at the hosted ImmPort MCP server and at the local knowledge server. `./bin/pi` does not read `.pi/`: it passes `--no-skills` and loads skills through `extensions/load-skills.ts`. A plain `pi` started in this directory can pick up `.pi/` instead.

`extensions/prompts/` holds one Pi prompt template per file in `prompts/evals/` (24 procedures). The filename is the command: `./bin/pi`, then `/robots-policy https://example.org/` and an optional second argument. The procedure text stays in `prompts/evals/` and can still be pasted into another model. The catalog of questions is `docs/evalPrompts.md`. When an evaluation changes, update the matching template in the same change. `python extensions/eval_prompt_templates.py` checks that the two copies still match; `--write` refreshes the templates.

## MCP knowledge server (`mcp_bp/`)

Read-only **Model Context Protocol** server over HTTP. Bridges files in this repo to tools an agent can call mid-conversation. It does **not** assess repositories or mint metadata by itself.

**Surfaces:** resources (docs / OKF / prompts by URI), tools (list/read/search/navigate/OKF atomics; `list_prompt_files` / `read_prompt_file` for `prompts/` including `prompts/evals`; `list_skills` / `read_skill` / `read_skill_file` / `validate_dataset`; and with `TAVILY_API_KEY` `inspect_url` / `web_search`), and user-invoked prompts: `fair_assessment_interview`, `fair_self_assessment`, `fair_self_assessment_short`, `fair_web_assessor`, `fair_crawl_assessor`, `work_plan_interview`. Eval files are not registered prompts. Localhost LibreChat compose: `deployment/README-librechat.md`.

```bash
uv sync --extra mcp
./bin/run_mcp.sh   # http://127.0.0.1:8000/mcp
uv run --extra mcp --with pytest pytest mcp_bp/tests
```

Hybrid search: BM25 + optional semantic embeddings (`BLUEPRINT_SEMANTIC_ENABLED=1`). Content roots overrideable via env (`BLUEPRINT_DOCS_DIR`, `BLUEPRINT_PROMPTS_DIR`, `BLUEPRINT_OKF_*`). Full tool table: `mcp_bp/README.md`.

## WebMCP test sites

Two local Chrome WebMCP fixtures. Serve with the bundled `serve.py` so `Origin-Agent-Cluster: ?1` is set. Enable `chrome://flags/#enable-webmcp-testing`.

| Path | Port | What it is |
|------|------|------------|
| `src/webmcp/` | 8088 | Paraphrased Blueprint handbook pages. Not the OKF files. |
| `okf/webmcp/` | 8089 | Tree + reader + search chat over `okf/bundles/niaid_blueprint/`. Humans and agents share the open document. |

```bash
python src/webmcp/serve.py      # http://127.0.0.1:8088/
python okf/webmcp/serve.py      # http://127.0.0.1:8089/
# Chrome: chrome://flags/#enable-webmcp-testing
```

Details: `src/webmcp/README.md` and `okf/webmcp/README.md`.

## Prompt personas (`prompts/`)

| File | Purpose |
|------|---------|
| `fairAssessmentInterview.md` | Structured 6-phase FAIR/Blueprint interview → gap report |
| `fairAssessorCrawl.md` | Crawl top page + key links; score against Blueprint with evidence |
| `contextPrompt.md` / `contextPromptShort.md` | Blueprint context primers for grounding a model |
| `workPlanInterview.md` / `workPlanSpec.md` | Interview + spec for repository work plans |
| `fairAssessorAgentOpenCode.md` | Pointer/config for the OpenCode agent variant |
| `evals/` | 24 single-question website evaluation procedures (sitemap, robots policy, `llms.txt`, FAIR Signposting, Dataset JSON-LD, OpenAPI discovery, and the rest listed in `docs/evalPrompts.md`). Mirrored as Pi templates in `extensions/prompts/`; keep the two in sync |
| `api_examples/` | Worked Section 3 API compatibility report (Metabolomics Workbench REST API) |
| `ror_experiment/` | ROR ID resolver prompt plus a sample model output |

The top-level `README.md` lists these prompts for end users. Update it when you add, rename, or remove a prompt.

## Competency questions (`compQuestions/`)

Worked questions for public NIAID repository sites, with answer keys. This is not a skill. The procedures an agent should see are `prompts/evals/competency-questions.md` and `prompts/evals/competency-answerability.md`. Do not paste `competency_questions.md` or `answerability_runs.md` into the chat the agent sees; those files hold the answer keys. The Metabolomics Workbench batch driver is `compQuestions/metabolomics/run-metabolomics-answerability.sh`. Run output under `compQuestions/runs/` is gitignored. The herd reads `docs/NIAID_RepostoryList.csv` (the filename is spelled that way).

## OKF knowledge layer (`okf/`)

Application of [OKF v0.2](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md): Markdown concept files with YAML frontmatter, atomic claims, and progressive `index.md` disclosure.

| Path | Contents |
|------|----------|
| `okf/bundles/niaid_blueprint/` | Blueprint requirements as linked concepts + atomic claims |
| `okf/prompt_examples/` | Filled few-shot domain prompts (ImmPort-style scenarios, etc.) |
| `okf/samples/` | Sample extract notes / sources |
| `okf/README.md` | What OKF is and how this repo uses it |

Prefer **docs/** narrative for full Blueprint wording; prefer **OKF atomics** for claim-level obligations with source line numbers.

## Python tooling (`src/` and related)

### genMeta (Herdr + Pi pipeline)

`src/genMeta/` — extract JSON-LD from a URL via **Pi agents over Herdr** (not Hermes) → host pySHACL → repair until pass (or budget). See `src/genMeta/README.md`.

```bash
uv sync --extra genmeta
uv run python src/genMeta/main.py --url …   # requires a running Herdr server
```

Uses the metadata-extract and validation skills (paths under `niaid-blueprint/skills/`).

### cedar (Obscura + DSPy CEDAR extract)

`src/cedar/` — turn a landing-page URL (and optional local files) into a **CEDAR template instance** matching `src/cedar/example.json`. DSPy extractors fill a typed record; host Python fetches with a local [Obscura](https://github.com/h4ckf0r0day/obscura) binary, then **drops identifiers that never appeared in the fetched text**. Empty is success. Not genMeta (no Herdr, no schema.org SHACL repair) and not a CEDAR upload client. See `src/cedar/README.md`.

```bash
uv run python src/cedar/main.py extract --url … --out /tmp/cedar-run --backend nrp
uv run --with pytest pytest src/cedar/tests
```

Needs Obscura on disk (`OBSCURA_BIN` or `--obscura-bin`; default is a local release binary). No jina.ai / third-party render fallback.

### immport (study / ELISA search helper)

`src/immport/` — stdlib script that searches ImmPort studies and subjects (default filter: rheumatoid arthritis, female, ELISA, *Homo sapiens*). Public search needs no extras; study summaries and ELISA rows need `IMMPORT_API_KEY`. See `src/immport/README.md`.

```bash
python3 src/immport/search_ra_elisa.py
python3 src/immport/search_ra_elisa.py --elisa --json /tmp/ra-elisa.json
```

### libraryOptimizer (GEPA on OKF prompt examples)

`src/libraryOptimizer/` — optimizes **one** filled prompt from `okf/prompt_examples/` with **DSPy GEPA**. Seed = `# Prompt` body (YAML stripped); metric = LLM judge against local Blueprint + Work Plans (section-sliced). See `src/libraryOptimizer/README.md`.

```bash
uv run python src/libraryOptimizer/main.py optimize --prompt okf/prompt_examples/… --gepa-budget 40
```

### promptOptimizer (multi-optimizer harness)

`src/promptOptimizer/` — DSPy harness comparing BootstrapFewShot / MIPROv2 / GEPA on Blueprint-oriented goals (API example vs Dataset JSON-LD profiles). Config-driven (`config/profile.yaml`, `config/profiles/`). Sibling of libraryOptimizer; more general bake-off. See `src/promptOptimizer/README.md` and `QUICKSTART.md`.

### promptLibrary (static UI)

`src/promptLibrary/` — static web app to browse/copy Blueprint-related prompts (`data.json`). Serve with any static HTTP server from that directory.

### OKF tooling (`okf_core`, `visualize-okf`, `okf2rdf`, `okf_quality`)

| Package | Role |
|---------|------|
| **`src/okf_core/`** | Shared OKF v0.2 parse/walk (`walk_bundle`, `OKFDocument`, atomic tables) |
| **`src/visualize-okf/`** | Interactive HTML / Gephi graph of a bundle |
| **`src/okf2rdf/`** | Export bundle → schema.org-centered RDF (Turtle or JSON-LD; PROV/DCTERMS/okf:; atomics as `okf:AtomicConcept`) |
| **`src/okf_quality/`** | Lint, SHACL shapes, SPARQL packs, rule catalogs (P0–P3). See `src/okf_quality/README.md` |

Examples:

```bash
PYTHONPATH=src/okf_core/src:src/okf2rdf/src python -m okf2rdf \
  --bundle okf/bundles/niaid_blueprint --out /tmp/bundle.ttl

PYTHONPATH=src:src/okf_core/src python -m okf_quality.scripts.okf_lint \
  --bundle okf/bundles/niaid_blueprint
```

Prebuilt RDF snapshots are under `graphs/` (`niaid_blueprint.ttl`, `niaid_with_atomics.ttl`, `example.json`, `shapes/blueprint-dataset.ttl`). There is no `resources/` directory. Oxigraph compose file: `deployment/docker-compose.oxigraph.yaml`.

## Batch workflows (`workflows/`)

These sit outside the skill bundle. Live herd runs need Pi on `PATH` (no Herdr daemon and no MCP server are required). `workflows/repo_herd/runs/` is gitignored.

| Path | Role |
|------|------|
| `workflows/repo_herd/` | Standalone Pi runner (one fresh `--no-mcp` Pi process per repository): the 23-check facet review (reachable, readable, callable, meaningful) and optional competency-answerability runs, supporting both CSV batches and single domains (`--url`, `--name`, `--hint`). Entry points: `workflows/repo_herd/run-repo-herd.sh` and `workflows/repo_herd/example_run.sh` (end-to-end JSON + PDFs). |
| `workflows/report-template/` | YAML to a landscape PDF of an agent-access review (Jinja2, WeasyPrint, matplotlib). `python3 workflows/report-template/build.py`. |
| `workflows/impactQuadrants/` | Extracts gaps (`absent` by default, or `absent` + `partial` via `impact-absent-partial.yaml`) from a `repo_herd` run, plots effort vs. impact (`impact.py`), and renders per-repository detailed gap PDFs (`gap_detail.py`). `impactQuadrantsOLD/` is the earlier standalone plotter; use `impactQuadrants/`. |
| `workflows/glossary2SKOS/` | Notes from a one-off glossary-to-SKOS experiment. The Turtle file in this repo is `workflows/glossary2SKOS/niaid-si-glossary.skos.ttl`. The README's link under `docs/Webinar_Nov_2026/assets/glossary2SKOS/` does not resolve. |

## Bio/NIH MCP catalog (`mcp-catalog/`)

Curated list of biomedical and NIH MCP servers, plus room for skills and plugins. `bio-nih-mcp.yaml` is the source; `yaml2ard.py` writes `ard.json` and `ard.pure.json`. Status in the README: draft, not published. The nested plugin catalog is `niaid-blueprint/catalog.yaml` (12 skills). Regenerate the plugin manifest from `niaid-blueprint/` with `python3 ../mcp-catalog/yaml2ard.py catalog.yaml`. Do not hand-edit either `ard.json`.

`checks/probe.py` and `checks/probe_stdio.py` hit live servers. They are not part of the unit tests.

## Docs and reference material (`docs/`)

| Path | Role |
|------|------|
| `docs/BluePrint/NIAID_Blueprint_v2_26Sep2025_forExternal.md` | Authoritative Blueprint spec (from PDF) |
| `docs/WorkPlans/` | Work Plans supplementary material |
| `docs/metadataGeneration.md` | URL → metadata extraction story |
| `docs/evalPrompts.md` | Catalog of the 24 `prompts/evals/` procedures, suggested order, and shared YAML verdicts |
| `docs/EVALUATIONS.md` | Color-coded Mermaid architecture map connecting `prompts/evals/`, `docs/checklist/`, `workflows/repo_herd/`, `mcp_bp/`, skills, and PDF builders |
| `docs/Webinar_Nov_2026/` | 6 November 2026 webinar slides, glossary, bibliography, and handouts |
| `docs/checklist/` | Action list for repository teams after that webinar. `checklist.md` is the only content authority; `build.py` renders HTML and PDF. Not a score or a certification |
| `docs/metabolomics-workplan/` | Metabolomics Workbench work plan drafts and a Pi-vs-LibreChat assessment comparison (`repoAssessment.md`) |
| `docs/assessments/` | Example FAIR assessment outputs |
| `docs/sources/` | Source PDF/DOCX inputs |
| `docs/GEPA_White_Paper.md` | Notes on the GEPA optimizer work |
| `educational/lesson/` | Proof-of-concept interactive lesson (static HTML). There is no top-level `lesson/` directory |
| `logs/` | Saved Pi and MCP session HTML and traces. Not procedures |

## Development commands

Uses [`uv`](https://docs.astral.sh/uv/) (Python 3.13+).

```bash
uv sync                         # base env
uv sync --extra mcp             # + MCP server deps
uv sync --extra validation      # + SHACL for skill validator
uv sync --extra genmeta         # + Herdr client + SHACL
uv add <package>

# MCP knowledge server
./bin/run_mcp.sh

# Tests
uv run --extra mcp --with pytest pytest mcp_bp/tests
uv run --with pytest pytest niaid-blueprint/skills/niaid-bp-validation/tests
uv run --with pytest pytest niaid-blueprint/skills/niaid-bp-model-influence/tests
uv run --no-project --with pytest --with httpx python -m pytest niaid-blueprint/skills/niaid-bp-sitemap/tests
uv run --no-project --with pytest --with httpx python -m pytest niaid-blueprint/skills/niaid-bp-robots/tests
uv run --no-project --with pytest --with httpx python -m pytest niaid-blueprint/skills/niaid-bp-llms/tests
uv run --with pytest pytest src/cedar/tests
uv run --with pytest pytest src/genMeta/tests
uv run --with pytest pytest niaid-blueprint/skills/niaid-bp-api-assess/tests
uv run --with pytest pytest workflows/repo_herd/tests
uv run --with pytest pytest workflows/report-template/tests
uv run --with pytest pytest workflows/impactQuadrants/tests
uv run --no-project --with pytest python -m pytest extensions/test_eval_prompts.py
uv run --no-project --with pyyaml --with jsonschema python -m unittest discover mcp-catalog/tests
uv run --no-project --with pytest --with markdown==3.11 --with weasyprint==70.0 \
  python -m pytest docs/checklist/tests

# Eval prompt ↔ Pi template sync
python extensions/eval_prompt_templates.py           # check
python extensions/eval_prompt_templates.py --write   # refresh templates

# Plugin release archive
./bin/build_plugin_zip.sh                 # -> dist/niaid-blueprint.zip

# DSPy RLM document analyzer (needs NRP_API_KEY or OPENROUTER_API_KEY)
uv run secret/rv2.py --prompt-file prompts/contextPrompt.md
uv run secret/rv2.py --prompt-file prompt.md --backend openrouter

# PoC interactive lesson
cd educational/lesson && python -m http.server 8000   # http://localhost:8000

# WebMCP fixtures (Chrome document.modelContext)
python src/webmcp/serve.py                # handbook, http://127.0.0.1:8088/
python okf/webmcp/serve.py                # OKF browser, http://127.0.0.1:8089/
uv run --with pytest pytest okf/webmcp/tests
```

`rv2.py` does **not** read files from the sandbox filesystem — it injects host-side helpers (`list_markdown_files`, `read_markdown`, `grep_markdown`, `save_report`, `SUBMIT`) into the RLM’s REPL globals. See `secret/USE.md`.

Optimizer / genMeta / cedar runs typically need `NRP_API_KEY` (default), or `OPENROUTER_API_KEY` / `XAI_API_KEY` / Ollama env vars depending on backend flags. Cedar also needs a local Obscura binary. ImmPort summaries/ELISA need `IMMPORT_API_KEY`.

## Key dependencies

| Package / extra | Used for |
|-----------------|----------|
| **`dspy`** | RLM (`secret/rv2.py`), GEPA optimizers (`libraryOptimizer`, `promptOptimizer`), CEDAR extract (`src/cedar/`) |
| **`docling`** / **`marker-pdf`** | PDF→Markdown for Blueprint/Work Plan docs |
| **`pyshacl`** / **`rdflib`** / **`owlrl`** | Dataset SHACL validation, OKF RDF, quality shapes. `owlrl` is the optional OWL-RL inference choice in the validation and `okf_quality` scripts |
| **`pyyaml`** | Base dependency. Skill scripts and the catalogs read YAML with it |
| **`weasyprint`**, **`jinja2`**, **`matplotlib`** | Checklist, agent-access, and impact-quadrant PDFs |
| **`fastmcp`**, **`rank-bm25`**, **`fastembed`**, **`rapidfuzz`** (extra `mcp`) | MCP server + hybrid search |
| **`herdr-python-client`** (extra `genmeta`) | Herdr transport for genMeta Pi agents |
| **Obscura** (external binary) | Page fetch for `src/cedar/` (`OBSCURA_BIN`) |

Heavy ML libraries (docling, marker, optional fastembed) mean a large `.venv` and downloads on first run.

## Domain context

Authoritative spec: `docs/BluePrint/NIAID_Blueprint_v2_26Sep2025_forExternal.md`.

Raw GitHub link for models:

`https://raw.githubusercontent.com/go-fair-us/ai-blueprint-core/refs/heads/master/docs/BluePrint/NIAID_Blueprint_v2_26Sep2025_forExternal.md`

The Blueprint’s five areas drive nearly every skill, prompt, and OKF concept:

1. **Metadata schema** (schema.org elements)
2. **Persistent identifiers** (DOI, ORCID, ROR, RRID, ontology terms)
3. **APIs / machine access** (JSON-LD, OpenAPI)
4. **Citation**
5. **Outreach / training**

Repositories ultimately feed the **NIAID Data Ecosystem Discovery Portal**.
