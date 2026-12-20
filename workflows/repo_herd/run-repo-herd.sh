#!/usr/bin/env bash
# Run a 23-check facet review and optional competency-answerability jobs for
# each repository in a CSV (or a single domain via --url), as fresh local Pi
# processes with native concurrency (no Herdr and no MCP server required).
#
# Usage:
#   ./run-repo-herd.sh --url https://example.org/ --only facet
#   ./run-repo-herd.sh --url https://example.org/ --name "Example Repo" --hint https://example.org/datasets/123 --only facet
#   ./run-repo-herd.sh --dry-run
#   ./run-repo-herd.sh --repos immport,iedb --concurrency 2
#   ./run-repo-herd.sh --only facet
#   ./run-repo-herd.sh --only answerability --no-sandbox
#   ./run-repo-herd.sh -- --provider openai --model gpt-4o-mini
#
# Default Pi model is --provider nrp --model deepseek-v4-flash.
# Pi options go after --. --provider, --model, or --models there replace that default.
# All jobs pass --no-mcp and read procedures directly from this repository.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
HERE="$ROOT/workflows/repo_herd"
JOBS="$HERE/jobs.py"
CSV="$ROOT/docs/NIAID_RepostoryList.csv"
CSV_EXPLICIT=0
TARGET_URL=""
TARGET_NAME=""
HINTS=()
QUESTIONS="$ROOT/compQuestions/answerability_runs.md"
ALIASES="$HERE/aliases.json"
TEMPLATE="$HERE/facet-prompt.md"
FACET_SYSTEM="$HERE/facet-system.txt"
ANSWER_SYSTEM="$HERE/answerability-system.txt"

OUT=""
DRY=0
ONLY="all"
REPOS=""
CONCURRENCY=3
FACET_TIMEOUT=2700
ANSWER_TIMEOUT=1200
SANDBOX=1
PI_EXTRA=()

usage() {
  sed -n '2,18p' "$0"
}

log() {
  printf '%s\n' "$*" >&2
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --out)
      OUT="${2:-}"
      shift 2
      ;;
    --csv)
      CSV="${2:-}"
      CSV_EXPLICIT=1
      shift 2
      ;;
    --url)
      TARGET_URL="${2:-}"
      shift 2
      ;;
    --name)
      TARGET_NAME="${2:-}"
      shift 2
      ;;
    --hint)
      HINTS+=("${2:-}")
      shift 2
      ;;
    --repos)
      REPOS="${2:-}"
      shift 2
      ;;
    --only)
      ONLY="${2:-}"
      shift 2
      ;;
    --concurrency)
      CONCURRENCY="${2:-}"
      shift 2
      ;;
    --facet-timeout)
      FACET_TIMEOUT="${2:-}"
      shift 2
      ;;
    --answerability-timeout)
      ANSWER_TIMEOUT="${2:-}"
      shift 2
      ;;
    --dry-run)
      DRY=1
      shift
      ;;
    --no-sandbox)
      SANDBOX=0
      shift
      ;;
    --help | -h)
      usage
      exit 0
      ;;
    --)
      shift
      PI_EXTRA=("$@")
      break
      ;;
    *)
      echo "Unknown argument: $1" >&2
      echo "Put Pi options after --, for example: -- --provider openai --model gpt-4o-mini" >&2
      exit 2
      ;;
  esac
done

if [[ "$CONCURRENCY" -lt 1 ]]; then
  echo "--concurrency must be at least 1" >&2
  exit 2
fi
if [[ -n "$TARGET_URL" ]]; then
  if [[ "$CSV_EXPLICIT" -eq 1 ]]; then
    echo "--url cannot be combined with --csv" >&2
    exit 2
  fi
  if [[ -n "$REPOS" ]]; then
    echo "--url cannot be combined with --repos" >&2
    exit 2
  fi
