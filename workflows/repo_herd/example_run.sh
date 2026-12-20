#!/usr/bin/env bash
# End-to-end example: evaluate one public repository domain with repo_herd
# and generate all JSON, YAML, Markdown, and PDF products.
#
# No background daemons (no MCP server and no Herdr) are required—just Pi
# with valid model credentials and the repo's Python environment.
#
# Usage (from repo root or from inside workflows/repo_herd/):
#   ./example_run.sh [DOMAIN] [NAME] [-- <pi-args>...]
#   ./example_run.sh https://doos.provisium.io/ "VR-DOOS"
#   ./example_run.sh https://example.org/ "Example Repo" -- --provider openai --model gpt-4o-mini
#
# Optional environment overrides:
#   IMPACT_BACKEND=stub    # use placeholder quadrant placements instead of LLM (default: pi)
#   IMPACT_CONFIG=...      # default: workflows/impactQuadrants/impact-absent-partial.yaml
#   HINTS="https://... https://..."  # space-separated --hint URLs for repo_herd

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

DOMAIN="${1:-https://doos.provisium.io/}"
NAME="${2:-VR-DOOS}"
PI_PASS=()
if [[ $# -ge 2 ]]; then
  shift 2
  if [[ $# -gt 0 ]]; then
    if [[ "$1" == "--" ]]; then
      PI_PASS=("$@")
    else
      PI_PASS=(-- "$@")
    fi
  fi
fi

STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
RUN_DIR="$ROOT/workflows/repo_herd/runs/$STAMP"

IMPACT_CONFIG="${IMPACT_CONFIG:-workflows/impactQuadrants/impact-absent-partial.yaml}"
IMPACT_BACKEND="${IMPACT_BACKEND:-pi}"

if [[ -x "$ROOT/.venv/bin/python" ]]; then
  PYTHON="$ROOT/.venv/bin/python"
else
  PYTHON="python3"
fi

HERD_ARGS=(
  --url "$DOMAIN"
  --name "$NAME"
  --only facet
  --out "$RUN_DIR"
)
if [[ -n "${HINTS:-}" ]]; then
  for hint in $HINTS; do
    HERD_ARGS+=(--hint "$hint")
  done
fi
if [[ ${#PI_PASS[@]} -gt 0 ]]; then
  HERD_ARGS+=("${PI_PASS[@]}")
fi

echo "==> Step 1/4: Running 23-check facet evaluation for $NAME ($DOMAIN)"
set +e
workflows/repo_herd/run-repo-herd.sh "${HERD_ARGS[@]}"
herd_rc=$?
set -e
if [[ ! -f "$RUN_DIR/summary.md" ]]; then
  echo "error: repo_herd did not produce $RUN_DIR/summary.md (exit $herd_rc)" >&2
  exit "${herd_rc:-1}"
fi
if ! find "$RUN_DIR" -path '*/facet/report.md' -size +0c | grep -q .; then
  echo "error: facet report.md is empty (exit $herd_rc); check $RUN_DIR/*/facet/stderr.txt" >&2
  exit "${herd_rc:-1}"
fi
if [[ "$herd_rc" -ne 0 ]]; then
  echo "warning: repo_herd exited $herd_rc (e.g. a Pi job hit its output limit after writing findings), continuing because summary.md and report.md are present." >&2
fi

echo "==> Step 2/4: Building Agent-Access Review YAML + landscape PDF"
"$PYTHON" workflows/report-template/tools/from_repo_herd.py \
  "$RUN_DIR" \
  -o "workflows/report-template/data/$STAMP.yaml"

"$PYTHON" workflows/report-template/build.py \
  "workflows/report-template/data/$STAMP.yaml" \
  -o "workflows/report-template/out/$STAMP.pdf"

echo "==> Step 3/4: Extracting gap JSON + building Effort-vs.-Impact Quadrant PDF (backend: $IMPACT_BACKEND)"
"$PYTHON" workflows/impactQuadrants/impact.py all \
  --config "$IMPACT_CONFIG" \
  --backend "$IMPACT_BACKEND" \
  --run "$RUN_DIR"

echo "==> Step 4/4: Building Per-Repository Detailed Gap PDF"
"$PYTHON" workflows/impactQuadrants/gap_detail.py \
  "workflows/impactQuadrants/work/$STAMP/gaps/" \
  --config "$IMPACT_CONFIG"

cat <<EOF

Done. Products for $NAME ($STAMP):
  Run directory:      $RUN_DIR/
  Summary & report:   $RUN_DIR/summary.md
  Review YAML:        workflows/report-template/data/$STAMP.yaml
  Review PDF:         workflows/report-template/out/$STAMP.pdf
  Extracted gap JSON: workflows/impactQuadrants/work/$STAMP/gaps/
  Gap quadrant PDF:   workflows/impactQuadrants/out/impact-$STAMP.pdf
  Detailed gap PDF:   workflows/impactQuadrants/out/*-detail-$STAMP.pdf
EOF
