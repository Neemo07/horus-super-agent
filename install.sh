#!/usr/bin/env bash
set -euo pipefail

MODE="${1:-project}"
TARGET_DIR=""
FORCE_CONFIG=0
APPLY_DSH_PROFILES=0
OPENCODE_V1=0
HARNESS="opencode"
PROFILE="full"

shift || true
while [[ $# -gt 0 ]]; do
  case "$1" in
    --force-config) FORCE_CONFIG=1 ;;
    --apply-dsh-profiles) APPLY_DSH_PROFILES=1 ;;
    --opencode-v1) OPENCODE_V1=1 ;;
    --harness)
      shift
      HARNESS="${1:-opencode}"
      ;;
    --harness=*)
      HARNESS="${1#--harness=}"
      ;;
    --profile)
      shift
      PROFILE="${1:-full}"
      ;;
    --profile=*)
      PROFILE="${1#--profile=}"
      ;;
    *) TARGET_DIR="$1" ;;
  esac
  shift || true
done

case "$HARNESS" in
  opencode|antigravity|dsh|all) ;;
  *)
    echo "Unsupported --harness '$HARNESS' (expected: opencode, antigravity, dsh, all)" >&2
    exit 1
    ;;
esac

case "$PROFILE" in
  full|minimal|web|systems) ;;
  *)
    echo "Unsupported --profile '$PROFILE' (expected: full, minimal, web, systems)" >&2
    exit 1
    ;;
esac

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HORUS_VERSION="$(if [ -f "$SCRIPT_DIR/VERSION" ]; then head -n 1 "$SCRIPT_DIR/VERSION" | tr -d '[:space:]'; else echo "0.12.0"; fi)"
TARGET_DIR="${TARGET_DIR:-$(pwd)}"

copy_jsonc_as_strict_json() {
  local src="$1"
  local dst="$2"
  local ctx_server="${3:-}"
  if command -v python3 >/dev/null 2>&1; then
    python3 - "$src" "$dst" "$ctx_server" << 'PYEOF'
import json, re, sys
from pathlib import Path
text = Path(sys.argv[1]).read_text(encoding="utf-8-sig")
lines = [ln for ln in text.splitlines() if not ln.lstrip().startswith("//")]
cleaned = re.sub(r",(\s*[}\]])", r"\1", "\n".join(lines))
if len(sys.argv) > 3 and sys.argv[3]:
    cleaned = cleaned.replace(".opencode/context-mode/server.js", sys.argv[3])
data = json.loads(cleaned)
Path(sys.argv[2]).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
PYEOF
  else
    grep -v '^[[:space:]]*//' "$src" > "$dst"
  fi
}

run_harness_adapter() {
  local adapter="$1"
  local extra=()
  if [[ "$FORCE_CONFIG" -eq 1 ]]; then
    extra+=(--force-config)
  fi
  if [[ "$APPLY_DSH_PROFILES" -eq 1 ]]; then
    extra+=(--apply-dsh-profiles)
  fi
  python3 "$SCRIPT_DIR/scripts/install_harness.py" \
    --harness "$adapter" \
    --mode "$MODE" \
    --target-dir "$TARGET_DIR" \
    --profile "$PROFILE" \
    ${extra[@]+"${extra[@]}"}   # bash 3.2 + `set -u` rejects a bare empty array
}

# Copy a config file aside without overwriting an earlier backup.
backup_file() {
  local src="$1" dst="$1.bak" n=1
  while [[ -e "$dst" ]]; do
    dst="$src.bak$n"
    n=$((n + 1))
  done
  cp "$src" "$dst"
  echo "$dst"
}

