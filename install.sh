#!/usr/bin/env bash
# RedStar-MATE user-local installer.
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
VERSION="$(tr -d '[:space:]' < "$SCRIPT_DIR/VERSION" 2>/dev/null || printf '0.3.23')"
DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
BIN_HOME="${XDG_BIN_HOME:-$HOME/.local/bin}"
INSTALL_ROOT="$DATA_HOME/redstar-mate"
THEME_DIR="$DATA_HOME/themes/RedStar-MATE"
LEGACY_THEME_DIR="$HOME/.themes/RedStar-MATE"
ICON_DIR="$DATA_HOME/icons/rss3-oxygen"
CURSOR_DIR="$DATA_HOME/icons/rss3-cursor"
BG_DIR="$DATA_HOME/backgrounds/redstar"
PIXMAP_DIR="$INSTALL_ROOT/share/pixmaps"
GTK_CONFIG_DIR="$CONFIG_HOME/gtk-3.0"
GTK_USER_CSS="$GTK_CONFIG_DIR/redstar-mate-user.css"
GTK_USER_CSS_24="$GTK_CONFIG_DIR/redstar-mate-user-24.css"
GTK_CSS="$GTK_CONFIG_DIR/gtk.css"
APPLY_NOW=0
APPLY_PANEL=0

usage() {
  cat <<EOF
RedStar-MATE $VERSION

用法:
  bash install.sh [选项]

选项:
  --apply       安装后立即应用主题、图标、光标和默认壁纸
  --panel       同时应用底部 32px MATE 面板布局（会先备份当前布局）
  --help        显示帮助

说明:
  安装完全位于当前用户目录，不需要 root。
  主题安装到: $THEME_DIR
  MATE 外观面板兼容目录: $LEGACY_THEME_DIR

如果不在图形会话中，可稍后运行:
  bash apply.sh
  bash panel-layout.sh
  bash panel-profile.sh 24
  bash panel-profile.sh 32
EOF
}

for arg in "$@"; do
  case "$arg" in
    --apply) APPLY_NOW=1 ;;
    --panel) APPLY_PANEL=1; APPLY_NOW=1 ;;
    --help|-h) usage; exit 0 ;;
    *) printf '未知选项: %s\n' "$arg" >&2; usage >&2; exit 2 ;;
  esac
done

if [ "$(id -u)" -eq 0 ]; then
  printf '警告: 建议以普通桌面用户身份运行，不要使用 sudo。\n' >&2
fi

printf '正在安装 RedStar-MATE %s ...\n' "$VERSION"
mkdir -p "$DATA_HOME/themes" "$DATA_HOME/icons" "$DATA_HOME/backgrounds" \
         "$INSTALL_ROOT" "$PIXMAP_DIR" "$BIN_HOME" \
         "$CONFIG_HOME/mate-background-properties" "$GTK_CONFIG_DIR" \
         "$HOME/.themes"

copy_tree() {
  local src="$1" dst="$2"
  if [ ! -d "$src" ]; then
    printf '安装源缺失: %s\n' "$src" >&2
    exit 1
  fi
  rm -rf -- "$dst"
  mkdir -p -- "$dst"
  cp -a -- "$src/." "$dst/"
}

copy_tree "$SCRIPT_DIR/share/themes/RedStar-MATE" "$THEME_DIR"
copy_tree "$SCRIPT_DIR/share/themes/RedStar-MATE" "$LEGACY_THEME_DIR"
copy_tree "$SCRIPT_DIR/share/icons/rss3-oxygen" "$ICON_DIR"
copy_tree "$SCRIPT_DIR/share/icons/rss3-cursor" "$CURSOR_DIR"
copy_tree "$SCRIPT_DIR/share/backgrounds/redstar" "$BG_DIR"

mkdir -p "$INSTALL_ROOT/share"
copy_tree "$SCRIPT_DIR/share/config" "$INSTALL_ROOT/share/config"
copy_tree "$SCRIPT_DIR/share/gtk-3.0" "$INSTALL_ROOT/share/gtk-3.0"
rm -rf -- "$INSTALL_ROOT/share/pixmaps"
cp -a -- "$SCRIPT_DIR/share/pixmaps" "$INSTALL_ROOT/share/pixmaps"
cp -a -- "$SCRIPT_DIR/apply.sh" "$SCRIPT_DIR/panel-layout.sh" \
       "$SCRIPT_DIR/restore-panel.sh" "$SCRIPT_DIR/panel-profile.sh" "$INSTALL_ROOT/"
cp -a -- "$SCRIPT_DIR/README.md" "$SCRIPT_DIR/README.zh-CN.md" \
       "$SCRIPT_DIR/NOTICE.md" "$SCRIPT_DIR/NOTICE.en.md" "$SCRIPT_DIR/LICENSE" \
       "$SCRIPT_DIR/COPYING.Clearlooks-Phenix" "$SCRIPT_DIR/VERSION" "$INSTALL_ROOT/"

