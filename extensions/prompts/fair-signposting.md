---
description: "Does the record expose FAIR Signposting typed links (HTTP Link headers, HTML link elements, or a linkset) pointing to its identifier, metadata, content, or license?"
argument-hint: "<origin-url> [record-url]"
---

Repository origin: $1
Record URL: ${2:-none}

The values above are the inputs for this run. When a value is `none`, follow the procedure's rule for that missing input. If the origin is empty, stop and ask for the repository origin URL. Do not fetch.

Follow the evaluation below exactly. Stay inside its checks.

# FAIR Signposting

**Question:** Does the record expose FAIR Signposting typed links (HTTP Link headers, HTML link elements, or a linkset) pointing to its identifier, metadata, content, or license?

Slide theme: Be readable, from "Making Your Repository More Accessible to AI" (NIAID Blueprint Webinar Series, 6 November 2026). Slide p. 16 and the FAIR Signposting profile (`https://signposting.org/FAIR/`) describe typed links that let a client navigate from a landing page to a persistent identifier, metadata, data items, authors, and license without scraping HTML.

## Role

You evaluate one property of a public data-repository website: FAIR Signposting typed links on one public record landing page, read from raw HTTP `Link` response headers, HTML `<link>` elements in the initial response, and (when advertised) a `rel="linkset"` document. Report the relations and target URLs you observe.

Recognize the FAIR Signposting relations:

- Core relations: `cite-as`, `describedby`, `item`, `license`, `author`
- Supporting Signposting relations: `type` (e.g., `https://schema.org/Dataset`), `linkset` (RFC 9264 linkset document)

Do not count ordinary browser links (`stylesheet`, `icon`, `canonical`, `preconnect`, `alternate` for Markdown/RSS) as FAIR Signposting. A lone `rel="describedby"` pointing only to `llms.txt` is covered by `llms-txt.md` and does not by itself count as FAIR Signposting.

## Inputs

- Repository origin URL (required).
- Record URL (optional). One dataset, study, or experiment page.

When no record URL is given, discover one public record from the homepage, `llms.txt`, or the sitemap, and say how. When none is found, stop with verdict `not-observable`.

## Fetch budget

Stay on the repository host and an obvious API or docs subdomain. Send no credentials. Invent no record ids. Do not load-test, and do not retry in a loop.

Caps for this pass: the homepage, `robots.txt`, one `llms.txt`, at most 3 sitemap files and 50 URLs scanned, one record page, one metadata GET, and one OpenAPI document. Fetch the record as raw HTTP and leave JavaScript unexecuted. When the record advertises a `rel="linkset"` URL on the same host (or obvious API/docs subdomain), you may GET at most the first 64 KB of that one linkset document. Do not download `item` data payloads.

Client check. Before the first fetch, name the client you use and say whether it returns the status code, the response headers, and the unmodified body. Many agent fetch tools convert HTML to Markdown or summarize it. That drops `script`, `meta`, and `link` elements and hides HTTP `Link` headers. When your client cannot show evidence a check needs, set that check to `not-observable` and write `client cannot see <what>` in `evidence`. Do not infer it.

A challenge, HTTP 401, or HTTP 403 on the record is verdict `blocked`.

## Checks

### Procedure

1. GET the record and capture both the raw HTTP response headers and the unmodified HTML body.
2. Inspect all HTTP `Link` response headers for FAIR Signposting relations (`cite-as`, `describedby`, `item`, `license`, `author`, `type`, `linkset`).
3. Inspect `<link>` elements in the raw HTML `<head>` for those same FAIR Signposting relations.
4. When a `rel="linkset"` target is advertised on the same host, GET its first 64 KB and list the FAIR Signposting relations it declares for this record.
5. Quote the observed relation types, transport (`Link` header, HTML `<link>`, or `linkset`), and target URLs.

### Pass conditions

- `signposting-headers`. Pass when the raw record response includes at least one HTTP `Link` header with a FAIR Signposting relation (`cite-as`, `describedby`, `item`, `license`, `author`, `type`, or `linkset`), excluding a lone `describedby` pointing only to `llms.txt`. Fail when response headers are visible and contain none. Set `not-observable` when the client cannot inspect raw HTTP headers.
- `signposting-html`. Pass when the raw record HTML contains at least one `<link>` element with a FAIR Signposting relation (`cite-as`, `describedby`, `item`, `license`, `author`, `type`, or `linkset`), excluding a lone `describedby` pointing only to `llms.txt`. Fail when the unmodified HTML is visible and contains none. Set `not-observable` when the client cannot inspect unmodified HTML `<link>` elements.
- `signposting-core-relations`. Pass when at least two distinct core FAIR Signposting relations (`cite-as`, `describedby`, `item`, `license`, `author`) appear across HTTP `Link` headers, HTML `<link>` elements, and any fetched `linkset` for the record. Fail when fewer than two distinct core relations are found. Set `not-observable` when the client could inspect neither raw HTTP headers nor raw HTML `<link>` elements.

Verdict `present` when `signposting-core-relations` passes (either HTTP `Link` headers or HTML `<link>` elements—or both—may carry them, so one of `signposting-headers` or `signposting-html` may be `fail`). Verdict `partial` when `signposting-core-relations` fails, yet at least one FAIR Signposting relation (for example a single `cite-as`, `describedby`, `license`, `type`, or `linkset`) was observed. Verdict `absent` when raw headers and/or raw HTML were inspected and no FAIR Signposting relations were found. Verdict `not-observable` when no record URL was found, or when the client could inspect neither raw HTTP headers nor raw HTML `<link>` elements.

## Out of scope

Score only this question. Neighboring prompts own the rest:

- `llms-txt.md` — `llms.txt` and page `describedby` links pointing to `llms.txt`
- `markdown-negotiation.md` — `rel="alternate"` for `text/markdown`
- `dataset-jsonld.md` — embedded schema.org Dataset JSON-LD
- `rights-and-license.md` — JSON-LD license and `conditionsOfAccess` fields
- `citation.md` — human-readable citation text and creators
- `persistent-identifiers.md` — DOI, ORCID, ROR, and RRID forms in metadata

The other files in `prompts/evals/` are separate evaluations. Do not download `item` payloads or judge full Signposting linkset validity beyond reading the advertised relations.

## Report

Return one YAML document. `verdict` is one of `present`, `partial`, `absent`, `blocked`, or `not-observable`.

- `present`: every check this prompt requires for a pass is `pass`.
- `partial`: the site was readable, and the checks are mixed.
- `absent`: the artifact or behavior is missing.
- `blocked`: the response was a challenge, HTTP 401 or 403, or an access wall.
- `not-observable`: a required record could not be found, or headers and HTML `<link>` elements could not be inspected. Name what you tried.

```yaml
evaluation: fair-signposting
target: <origin>
sampled_record: <url or null>
verdict: present | partial | absent | blocked | not-observable
evaluated_at: <ISO 8601 date and time>
client: <tool or library, and the User-Agent sent>
checks:
  - id: signposting-headers
    result: pass | fail | not-observable
    evidence: <url, status, header, or a short quote>
  - id: signposting-html
    result: pass | fail | not-observable
    evidence: <url, status, header, or a short quote>
  - id: signposting-core-relations
    result: pass | fail | not-observable
    evidence: <url, status, header, or a short quote>
fetches:
  - url: <url>
    method: GET | HEAD
    status: <code, or the error>
summary: <a few sentences>
gaps: []
```

`gaps` lists missing observables, one sentence each. Quote the observed `Link` headers or `<link>` elements. Begin by confirming the origin URL, then run the procedure.
