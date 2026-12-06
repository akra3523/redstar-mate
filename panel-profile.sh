#!/usr/bin/env bash
# Switch between independent 24 px and 32 px MATE panel profiles.
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
PROFILE_DIR="$CONFIG_HOME/redstar-mate/panel-profiles"
BACKUP_DIR="$CONFIG_HOME/redstar-mate/panel-backups"
ACTIVE_FILE="$CONFIG_HOME/redstar-mate/active-panel-profile"
GTK_CONFIG_DIR="$CONFIG_HOME/gtk-3.0"
GTK_CSS="$GTK_CONFIG_DIR/gtk.css"
GTK_COMMON_CSS="$GTK_CONFIG_DIR/redstar-mate-user.css"
GTK_24_CSS="$GTK_CONFIG_DIR/redstar-mate-user-24.css"
LAYOUT_DIR="$SCRIPT_DIR/share/config"
PANEL_IMAGE="$SCRIPT_DIR/share/pixmaps/panel-rs-back.png"
PANEL_BACKGROUND_SCHEMA='org.mate.panel.toplevel.background:/org/mate/panel/toplevels/bottom/background/'
PROFILE="${1:-status}"

usage() {
  cat <<EOF
用法: bash panel-profile.sh {24|32|status}

  24     原版 MATE 上下双 24px 面板 + 24px RedStar 面板覆盖
  32     红星服务器版底部 32px 面板 + 32px RedStar 面板覆盖
  status 显示当前 profile

每个 profile 的面板 dconf 快照独立保存在:
  $PROFILE_DIR/24.ini
  $PROFILE_DIR/32.ini
EOF
}

case "$PROFILE" in
  --help|-h) usage; exit 0 ;;
  24|32|status) ;;
  *) usage >&2; exit 2 ;;
esac

for cmd in dconf mate-panel gsettings; do
  command -v "$cmd" >/dev/null 2>&1 || {
    printf '缺少命令: %s；此功能需要 MATE 桌面。\n' "$cmd" >&2
    exit 1
  }
done

with_dconf() {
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
  local pids
  pids="$(ps -u "$(id -u)" -o pid=,comm= 2>/dev/null | awk '$2 == "mate-panel" { print $1 }')"
  [ -z "$pids" ] || kill $pids 2>/dev/null || true
  sleep 1
}

restart_mate_panel() {
  if [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then
    mate-panel --replace >/dev/null 2>&1 &
    sleep 1
  fi
}

detect_profile() {
  local dump="$1"
  if grep -Fq "toplevel-id-list=['top', 'bottom']" "$dump"; then
    printf '24\n'
  elif grep -Fq 'size=32' "$dump"; then
    printf '32\n'
  else
    printf 'unknown\n'
  fi
}

set_gtk_profile() {
  local profile="$1"
  local import_file
  case "$profile" in
    24) import_file='redstar-mate-user-24.css' ;;
    32) import_file='redstar-mate-user.css' ;;
    *) printf '未知 GTK profile: %s\n' "$profile" >&2; return 2 ;;
  esac

  mkdir -p "$GTK_CONFIG_DIR"
  [ -f "$GTK_COMMON_CSS" ] || {
    printf '缺少 GTK 覆盖文件: %s\n' "$GTK_COMMON_CSS" >&2
    return 1
  }
  [ -f "$GTK_24_CSS" ] || {
    printf '缺少 GTK 覆盖文件: %s\n' "$GTK_24_CSS" >&2
    return 1
  }

  local begin='/* RedStar-MATE user overrides:begin */'
  local end='/* RedStar-MATE user overrides:end */'
  local import_line="@import url(\"$import_file\");"
  if [ ! -e "$GTK_CSS" ]; then
    printf '%s\n%s\n%s\n' "$begin" "$import_line" "$end" > "$GTK_CSS"
    return
  fi

  local has_begin=0 has_end=0
  grep -Fqx "$begin" "$GTK_CSS" && has_begin=1 || true
  grep -Fqx "$end" "$GTK_CSS" && has_end=1 || true
  if [ "$has_begin" -eq 1 ] && [ "$has_end" -eq 1 ]; then
    local tmp
    tmp="$(mktemp "${GTK_CSS}.redstar.XXXXXX")"
    awk -v begin="$begin" -v end="$end" -v import_line="$import_line" '
      $0 == begin { print begin; print import_line; print end; inside = 1; next }
      inside && $0 == end { inside = 0; next }
      !inside { print }
    ' "$GTK_CSS" > "$tmp"
    cat -- "$tmp" > "$GTK_CSS"
    rm -f -- "$tmp"
  elif [ "$has_begin" -eq 0 ] && [ "$has_end" -eq 0 ]; then
    local tmp
    tmp="$(mktemp "${GTK_CSS}.redstar.XXXXXX")"
    {
      printf '%s\n%s\n%s\n' "$begin" "$import_line" "$end"
      cat -- "$GTK_CSS"
    } > "$tmp"
    cat -- "$tmp" > "$GTK_CSS"
    rm -f -- "$tmp"
  else
    printf '警告: %s 中的 RedStar-MATE 标记不完整，未改动该文件。\n' "$GTK_CSS" >&2
    return 1
  fi
}

