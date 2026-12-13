# Checklist alignment: https://doos.provisium.io/

External, read-only review of the public site against the repository checklist in [`docs/checklist/checklist.md`](../checklist/checklist.md). The method follows [`docs/checklist/ai-review.md`](../checklist/ai-review.md) and the single-question procedures in [`prompts/evals/`](../../prompts/evals/).

This is **not** a certification, a maturity score, or a legal opinion. Optional items that are absent are recorded as optional and are not failures. Levels describe the kind of access an action usually needs. They are not a ranking.

Evaluated at **2026-12-13T03:20:00Z** (response `Date` headers on the main fetches). Workspace procedures: checkout `9ef66ff`, local `prompts/evals/` files named by the AI review companion. The companion’s pinned prompt revision is `f0a7198`; this run used the files in the checkout.

## What the site is

`https://doos.provisium.io/` is **VR-DOOS**, a generated reading view of a Deep Ocean Observation System repository. The homepage describes it as a place where schema.org descriptions, depth vocabulary, shapes, skills, queries, and accepted data can be read. It links out to [DeCODER](https://www.earthcube.org/decoder), [DOOS](https://www.deepoceanobserving.org/), and [Ocean InfoHub](https://odis.org/). Those other hosts were not assessed.

The server on successful responses was **Caddy**. HTML pages are server-rendered. A Markdown twin is published beside each page (`/index.md`, `/resources/index.md`, and the same pattern elsewhere). Dataset metadata that is on this host is a small set of files under `/repository/data/`, listed in `/repository/data/catalog.yaml`.

## Client and limits

| Capability | This run |
| --- | --- |
| Raw status code | yes (`curl --http1.1`) |
| Response headers | yes |
| Unmodified body, including `script` elements | yes |
| JavaScript rendering | no. Render-only checks are `not-observable`. The HTML that was fetched already contained the page text. |
| Operator evidence (CDN bot rules, rate-limit policy, logs) | no |

User-Agent: `ai-blueprint-checklist-review/1.0 (public read-only evaluation; +https://github.com/go-fair-us/ai-blueprint-core)`.

No credentials, no login, no load test, and no attempt to provoke HTTP 429. A prompt verdict below is the eval file’s own result. The checklist assessment is separate. `absent` on a prompt means that prompt did not find its artifact inside its fetch cap.

**Transport.** Some handshakes to the same host failed with `tlsv1 alert internal error` before any HTTP status. The homepage continued to return HTTP 200 between those failures. URLs that never returned a status in this session: `/technical/index.md`, `/repository/skills/DOOS_bundle/doos-graph-inspect/SKILL.md`, and a HEAD of `/repository/data/graphs/doos.rete`. Sibling documents were fetched instead where they existed (`/technical/` HTML, `ard.json` entries, `doos.manifest.json`). Those failures are not recorded as HTTP 401, 403, or 429.

**Sample record.** No HTML dataset landing page was linked from the homepage, `llms.txt`, or a sitemap. The catalog and `llms.txt` name copied datasets. The sample used for record checks is the file the catalog calls a copy:

`https://doos.provisium.io/repository/data/examples/edmoExample.json`

(`id: edmo-example`, title “EDMO example”). A second copied file, `thoughts.json`, is a schema.org template with placeholder URLs. It is cited only as a catalog accuracy note.

## How the public site lines up

The site is built for agents that read files: `llms.txt`, Markdown twins, `SKILL.md`, `/.well-known/ard.json`, a depth vocabulary, and published SHACL. That is the part that matches the checklist’s readable and meaningful file layer.

The classic repository discovery layer is thin on this host. There is no sitemap. HTML pages do not carry a dataset identifier, a license, JSON-LD, or FAIR Signposting relations for citation, the item, or the license. Persistent identifiers in the sample record are a provider URL and a bare series number, not a DOI, ORCID, or ROR. No public metadata API or OpenAPI document was linked. SPARQL is documented as a skill that needs an endpoint the visitor supplies, with `http://localhost:7878/query` as the suggested local default.

Host policy that only an operator can see — bot filtering, rate limits, and logs — stays unassessed.

## Three questions, kept separate

### 1. Can an agent discover and read the public documentation?

Yes for the pages and files that returned HTTP 200. The homepage, technical notes, layout, resources, runs, `llms.txt`, `robots.txt`, `ard.json`, the catalog, the EDMO example, one SHACL file, the depth vocabulary, and two skill files were readable without running JavaScript. A sitemap was not. Content negotiation to Markdown at the HTML URL was not. See the item table.

### 2. Can those pages answer concrete questions, with a URL?

From the files fetched in this pass:

| Question | Supported by | Answer the files support |
| --- | --- | --- |
| What is this site for? | `GET /` and `/llms.txt` | A reading view of VR-DOOS: schema.org descriptions of deep-ocean observations, with depth called out, plus shapes, skills, queries, and accepted data. |
| Which datasets are copied onto this host? | `/repository/data/catalog.yaml` | `edmo-example`, `thoughts-example`, `doos-rete`, `oceanscape-release-sample`. Other provider graphs are `managed: reference` and are not copied. |
| What license does the EDMO example declare? | `edmoExample.json` field `license`, then one GET of that URL | `https://www.bodc.ac.uk/data/documents/nodb/281368/` returned HTTP 200. The page title is “Open Data — BODC Document 281368”. The body says the licence incorporates the Open Government Licence. |

This was not a full `competency-answerability.md` run. The site did not publish a competency-question set in the pages fetched. No scientific claim about the ocean observations was checked.

### 3. Are the docs accurate on the points this pass could check?

- `thoughts.json` is catalogued as a copied dataset. Its `@id` is `https://registry.org/permanentUrlToThisJsonDoc` and its `url` is `https://urlToTheDatasetOrLandingPage.org/`. Those are template placeholders.
- `/technical/` says a request with `Accept: text/markdown` receives the Markdown twin at the same URL when the site is served with content negotiation. `GET /` and `GET /resources/` with that Accept header returned `Content-Type: text/html`. The linked twins (`/index.md`, `/resources/index.md`) returned `text/markdown`.
- `/repository/shapes/vertical_coord_aliases.md` says the alias table is for specialist review and should not be treated as a final ontology mapping.

## Item results

Assessments: **aligns**, **partial**, **gap**, **not observable**, **n/a**, or **optional, not published**. “Gap” means a non-optional public artifact the item asks for was missing inside this pass. Optional absence is not a gap.

| ID | Optional | Prompt verdict | Checklist | What was observed |
| --- | --- | --- | --- | --- |
| RCH-01 | no | manual | not observable | Successful pages were ordinary Caddy HTTP 200 responses, with no challenge text. Bot, WAF, and CDN rules were not visible. |
| RCH-02 | no | partial (`robots-policy`) | aligns | `GET /robots.txt` → 200, `text/plain`, 94 bytes. One group: `User-agent: *` / `Allow: /`. |
| RCH-03 | no | partial (same file) | partial | No named trainer, search, or user-triggered tokens. `*` allows `/` for every cooperating client. Whether that single outcome is deliberate is not on the page. CDN consistency was not visible. |
| RCH-04 | no | manual | not observable | No HTTP 429 on the ordinary requests that completed. That does not show whether a rate limit exists. No `Retry-After` was observed. |
| RCH-05 | no | manual | not observable | No request logs. |
| RCH-06 | yes | manual | optional, not published | No `Content-Usage` line in `robots.txt`. No `Content-Usage` header on the responses saved. |
| RCH-07 | yes | manual | optional, not published | No `License:` line in `robots.txt`. |
| RD-01 | no | absent (`sitemap`) | gap | No `Sitemap:` line. `GET /sitemap.xml` → 404, empty body. `GET /sitemap_index.xml` → 404, empty body. |
| RD-02 | no | partial (`server-rendered-content`) | partial | HTML pages include title and description in the first response. They do not include a dataset identifier or license. Those four strings are in the raw EDMO JSON file. |
| RD-03 | yes | present (`markdown-negotiation`) | aligns, with one mismatch | HTML `link rel="alternate" type="text/markdown"` points at `index.md`, which returns Markdown. `Accept: text/markdown` on the HTML URL returned HTML. |
| RD-04 | no | manual | partial | HTML `link` tags: `rel="describedby"` → `llms.txt`, `rel="alternate"`, `rel="ard"`. No HTTP `Link` header on the saved responses. No `cite-as`, `item`, `license`, or `author`. |
| RD-05 | yes | present (`llms-txt`) | aligns | `/llms.txt` is an H1 (“VR-DOOS”) plus H2 sections whose links are Markdown lists. Record pages carry `describedby` and the Markdown alternate. |
| RD-06 | yes | present (`agent-documentation`) | aligns | Technical notes and skills are linked and contain concrete steps. `doos-fair-interview/SKILL.md` and `doos-sparql/SKILL.md` have YAML `name` and `description`. The graph-inspect skill file did not complete a handshake; `ard.json` still lists it. |
| RD-07 | yes | manual | aligns | `GET /.well-known/ard.json` → 200, `application/json`. Four skill entries, each with `identifier`, `url`, and `type`. `robots.txt` also has a non-standard `Agentmap:` line pointing at that file. |
| RD-08 | yes | manual | optional, not published | Fetched pages do not link an Agent Plugins package. |
| CAL-01 | no | absent (`openapi-discovery`) | n/a | Homepage, `llms.txt`, and `/technical/` do not link an OpenAPI or Swagger document. No metadata API is described. |
| CAL-02 | no | absent (`metadata-api`) | n/a | The SPARQL skill requires `--endpoint` and suggests `http://localhost:7878/query`. No concrete public metadata GET was published. The EDMO URL is a static file. |
| CAL-03 | no | absent on HTML; the JSON file is a Dataset | partial | No `application/ld+json` script in the HTML pages. `edmoExample.json` is `schema:Dataset` with `name`, `description`, `identifier`, `license`, `url`, `distribution`, and a nested creator. `thoughts.json` is a template. |
| CAL-04 | yes | partial (`mcp-exposure`) | optional; local helper only | `/resources/` and `ard.json` call graph inspection an “MCP helper” and prefer `doos-sparql`. No `https://` MCP URL in the pages that were fetched. |
| CAL-05 | yes | manual | n/a | No protected HTTP MCP server was advertised in the fetched pages. |
| MEA-01 | no | partial (`persistent-identifiers`) | partial | EDMO `@id` is `https://api.linked-systems.uk/api/schema-org/dataset/1927880`. `identifier` is the bare number `1927880`. The organization id is an EDMO report URL. The person has a name and a university URL. No DOI, ORCID, ROR, or RRID in that file. |
| MEA-02 | no | present (`vocabulary`) | aligns | `/repository/shapes/depth_vocab.yaml` defines sampling depth, seafloor depth, and excluded terms, and points at NERC P01/P09 patterns. The shape README defines the fields each shape checks. |
| MEA-03 | no | partial (`metadata-profile`) | partial | The example is schema.org `Dataset` and uses `variableMeasured` and `DefinedTerm`. No `conformsTo`. No DataCite, Bioschemas, Croissant, RO-Crate, or NDE profile declaration. |
| MEA-04 | no | present on the JSON file (`rights-and-license`) | partial | EDMO `license` is the BODC URL above, which resolved. `isAccessibleForFree` is `true`. No SPDX id, no `conditionsOfAccess`, and no license in the HTML pages. Skill front matter `license: Apache-2.0` is the skill file’s license. |
| MEA-05 | no | partial (`citation`) | partial | The example names a creator (`Ms. Anna Rumyantseva`) inside `schema:Role` / `roleName: Contact`. No citation string, BibTeX, or `cite-as` link on the HTML or in that JSON. |
| MEA-06 | no | partial (`provenance-lineage`) | partial | The example has `version` `1.0.0` and `dateModified`. `/repository/PROVENANCE.md` records the DOOS checkout commit `a97588e`. `doos.manifest.json` records `built_at` and source graphs. No PROV-O property and no checksum on the example’s `distribution` entries. |
| MEA-07 | yes | manual | optional, not published | `GET /.well-known/tdmrep.json` → 404, empty body. |
| MEA-08 | yes | present (`shacl-shapes`) | aligns for publication | `llms.txt` links the shape directory. `googleRequired.ttl` contains `sh:NodeShape` terms aimed at `schema:Dataset` (`url`, `description`, `name`). A validator was not run. |
| MEA-09 | yes | manual | optional, not published | Fetched query files are SPARQL used against a graph. No SPARQL RL rules document was linked. |
| MEA-10 | yes | partial (`sssom-mappings`) | optional, not published as SSSOM | `vertical_coord_aliases.md` is a Markdown alias table with NERC links. It does not use SSSOM columns and says it is not a final mapping. |
| EVL-01 | no | manual | not observable as an operator practice | This file is one external pass. The site does not publish its own question log in the pages fetched. |
| EVL-02 | no | manual | method of this report | Access, answerability, and accuracy are separate sections above. No combined grade. |
| EVL-03 | yes | manual | optional, not run | Chrome Lighthouse was not run. An NIAID Data Ecosystem comparison does not apply to this host. |

## Where it aligns

**A cooperating client can fetch the site and read a crawl preference.** `GET /` returned HTTP 200, `text/html`, 3993 bytes, with the title “VR-DOOS” and the description “Collaboratively fostering deep ocean data discovery.” in the raw body. `robots.txt` is:

```text
User-agent: *
Allow: /

# Agentic Resource Discovery manifest
Agentmap: /.well-known/ard.json
```

`Allow: /` starts with `/`. There is no `Disallow`. The `Agentmap:` line is outside RFC 9309; the same target is also a real JSON document.

**The reading layer matches the optional checklist items the site chose to implement.**

- `/llms.txt` opens with `# VR-DOOS` and a blockquote, then H2 sections Pages, Shapes, Skills, Queries, Data, and Runs. Each section is a Markdown link list.
- HTML heads include:

```html
<link rel="describedby" href="./llms.txt">
<link rel="ard" href="./.well-known/ard.json">
<link rel="alternate" type="text/markdown" href="index.md" title="Markdown for this page">
```

`/index.md` returned `text/markdown`. The same alternate pattern is on `/resources/` and `/technical/`.

- `/.well-known/ard.json` lists `doos-fair-interview`, `doos-graph-inspect`, `doos-rete`, and `doos-sparql`, each with a `url` ending in `SKILL.md`.
- `doos-sparql/SKILL.md` states when to use the skill, requires `--endpoint`, and shows commands. It tells the agent not to invent a live URL.
- `depth_vocab.yaml` is a field dictionary: sampling depth versus seafloor depth versus sediment depth, with name lists and NERC id patterns.
- `googleRequired.ttl` is SHACL (`sh:NodeShape`, `sh:path`, `sh:minCount`) targeted at `schema:Dataset`.

**One copied dataset file is real schema.org JSON-LD.** `edmoExample.json` (`Content-Type: application/json`, 7154 bytes) includes `name` “BODC Series 1927880”, a description, `identifier` 1927880, a license URL, `distribution` download URLs, `variableMeasured` values with NERC P01 `propertyID`s (including `DepBelowSurf`), and `dateModified` `2024-09-10T08:16:49Z`. The license URL returned the BODC Open Data page quoted above. The file also sends `ETag` and `Last-Modified`. A conditional GET was not completed (the follow-up handshake failed).

## Where it does not align

**No sitemap (RD-01).** Nothing in `robots.txt` advertises one, and both conventional sitemap URLs returned 404 with an empty body. An agent that starts from the sitemap protocol will not get an inventory. `llms.txt` is a curated reading list, which the checklist treats as a different job.

**Dataset facts are not on the HTML landing pages (RD-02, RD-04, CAL-03).** The pages that exist are about the repository. A non-browser fetch of `/` or `/resources/` gets prose, navigation, and the three link relations above. It does not get a dataset id, a license, a `cite-as` link, or a JSON-LD script. The checklist asks for those on the server-rendered landing page even when there is no API.

**Visitor classes are not separated (RCH-03).** Trainer, index, and user-triggered tokens do not appear. One `User-agent: *` group allows the whole site. User-triggered fetchers often ignore `robots.txt` anyway; this file does not say anything different for them.

**Identifiers, profile declaration, and citation are incomplete on the sample record (MEA-01, MEA-03, MEA-05).** The series is identified by a linked-systems API URL and the integer 1927880. The creator is a named person without an ORCID. The organization is “British Oceanographic Data Centre” / BODC with an EDMO report URL, not a ROR. Nothing in the JSON says `conformsTo`. Nothing in the HTML or the JSON is a citation string or BibTeX. `roleName` is “Contact”, not a CRediT role.

**Rights are on the example file and not on the site pages (MEA-04).** The machine-readable license is one BODC document URL, not an SPDX identifier. `thoughts.json` has no license. The HTML footer does not state a license for the repository or for the datasets.

**Lineage is prose and a manifest, not the relations the checklist names (MEA-06).** `PROVENANCE.md` says the tree was copied from a DOOS checkout at commit `a97588e` on 2026-12-04. The manifest lists source graphs (`argo`, `obis`, `aodn`, `bodc`, `bcodmo`) and triple counts. The example record does not use `wasDerivedFrom` or a distribution checksum.

## Optional items the site published

Skipping these would not have been a failure. They are present, so they count as alignment with the optional actions:

| Item | What is on the host |
| --- | --- |
| RD-03 Markdown | Twins at `*.md`, advertised with `rel="alternate"`. Negotiation at the HTML URL returned HTML on this deployment. |
| RD-05 `llms.txt` | Root file plus per-page `describedby` and Markdown alternate. |
| RD-06 `SKILL.md` | Four client skills listed; two skill bodies fetched and readable. |
| RD-07 `ard.json` | `/.well-known/ard.json` parses and points at those skills. |
| MEA-08 SHACL | Turtle shapes linked from `llms.txt`. Publication was checked. A pySHACL run was not. |

Optional items with nothing published, which is fine: IETF `Content-Usage` (RCH-06), RSL (RCH-07), Agent Plugins (RD-08), a remote MCP service (CAL-04), TDMRep (MEA-07), SPARQL RL (MEA-09), SSSOM/TSV (MEA-10), Lighthouse (EVL-03).

## Not observable without an operator

- **RCH-01.** Whether Caddy, a proxy, or a provider filters automated clients. Public 200 responses do not answer that.
- **RCH-04.** Whether overload returns 429 and `Retry-After`. This pass did not try to cause a 429.
- **RCH-05.** Whether logs are reviewed by user agent.
- **CAL-05.** There is nothing to test until a protected HTTP MCP server exists.
- **EVL-01 as an internal habit.** Only the operator knows whether they repeat this kind of check and keep the notes.
- **Handshake failures.** `doos-graph-inspect/SKILL.md`, `/technical/index.md`, and `doos.rete` did not return a status here. The resources page and `ard.json` already describe the skill and the `.rete` file (HTTP range requests, manifest beside it). A later fetch can fill those three URLs in.

## Fetches that returned a status

| URL | Status | Content-Type | Role |
| --- | --- | --- | --- |
| `https://doos.provisium.io/` | 200 | `text/html` | Homepage. Same HTML when `Accept` was `text/markdown` or `application/ld+json`. |
| `/robots.txt` | 200 | `text/plain` | Crawl preferences. |
| `/llms.txt` | 200 | `text/plain` | Reading list. |
| `/.well-known/ard.json` | 200 | `application/json` | Skill manifest. |
| `/sitemap.xml`, `/sitemap_index.xml`, `/.well-known/tdmrep.json` | 404 | empty | Missing inventory and TDM file. |
| `/index.md`, `/layout/index.md`, `/resources/index.md` | 200 | `text/markdown` | Markdown twins. |
| `/technical/`, `/resources/`, `/runs/` | 200 | `text/html` | Server-rendered pages. |
| `/repository/data/catalog.yaml` | 200 | `application/yaml` | Dataset list. |
| `/repository/data/examples/edmoExample.json` | 200 | `application/json` | Sample Dataset. |
| `/repository/data/examples/thoughts.json` | 200 | `application/json` | Template Dataset. |
| `/repository/data/graphs/doos.manifest.json` | 200 | `application/json` | Build record. |
| `/repository/PROVENANCE.md` | 200 | `text/markdown` | Copy provenance. |
| `/repository/shapes/README.md`, `depth_vocab.yaml`, `googleRequired.ttl`, `vertical_coord_aliases.md` | 200 | markdown, yaml, turtle, markdown | Dictionary, shapes, alias table. |
| Two `SKILL.md` files under `doos-fair-interview` and `doos-sparql` | 200 | `text/markdown` | Client skills. |
| `https://www.bodc.ac.uk/data/documents/nodb/281368/` | 200 | `text/html` | License URL from the example. One off-host GET. |

Saved response headers did not include `Link`, `Content-Usage`, `Content-Signal`, `Cache-Control`, `Vary`, or `Retry-After`. They did include `ETag`, `Last-Modified`, `Accept-Ranges`, and `Server: Caddy`. `Last-Modified` on these files was `Wed, 09 Dec 2026 13:22:36 GMT` through `13:22:38 GMT`.
