# Evaluation & Checklist Architecture

This document maps how the repository's **November 2026 webinar evaluation system** fits together—connecting the source materials, single-question evaluation prompts, human checklist, automated batch runner, local checking skills, MCP knowledge server, and downstream PDF/Markdown report builders.

At the center of the system are three core components that all draw from the same November 2026 webinar ([`Webinar_Nov_2026/`](Webinar_Nov_2026/)) and shared 24-file prompt library ([`prompts/evals/`](../prompts/evals/)):

1. **[`prompts/evals/`](../prompts/evals/)** — 24 atomic, single-question website evaluation procedures with a shared YAML verdict format (`present`, `partial`, `absent`, `blocked`, `not-observable`).
2. **[`docs/checklist/`](checklist/)** — The 33-item human action list ([`checklist.md`](checklist/checklist.md)), 1-page handout ([`quick-start.md`](checklist/quick-start.md)), and AI routing companion ([`ai-review.md`](checklist/ai-review.md)) mapping checklist IDs to 19 pinned evals (`f0a7198`; `fair-signposting.md` is now available for `RD-04` once the pin is refreshed).
3. **[`workflows/repo_herd/`](../workflows/repo_herd/)** — The automated runner (Pi + Herdr) that executes 23 facet checks plus competency-answerability runs across either a CSV of repository domains or a single domain via `--url` (with optional `--name` and repeatable `--hint`), and feeds downstream PDF report generators.

---

## Color Legend

All diagrams below use a consistent color scheme to separate **executable evaluation runners and builders** from **documentation**, **procedures/inputs**, **runtime infrastructure**, and **produced artifacts**:

| Color | Class | Meaning |
| --- | --- | --- |
| **Teal / Emerald** | `exec` | **Executable evaluation or build tooling** that runs checks, orchestrates agents, or generates output products |
| **Violet / Plum** | `product` | **Generated products & saved outputs** (run directories, scored summaries, HTML/PDF reports, alignment write-ups) |
| **Indigo / Blue** | `proc` | **Machine-oriented procedures & structured inputs** (eval prompt files, routing tables, target CSVs, question keys) |
| **Amber / Gold** | `infra` | **Runtime services & sync glue** (local MCP server, template sync script) |
| **Cool Slate** | `doc` | **Static documentation & reference sources** (slides, glossary, human checklist prose, pilot notes) |
| **Muted Rose (dashed)** | `separate` | **Deliberately separate assessment layer** (whole-Blueprint FAIR interviews/crawls kept out of webinar runs) |

---

## 1. End-to-End Component Map

