"""Render a single repository gap JSON file (schema impact-gaps/1) to HTML/PDF."""
from __future__ import annotations

import html
import json
import re
from collections import Counter
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup

from . import config as config_mod
from . import runfiles, style

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "templates"

STANDARD_PILLARS = ("Reachable", "Readable", "Callable", "Meaningful")
VERDICT_ORDER = ("present", "partial", "absent", "blocked", "not-observable", "unparsed")

# Default pillar assignment for standard repo_herd checks so "present" checks
# (which do not appear in data["gaps"]) still group under the right pillar.
CHECK_PILLARS: dict[str, str] = {
    "reachable-fetch": "Reachable",
    "robots-policy": "Reachable",
    "llms-txt": "Readable",
    "sitemap": "Readable",
    "server-rendered-content": "Readable",
    "fair-signposting": "Readable",
    "markdown-negotiation": "Readable",
    "bulk-export": "Readable",
    "agent-documentation": "Readable",
    "openapi-discovery": "Callable",
    "metadata-api": "Callable",
    "api-http-behavior": "Callable",
    "mcp-exposure": "Callable",
    "dataset-jsonld": "Meaningful",
    "persistent-identifiers": "Meaningful",
    "vocabulary": "Meaningful",
    "metadata-profile": "Meaningful",
    "rights-and-license": "Meaningful",
    "citation": "Meaningful",
    "provenance-lineage": "Meaningful",
    "shacl-shapes": "Meaningful",
    "sssom-mappings": "Meaningful",
    "competency-questions": "Meaningful",
}

EVIDENCE_RE = re.compile(
    r"^([a-zA-Z0-9_.-]+):\s*(fail|pass|not-observable|blocked)\s*[—-]\s*(.*)$",
    re.I,
)


def css_string(text: str) -> Markup:
    """Format a safe CSS double-quoted string literal preserving UTF-8 characters."""
    cleaned = str(text or "").replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")
    return Markup(f'"{cleaned}"')


def inline_code(text: str) -> Markup:
    """Escape HTML, then render `backtick` spans as <code> elements safely."""
    escaped = html.escape(str(text or ""))
    formatted = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    return Markup(formatted)


def parse_evidence_line(line: str) -> dict[str, str]:
    match = EVIDENCE_RE.match(str(line).strip())
    if match:
        return {
            "id": match.group(1),
            "status": match.group(2).lower(),
            "detail": match.group(3),
        }
    return {"id": "", "status": "", "detail": str(line).strip()}


def _category_colors(categories: list[str], cfg: dict) -> dict[str, str]:
    configured = dict(cfg.get("categories") or {})
    palette = list(style.CATEGORY_PALETTE)
    colors: dict[str, str] = {}
    idx = 0
    for cat in categories:
        if cat in configured:
            colors[cat] = configured[cat]
        else:
            colors[cat] = palette[idx % len(palette)]
            idx += 1
    return colors


def _ordered_categories(seen: list[str], cfg: dict) -> list[str]:
    order: list[str] = []
    for preferred in (*STANDARD_PILLARS, *(cfg.get("categories") or {}).keys()):
        if preferred in seen and preferred not in order:
            order.append(preferred)
    for cat in seen:
        if cat not in order:
            order.append(cat)
    return order


def _collect_verdicts(data: dict) -> dict[str, str]:
    verdicts: dict[str, str] = {}
    for source_info in (data.get("sources") or {}).values():
        ctx = (source_info or {}).get("context") or {}
        if isinstance(ctx.get("verdicts"), dict):
            for key, verdict in ctx["verdicts"].items():
                verdicts[str(key)] = str(verdict)
    for gap in data.get("gaps") or []:
        key = str(gap.get("key") or "")
        if key and key not in verdicts:
            verdicts[key] = str(gap.get("verdict") or "absent")
    return verdicts


def _pillar_heading(name: str, gaps_in_pillar: list[dict]) -> str:
    for g in gaps_in_pillar:
        prop = ((g.get("context") or {}).get("property") or "").strip()
        if prop:
            return prop
    if name in STANDARD_PILLARS:
        return f"Be {name}"
    return name


