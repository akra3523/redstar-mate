#!/usr/bin/env bash
# Restore a MATE panel backup created by panel-layout.sh.
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
BACKUP_DIR="$CONFIG_HOME/redstar-mate/panel-backups"
SOURCE="${1:-$BACKUP_DIR/latest.ini}"

if [ "${1:-}" = "--help" ] || [ "${1:-}" = "-h" ]; then
  cat <<EOF
用法: bash restore-panel.sh [备份文件]

不带参数时恢复最近一次由 panel-layout.sh 保存的布局。
备份目录: $BACKUP_DIR
EOF
  exit 0
fi

if [ ! -f "$SOURCE" ]; then
  printf '找不到面板备份: %s\n' "$SOURCE" >&2
  exit 1
fi
for cmd in dconf mate-panel; do
  command -v "$cmd" >/dev/null 2>&1 || { printf '缺少命令: %s\n' "$cmd" >&2; exit 1; }
done

with_dconf() {
  # SSH-only shells normally have no session bus or /run/user/$UID.  In that
  # case run dconf against an isolated bus; it still reads and writes the
  # persistent ~/.config/dconf/user database used by the next MATE login.
  if [ -n "${DBUS_SESSION_BUS_ADDRESS:-}" ] &&
     [ -d "${XDG_RUNTIME_DIR:-/nonexistent}" ]; then
    "$@"
    return
  fi
  command -v dbus-run-session >/dev/null 2>&1 || {
    printf '缺少命令: dbus-run-session；无法在 SSH 环境写入 dconf。\n' >&2
    return 1
  }
  local runtime rc=0
  runtime="$(mktemp -d "${TMPDIR:-/tmp}/redstar-dconf.XXXXXX")"
  chmod 700 "$runtime"
  XDG_RUNTIME_DIR="$runtime" dbus-run-session -- "$@" || rc=$?
  rm -rf -- "$runtime"
  return "$rc"
}

stop_mate_panel() {
  local pids="" pid env_file proc_home proc_cfg target_home target_cfg
  target_home="${HOME%/}"
  target_cfg="${CONFIG_HOME%/}"
  for pid in $(ps -u "$(id -u)" -o pid=,comm= 2>/dev/null | awk '$2 == "mate-panel" { print $1 }'); do
    env_file="/proc/$pid/environ"
    if [ -r "$env_file" ]; then
      proc_home="$(tr '\0' '\n' < "$env_file" 2>/dev/null | awk -F= '$1 == "HOME" { print $2; exit }')"
      proc_cfg="$(tr '\0' '\n' < "$env_file" 2>/dev/null | awk -F= '$1 == "XDG_CONFIG_HOME" { print $2; exit }')"
      proc_home="${proc_home%/}"
      proc_cfg="${proc_cfg:-$proc_home/.config}"
      proc_cfg="${proc_cfg%/}"
      [ "$proc_home" = "$target_home" ] && [ "$proc_cfg" = "$target_cfg" ] || continue
    fi
    pids="$pids $pid"
  done
  [ -z "$pids" ] || kill $pids 2>/dev/null || true
  sleep 1
}

restart_mate_panel() {
  # An SSH-only shell has no graphical display. The dconf layout still
  # persists and will be read when the user next starts a MATE session.
  if [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then
    mate-panel --replace >/dev/null 2>&1 &
    sleep 1
  fi
}

mkdir -p "$BACKUP_DIR"
CURRENT="$BACKUP_DIR/restore-point-$(date +%Y%m%d-%H%M%S).ini"
with_dconf dconf dump /org/mate/panel/ > "$CURRENT"
printf '恢复前配置另存为: %s\n' "$CURRENT"

stop_mate_panel
with_dconf dconf reset -f /org/mate/panel/
with_dconf dconf load /org/mate/panel/ < "$SOURCE"
restart_mate_panel
printf '已恢复面板布局: %s\n' "$SOURCE"
