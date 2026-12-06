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
SOURCE_GTK_DIR="$SCRIPT_DIR/share/gtk-3.0"
LAYOUT_DIR="$SCRIPT_DIR/share/config"
PANEL_IMAGE="$SCRIPT_DIR/share/pixmaps/panel-rs-back.png"
PANEL_IMAGE_24_BOTTOM="$SCRIPT_DIR/share/pixmaps/panel-rs-back-24.png"
PANEL_IMAGE_24_TOP="$SCRIPT_DIR/share/pixmaps/panel-rs-back-24-top.png"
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
  if [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then
    mate-panel --replace >/dev/null 2>&1 &
    sleep 1
  fi
}

detect_profile() {
  local dump="$1"
  if grep -Fq "toplevel-id-list=['top', 'bottom']" "$dump" ||
     grep -Fq "toplevel-id-list=['bottom', 'top']" "$dump"; then
    printf '24\n'
  elif grep -Fq 'size=32' "$dump"; then
    printf '32\n'
  else
    printf 'unknown\n'
  fi
}

sync_user_css() {
  mkdir -p "$GTK_CONFIG_DIR"
  if [ -f "$SOURCE_GTK_DIR/redstar-mate-user.css" ]; then
    cp -f -- "$SOURCE_GTK_DIR/redstar-mate-user.css" "$GTK_COMMON_CSS"
  fi
  if [ -f "$SOURCE_GTK_DIR/redstar-mate-user-24.css" ]; then
    cp -f -- "$SOURCE_GTK_DIR/redstar-mate-user-24.css" "$GTK_24_CSS"
  fi
}

apply_24_panel_backgrounds() {
  local raw ids id top_schema bg_schema orient img
  [ -f "$PANEL_IMAGE_24_BOTTOM" ] || {
    printf '面板背景素材缺失: %s\n' "$PANEL_IMAGE_24_BOTTOM" >&2
    return 1
  }
  [ -f "$PANEL_IMAGE_24_TOP" ] || {
    printf '面板背景素材缺失: %s\n' "$PANEL_IMAGE_24_TOP" >&2
    return 1
  }
  raw="$(with_dconf gsettings get org.mate.panel toplevel-id-list 2>/dev/null || true)"
  raw="${raw#@as }"
  ids="$(printf '%s\n' "$raw" | tr -d "[]',")"
  [ -n "$ids" ] || ids="top bottom"
  for id in $ids; do
    [ -n "$id" ] || continue
    top_schema="org.mate.panel.toplevel:/org/mate/panel/toplevels/$id/"
    bg_schema="org.mate.panel.toplevel.background:/org/mate/panel/toplevels/$id/background/"
    orient="$(with_dconf gsettings get "$top_schema" orientation 2>/dev/null || true)"
    case "$orient" in
      *top*) img="$PANEL_IMAGE_24_TOP" ;;
      *) img="$PANEL_IMAGE_24_BOTTOM" ;;
    esac
    with_dconf gsettings set "$bg_schema" image "'$img'" >/dev/null 2>&1 || true
    with_dconf gsettings set "$bg_schema" type "'image'" >/dev/null 2>&1 || true
    with_dconf gsettings set "$bg_schema" fit false >/dev/null 2>&1 || true
    with_dconf gsettings set "$bg_schema" stretch true >/dev/null 2>&1 || true
    with_dconf gsettings set "$bg_schema" rotate false >/dev/null 2>&1 || true
    with_dconf gsettings set "$bg_schema" opacity 65535 >/dev/null 2>&1 || true
  done
}

set_gtk_profile() {
  local profile="$1"
  local import_file
  case "$profile" in
    24) import_file='redstar-mate-user-24.css' ;;
    32) import_file='redstar-mate-user.css' ;;
    *) printf '未知 GTK profile: %s\n' "$profile" >&2; return 2 ;;
  esac

  sync_user_css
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

target="$PROFILE_DIR/$PROFILE.ini"
if [ "$current_profile" != "$PROFILE" ]; then
  if [ ! -f "$target" ]; then
    case "$PROFILE" in
      24) cp -f -- "$LAYOUT_DIR/panel-layout-24.ini" "$target" ;;
      32) cp -f -- "$LAYOUT_DIR/panel-layout.ini" "$target" ;;
    esac
  fi

  stop_mate_panel
  with_dconf dconf reset -f /org/mate/panel/
  with_dconf dconf load /org/mate/panel/ < "$target"
else
  stop_mate_panel
fi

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
else
  apply_24_panel_backgrounds
fi

with_dconf dconf dump /org/mate/panel/ > "$target"
set_gtk_profile "$PROFILE"
printf '%s\n' "$PROFILE" > "$ACTIVE_FILE"
restart_mate_panel

if [ "$current_profile" = "$PROFILE" ]; then
  printf '已刷新并同步 %spx 面板 profile。\n' "$PROFILE"
else
  printf '已切换到 %spx 面板 profile。\n' "$PROFILE"
fi
printf '当前配置已独立保存: %s\n' "$target"