def build_context(
    data: dict,
    cfg: dict | None = None,
    *,
    source_path: Path | None = None,
    title: str | None = None,
    org: str | None = None,
) -> dict:
    cfg = cfg if cfg is not None else config_mod.load()
    repo = dict(data.get("repo") or {})
    repo.setdefault("display", repo.get("name") or repo.get("slug") or "Repository")
    run_id = str(data.get("run") or "unknown")
    raw_gaps = list(data.get("gaps") or [])

    verdicts = _collect_verdicts(data)
    gap_by_key = {str(g.get("key") or ""): g for g in raw_gaps}

    # Determine categories for every check we know about.
    check_category: dict[str, str] = {}
    for key in verdicts:
        if key in gap_by_key and gap_by_key[key].get("category"):
            check_category[key] = str(gap_by_key[key]["category"])
        elif key in CHECK_PILLARS:
            check_category[key] = CHECK_PILLARS[key]
        else:
            check_category[key] = "Other"

    all_cats = _ordered_categories(
        list(check_category.values()) + [str(g.get("category") or "Other") for g in raw_gaps],
        cfg,
    )
    colors = _category_colors(all_cats, cfg)

    # Overall verdict counts.
    if verdicts:
        counts = Counter(verdicts.values())
        total_checks = len(verdicts)
    else:
        counts = Counter(str(g.get("verdict") or "absent") for g in raw_gaps)
        for v, n in (data.get("non_gaps") or {}).items():
            counts[str(v)] += int(n)
        total_checks = sum(counts.values())

    def pct(n: int) -> float:
        return round(100.0 * n / total_checks, 1) if total_checks else 0.0

    # KPI cards: Total, Present, Partial, Absent (+ Blocked/Other if present).
    n_present = counts.get("present", 0)
    n_partial = counts.get("partial", 0)
    n_absent = counts.get("absent", 0)
    n_blocked = counts.get("blocked", 0)
    n_other = sum(
        v for k, v in counts.items()
        if k not in {"present", "partial", "absent", "blocked"}
    )

    kpi_cards = [
        {"value": total_checks, "label": "Checks Evaluated", "cls": ""},
        {"value": n_present, "label": f"Present ({pct(n_present):.0f}%)", "cls": "k-present"},
        {"value": n_partial, "label": f"Partial ({pct(n_partial):.0f}%)", "cls": "k-partial"},
        {"value": n_absent, "label": f"Absent ({pct(n_absent):.0f}%)", "cls": "k-absent"},
    ]
    if n_blocked:
        kpi_cards.append(
            {"value": n_blocked, "label": f"Blocked ({pct(n_blocked):.0f}%)", "cls": "k-blocked"}
        )
    if n_other:
        kpi_cards.append(
            {"value": n_other, "label": f"Other ({pct(n_other):.0f}%)", "cls": "k-other"}
        )

    # Stacked bar segments across all non-zero verdicts in display order.
    bar_segments = []
    if total_checks:
        ordered_verdicts = [v for v in VERDICT_ORDER if counts.get(v, 0) > 0]
        for v in counts:
            if v not in ordered_verdicts and counts[v] > 0:
                ordered_verdicts.append(v)
        used = 0.0
        for idx, v in enumerate(ordered_verdicts):
            c = counts[v]
            width = round(100.0 - used, 1) if idx == len(ordered_verdicts) - 1 else pct(c)
            used += width
            bar_segments.append(
                {
                    "verdict": v,
                    "label": v.replace("-", " ").capitalize(),
                    "count": c,
                    "pct": max(width, 0.0),
                }
            )

    # Overview matrix (all checks grouped by category).
    overview_pillars = []
    if verdicts:
        verdict_keys = list(verdicts.keys())
        pos_of = {key: i + 1 for i, key in enumerate(verdict_keys)}
        for cat in all_cats:
            items = []
            for key in verdict_keys:
                if check_category.get(key) != cat:
                    continue
                g = gap_by_key.get(key)
                label = (g.get("label") if g else None) or runfiles.check_label(key)
                items.append(
                    {
                        "num": pos_of[key],
                        "key": key,
                        "label": label,
                        "verdict": verdicts[key],
                    }
                )
            if items:
                overview_pillars.append(
                    {"name": cat, "color": colors[cat], "checks": items}
                )

    # Group gaps by category in category order.
    gaps_by_cat: dict[str, list[dict]] = {cat: [] for cat in all_cats}
    for g in raw_gaps:
        cat = str(g.get("category") or "Other")
        gaps_by_cat.setdefault(cat, []).append(g)

    pillar_sections = []
    for cat in all_cats:
        pgaps = gaps_by_cat.get(cat) or []
        if not pgaps:
            continue
        cat_counts = Counter(
            verdicts[k] for k in verdicts if check_category.get(k) == cat
        )
        if not cat_counts:
            cat_counts = Counter(str(g.get("verdict") or "absent") for g in pgaps)

        badges = []
        for v in ("absent", "partial", "blocked", "not-observable", "unparsed", "present"):
            if v in ("absent", "partial", "present") or cat_counts.get(v, 0) > 0:
                badges.append({"verdict": v, "count": cat_counts.get(v, 0)})

        # Deduplicate operator_fix paragraphs within the pillar while preserving order.
        operator_fixes: list[str] = []
        for g in pgaps:
            fix = str(g.get("operator_fix") or "").strip()
            if fix and fix not in operator_fixes:
                operator_fixes.append(fix)

        cards = []
        for g in pgaps:
            ctx = g.get("context") or {}
            cards.append(
                {
                    "position": ctx.get("position"),
                    "key": str(g.get("key") or ""),
                    "label": str(g.get("label") or runfiles.check_label(str(g.get("key") or ""))),
                    "verdict": str(g.get("verdict") or "absent"),
                    "evidence_url": str(g.get("evidence_url") or ""),
                    "summary": str(g.get("summary") or ""),
                    "report_gaps": list(g.get("report_gaps") or []),
                    "evidence_rows": [parse_evidence_line(line) for line in (g.get("evidence") or [])],
                }
            )

        pillar_sections.append(
            {
                "name": cat,
                "heading": _pillar_heading(cat, pgaps),
                "color": colors[cat],
                "badges": badges,
                "operator_fixes": operator_fixes,
                "gaps": cards,
            }
        )

    non_gaps = data.get("non_gaps") or {}
    non_gap_summary = ", ".join(f"{n} {v}" for v, n in non_gaps.items() if n)
    gap_v_counts = Counter(str(g.get("verdict") or "absent") for g in raw_gaps)
    gap_verdict_summary = ", ".join(
        f"{gap_v_counts[v]} {v}"
        for v in VERDICT_ORDER
        if gap_v_counts.get(v, 0) > 0
    )

    if source_path is not None:
        try:
            source_label = str(source_path.resolve().relative_to(ROOT.parent.parent))
        except ValueError:
            source_label = source_path.name
    else:
        source_label = f"{repo.get('slug', 'repository')}.json"

    return {
        "report_title": title or "Agent-Access Detailed Gap Report",
        "org": org or (cfg.get("report") or {}).get("org") or "NIAID Blueprint repository herd",
        "repo": repo,
        "run_id": run_id,
        "source_label": source_label,
        "total_checks": total_checks,
        "gap_count": len(raw_gaps),
        "kpi_cards": kpi_cards,
        "bar_segments": bar_segments,
        "overview_pillars": overview_pillars,
        "pillar_sections": pillar_sections,
        "non_gap_summary": non_gap_summary,
        "gap_verdict_summary": gap_verdict_summary,
    }


def render_html(
    data: dict,
    cfg: dict | None = None,
    *,
    source_path: Path | None = None,
    title: str | None = None,
    org: str | None = None,
) -> str:
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES)),
        autoescape=select_autoescape(["html", "j2"]),
    )
    env.filters["inline_code"] = inline_code
    env.filters["css_string"] = css_string
    ctx = build_context(data, cfg, source_path=source_path, title=title, org=org)
    ctx["css"] = (TEMPLATES / "gap_detail.css").read_text(encoding="utf-8")
    return env.get_template("gap_detail.html.j2").render(**ctx)


def render_file(
    json_path: Path,
    pdf_path: Path,
    *,
    html_path: Path | None = None,
    cfg: dict | None = None,
    title: str | None = None,
    org: str | None = None,
) -> Path:
    from weasyprint import HTML

    data = json.loads(json_path.read_text(encoding="utf-8"))
    html_str = render_html(data, cfg, source_path=json_path, title=title, org=org)
    if html_path is not None:
        html_path.parent.mkdir(parents=True, exist_ok=True)
        html_path.write_text(html_str, encoding="utf-8")
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    HTML(string=html_str).write_pdf(pdf_path)
    return pdf_path
