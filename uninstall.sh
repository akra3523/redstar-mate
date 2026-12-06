#!/usr/bin/env bash
# Remove user-local RedStar-MATE files. Settings and panel backups are preserved by default.
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
BIN_HOME="${XDG_BIN_HOME:-$HOME/.local/bin}"
PURGE=0

for arg in "$@"; do
  case "$arg" in
    --purge) PURGE=1 ;;
    --help|-h)
      printf '用法: bash uninstall.sh [--purge]\n'
      printf '  --purge  同时删除面板备份和本地配置\n'
      exit 0 ;;
    *) printf '未知选项: %s\n' "$arg" >&2; exit 2 ;;
  esac
done

rm -rf -- "$DATA_HOME/themes/RedStar-MATE"
rm -rf -- "$HOME/.themes/RedStar-MATE"
rm -rf -- "$DATA_HOME/icons/rss3-oxygen"
rm -rf -- "$DATA_HOME/icons/rss3-cursor"
rm -rf -- "$DATA_HOME/backgrounds/redstar"
rm -rf -- "$DATA_HOME/redstar-mate"
rm -f -- "$CONFIG_HOME/mate-background-properties/redstar.xml"
rm -f -- "$BIN_HOME/redstar-mate-apply" "$BIN_HOME/redstar-mate-panel" \
        "$BIN_HOME/redstar-mate-restore-panel" "$BIN_HOME/redstar-mate-panel-profile"

GTK_CONFIG_DIR="$CONFIG_HOME/gtk-3.0"
GTK_USER_CSS="$GTK_CONFIG_DIR/redstar-mate-user.css"
GTK_CSS="$GTK_CONFIG_DIR/gtk.css"
begin='/* RedStar-MATE user overrides:begin */'
end='/* RedStar-MATE user overrides:end */'
if [ -f "$GTK_CSS" ]; then
  has_begin=0
  has_end=0
  grep -Fqx "$begin" "$GTK_CSS" && has_begin=1 || true
  grep -Fqx "$end" "$GTK_CSS" && has_end=1 || true
  if [ "$has_begin" -eq 1 ] && [ "$has_end" -eq 1 ]; then
    tmp="$GTK_CSS.redstar-mate.tmp"
    awk -v begin="$begin" -v end="$end" '
      $0 == begin { inside = 1; next }
      inside && $0 == end { inside = 0; next }
      !inside { print }
    ' "$GTK_CSS" > "$tmp"
    mv -- "$tmp" "$GTK_CSS"
  elif [ "$has_begin" -eq 1 ] || [ "$has_end" -eq 1 ]; then
    printf '警告: %s 中的 RedStar-MATE 标记不完整，未改动该文件。\n' "$GTK_CSS" >&2
  fi
fi
rm -f -- "$GTK_USER_CSS"
rm -f -- "$GTK_CONFIG_DIR/redstar-mate-user-24.css"

if [ "$PURGE" -eq 1 ]; then
  rm -rf -- "$CONFIG_HOME/redstar-mate"
fi

printf 'RedStar-MATE 文件已移除。\n'
printf '当前 MATE 主题设置没有自动更改；如有需要，请在“外观”中切回其他主题。\n'