if [[ "$HARNESS" == "opencode" || "$HARNESS" == "all" ]]; then
  if [[ "$MODE" == "global" ]]; then
    BASE="$HOME/.config/opencode"
    CFG="$BASE"
  else
    BASE="$TARGET_DIR/.opencode"
    CFG="$TARGET_DIR"
  fi

  mkdir -p "$BASE" "$CFG/scripts"
  if command -v python3 >/dev/null 2>&1; then
    v1_args=()
    if [[ "$OPENCODE_V1" -eq 1 ]]; then
      v1_args+=(--opencode-v1)
    fi
    # Overlay copy: nothing is deleted, and any file that differs is backed up first.
    python3 "$SCRIPT_DIR/scripts/install_harness.py" --harness opencode --mode "$MODE" \
      --target-dir "$TARGET_DIR" --profile "$PROFILE" ${v1_args[@]+"${v1_args[@]}"}
  else
    if [[ "$OPENCODE_V1" -eq 1 || "$MODE" == "global" || "$PROFILE" != "full" ]]; then
      echo "Python 3.8+ is required for global, --opencode-v1, and non-full --profile installs." >&2
      exit 1
    fi
    # Without Python: snapshot whatever is already there, then overlay.
    STAMP="$BASE/horus-backup/$(date +%Y%m%d-%H%M%S)-$$"
    for d in agents skills commands context-mode dashboard; do
      if [[ -d "$BASE/$d" ]]; then
        mkdir -p "$STAMP"
        cp -R "$BASE/$d" "$STAMP/$d"
        echo "Backed up $BASE/$d to $STAMP/$d"
      fi
      mkdir -p "$BASE/$d"
      cp -R "$SCRIPT_DIR/.opencode/$d/." "$BASE/$d/"
    done
    for s in sync_upstream.py validate_horus.py migrate-opencode-db.py horus_foundry.py horus_todo.py install_harness.py doctor.py gen_skills_index.py benchmark_catalog.py bump_version.py; do
      cp "$SCRIPT_DIR/scripts/$s" "$CFG/scripts/$s"
    done
  fi

  CTX_SERVER=""
  if [[ "$MODE" == "global" ]]; then
    CTX_SERVER="$BASE/context-mode/server.js"
  fi

  CONFIG_SRC="opencode.jsonc"
  if [[ "$OPENCODE_V1" -eq 1 ]]; then
    CONFIG_SRC="opencode.v1.json"
  fi

  for f in AGENTS.md "$CONFIG_SRC"; do
    dest="$CFG/$f"
    write_strict_json=0

    if [[ "$f" == "opencode.v1.json" ]]; then
      dest="$CFG/opencode.json"
      write_strict_json=1
      if [[ -f "$CFG/opencode.jsonc" ]]; then
        echo "Skipped $dest (opencode.jsonc already exists; merge opencode.v1.json by hand)"
        continue
      fi
    elif [[ "$f" == "opencode.jsonc" && "$MODE" == "global" ]]; then
      if [[ -f "$CFG/opencode.json" ]]; then
        echo "Skipped $dest (opencode.json already exists; add permissions manually)"
        continue
      fi
      dest="$CFG/opencode.json"
      write_strict_json=1
    fi

    if [[ -f "$dest" ]]; then
      if [[ "$FORCE_CONFIG" -eq 1 ]]; then
        saved="$(backup_file "$dest")"
        if [[ "$write_strict_json" -eq 1 ]]; then
          copy_jsonc_as_strict_json "$SCRIPT_DIR/$f" "$dest" "$CTX_SERVER"
        else
          cp "$SCRIPT_DIR/$f" "$dest"
        fi
        echo "Updated $dest (backup saved to $saved)"
      else
        echo "Kept existing $dest (pass --force-config to upgrade with .bak backup)"
        rules_version="$(sed -n '1s/.*v\([0-9][0-9.]*\)).*/\1/p' "$SCRIPT_DIR/AGENTS.md")"
        if [[ "$f" == "AGENTS.md" ]] && ! grep -q "Horus Super Agent Harness Rules.*v${rules_version//./\\.})" "$dest"; then
          if grep -q "Horus" "$dest"; then
            echo "WARNING: $dest is from an older Horus and lacks the always-on rules of this release. Copy the new AGENTS.md over it by hand. (--force-config also does this, but replaces your other config files too, keeping .bak copies.)"
          else
            echo "WARNING: $dest is your own file and has no Horus rules, so the always-on behaviour is not active. Append the Horus AGENTS.md to it by hand."
          fi
        fi
      fi
    else
      if [[ "$write_strict_json" -eq 1 ]]; then
        copy_jsonc_as_strict_json "$SCRIPT_DIR/$f" "$dest" "$CTX_SERVER"
      else
        cp "$SCRIPT_DIR/$f" "$dest"
      fi
    fi
  done

  if [[ "$MODE" == "global" ]] && command -v python3 >/dev/null 2>&1; then
    python3 "$SCRIPT_DIR/scripts/install_harness.py" --harness opencode-global --mode global --target-dir "$BASE"
  fi
  echo "Installed Horus v$HORUS_VERSION ($MODE) to $BASE"

  if command -v python3 >/dev/null 2>&1; then
    python3 "$CFG/scripts/validate_horus.py" --harness opencode || true
  fi
fi

if [[ "$HARNESS" == "antigravity" || "$HARNESS" == "all" ]]; then
  run_harness_adapter "antigravity"
fi

if [[ "$HARNESS" == "dsh" || "$HARNESS" == "all" ]]; then
  run_harness_adapter "dsh"
fi

if ! command -v node >/dev/null 2>&1; then
  echo "Note: Horus Context Mode MCP requires Node.js >= 22.5.0 (built-in node:sqlite)."
else
  NODE_MAJ="$(node -p "process.versions.node.split('.')[0]" 2>/dev/null || echo 0)"
  NODE_MIN="$(node -p "process.versions.node.split('.')[1]" 2>/dev/null || echo 0)"
  if [[ "$NODE_MAJ" -lt 22 || ( "$NODE_MAJ" -eq 22 && "$NODE_MIN" -lt 5 ) ]]; then
    echo "Note: Horus Context Mode MCP requires Node.js >= 22.5.0 (found $(node -v))."
  fi
fi
command -v graphify >/dev/null 2>&1 || {
  echo 'Note: Graphify CLI not found (AST knowledge graphs):  uv tool install --upgrade "graphifyy[mcp]"'; }
python3 -c "import playwright" >/dev/null 2>&1 || {
  echo "Note: 'webapp-testing' needs Playwright:  pip install playwright && python -m playwright install chromium"; }