```mermaid
flowchart TD
    %% Color palette
    classDef exec fill:#d8f3ec,stroke:#0f766e,stroke-width:2px,color:#133834
    classDef product fill:#f3e8ff,stroke:#7e22ce,stroke-width:2px,color:#3b0764
    classDef proc fill:#e0e7ff,stroke:#3730a3,stroke-width:2px,color:#1e1b4b
    classDef infra fill:#fef3c7,stroke:#b45309,stroke-width:2px,color:#451a03
    classDef doc fill:#f1f5f9,stroke:#475569,stroke-width:1.5px,color:#1e293b
    classDef separate fill:#ffe4e6,stroke:#be123c,stroke-width:1.5px,stroke-dasharray:5 4,color:#4c0519

    subgraph SOURCES["Upstream Documentation & Reference Sources"]
        webinar["docs/Webinar_Nov_2026/ · slides, glossary, handouts, assets"]:::doc
        pilot["docs/metabolomics-workplan/repoAssessment.md · 19-check pilot"]:::doc
        evalcat["docs/evalPrompts.md · catalog, fetch caps, verdict rules"]:::doc
    end

    subgraph CORE_PROCS["Shared Procedures & Structured Inputs"]
        evals["prompts/evals/ · 24 single-question eval procedures"]:::proc
        repo_csv["docs/NIAID_RepostoryList.csv · target repository list"]:::proc
        compq["compQuestions/ · answerability_runs.md + answer keys"]:::proc
    end

    subgraph CHECKLIST_SYS["Checklist Layer (docs/checklist/)"]
        cl_md["checklist.md (33 items) & quick-start.md"]:::doc
        ai_rev["ai-review.md · maps 33 IDs to 19 evals + 14 manual"]:::proc
        cl_build["docs/checklist/build.py · Markdown + WeasyPrint"]:::exec
        cl_dist["docs/checklist/dist/ · 4 HTML + 4 PDF views"]:::product
    end

    subgraph RUNTIME["Runtime Services & Interactive Glue"]
        mcp["mcp_bp/ (./bin/run_mcp.sh) · HTTP MCP knowledge server"]:::infra
        sync["extensions/eval_prompt_templates.py · sync check/write"]:::infra
        pi_ext["bin/pi + extensions/prompts/ · 24 interactive /slash commands"]:::exec
        skills["niaid-blueprint/skills/ · robots, sitemap, llms, api-assess, validation"]:::exec
    end

    subgraph BATCH_EXEC["Executable Batch Workflows & Report Builders"]
        herd["workflows/repo_herd/run-repo-herd.sh · Pi + Herdr batch runner"]:::exec
        metab_sh["compQuestions/metabolomics/run-metabolomics-answerability.sh"]:::exec
        herd_runs["workflows/repo_herd/runs/{stamp}/ · report.md, summary.md, score.md"]:::product
        rep_tpl["workflows/report-template/build.py · Jinja2 + WeasyPrint"]:::exec
        rep_pdf["workflows/report-template/out/*.pdf · landscape agent-access PDF"]:::product
        quad_py["workflows/impactQuadrants/impact.py & gap_detail.py · gap quadrants + detail PDF"]:::exec
        quad_pdf["workflows/impactQuadrants/out/ · impact-*.pdf & {slug}-detail-*.pdf"]:::product
    end

    subgraph SAVED["Saved Assessment Reports"]
        assess["docs/assessments/ · e.g. doos-provisium-checklist-alignment.md"]:::product
    end

    subgraph FAIR_SEP["Separate Scope: Whole-Blueprint FAIR Scoring"]
        fair_sep["prompts/fairAssessorCrawl.md, fairAssessmentInterview.md, niaid-bp-fair-assess, mcp_bp fair_*"]:::separate
    end

    %% Source derivations
    webinar --> evals
    webinar --> evalcat
    webinar --> cl_md
    evals --> evalcat
    evals --> pilot

    %% Checklist internal + outputs
    cl_md --> cl_build --> cl_dist
    cl_md --> ai_rev
    evals --> ai_rev
    ai_rev -. "isolated single-ID chat or harness runs" .-> assess

    %% Interactive Pi slash commands
    evals --> sync --> pi_ext
    pi_ext -. "manual single-check runs" .-> assess

    %% MCP & skill wiring into repo_herd
    evals --> mcp
    evalcat --> mcp
    webinar --> mcp
    skills --> mcp

    pilot --> herd
    repo_csv --> herd
    compq --> herd
    mcp --> herd
    skills --> herd
    herd --> herd_runs

    compq --> metab_sh

    %% Downstream PDF products from repo_herd
    herd_runs --> rep_tpl --> rep_pdf
    herd_runs --> quad_py --> quad_pdf

    %% Explicit separation
    herd -.-x|"explicitly left unused"| fair_sep
```

---

## 2. How the 24 Eval Prompts Split Between `repo_herd` and `docs/checklist`

Originally (`2026-11-17`), `workflows/repo_herd/` ran 19 checks copied from `repoAssessment.md` and omitted the three rights/citation/provenance evals. With `fair-signposting.md` added and all four wired into `repo_herd`, **`repo_herd` now runs all 23 non-answerability evals** (covering every eval mapped in `docs/checklist/ai-review.md` plus `RD-04` Signposting) alongside its separate `competency-answerability` job:

```mermaid
flowchart LR
    classDef exec fill:#d8f3ec,stroke:#0f766e,stroke-width:2px,color:#133834
    classDef proc fill:#e0e7ff,stroke:#3730a3,stroke-width:2px,color:#1e1b4b
    classDef doc fill:#f1f5f9,stroke:#475569,stroke-width:1.5px,color:#1e293b

    pool["prompts/evals/ · 24 total files"]:::proc

    shared["19 Shared Evals (all checklist-mapped evals) · robots-policy, sitemap, server-rendered-content, markdown-negotiation, llms-txt, agent-documentation, openapi-discovery, metadata-api, api-http-behavior, dataset-jsonld, mcp-exposure, persistent-identifiers, vocabulary, metadata-profile, rights-and-license, citation, provenance-lineage, shacl-shapes, sssom-mappings"]:::proc

    signpost["1 New Signposting Eval · fair-signposting (RD-04; pending ai-review.md pin refresh)"]:::proc
    herd_extra["3 Extra repo_herd Facet Evals · reachable-fetch, bulk-export, competency-questions"]:::proc
    ans_eval["1 Separate Answerability Eval · competency-answerability"]:::proc
    manual13["13 Remaining Manual Checklist Items · operator logs/WAF/429/OAuth, AIPREF, RSL, ard.json, Plugins, TDMRep, SPARQL RL, EVL-01..03"]:::doc

    herd_box["workflows/repo_herd/ · 23 facet checks + answerability job"]:::exec
    cl_box["docs/checklist/ai-review.md · 18 eval + 1 partial (MEA-08) + 14 manual at pinned f0a7198"]:::proc

    pool --> shared
    pool --> signpost
    pool --> herd_extra
    pool --> ans_eval

    shared --> herd_box
    signpost --> herd_box
    herd_extra --> herd_box
    ans_eval --> herd_box

    shared --> cl_box
    signpost -. "ready for RD-04 pin update" .-> cl_box
    manual13 --> cl_box
```