else
  if [[ -n "$TARGET_NAME" ]]; then
    echo "--name requires --url" >&2
    exit 2
  fi
  if [[ ${#HINTS[@]} -gt 0 ]]; then
    echo "--hint requires --url" >&2
    exit 2
  fi
fi

# Default model. Flags after -- replace this pair when they name a provider or model.
MODEL_ARGS=(--provider nrp --model deepseek-v4-flash)
for arg in "${PI_EXTRA[@]}"; do
  case "$arg" in
    --provider|--provider=*|--model|--model=*|--models|--models=*)
      MODEL_ARGS=()
      break
      ;;
  esac
done

if [[ -z "$OUT" ]]; then
  STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
  OUT="$HERE/runs/$STAMP"
fi
mkdir -p "$OUT"
OUT="$(cd "$OUT" && pwd)"

if [[ -x "$ROOT/.venv/bin/python" ]]; then
  PY_CMD=("$ROOT/.venv/bin/python")
elif command -v uv >/dev/null 2>&1; then
  PY_CMD=(uv run python)
elif command -v python3 >/dev/null 2>&1; then
  PY_CMD=(python3)
else
  echo "python3 or uv is required to run workflows/repo_herd/jobs.py" >&2
  exit 1
fi

PREPARE_ARGS=(
  --questions "$QUESTIONS"
  --aliases "$ALIASES"
  --template "$TEMPLATE"
  --out "$OUT"
  --only "$ONLY"
)
if [[ -n "$TARGET_URL" ]]; then
  PREPARE_ARGS+=(--url "$TARGET_URL")
  if [[ -n "$TARGET_NAME" ]]; then
    PREPARE_ARGS+=(--name "$TARGET_NAME")
  fi
  if [[ ${#HINTS[@]} -gt 0 ]]; then
    for h in "${HINTS[@]}"; do
      PREPARE_ARGS+=(--hint "$h")
    done
  fi
else
  PREPARE_ARGS+=(--csv "$CSV" --repos "$REPOS")
fi

"${PY_CMD[@]}" "$JOBS" prepare "${PREPARE_ARGS[@]}"

write_run_sh() {
  local dest="$1" kind="$2" prompt="$3" report="$4" stderr_path="$5" meta="$6" timeout="$7"
  local system extra_quoted="" model_quoted="" arg
  if [[ "$kind" == "facet" ]]; then
    system="$FACET_SYSTEM"
  else
    system="$ANSWER_SYSTEM"
  fi
  for arg in "${MODEL_ARGS[@]}"; do
    model_quoted+=" $(printf '%q' "$arg")"
  done
  for arg in "${PI_EXTRA[@]}"; do
    extra_quoted+=" $(printf '%q' "$arg")"
  done
  cat >"$dest" <<EOF
#!/usr/bin/env bash
set -u
ROOT=$(printf '%q' "$ROOT")
PROMPT=$(printf '%q' "$prompt")
REPORT=$(printf '%q' "$report")
REPORT_TMP=$(printf '%q' "$report.partial")
STDERR=$(printf '%q' "$stderr_path")
STDERR_TMP=$(printf '%q' "$stderr_path.partial")
META=$(printf '%q' "$meta")
SYSTEM=$(printf '%q' "$system")
TIMEOUT=$(printf '%q' "$timeout")
STAMP=$(printf '%q' "$OUT")
SANDBOX=$SANDBOX
MODEL_ARGS=($model_quoted)
PI_EXTRA=($extra_quoted)
start=\$(date +%s)
set +e
if [[ "\$SANDBOX" -eq 1 ]]; then
  bwrap --dev-bind / / --die-with-parent --tmpfs "\$ROOT/compQuestions" --tmpfs "\$STAMP" -- \\
    timeout --foreground "\$TIMEOUT" \\
    "\$ROOT/bin/pi" \\
    --print --no-session --no-approve --no-context-files --no-mcp --tools bash,codemode \\
    --append-system-prompt "\$SYSTEM" \\
    "\${MODEL_ARGS[@]}" \\
    "\${PI_EXTRA[@]}" \\
    -- "\$(cat "\$PROMPT")" \\
    > "\$REPORT_TMP" 2> "\$STDERR_TMP"
else
  timeout --foreground "\$TIMEOUT" \\
    "\$ROOT/bin/pi" \\
    --print --no-session --no-approve --no-context-files --no-mcp --tools bash,codemode \\
    --append-system-prompt "\$SYSTEM" \\
    "\${MODEL_ARGS[@]}" \\
    "\${PI_EXTRA[@]}" \\
    -- "\$(cat "\$PROMPT")" \\
    > "\$REPORT_TMP" 2> "\$STDERR_TMP"
fi
code=\$?
end=\$(date +%s)
mv -f "\$REPORT_TMP" "\$REPORT"
mv -f "\$STDERR_TMP" "\$STDERR"
{
  echo "exit_code=\$code"
  echo "seconds=\$((end - start))"
  echo "timeout=\$TIMEOUT"
  echo "kind=$kind"
} > "\$META"
exit "\$code"
EOF
  chmod +x "$dest"
}

write_job_scripts() {
  local id kind dir prompt timeout dest
  while IFS=$'\t' read -r id kind dir; do
    prompt="$OUT/${dir}/prompt.txt"
    if [[ "$kind" == "facet" ]]; then
      timeout="$FACET_TIMEOUT"
    else
      timeout="$ANSWER_TIMEOUT"
    fi
    dest="$OUT/${dir}/run.sh"
    write_run_sh "$dest" "$kind" "$prompt" "$OUT/${dir}/report.md" "$OUT/${dir}/stderr.txt" "$OUT/${dir}/meta.txt" "$timeout"
    {
      printf 'bin/pi --print --no-session --no-approve --no-context-files --no-mcp --tools bash,codemode'
      printf ' --append-system-prompt %q' "$([[ "$kind" == "facet" ]] && printf '%s' "$FACET_SYSTEM" || printf '%s' "$ANSWER_SYSTEM")"
      for arg in "${MODEL_ARGS[@]}" "${PI_EXTRA[@]}"; do
        printf ' %q' "$arg"
      done
      printf ' -- <prompt.txt>\n'
      printf 'timeout_seconds=%s\n' "$timeout"
      printf 'sandbox=%s\n' "$SANDBOX"
    } >"$OUT/${dir}/command.txt"
  done < <("${PY_CMD[@]}" -c '
import json, sys
data = json.load(open(sys.argv[1], encoding="utf-8"))
for job in data.get("jobs", []):
    print(job["id"], job["kind"], job["dir"], sep="\t")
' "$OUT/manifest.json")
}

if [[ ${#MODEL_ARGS[@]} -gt 0 ]]; then
  log "Pi model: ${MODEL_ARGS[*]}"
else
  log "Pi model: flags after --"
fi
write_job_scripts

if [[ "$DRY" -eq 1 ]]; then
  log "Dry run only. Prompts and run.sh are in $OUT. Pi was not started."
  exit 0
fi

if ! command -v pi >/dev/null 2>&1; then
  echo "pi is not on PATH" >&2
  exit 1
fi

if [[ "$SANDBOX" -eq 1 ]] && ! command -v bwrap >/dev/null 2>&1; then
  echo "bwrap is not installed. Re-run with --no-sandbox if you accept that bash can read the answer key." >&2
  exit 1
fi

set +e
"${PY_CMD[@]}" "$JOBS" run --out "$OUT" --concurrency "$CONCURRENCY" --cwd "$ROOT"
run_rc=$?
set -e

"${PY_CMD[@]}" "$JOBS" finish --out "$OUT"
log "Summary: $OUT/summary.md"
exit "$run_rc"
