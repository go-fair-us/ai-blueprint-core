"""Planner and grader tests for the repository herd. No network and no Pi."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import jobs

ROOT = Path(__file__).resolve().parents[3]
HERE = ROOT / "workflows" / "repo_herd"
CSV = ROOT / "docs" / "NIAID_RepostoryList.csv"
QUESTIONS = ROOT / "compQuestions" / "answerability_runs.md"


def prepare(out: Path, repos: str = "", only: str = "all") -> dict:
    return jobs.prepare(
        csv_path=CSV,
        questions_path=QUESTIONS,
        aliases_path=HERE / "aliases.json",
        template_path=HERE / "facet-prompt.md",
        out=out,
        repos_filter=repos,
        only=only,
    )


def test_full_catalog_shapes(tmp_path: Path) -> None:
    manifest = prepare(tmp_path / "stamp")
    facet = [job for job in manifest["jobs"] if job["kind"] == "facet"]
    answer = [job for job in manifest["jobs"] if job["kind"] == "answerability"]
    assert len(facet) == 12
    assert len(answer) == 11
    assert manifest["warnings"] == []

    skipped_names = set()
    for repo in manifest["repos"]:
        skipped = tmp_path / "stamp" / repo["slug"] / "skipped-answerability.md"
        if skipped.is_file():
            skipped_names.add(repo["name"])
    assert skipped_names == {
        "MACS WHIS Combined Cohort Study (MWCCS)",
        "ACTG",
        "ITN Trialshare",
        "immunspace",
        "CEIRR",
        "ClinEpiDB",
    }

    prompts = list((tmp_path / "stamp").rglob("prompt.txt"))
    blob = "\n".join(path.read_text(encoding="utf-8") for path in prompts)
    assert "IMPACC" not in blob
    assert "Natural History Study" not in blob
    assert "SDY1760" not in blob
    assert "| ID | Expected answer |" not in blob


def test_immunspace_origin_and_hint(tmp_path: Path) -> None:
    manifest = prepare(tmp_path / "stamp", repos="immunspace")
    repo = manifest["repos"][0]
    assert repo["origin"] == "https://immunespace.org/"
    assert repo["host"] == "immunespace.org"
    assert "https://immunespace.org/query/filters" in repo["hints"]
    prompt = (tmp_path / "stamp" / repo["slug"] / "facet" / "prompt.txt").read_text(encoding="utf-8")
    assert "https://immunespace.org/" in prompt
    assert "https://immunespace.org/query/filters" in prompt
    assert repo["notes"] not in prompt
    assert "ST000001" not in prompt


def test_veupathdb_alias_keeps_the_answer_key_out(tmp_path: Path) -> None:
    manifest = prepare(tmp_path / "stamp", repos="veupath")
    repo = manifest["repos"][0]
    assert repo["origin"] == "https://veupathdb.org/"
    assert repo["question_origin"] == "https://plasmodb.org/"
    facet = (tmp_path / "stamp" / repo["slug"] / "facet" / "prompt.txt").read_text(encoding="utf-8")
    assert "https://veupathdb.org/" in facet
    assert "There is no prior compatibility note" in facet

    run_a = tmp_path / "stamp" / repo["slug"] / "answerability" / "run-a"
    prompt = (run_a / "prompt.txt").read_text(encoding="utf-8")
    yaml_text = (run_a / "input.yaml").read_text(encoding="utf-8")
    key = (run_a / "key.md").read_text(encoding="utf-8")
    assert prompt.startswith("/competency-answerability https://plasmodb.org/ ")
    assert "GenesByTaxonGene" not in prompt
    assert "apical membrane antigen 1" not in prompt
    questions = jobs.yaml.safe_load(yaml_text)["questions"]
    assert any("Is 'gene' a record type" in question for question in questions)
    assert "GenesByTaxonGene" in key
    args = jobs.parse_pi_args(prompt.removeprefix("/competency-answerability "), honor_backslash=True)
    assert args[0] == "https://plasmodb.org/"
    assert args[1] == yaml_text


def test_every_answerability_message_roundtrips(tmp_path: Path) -> None:
    prepare(tmp_path / "stamp")
    for prompt_path in (tmp_path / "stamp").rglob("answerability/**/prompt.txt"):
        prompt = prompt_path.read_text(encoding="utf-8")
        yaml_text = (prompt_path.parent / "input.yaml").read_text(encoding="utf-8")
        for honor in (True, False):
            args = jobs.parse_pi_args(
                prompt.removeprefix("/competency-answerability "),
                honor_backslash=honor,
            )
            assert len(args) == 2
            assert args[1] == yaml_text
        assert "| ID | Expected answer |" not in prompt


def test_tb_portals_hints_and_single_run(tmp_path: Path) -> None:
    manifest = prepare(tmp_path / "stamp", repos="tb portals")
    repo = manifest["repos"][0]
    assert "https://datasharing.tbportals.niaid.nih.gov/#/data-api" in repo["hints"]
    runs = [job for job in manifest["jobs"] if job["kind"] == "answerability"]
    assert [job["run"] for job in runs] == ["A"]
    prompt = (tmp_path / "stamp" / repo["slug"] / "facet" / "prompt.txt").read_text(encoding="utf-8")
    assert "token based" not in prompt
    assert "prompts/evals/reachable-fetch.md" in prompt
    assert "prompts/evals/fair-signposting.md" in prompt
    assert "prompts/evals/rights-and-license.md" in prompt
    assert "prompts/evals/citation.md" in prompt
    assert "prompts/evals/provenance-lineage.md" in prompt
    assert "prompts/evals/competency-questions.md" in prompt
    assert "no MCP server is used" in prompt


def test_repo_filter_and_only(tmp_path: Path) -> None:
    manifest = prepare(tmp_path / "stamp", repos="immport,iedb", only="answerability")
    assert {repo["name"] for repo in manifest["repos"]} == {"ImmPort", "IEDB"}
    assert all(job["kind"] == "answerability" for job in manifest["jobs"])
    assert len(manifest["jobs"]) == 4


def test_metabolomics_prior_note(tmp_path: Path) -> None:
    csv_path = tmp_path / "one.csv"
    csv_path.write_text(
        "Community,Name,URL,Additional Reference URL,style,open web search,NDE,GDS,Notes\n"
        "X,Metabolomics Workbench,https://www.metabolomicsworkbench.org/,https://www.metabolomicsworkbench.org/tools/mw_rest.php,REST,,secret note,,\n",
        encoding="utf-8",
    )
    jobs.prepare(
        csv_path=csv_path,
        questions_path=QUESTIONS,
        aliases_path=HERE / "aliases.json",
        template_path=HERE / "facet-prompt.md",
        out=tmp_path / "out",
    )
    prompt = next((tmp_path / "out").rglob("facet/prompt.txt")).read_text(encoding="utf-8")
    assert "MW_REST_API_NIAID_Blueprint_Compatibility.md" in prompt
    assert "secret note" not in prompt
    assert "www.metabolomicsworkbench.org" in prompt


def test_grade_rules() -> None:
    assert jobs.grade_check("contains: 'NCT05559099'", "NCT05559099", "The id is NCT05559099.") == "match"
    assert jobs.grade_check("contains: 'Monkeypox' AND '2022-10-10'", "Monkeypox; 2022-10-10", "nope") == "miss"
    assert jobs.grade_check("numeric, tolerance: may grow; accept >=13", "13", "20 studies") == "match"
    assert jobs.grade_check("numeric, tolerance: may grow; accept >=13", "13", "4") == "miss"
    assert jobs.grade_check("exact (case-insensitive)", "Belarus", "Belarus") == "ungraded"
    assert jobs.grade_check("exact on 58560", "58560 (IEDB_EPITOPE:58560)", "structure 58560") == "match"
    assert jobs.grade_check("exact on branch_or_tag", "v5.0.4", "v5.0.4") == "ungraded"
    assert jobs.grade_check("exact 'GenesByTaxonGene'", "Yes; GenesByTaxonGene", "Yes; GenesByTaxonGene") == "match"
    assert jobs.grade_check("contains: '401' or 'no' AND 'Study Search'", "No", "401") == "ungraded"
    assert jobs.grade_check("contains: 'Bearer'", "Bearer", None) == "no-answer"


def test_finish_extracts_facet_yaml_and_scores_answers(tmp_path: Path) -> None:
    manifest = prepare(tmp_path / "stamp", repos="immport")
    repo = manifest["repos"][0]
    slug = repo["slug"]
    report = tmp_path / "stamp" / slug / "facet" / "report.md"
    report.write_text(
        """```yaml
evaluation: reachable-fetch
target: https://www.immport.org/
verdict: present
checks:
  - id: homepage-get
    result: pass
    evidence: "GET https://www.immport.org/ returned HTTP 200"
fetches:
  - url: https://www.immport.org/
    method: GET
    status: 200
```

