#!/usr/bin/env bash
# Apply RedStar-MATE colors, icons, cursor, window frame and wallpaper.
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
THEME_DIR="$DATA_HOME/themes/RedStar-MATE"
ICON_DIR="$DATA_HOME/icons/rss3-oxygen"
CURSOR_DIR="$DATA_HOME/icons/rss3-cursor"
BG_DIR="$DATA_HOME/backgrounds/redstar"
WALLPAPER_NUMBER=13
APPLY_PANEL=0
APPLY_WALLPAPER=1

usage() {
  cat <<EOF
用法: bash apply.sh [选项]

选项:
  --wallpaper N   使用 BackgroundNN.jpg，范围 01-13（默认 13）
  --no-wallpaper  不修改当前壁纸
  --panel         同时应用 RedStar-MATE 底部面板布局
  --help          显示帮助
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --wallpaper)
      [ "$#" -ge 2 ] || { printf '缺少壁纸编号\n' >&2; exit 2; }
      WALLPAPER_NUMBER="$2"; shift 2 ;;
    --no-wallpaper) APPLY_WALLPAPER=0; shift ;;
    --panel) APPLY_PANEL=1; shift ;;
    --help|-h) usage; exit 0 ;;
    *) printf '未知选项: %s\n' "$1" >&2; usage >&2; exit 2 ;;
  esac
done

if [ ! -d "$THEME_DIR" ] || [ ! -d "$ICON_DIR" ]; then
  printf '未找到已安装的 RedStar-MATE。请先运行 bash install.sh\n' >&2
  exit 1
fi

if ! command -v gsettings >/dev/null 2>&1; then
  printf '缺少 gsettings；请在 MATE 桌面会话中运行。\n' >&2
  exit 1
fi

schemas="$(gsettings list-schemas 2>/dev/null || true)"
has_schema() { printf '%s\n' "$schemas" | grep -qx "$1"; }
set_key() {
  local schema="$1" key="$2" value="$3"
  if has_schema "$schema"; then
    gsettings set "$schema" "$key" "$value" 2>/dev/null || \
      printf '警告: 无法设置 %s %s\n' "$schema" "$key" >&2
  else
    printf '警告: 当前 MATE 缺少 schema %s\n' "$schema" >&2
  fi
}

set_key org.mate.interface gtk-theme "'RedStar-MATE'"
set_key org.mate.interface icon-theme "'rss3-oxygen'"
set_key org.mate.interface gtk-decoration-layout "'close,minimize,maximize:menu'"

if has_schema org.mate.Marco.general; then
  set_key org.mate.Marco.general theme "'RedStar-MATE'"
  set_key org.mate.Marco.general button-layout "'close,minimize,maximize:menu'"
elif has_schema org.mate.marco.general; then
  set_key org.mate.marco.general theme "'RedStar-MATE'"
  set_key org.mate.marco.general button-layout "'close,minimize,maximize:menu'"
fi

set_key org.mate.peripherals-mouse cursor-theme "'rss3-cursor'"
set_key org.mate.peripherals-mouse cursor-size 24

if [ "$APPLY_WALLPAPER" -eq 1 ]; then
  WALLPAPER_NUMBER=$(printf '%02d' "$((10#$WALLPAPER_NUMBER))" 2>/dev/null || printf '%s' "$WALLPAPER_NUMBER")
  WALLPAPER="$BG_DIR/Background${WALLPAPER_NUMBER}.jpg"
  if [ -f "$WALLPAPER" ]; then
    set_key org.mate.background picture-filename "'$WALLPAPER'"
    set_key org.mate.background picture-options "'zoom'"
  else
    printf '警告: 找不到壁纸 %s\n' "$WALLPAPER" >&2
  fi
fi

printf '已应用 RedStar-MATE 视觉主题。\n'
printf '当前会话中的部分应用可能需要重新打开才能完全刷新。\n'

if [ "$APPLY_PANEL" -eq 1 ]; then
  bash "$SCRIPT_DIR/panel-layout.sh" --yes
fi