> **Note on counts:** Inside `docs/checklist/ai-review.md` (currently pinned to commit `f0a7198`), `robots-policy.md` is shared by two items (`RCH-02` and `RCH-03`), while `CAL-02` maps to two eval files (`metadata-api.md` and `api-http-behavior.md`), so 19 unique eval files cover 19 checklist IDs (`18 eval` + `1 partial` for `MEA-08`). Updating the pin in `ai-review.md` after pushing `fair-signposting.md` will move `RD-04` from `manual` to `eval`.

---

## 3. Executable Pipelines & Produced Artifacts

The repository currently supports **three executable paths** that produce concrete outputs:

```mermaid
flowchart LR
    classDef exec fill:#d8f3ec,stroke:#0f766e,stroke-width:2px,color:#133834
    classDef product fill:#f3e8ff,stroke:#7e22ce,stroke-width:2px,color:#3b0764
    classDef proc fill:#e0e7ff,stroke:#3730a3,stroke-width:2px,color:#1e1b4b
    classDef infra fill:#fef3c7,stroke:#b45309,stroke-width:2px,color:#451a03
    classDef doc fill:#f1f5f9,stroke:#475569,stroke-width:1.5px,color:#1e293b

    subgraph PATH1["Path A: Automated Repo Herd Evaluation (CSV or --url)"]
        in_csv["NIAID_RepostoryList.csv (or --url / --hint) + compQuestions/"]:::proc
        srv_mcp["./bin/run_mcp.sh (mcp_bp)"]:::infra
        run_herd["workflows/repo_herd/run-repo-herd.sh"]:::exec
        out_run["runs/{stamp}/summary.md + report.md + score.md"]:::product
        run_rep["workflows/report-template/build.py"]:::exec
        out_rep["out/{stamp}.pdf (agent-access review)"]:::product
        run_quad["workflows/impactQuadrants/impact.py"]:::exec
        out_quad["out/impact-{stamp}.pdf (gap quadrants)"]:::product

        in_csv --> run_herd
        srv_mcp --> run_herd
        run_herd --> out_run
        out_run --> run_rep --> out_rep
        out_run --> run_quad --> out_quad
    end

    subgraph PATH2["Path B: Single-Domain Interactive or Scripted Checks"]
        in_url["Public Repository URL"]:::proc
        run_pi["./bin/pi · /sitemap, /robots-policy, ..."]:::exec
        run_scripts["Skill scripts · check_robots.py, check_sitemap.py, check_llms.py, analyze_api.py, validate.py"]:::exec
        in_airev["docs/checklist/ai-review.md"]:::proc
        out_align["docs/assessments/*-checklist-alignment.md"]:::product

        in_url --> run_pi --> out_align
        in_url --> run_scripts --> out_align
        in_airev --> out_align
    end

    subgraph PATH3["Path C: Checklist Publication Build"]
        in_cl["docs/checklist/checklist.md + quick-start.md"]:::doc
        run_cl["docs/checklist/build.py"]:::exec
        out_cl["docs/checklist/dist/*.html + *.pdf"]:::product

        in_cl --> run_cl --> out_cl
    end
```

---

## 4. Component Reference