```yaml
evaluation: robots-policy
target: https://www.immport.org/robots.txt
verdict: partial
checks:
  - id: robots
    result: pass
    evidence: "https://www.immport.org/robots.txt HTTP 200"
```
""",
        encoding="utf-8",
    )
    run_a = tmp_path / "stamp" / slug / "answerability" / "run-a"
    (run_a / "report.md").write_text(
        """```yaml
evaluation: competency-answerability
verdict: partial
checks:
  - id: q1
    answer: "159 and NCT00078195"
    result: pass
  - id: q2
    answer: "someone else"
    result: fail
  - id: q3
    answer: "SNOMED 248152002"
    result: pass
```
""",
        encoding="utf-8",
    )
    (run_a / "meta.txt").write_text("exit_code=0\nseconds=3\ntimeout=1200\nkind=answerability\n", encoding="utf-8")

    summary = jobs.finish(tmp_path / "stamp")
    assert "reachable-fetch" in summary
    assert "| 1 | Be reachable | reachable-fetch | present | https://www.immport.org/ |" in summary
    assert "report did not include this evaluation" in summary
    assert "llms-txt" in summary
    assert "fair-signposting" in summary
    assert "rights-and-license" in summary
    assert "citation" in summary
    assert "provenance-lineage" in summary
    assert len(jobs.FACETS) == 23

    score = (tmp_path / "stamp" / slug / "answerability" / "score.md").read_text(encoding="utf-8")
    assert "| IMMPORT-1 | stable | ungraded |" in score
    assert "| IMMPORT-2 | stable | miss |" in score
    assert "| IMMPORT-3 | stable | match |" in score
    run_b = tmp_path / "stamp" / slug / "answerability" / "run-b"
    assert "no-report" in (tmp_path / "stamp" / slug / "answerability" / "score.md").read_text(encoding="utf-8")
    assert (run_b / "key.md").is_file()


def test_single_url_mode_with_name_and_hints(tmp_path: Path) -> None:
    manifest = jobs.prepare(
        url="example.org/datasets/42",
        name="Example Data Repo",
        hints=[
            "https://example.org/api/docs",
            "https://example.org/datasets/42",  # duplicate of --url path
            "example.org/about/cite",
        ],
        questions_path=QUESTIONS,
        aliases_path=HERE / "aliases.json",
        template_path=HERE / "facet-prompt.md",
        out=tmp_path / "single",
        only="facet",
    )
    assert manifest["csv"] is None
    assert manifest["url"] == "https://example.org/datasets/42"
    assert manifest["warnings"] == []
    assert len(manifest["repos"]) == 1
    repo = manifest["repos"][0]
    assert repo["name"] == "Example Data Repo"
    assert repo["slug"] == "example-data-repo"
    assert repo["origin"] == "https://example.org/"
    assert repo["host"] == "example.org"
    assert repo["hints"] == [
        "https://example.org/datasets/42",
        "https://example.org/api/docs",
        "https://example.org/about/cite",
    ]
    assert len(manifest["jobs"]) == 1
    assert manifest["jobs"][0]["kind"] == "facet"
    prompt = (tmp_path / "single" / repo["slug"] / "facet" / "prompt.txt").read_text(encoding="utf-8")
    assert "Repository name: Example Data Repo" in prompt
    assert "Repository origin: https://example.org/" in prompt
    assert "https://example.org/datasets/42" in prompt
    assert "https://example.org/api/docs" in prompt
    assert "https://example.org/about/cite" in prompt
    assert (tmp_path / "single" / repo["slug"] / "skipped-answerability.md").is_file()


def test_single_url_defaults_name_to_host_and_validates_conflicts(tmp_path: Path) -> None:
    import pytest

    manifest = jobs.prepare(
        url="https://data.example.edu/",
        questions_path=QUESTIONS,
        aliases_path=HERE / "aliases.json",
        template_path=HERE / "facet-prompt.md",
        out=tmp_path / "bare",
        only="facet",
    )
    repo = manifest["repos"][0]
    assert repo["name"] == "data.example.edu"
    assert repo["hints"] == []
    prompt = (tmp_path / "bare" / repo["slug"] / "facet" / "prompt.txt").read_text(encoding="utf-8")
    assert "- Hint pages: none." in prompt

    with pytest.raises(SystemExit, match="cannot be combined with --csv"):
        jobs.prepare(
            csv_path=CSV,
            url="https://data.example.edu/",
            questions_path=QUESTIONS,
            aliases_path=HERE / "aliases.json",
            template_path=HERE / "facet-prompt.md",
            out=tmp_path / "bad1",
        )
    with pytest.raises(SystemExit, match="cannot be combined with --repos"):
        jobs.prepare(
            url="https://data.example.edu/",
            repos_filter="immport",
            questions_path=QUESTIONS,
            aliases_path=HERE / "aliases.json",
            template_path=HERE / "facet-prompt.md",
            out=tmp_path / "bad2",
        )
    with pytest.raises(SystemExit, match="--name requires --url"):
        jobs.prepare(
            csv_path=CSV,
            name="Only Name",
            questions_path=QUESTIONS,
            aliases_path=HERE / "aliases.json",
            template_path=HERE / "facet-prompt.md",
            out=tmp_path / "bad3",
        )
    with pytest.raises(SystemExit, match="--hint requires --url"):
        jobs.prepare(
            csv_path=CSV,
            hints=["https://example.org/api"],
            questions_path=QUESTIONS,
            aliases_path=HERE / "aliases.json",
            template_path=HERE / "facet-prompt.md",
            out=tmp_path / "bad4",
        )


def test_load_report_docs_handles_unquoted_colons_and_inline_backticks() -> None:
    report = '''## Be readable

```yaml
evaluation: agent-documentation
target: https://example.org/
verdict: present
client: curl 8.23.0 (raw HTTP); User-Agent: BlueprintEvalAgent/1.0 (test)
checks:
  - id: docs-readable
    result: pass
    evidence: "raw SKILL.md includes '```bash python run.py ```' and links /docs"
summary: Docs are readable: all checks passed.
gaps: []
```
'''
    docs = jobs.load_report_docs(report)
    assert len(docs) == 1
    assert docs[0]["evaluation"] == "agent-documentation"
    assert docs[0]["verdict"] == "present"
    assert "User-Agent: BlueprintEvalAgent/1.0" in docs[0]["client"]
    assert "```bash" in docs[0]["checks"][0]["evidence"]


def test_run_jobs_serializes_same_host_and_runs_other_hosts_concurrently(tmp_path: Path) -> None:
    out = tmp_path / "run"
    out.mkdir()
    log_file = tmp_path / "events.log"
    manifest = {
        "jobs": [
            {"id": "a-facet", "kind": "facet", "host": "a.example", "dir": "a/facet"},
            {"id": "a-ans", "kind": "answerability", "host": "a.example", "dir": "a/ans"},
            {"id": "b-facet", "kind": "facet", "host": "b.example", "dir": "b/facet"},
        ]
    }
    (out / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

    for job in manifest["jobs"]:
        d = out / job["dir"]
        d.mkdir(parents=True)
        script = d / "run.sh"
        script.write_text(
            "#!/usr/bin/env bash\n"
            f"echo 'start {job['id']}' >> '{log_file}'\n"
            "sleep 0.15\n"
            f"echo 'end {job['id']}' >> '{log_file}'\n"
            f"echo 'exit_code=0' > '{d / 'meta.txt'}'\n"
            "exit 0\n",
            encoding="utf-8",
        )
        script.chmod(0o755)

    rc = jobs.run_jobs(out=out, concurrency=2, cwd=tmp_path, poll_interval=0.02)
    assert rc == 0
    events = log_file.read_text(encoding="utf-8").splitlines()
    # Same-host jobs must never overlap: a-facet must end before a-ans starts.
    assert events.index("end a-facet") < events.index("start a-ans")
    # Different-host jobs run in parallel: b-facet starts before a-facet finishes.
    assert events.index("start b-facet") < events.index("end a-facet")

    # Non-zero exit in meta.txt returns 1.
    (out / "b/facet/run.sh").write_text(
        "#!/usr/bin/env bash\n"
        f"echo 'exit_code=1' > '{out / 'b/facet/meta.txt'}'\n"
        "exit 1\n",
        encoding="utf-8",
    )
    rc_fail = jobs.run_jobs(out=out, concurrency=2, cwd=tmp_path, poll_interval=0.02)
    assert rc_fail == 1


def test_first_url_strips_quotes_and_backticks() -> None:
    assert jobs.first_url("value 'https://example.org/datasets/1/' (ok)") == "https://example.org/datasets/1/"
    assert jobs.first_url("see `https://example.org/api/`, then stop.") == "https://example.org/api/"
    assert jobs.first_url('href="https://spdx.org/licenses/CC-BY-4.0".') == "https://spdx.org/licenses/CC-BY-4.0"
