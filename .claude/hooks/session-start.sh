#!/usr/bin/env bash
# SessionStart hook: puts the project state and the current model/effort into Claude's context.
# Stdout of a SessionStart hook is added to the session context.

dir="${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
input="$(cat 2>/dev/null || true)"

# Model: from the hook input if Claude Code sends it, else the saved setting.
model="$(printf '%s' "$input" | jq -r '(.model.id? // .model? // empty) | strings' 2>/dev/null)"
source_model="hook input"
if [ -z "$model" ]; then
    model="$(jq -r '.model // empty' "$dir/.claude/settings.local.json" "$HOME/.claude/settings.json" 2>/dev/null | head -n1)"
    source_model="saved setting"
fi

# Effort: env override, else the per-model or global saved setting.
effort="${CLAUDE_CODE_EFFORT_LEVEL:-}"
source_effort="env"
if [ -z "$effort" ] && [ -n "$model" ]; then
    source_effort="saved setting"
    for f in "$dir/.claude/settings.local.json" "$HOME/.claude/settings.json"; do
        [ -f "$f" ] || continue
        effort="$(jq -r --arg m "$model" '
            (.modelSettings // {}) as $s
            | ($s[$m].effortLevel
               // ([$s | to_entries[] | select(.key | contains($m)) | .value.effortLevel // empty] | first)
               // .effortLevel
               // empty)' "$f" 2>/dev/null)"
        [ -n "$effort" ] && break
    done
fi

echo "=== understanding-uboot: session context ==="
echo "Model: ${model:-unknown} (${source_model}); effort: ${effort:-unknown} (${source_effort})."
echo "Effort may be stale if changed with /effort; ask the owner for tier A/B work if it matters."
echo "Pinned U-Boot: $(cat "$dir/UBOOT_VERSION" 2>/dev/null); local tree: $(git -C "$dir/u-boot" describe --tags 2>/dev/null || echo 'missing (run scripts/setup-uboot.sh)')"
echo
cat "$dir/.claude/state/handoff.md" 2>/dev/null || echo "(no .claude/state/handoff.md)"
echo
echo "Run the model & effort check from CLAUDE.md before starting the next task."
