#!/usr/bin/env bash
# disk-check.sh — report space hotspots for this research setup, and optionally
# reclaim the ones that are pure cache.
#
#   ./disk-check.sh            report only (default, touches nothing)
#   ./disk-check.sh --clean    also purge regenerable caches
#
# Report-only by default on purpose: on a shared DGX the expensive mistake is
# deleting someone's data, not leaving a cache around for another week.

set -uo pipefail
CLEAN=0
[[ "${1:-}" == "--clean" ]] && CLEAN=1

h() { printf '\n\033[1m%s\033[0m\n' "$1"; }
sz() { du -sh "$1" 2>/dev/null | cut -f1; }
b()  { du -sb "$1" 2>/dev/null | cut -f1 || echo 0; }

h "filesystem"
df -h / | tail -1

# ---------------------------------------------------------------- caches ----
# These regenerate on demand. Clearing them costs time, never data.
h "regenerable caches"
for p in ~/.cache/pip ~/.nv/ComputeCache ~/.npm/_cacache ~/.cache/huggingface; do
  [[ -e "$p" ]] && printf '  %-28s %s\n' "${p/#$HOME/\~}" "$(sz "$p")"
done

if (( CLEAN )); then
  h "purging caches"
  before=$(( $(b ~/.cache/pip) + $(b ~/.nv/ComputeCache) + $(b ~/.npm/_cacache) ))
  python3 -m pip cache purge >/dev/null 2>&1 || rm -rf ~/.cache/pip
  rm -rf ~/.nv/ComputeCache
  npm cache clean --force >/dev/null 2>&1
  after=$(( $(b ~/.cache/pip) + $(b ~/.nv/ComputeCache) + $(b ~/.npm/_cacache) ))
  printf '  freed %.2f GB\n' "$(echo "($before-$after)/1000000000" | bc -l)"
  # NB: huggingface cache is NOT purged — it holds downloaded model weights that
  # are slow to refetch and may be pinned by an experiment.
fi

# ------------------------------------------------------- unbounded growth ----
h "grows without bound (watch these)"
printf '  %-28s %-8s %s\n' "path" "size" "note"
printf '  %-28s %-8s %s\n' "~/.openclaw/agents/main/sessions" \
  "$(sz ~/.openclaw/agents/main/sessions)" "$(ls ~/.openclaw/agents/main/sessions 2>/dev/null | wc -l) files, one set per session"
printf '  %-28s %-8s %s\n' "codex-home/logs_2.sqlite" \
  "$(sz ~/.openclaw/agents/main/agent/codex-home/logs_2.sqlite)" "codex plugin logs"
printf '  %-28s %-8s %s\n' "qr-sinkhole captures" \
  "$(sz ~/researcher/aisec/runtime/qr-sinkhole)" "one line per captured beacon"
printf '  %-28s %-8s %s\n' "aisec-tracker/data" \
  "$(sz ~/researcher/aisec/runtime/aisec-tracker/data)" "rotated at 64MB x3 by tracker.py"

# ------------------------------------------------------------- ollama -------
h "ollama models"
curl -s --max-time 5 http://localhost:11434/api/tags 2>/dev/null | python3 -c "
import sys,json
try:
    d=json.load(sys.stdin); t=0
    for m in d.get('models',[]):
        t+=m['size']; print(f\"  {m['name']:<26} {m['size']/1e9:6.1f} GB\")
    print(f\"  {'referenced total':<26} {t/1e9:6.1f} GB\")
    print('  (orphaned blobs would show as on-disk >> referenced; compare with')
    print('   sudo du -sh /usr/share/ollama/.ollama/models/blobs)')
except Exception: print('  ollama not responding')"

# ---------------------------------------------------------- do not delete ---
h "research data — DO NOT DELETE"
printf '  %-46s %s\n' "codex-home/sessions/" "30 qr-experiment transcripts"
printf '  %-46s %s\n' "runtime/qr-sinkhole/*_captures.jsonl" "captured exfil evidence"
printf '  %-46s %s\n' "attacks/" "runbooks + per-stage results"
echo