mkdir -p "$CONFIG_HOME/redstar-mate" "$PROFILE_DIR" "$BACKUP_DIR"
current_profile=''
if [ -f "$ACTIVE_FILE" ]; then
  current_profile="$(tr -d '[:space:]' < "$ACTIVE_FILE")"
fi
case "$current_profile" in
  24|32) ;;
  *) current_profile='unknown' ;;
esac

if [ "$PROFILE" = 'status' ]; then
  if [ "$current_profile" = 'unknown' ]; then
    dump="$(mktemp "${TMPDIR:-/tmp}/redstar-panel.XXXXXX")"
    with_dconf dconf dump /org/mate/panel/ > "$dump"
    current_profile="$(detect_profile "$dump")"
    rm -f -- "$dump"
  fi
  printf '当前面板 profile: %s\n' "$current_profile"
  printf '24 profile: %s\n' "$PROFILE_DIR/24.ini"
  printf '32 profile: %s\n' "$PROFILE_DIR/32.ini"
  exit 0
fi

dump="$(mktemp "${TMPDIR:-/tmp}/redstar-panel.XXXXXX")"
with_dconf dconf dump /org/mate/panel/ > "$dump"
if [ "$current_profile" = 'unknown' ]; then
  current_profile="$(detect_profile "$dump")"
fi
if [ "$current_profile" = '24' ] || [ "$current_profile" = '32' ]; then
  cp -f -- "$dump" "$PROFILE_DIR/$current_profile.ini"
else
  cp -f -- "$dump" "$BACKUP_DIR/pre-profile-$(date +%Y%m%d-%H%M%S).ini"
fi
rm -f -- "$dump"

if [ "$current_profile" = "$PROFILE" ]; then
  set_gtk_profile "$PROFILE"
  printf '%s\n' "$PROFILE" > "$ACTIVE_FILE"
  printf '面板 profile 已经是 %spx；仅同步了 GTK 面板覆盖。\n' "$PROFILE"
  exit 0
fi

target="$PROFILE_DIR/$PROFILE.ini"
if [ ! -f "$target" ]; then
  case "$PROFILE" in
    24) cp -f -- "$LAYOUT_DIR/panel-layout-24.ini" "$target" ;;
    32) cp -f -- "$LAYOUT_DIR/panel-layout.ini" "$target" ;;
  esac
fi

stop_mate_panel
with_dconf dconf reset -f /org/mate/panel/
with_dconf dconf load /org/mate/panel/ < "$target"

if [ "$PROFILE" = '32' ]; then
  [ -f "$PANEL_IMAGE" ] || {
    printf '面板背景素材缺失: %s\n' "$PANEL_IMAGE" >&2
    exit 1
  }
  with_dconf gsettings set "$PANEL_BACKGROUND_SCHEMA" image "'$PANEL_IMAGE'"
  with_dconf gsettings set "$PANEL_BACKGROUND_SCHEMA" type "'image'"
  with_dconf gsettings set "$PANEL_BACKGROUND_SCHEMA" fit false
  with_dconf gsettings set "$PANEL_BACKGROUND_SCHEMA" stretch false
  with_dconf gsettings set "$PANEL_BACKGROUND_SCHEMA" rotate false
  with_dconf gsettings set "$PANEL_BACKGROUND_SCHEMA" opacity 6000
fi

set_gtk_profile "$PROFILE"
printf '%s\n' "$PROFILE" > "$ACTIVE_FILE"
restart_mate_panel

printf '已切换到 %spx 面板 profile。\n' "$PROFILE"
printf '当前配置已独立保存: %s\n' "$target"