# MATE Panel's wnck applet resets task-button margin/padding at APPLICATION
# priority.  Install a managed USER-priority sheet without replacing an
# existing gtk.css or duplicating our import block on later installs.
install_user_gtk_override() {
  local begin='/* RedStar-MATE user overrides:begin */'
  local end='/* RedStar-MATE user overrides:end */'
  local active_file="$CONFIG_HOME/redstar-mate/active-panel-profile"
  local profile='24' import_file='redstar-mate-user-24.css' import_line
  if [ "$APPLY_PANEL" -eq 1 ]; then
    profile='32'
  elif [ -f "$active_file" ]; then
    case "$(tr -d '[:space:]' < "$active_file" 2>/dev/null || true)" in
      32) profile='32' ;;
      24) profile='24' ;;
    esac
  elif command -v dconf >/dev/null 2>&1; then
    local dump
    dump="$(dconf dump /org/mate/panel/ 2>/dev/null || true)"
    if printf '%s\n' "$dump" | grep -Fq 'size=32' &&
       ! printf '%s\n' "$dump" | grep -Eq "toplevel-id-list=\['(top|bottom)', '(bottom|top)'\]"; then
      profile='32'
    fi
  fi
  [ "$profile" = '32' ] && import_file='redstar-mate-user.css'
  import_line="@import url(\"$import_file\");"

  cp -a -- "$SCRIPT_DIR/share/gtk-3.0/redstar-mate-user.css" "$GTK_USER_CSS"
  cp -a -- "$SCRIPT_DIR/share/gtk-3.0/redstar-mate-user-24.css" "$GTK_USER_CSS_24"
  if [ ! -e "$GTK_CSS" ]; then
    {
      printf '%s\n' "$begin"
      printf '%s\n' "$import_line"
      printf '%s\n' "$end"
    } > "$GTK_CSS"
  elif grep -Fqx "$begin" "$GTK_CSS" && grep -Fqx "$end" "$GTK_CSS"; then
    tmp="$GTK_CSS.redstar-mate.tmp"
    awk -v begin="$begin" -v end="$end" -v import_line="$import_line" '
      $0 == begin { print begin; print import_line; print end; inside = 1; next }
      inside && $0 == end { inside = 0; next }
      !inside { print }
    ' "$GTK_CSS" > "$tmp"
    cat -- "$tmp" > "$GTK_CSS"
    rm -f -- "$tmp"
  elif ! grep -Fqx "$begin" "$GTK_CSS"; then
    tmp="$GTK_CSS.redstar-mate.tmp"
    {
      printf '%s\n' "$begin"
      printf '%s\n' "$import_line"
      printf '%s\n' "$end"
      cat -- "$GTK_CSS"
    } > "$tmp"
    cat -- "$tmp" > "$GTK_CSS"
    rm -f -- "$tmp"
  fi
}
install_user_gtk_override

# A settings-panel entry for all 13 original wallpapers.
BG_XML="$CONFIG_HOME/mate-background-properties/redstar.xml"
{
  printf '%s\n' '<?xml version="1.0" encoding="UTF-8"?>'
  printf '%s\n' '<!DOCTYPE wallpapers SYSTEM "gnome-wp-list.dtd">'
  printf '%s\n' '<wallpapers>'
  n=0
  for image in "$BG_DIR"/Background*.jpg; do
    [ -e "$image" ] || continue
    n=$((n + 1))
    xml_image=${image//&/&amp;}
    xml_image=${xml_image//</&lt;}
    xml_image=${xml_image//>/&gt;}
    printf '  <wallpaper deleted="false">\n'
    printf '    <name>红星壁纸 %02d</name>\n' "$n"
    printf '    <filename>%s</filename>\n' "$xml_image"
    printf '%s\n' '    <options>zoom</options>' \
                  '    <pcolor>#000000</pcolor>' \
                  '    <scolor>#000000</scolor>' \
                  '    <shade_type>solid</shade_type>'
    printf '  </wallpaper>\n'
  done
  printf '%s\n' '</wallpapers>'
} > "$BG_XML"

make_wrapper() {
  local name="$1" target="$2"
  cat > "$BIN_HOME/$name" <<EOF
#!/usr/bin/env bash
exec bash "$INSTALL_ROOT/$target" "\$@"
EOF
  chmod 755 "$BIN_HOME/$name"
}

make_wrapper redstar-mate-apply apply.sh
make_wrapper redstar-mate-panel panel-layout.sh
make_wrapper redstar-mate-restore-panel restore-panel.sh
make_wrapper redstar-mate-panel-profile panel-profile.sh
chmod 755 "$INSTALL_ROOT/apply.sh" "$INSTALL_ROOT/panel-layout.sh" \
          "$INSTALL_ROOT/restore-panel.sh" "$INSTALL_ROOT/panel-profile.sh"

if command -v gtk-update-icon-cache >/dev/null 2>&1; then
  gtk-update-icon-cache -f -t "$ICON_DIR" >/dev/null 2>&1 || true
fi

printf '安装完成。\n'
printf '  主题: %s\n' "$THEME_DIR"
printf '  外观面板兼容主题: %s\n' "$LEGACY_THEME_DIR"
printf '  图标: %s\n' "$ICON_DIR"
printf '  光标: %s\n' "$CURSOR_DIR"
printf '  壁纸: %s\n' "$BG_DIR"
printf '  面板覆盖: %s\n' "$GTK_USER_CSS"
printf '  命令: %s/redstar-mate-apply\n' "$BIN_HOME"
printf '  面板 profile 命令: %s/redstar-mate-panel-profile\n' "$BIN_HOME"

if [ "$APPLY_NOW" -eq 1 ]; then
  bash "$INSTALL_ROOT/apply.sh" --wallpaper 13
  if [ "$APPLY_PANEL" -eq 1 ]; then
    bash "$INSTALL_ROOT/panel-layout.sh" --yes
  fi
else
  printf '\n下一步:\n  bash "%s/apply.sh"\n' "$INSTALL_ROOT"
  printf '  bash "%s/panel-layout.sh"   # 可选，应用底部面板并备份原布局\n' "$INSTALL_ROOT"
  printf '  bash "%s/panel-profile.sh" 24|32  # 切换独立面板 profile\n' "$INSTALL_ROOT"
fi
