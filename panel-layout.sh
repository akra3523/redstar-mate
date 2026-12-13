#!/usr/bin/env bash
# Install the MATE bottom-panel layout reconstructed from gnome-panel-rss3.
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
BACKUP_DIR="$CONFIG_HOME/redstar-mate/panel-backups"
LAYOUT="$SCRIPT_DIR/share/config/panel-layout.ini"
PANEL_IMAGE="$SCRIPT_DIR/share/pixmaps/panel-rs-back.png"
ASSUME_YES=0

usage() {
  cat <<EOF
用法: bash panel-layout.sh [--yes]

把 MATE 面板改成红星服务器版布局：底部、32px、主菜单、窗口列表、通知区、时钟。
执行前会备份当前 MATE 面板配置。恢复命令:
  bash restore-panel.sh
EOF
}

for arg in "$@"; do
  case "$arg" in
    --yes|-y) ASSUME_YES=1 ;;
    --help|-h) usage; exit 0 ;;
    *) printf '未知选项: %s\n' "$arg" >&2; usage >&2; exit 2 ;;
  esac
done

for cmd in dconf mate-panel; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    printf '缺少命令: %s；此功能需要 MATE 桌面。\n' "$cmd" >&2
    exit 1
  fi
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

[ -f "$LAYOUT" ] || { printf '布局文件缺失: %s\n' "$LAYOUT" >&2; exit 1; }
[ -f "$PANEL_IMAGE" ] || { printf '面板背景素材缺失: %s\n' "$PANEL_IMAGE" >&2; exit 1; }

if [ "$ASSUME_YES" -ne 1 ]; then
  printf '这会替换当前 MATE 面板布局，但会先备份。继续？[y/N] '
  read -r answer
  case "$answer" in y|Y|yes|YES) ;; *) printf '已取消。\n'; exit 0 ;; esac
fi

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
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="$BACKUP_DIR/panel-$STAMP.ini"
with_dconf dconf dump /org/mate/panel/ > "$BACKUP"
cp -f -- "$BACKUP" "$BACKUP_DIR/latest.ini"
printf '已备份当前面板配置: %s\n' "$BACKUP"

stop_mate_panel
with_dconf dconf reset -f /org/mate/panel/
with_dconf dconf load /org/mate/panel/ < "$LAYOUT"

# The INI format cannot expand $HOME. Point the relocatable background schema
# at the installed original 6x32 gnome-panel-rss3 strip after loading it.
PANEL_BACKGROUND_SCHEMA='org.mate.panel.toplevel.background:/org/mate/panel/toplevels/bottom/background/'
with_dconf gsettings set "$PANEL_BACKGROUND_SCHEMA" image "'$PANEL_IMAGE'"
with_dconf gsettings set "$PANEL_BACKGROUND_SCHEMA" type "'image'"
with_dconf gsettings set "$PANEL_BACKGROUND_SCHEMA" fit false
with_dconf gsettings set "$PANEL_BACKGROUND_SCHEMA" stretch false
with_dconf gsettings set "$PANEL_BACKGROUND_SCHEMA" rotate false
with_dconf gsettings set "$PANEL_BACKGROUND_SCHEMA" opacity 6000

sync_gtk_32_profile() {
  local gtk_dir="$CONFIG_HOME/gtk-3.0" gtk_css="$CONFIG_HOME/gtk-3.0/gtk.css"
  local begin='/* RedStar-MATE user overrides:begin */'
  local end='/* RedStar-MATE user overrides:end */'
  local import_line='@import url("redstar-mate-user.css");'
  mkdir -p "$gtk_dir"
  [ -f "$SCRIPT_DIR/share/gtk-3.0/redstar-mate-user.css" ] &&
    cp -f -- "$SCRIPT_DIR/share/gtk-3.0/redstar-mate-user.css" "$gtk_dir/redstar-mate-user.css"
  [ -f "$SCRIPT_DIR/share/gtk-3.0/redstar-mate-user-24.css" ] &&
    cp -f -- "$SCRIPT_DIR/share/gtk-3.0/redstar-mate-user-24.css" "$gtk_dir/redstar-mate-user-24.css"
  if [ ! -e "$gtk_css" ]; then
    printf '%s\n%s\n%s\n' "$begin" "$import_line" "$end" > "$gtk_css"
  elif grep -Fqx "$begin" "$gtk_css" && grep -Fqx "$end" "$gtk_css"; then
    local tmp
    tmp="$(mktemp "${gtk_css}.redstar.XXXXXX")"
    awk -v begin="$begin" -v end="$end" -v import_line="$import_line" '
      $0 == begin { print begin; print import_line; print end; inside = 1; next }
      inside && $0 == end { inside = 0; next }
      !inside { print }
    ' "$gtk_css" > "$tmp"
    cat -- "$tmp" > "$gtk_css"
    rm -f -- "$tmp"
  elif ! grep -Fqx "$begin" "$gtk_css"; then
    local tmp
    tmp="$(mktemp "${gtk_css}.redstar.XXXXXX")"
    {
      printf '%s\n%s\n%s\n' "$begin" "$import_line" "$end"
      cat -- "$gtk_css"
    } > "$tmp"
    cat -- "$tmp" > "$gtk_css"
    rm -f -- "$tmp"
  fi
}

mkdir -p "$CONFIG_HOME/redstar-mate/panel-profiles"
with_dconf dconf dump /org/mate/panel/ > "$CONFIG_HOME/redstar-mate/panel-profiles/32.ini"
printf '32\n' > "$CONFIG_HOME/redstar-mate/active-panel-profile"
sync_gtk_32_profile
restart_mate_panel

printf '验证面板设置：\n'
with_dconf gsettings get org.mate.panel toplevel-id-list
with_dconf gsettings get org.mate.panel object-id-list
with_dconf gsettings get org.mate.panel.toplevel:/org/mate/panel/toplevels/bottom/ size
with_dconf gsettings get "$PANEL_BACKGROUND_SCHEMA" type
with_dconf gsettings get "$PANEL_BACKGROUND_SCHEMA" image
with_dconf gsettings get org.mate.panel.object:/org/mate/panel/objects/main-menu/ has-arrow
with_dconf gsettings get org.mate.panel.object:/org/mate/panel/objects/separator/ position
with_dconf gsettings get org.mate.panel.object:/org/mate/panel/objects/separator/ object-type
with_dconf gsettings get org.mate.panel.object:/org/mate/panel/objects/window-list/ position
with_dconf gsettings get org.mate.panel.object:/org/mate/panel/objects/window-list/ relative-to-edge
with_dconf gsettings get org.mate.panel.object:/org/mate/panel/objects/notification-area/ relative-to-edge
with_dconf gsettings get org.mate.panel.object:/org/mate/panel/objects/clock/ relative-to-edge
with_dconf gsettings get org.mate.panel.object:/org/mate/panel/objects/clock/ position

printf '已应用 RedStar-MATE 底部 32px 面板布局。\n'
printf '恢复原布局: bash "%s/restore-panel.sh"\n' "$SCRIPT_DIR"