| Path | Category | Consumes | Produces |
| --- | --- | --- | --- |
| [`docs/Webinar_Nov_2026/`](Webinar_Nov_2026/) | Documentation | — (primary webinar materials) | Source slides, glossary, bibliography, handouts, and sample files |
| [`docs/evalPrompts.md`](evalPrompts.md) | Documentation | `prompts/evals/` | Human catalog, fetch caps, JS rules, and shared verdict definitions |
| [`docs/metabolomics-workplan/repoAssessment.md`](metabolomics-workplan/repoAssessment.md) | Documentation | `prompts/evals/`, Blueprint MCP | Pilot 19-check four-facet comparison (origin of `repo_herd`'s check list) |
| [`prompts/evals/`](../prompts/evals/) | Procedure | Webinar framework | 24 single-question Markdown evaluation procedures |
| [`docs/checklist/checklist.md`](checklist/checklist.md) & [`quick-start.md`](checklist/quick-start.md) | Documentation | `Webinar_Nov_2026/` | 33-item action authority and 1-page handout |
| [`docs/checklist/ai-review.md`](checklist/ai-review.md) | Procedure | `checklist.md`, `prompts/evals/` | 33-ID routing table, capability declaration block, and YAML evidence schema |
| [`docs/checklist/build.py`](checklist/build.py) | **Executable** | `checklist.md`, `quick-start.md`, `style.css` | [`docs/checklist/dist/`](checklist/dist/) (complete, Level 1, Levels 1–2, and quick-start HTML & PDF) |
| [`docs/NIAID_RepostoryList.csv`](NIAID_RepostoryList.csv) | Input data | — | Target repository names, origins, and hint URLs for `repo_herd` |
| [`compQuestions/`](../compQuestions/) | Input data / **Executable** | Target repository sites | Competency question sets + answer keys (`answerability_runs.md`) and [`run-metabolomics-answerability.sh`](../compQuestions/metabolomics/run-metabolomics-answerability.sh) |
| [`mcp_bp/`](../mcp_bp/) | Runtime infra | `docs/`, `prompts/`, `okf/`, `niaid-blueprint/skills/` | HTTP MCP server (`./bin/run_mcp.sh`) serving docs, eval prompts, skills, and `validate_dataset` |
| [`extensions/eval_prompt_templates.py`](../extensions/eval_prompt_templates.py) | Runtime infra | `prompts/evals/` | Syncs [`extensions/prompts/`](../extensions/prompts/) Pi slash-command templates |
| [`bin/pi`](../bin/pi) + [`extensions/prompts/`](../extensions/prompts/) | **Executable** | `prompts/evals/`, `niaid-blueprint/skills/` | Interactive single-check Pi sessions (e.g., `/sitemap <url>`) |
| [`niaid-blueprint/skills/`](../niaid-blueprint/skills/) (5 check skills) | **Executable** | Target URL / OpenAPI spec / JSON-LD | JSON/report outputs from `check_robots.py`, `check_sitemap.py`, `check_llms.py`, `analyze_api.py`, `validate.py` |
| [`workflows/repo_herd/run-repo-herd.sh`](../workflows/repo_herd/run-repo-herd.sh) | **Executable** | CSV or `--url`/`--name`/`--hint`, `compQuestions/`, `mcp_bp`, skills | `workflows/repo_herd/runs/<stamp>/` (`manifest.json`, `summary.md`, per-repo `report.md`, `score.md`) |
| [`workflows/report-template/build.py`](../workflows/report-template/build.py) | **Executable** | `repo_herd` run directory / YAML | Landscape agent-access review PDF (`workflows/report-template/out/*.pdf`) |
| [`workflows/impactQuadrants/impact.py`](../workflows/impactQuadrants/impact.py) & [`gap_detail.py`](../workflows/impactQuadrants/gap_detail.py) | **Executable** | `repo_herd` run directory (`absent` / `partial` checks) | Effort-vs.-impact quadrant PDF (`impact-*.pdf`) and per-repo detailed gap PDF (`<slug>-detail-<stamp>.pdf`) |
| [`docs/assessments/`](assessments/) | Product | Checklist or FAIR assessment runs | Saved alignment reports (e.g., [`doos-provisium-checklist-alignment.md`](assessments/doos-provisium-checklist-alignment.md)) |

---

## 5. Complete 24-Eval Coverage Matrix

| `prompts/evals/` file | `repo_herd` job | `docs/checklist` ID(s) | Related deterministic skill script |
| --- | --- | --- | --- |
| [`reachable-fetch.md`](../prompts/evals/reachable-fetch.md) | Facet (Be reachable) | — *(not primary)* | — |
| [`robots-policy.md`](../prompts/evals/robots-policy.md) | Facet (Be reachable) | `RCH-02`, `RCH-03` | `niaid-bp-robots/scripts/check_robots.py` |
| [`sitemap.md`](../prompts/evals/sitemap.md) | Facet (Be readable) | `RD-01` | `niaid-bp-sitemap/scripts/check_sitemap.py` |
| [`server-rendered-content.md`](../prompts/evals/server-rendered-content.md) | Facet (Be readable) | `RD-02` | — |
| [`fair-signposting.md`](../prompts/evals/fair-signposting.md) | Facet (Be readable) | `RD-04` *(pending `ai-review.md` pin refresh)* | — |
| [`markdown-negotiation.md`](../prompts/evals/markdown-negotiation.md) | Facet (Be readable) | `RD-03` | — |
| [`llms-txt.md`](../prompts/evals/llms-txt.md) | Facet (Be readable) | `RD-05` | `niaid-bp-llms/scripts/check_llms.py` |
| [`bulk-export.md`](../prompts/evals/bulk-export.md) | Facet (Be readable) | — *(not primary)* | — |
| [`agent-documentation.md`](../prompts/evals/agent-documentation.md) | Facet (Be readable) | `RD-06` | — |
| [`openapi-discovery.md`](../prompts/evals/openapi-discovery.md) | Facet (Be callable) | `CAL-01` | `niaid-bp-api-assess/scripts/analyze_api.py` *(scores found spec)* |
| [`metadata-api.md`](../prompts/evals/metadata-api.md) | Facet (Be callable) | `CAL-02` | — |
| [`api-http-behavior.md`](../prompts/evals/api-http-behavior.md) | Facet (Be callable) | `CAL-02` | — |
| [`dataset-jsonld.md`](../prompts/evals/dataset-jsonld.md) | Facet (Be meaningful) | `CAL-03` *(Callable)* | `niaid-bp-validation/scripts/validate.py` *(validates extracted graph)* |
| [`mcp-exposure.md`](../prompts/evals/mcp-exposure.md) | Facet (Be callable) | `CAL-04` | — |
| [`persistent-identifiers.md`](../prompts/evals/persistent-identifiers.md) | Facet (Be meaningful) | `MEA-01` | — |
| [`vocabulary.md`](../prompts/evals/vocabulary.md) | Facet (Be meaningful) | `MEA-02` | — |
| [`metadata-profile.md`](../prompts/evals/metadata-profile.md) | Facet (Be meaningful) | `MEA-03` | — |
| [`rights-and-license.md`](../prompts/evals/rights-and-license.md) | Facet (Be meaningful) | `MEA-04` | — |
| [`citation.md`](../prompts/evals/citation.md) | Facet (Be meaningful) | `MEA-05` | — |
| [`provenance-lineage.md`](../prompts/evals/provenance-lineage.md) | Facet (Be meaningful) | `MEA-06` | — |
| [`shacl-shapes.md`](../prompts/evals/shacl-shapes.md) | Facet (Be meaningful) | `MEA-08` *(partial)* | `niaid-bp-validation/scripts/validate.py` *(local validation, separate job)* |
| [`sssom-mappings.md`](../prompts/evals/sssom-mappings.md) | Facet (Be meaningful) | `MEA-10` | — |
| [`competency-questions.md`](../prompts/evals/competency-questions.md) | Facet (Be meaningful) | — *(not primary)* | — |
| [`competency-answerability.md`](../prompts/evals/competency-answerability.md) | Separate `answerability` job | — *(not primary)* | — |

The remaining **13 checklist items** without an eval prompt in `prompts/evals/` are: `RCH-01`, `RCH-04`, `RCH-05`, `RCH-06`, `RCH-07`, `RD-07`, `RD-08`, `CAL-05`, `MEA-07`, `MEA-09`, `EVL-01`, `EVL-02`, and `EVL-03` (plus `RD-04` remains listed as `manual` in `ai-review.md` until its pinned commit is refreshed).

---

## 6. Deliberately Separate: Whole-Blueprint FAIR Assessment

The repository also includes an earlier, broader FAIR assessment suite that evaluates overall compliance with the full NIAID Blueprint (interviews and whole-site scoring):

- [`prompts/fairAssessorCrawl.md`](../prompts/fairAssessorCrawl.md) & [`prompts/fairAssessmentInterview.md`](../prompts/fairAssessmentInterview.md)
- [`niaid-blueprint/skills/niaid-bp-fair-assess/`](../niaid-blueprint/skills/niaid-bp-fair-assess/)
- Registered `fair_*` prompts in [`mcp_bp/`](../mcp_bp/)

Both [`docs/evalPrompts.md`](evalPrompts.md) and [`workflows/repo_herd/facet-prompt.md`](../workflows/repo_herd/facet-prompt.md) explicitly instruct agents **not** to mix these into webinar SI-access evaluations, because the webinar checks intentionally avoid collapsing repository properties into a single FAIR or readiness score.
