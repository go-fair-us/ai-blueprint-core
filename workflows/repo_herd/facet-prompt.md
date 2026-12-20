You are evaluating one public data repository for agent access, using the
local procedure files in this repository. Do not invent pages, headers, status
codes, or JSON-LD.

Target
- Repository name: {{NAME}}
- Repository origin: {{ORIGIN}}
{{HINT_BLOCK}}
- If no hint page is a dataset, study, or experiment record that returns HTTP 2xx, discover one public record from the homepage, robots.txt, llms.txt, or the sitemap. Say how you found it. Do not invent record ids.
- One metadata GET is allowed after you have read prompts/evals/metadata-api.md. Choose it from the API documentation the site publishes. Do not invent a path.

Question
Apply the November 2026 webinar properties Be reachable, Be readable, Be callable, and Be meaningful. The working definitions and exact checks live as local files in this repository (no MCP server is used). Load them before you fetch the site.

Use the local repository files as your procedure library
Read these local files (relative to the repository root), in this order, before the first request to the target:
1. Read `docs/evalPrompts.md`. That catalog is the index. Obey its verdict labels, client check, and the rule that each file scores only its own question.
2. Read `docs/Webinar_Nov_2026/glossary.md` only if a term in a check is unclear (Being reachable, Being readable, Being callable, and Being meaningful sections).
3. For each check below, read `prompts/evals/<file>` immediately before you score it. Follow that file's pass conditions. Keep its check ids.
4. {{STEP_PRIOR_NOTES}}
5. When you score the API, read `niaid-blueprint/skills/niaid-bp-api-assess/references/api-checklist.md` and `okf/bundles/niaid_blueprint/api-specification/requirements.md` (and you may run `niaid-blueprint/skills/niaid-bp-api-assess/scripts/analyze_api.py` on a fetched OpenAPI/Swagger spec).
6. Run the local skill check scripts against the origin when available:
   - `uv run --no-project niaid-blueprint/skills/niaid-bp-robots/scripts/check_robots.py {{ORIGIN}}`
   - `uv run --no-project niaid-blueprint/skills/niaid-bp-sitemap/scripts/check_sitemap.py {{ORIGIN}} --sample 3`
   - `uv run --no-project niaid-blueprint/skills/niaid-bp-llms/scripts/check_llms.py {{ORIGIN}} --sample 3`
   Quote only key fields and warnings from their JSON inside the matching eval YAML; do not paste raw script JSON dumps into the report. If a script cannot run, follow the matching eval file with your HTTP client and say the script did not run.
7. If a server-rendered schema.org Dataset JSON-LD block is in the record HTML, write that JSON-LD graph to a temporary file (for example `/tmp/record.jsonld`) and validate it locally with:
   `.venv/bin/python niaid-blueprint/skills/niaid-bp-validation/scripts/validate.py /tmp/record.jsonld --out-dir /tmp/validation_out`
   (or `uv run --extra validation python niaid-blueprint/skills/niaid-bp-validation/scripts/validate.py /tmp/record.jsonld --out-dir /tmp/validation_out`). Report its `conforms` result and violation counts inside `dataset-jsonld`. If there is no such block, skip validation.

Do not load or use `prompts/fairAssessorCrawl.md`, `prompts/fairAssessmentInterview.md`, or the interview/authoring skills (`niaid-bp-fair-assess`, `niaid-bp-dataset-intake`, `niaid-bp-citation`, `niaid-bp-teach`, `niaid-bp-model-influence`). Those are interviews or whole-Blueprint scores.

Checks, in order
Be reachable: prompts/evals/reachable-fetch.md, prompts/evals/robots-policy.md
Be readable: prompts/evals/llms-txt.md, prompts/evals/sitemap.md, prompts/evals/server-rendered-content.md, prompts/evals/fair-signposting.md, prompts/evals/markdown-negotiation.md, prompts/evals/bulk-export.md, prompts/evals/agent-documentation.md
Be callable: prompts/evals/openapi-discovery.md, then prompts/evals/metadata-api.md, then prompts/evals/api-http-behavior.md on the same GET, then prompts/evals/mcp-exposure.md
Be meaningful: prompts/evals/dataset-jsonld.md, prompts/evals/persistent-identifiers.md, prompts/evals/vocabulary.md, prompts/evals/metadata-profile.md, prompts/evals/rights-and-license.md, prompts/evals/citation.md, prompts/evals/provenance-lineage.md, prompts/evals/shacl-shapes.md, prompts/evals/sssom-mappings.md, prompts/evals/competency-questions.md

For Be callable, openapi-discovery only locates a spec. If you find an OpenAPI or Swagger document, score it with `niaid-blueprint/skills/niaid-bp-api-assess/references/api-checklist.md`. If the page has no spec, say so, set confidence to low, and keep undeclared facts as not stated. A remote MCP server on this host is optional. Missing one is a finding. Do not call any MCP tool on {{HOST}}.

HTTP rules
Name your client before the first fetch. Say whether it returns the status code, the response headers, and the unmodified body. A tool that summarizes HTML or returns extracted text cannot support script, meta, link, or header checks. Mark those checks not-observable and write "client cannot see ..." in evidence. Prefer `curl -i` style requests via bash or codemode. Send `Accept: text/markdown` only for the markdown-negotiation check.

Fetch each URL once and reuse that body across checks. Stay on {{HOST}} and an obvious API or docs host the site itself uses. Send no credentials and no cookies. Do not load-test. On HTTP 429, copy Retry-After into the evidence and stop. Combined cap: homepage, robots.txt, one llms.txt, at most 3 sitemap files and 50 URLs scanned, one record page, one metadata GET, one API docs or OpenAPI document, one Markdown probe of the record, and—when linked—one citation page plus the first 64 KB of one Signposting linkset or Croissant/RO-Crate metadata file. One render of a URL is allowed only when the eval file you just read allows it. Count it in fetches.

Report
Return one compact Markdown report so all 23 YAML blocks finish well within the output token limit without truncation. Do not collapse the checks into a single score. Organize the report under four headings (`## Be reachable`, `## Be readable`, `## Be callable`, `## Be meaningful`): under each heading, give one concise 2-3 sentence paragraph of what a repository operator should do next, then the fenced `yaml` block for each eval in that property. Each YAML block keeps evaluation, target, verdict, evaluated_at, client, checks, fetches, summary, and gaps. verdict is one of present, partial, absent, blocked, or not-observable, as that file defines it.

YAML and brevity rules:
- Always double-quote `client`, `summary`, `evidence`, and any scalar string containing `:`, quotes, brackets, or backticks. Never include literal triple backticks inside a YAML string.
- Keep each `evidence` line to one concise sentence (under ~180 characters) quoting the URL, status, header, or short passage.
- Keep `fetches` as compact single-line flow mappings listing only the requests used by that check; do not paste raw script JSON or HTML dumps.
- End with one compact summary table (`property | evaluation | verdict | evidence URL`) and a single line naming the local skill scripts you ran (if any).
