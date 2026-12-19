"""Tests for the per-repository detailed gap report (gap_detail.py + detail_report.py)."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from conftest import ROOT
from synth import small_run

from impactlib import config, detail_report, gaps
from impactlib.runfiles import load_run


def test_inline_code_escapes_html_and_wraps_backticks() -> None:
    rendered = str(detail_report.inline_code('Use `<link rel="license">` & check <script>'))
    assert "<code>&lt;link rel=&quot;license&quot;&gt;</code>" in rendered
    assert "&lt;script&gt;" in rendered
    assert "<script>" not in rendered


def test_parse_evidence_line() -> None:
    row = detail_report.parse_evidence_line("sitemap-named: fail — robots.txt has no Sitemap line.")
    assert row == {
        "id": "sitemap-named",
        "status": "fail",
        "detail": "robots.txt has no Sitemap line.",
    }
    plain = detail_report.parse_evidence_line("Unstructured fallback evidence line.")
    assert plain == {"id": "", "status": "", "detail": "Unstructured fallback evidence line."}


def test_build_context_and_html_for_synthetic_run(tmp_path: Path) -> None:
    run = load_run(small_run(tmp_path))
    cfg = config.load()
    cfg["gap_verdicts"] = {"facet-check": ["absent", "partial"]}
    work = tmp_path / "work"
    paths = gaps.extract(run, cfg, work)
    alpha_path = next(p for p in paths if p.stem == "alpha")
    alpha = json.loads(alpha_path.read_text(encoding="utf-8"))

    ctx = detail_report.build_context(alpha, cfg, source_path=alpha_path)
    assert ctx["repo"]["display"] == "ALP"
    assert ctx["total_checks"] == 9
    assert ctx["gap_count"] == 7  # 6 absent + 1 partial (sitemap)
    assert any(c["cls"] == "k-blocked" and c["value"] == 1 for c in ctx["kpi_cards"])
    # Custom category "Governed" from synthetic run is included cleanly
    assert any(s["name"] == "Governed" for s in ctx["pillar_sections"])

    html_str = detail_report.render_html(alpha, cfg, source_path=alpha_path)
    assert "ALP" in html_str
    assert "Robots policy" in html_str
    assert "License clarity" in html_str
    assert "pill-blocked" in html_str


def test_zero_gap_repo_renders_empty_state(tmp_path: Path) -> None:
    run = load_run(small_run(tmp_path))
    cfg = config.load()
    work = tmp_path / "work"
    paths = gaps.extract(run, cfg, work)
    beta_path = next(p for p in paths if p.stem == "beta")
    beta = json.loads(beta_path.read_text(encoding="utf-8"))

    html_str = detail_report.render_html(beta, cfg, source_path=beta_path)
    assert "No gaps to detail." in html_str


def test_cli_renders_single_file_and_directory(tmp_path: Path) -> None:
    run = load_run(small_run(tmp_path))
    cfg = config.load()
    work = tmp_path / "work"
    paths = gaps.extract(run, cfg, work)
    alpha_path = next(p for p in paths if p.stem == "alpha")

    # Single file mode with --output and --html
    out_pdf = tmp_path / "alpha.pdf"
    out_html = tmp_path / "alpha.html"
    res = subprocess.run(
        [
            sys.executable,
            str(ROOT / "gap_detail.py"),
            str(alpha_path),
            "-o",
            str(out_pdf),
            "--html",
            str(out_html),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, res.stderr
    assert out_pdf.is_file() and out_pdf.stat().st_size > 2000
    assert out_html.is_file() and "Robots policy" in out_html.read_text(encoding="utf-8")

    # Directory batch mode
    batch_dir = tmp_path / "batch_out"
    res_dir = subprocess.run(
        [
            sys.executable,
            str(ROOT / "gap_detail.py"),
            str(work / "gaps"),
            "--out-dir",
            str(batch_dir),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res_dir.returncode == 0, res_dir.stderr
    pdfs = sorted(batch_dir.glob("*.pdf"))
    assert len(pdfs) == len(paths)
    assert all(p.stat().st_size > 2000 for p in pdfs)
