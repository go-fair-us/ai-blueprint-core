#!/usr/bin/env python3
"""Render impactQuadrants gap JSON file(s) (schema impact-gaps/1) into detailed PDF reports.

Usage:
    python3 gap_detail.py work/<stamp>/gaps/<slug>.json
    python3 gap_detail.py work/<stamp>/gaps/<slug>.json -o out/custom.pdf --html out/custom.html
    python3 gap_detail.py work/<stamp>/gaps/ --out-dir out/details/
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from impactlib import config as config_mod  # noqa: E402
from impactlib import detail_report  # noqa: E402


def default_output_for(json_path: Path, out_dir: Path | None = None) -> Path:
    data = json.loads(json_path.read_text(encoding="utf-8"))
    slug = (data.get("repo") or {}).get("slug") or json_path.stem
    run_id = data.get("run") or ""
    stem = f"{slug}-detail-{run_id}" if run_id else f"{slug}-detail"
    target_dir = out_dir if out_dir is not None else ROOT / "out"
    return target_dir / f"{stem}.pdf"


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Render impactQuadrants gap JSON file(s) into formatted detailed PDF reports."
    )
    p.add_argument(
        "input",
        help="Path to one gap JSON file (work/<stamp>/gaps/<slug>.json) or a directory of gap JSON files.",
    )
    p.add_argument(
        "-o", "--output",
        help="Output PDF path (single-file input only; default: out/<slug>-detail-<run>.pdf).",
    )
    p.add_argument(
        "--out-dir",
        help="Output directory when rendering a directory of gap JSON files (default: out/).",
    )
    p.add_argument(
        "--html",
        help="Optional HTML output path (single-file input only, useful for layout inspection).",
    )
    p.add_argument(
        "--config",
        help="Optional impact.yaml config file (used for category colors and org header).",
    )
    p.add_argument("--title", help="Override the report title.")
    p.add_argument("--org", help="Override the organization kicker text.")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    src = Path(args.input)
    if not src.exists():
        raise SystemExit(f"input not found: {src}")

    cfg = config_mod.load(args.config)

    if src.is_dir():
        if args.output or args.html:
            raise SystemExit("--output and --html cannot be used when input is a directory; use --out-dir")
        files = []
        for candidate in sorted(src.glob("*.json")):
            if candidate.name == "index.json":
                continue
            try:
                probe = json.loads(candidate.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if isinstance(probe, dict) and probe.get("schema") == "impact-gaps/1":
                files.append(candidate)
        if not files:
            raise SystemExit(f"no impact-gaps/1 .json files found in {src}")
        out_dir = Path(args.out_dir) if args.out_dir else ROOT / "out"
        for f in files:
            out_pdf = default_output_for(f, out_dir=out_dir)
            detail_report.render_file(f, out_pdf, cfg=cfg, title=args.title, org=args.org)
            print(out_pdf)
        return 0

    out_dir = Path(args.out_dir) if args.out_dir else None
    out_pdf = Path(args.output) if args.output else default_output_for(src, out_dir=out_dir)
    out_html = Path(args.html) if args.html else None
    detail_report.render_file(
        src, out_pdf, html_path=out_html, cfg=cfg, title=args.title, org=args.org
    )
    print(out_pdf)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
