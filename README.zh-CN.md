# RedStar-MATE 0.3.23

简体中文 | [English](README.md)

把朝鲜 **红星操作系统 3.0 服务器版（RSS3，2013-12-12 更新版）** 的 GNOME 2
桌面外观，重做成现代 MATE 可用的用户级视觉复刻包。

![RedStar-MATE 实际 MATE 桌面截图](preview/redstar-mate-screenshot.png)

> 这是视觉和桌面布局复刻，不是把原版 GNOME 2/Bonobo/GConf 二进制移植到 MATE。
> 包内不包含红星服务器工具，也不能让普通 MATE 系统获得原发行版的管理功能。
> 以下截图均是在 Debian 13 MATE 会话中使用本包主题的实际运行效果。

### 普通 24px 上下双面板布局

![RedStar-MATE 24px 上下双面板桌面截图](preview/redstar-mate-panel-24.png)

### GTK 3 控件总览（`gtk3-widget-factory`）

![RedStar-MATE gtk3-widget-factory 实机截图](preview/redstar-mate-widget-factory.png)

## 复刻了什么

| 原版组件 | 原版内容 | 本包处理 |
|---|---|---|
| `rss3-themes` | Glossy GTK 2、Mac4Lin 风格 Marco/Metacity 边框、13 张壁纸 | 保留 GTK 2 与窗口边框，并用 GTK 3 CSS/图片重建 Glossy 控件 |
| `rss3-oxygen-icon` | 约 5500 个 RSS3 Oxygen 图标 | 原样保留为 `rss3-oxygen` 图标主题 |
| `rss3-cursor-theme` | RSS3 光标 | 原样保留为 `rss3-cursor` |
| `gnome-panel-rss3` | 底部 32px 面板；主菜单、窗口列表、通知区、时钟 | 提供可选 MATE 面板布局和 RSS3 Glossy 面板样式，并在修改前备份 |
| `redstar-release-server` | 红星系统标识 | 随包提供，仅作预览/素材 |
| `redstar-menus` | 定制应用菜单 | 未强制替换 MATE 菜单，避免破坏现代应用分类 |

核心视觉参数来自原版 `Glossy/gtk-2.0/gtkrc`：

- 背景：`#ede9e3`
- 输入框/列表底色：`#ffffff`
- 选中色：`#5598d7`
- 选中文字：`#ffffff`
- 工具提示：`#ffffbf`
- 按钮/输入框边框：约 3px
- 菜单边框：约 2px
- 滚动条宽：15px，最小滑块长度：30px
- 圆角：约 2–4px，保留老式 Clearlooks 的控制感
- 面板：底部、32px，使用原版 `panel-rs-back.png` 的 6×32 RGBA 像素条横向重复
- 窗口按钮布局：`close,minimize,maximize:menu`

## GTK 2 是怎样转换成 GTK 3 的

GTK 3.14 以后不再使用 GTK 2 的 `engine "clearlooks"`，所以不能把原版
`gtkrc` 直接交给现代 MATE。GTK 3 的[官方 2→3 迁移文档](https://docs.gtk.org/gtk3/migrating-2to3.html)
当时给出的主题路线是 `GtkStyleContext` + `GtkThemingEngine`，并把 GTK 2 的
`detail` 字符串换成 CSS 节点、region 和 style class。但
[`GtkThemingEngine`](https://docs.gtk.org/gtk3/class.ThemingEngine.html) 后来已被
弃用，MATE 1.27/GTK 3.24 上继续维护一个私有二进制引擎并不现实。因此本项目
采用[官方 CSS 文档](https://docs.gtk.org/gtk3/css-overview.html)支持的 provider
方案，按 Clearlooks 的原绘制顺序重建。

| GTK 2 / Clearlooks | GTK 3 对应实现 |
|---|---|
| `engine "clearlooks" { style = GLOSSY }` | `redstar-glossy.css` 中的分层 CSS |
| `xthickness` / `ythickness` | `border` / `padding` / `min-width` / `min-height` |
| `bg[NORMAL]`、`bg[PRELIGHT]` 等 | `background-color` 与 `:hover` / `:active` / `:disabled` |
| 引擎绘制的圆角外框 | 透明中心 SVG + `border-image` 九宫格 |
| Glossy 四段渐变 | `background-image: linear-gradient(...)` |
| 内高光、内阴影、按下方向阴影 | `box-shadow` 与额外渐变层 |
| `GtkCheckButton::indicator-size = 14` | indicator `min-width/min-height: 14px` + `-gtk-icon-source` |
| `toolbarstyle` / `menubarstyle` / `detail` 字符串 | 控件 CSS 节点、伪类与 style class |
| 原版 GTK 2 菜单 10–11px PNG | 改为统一的 14px Glossy SVG，避免旧选择器覆盖 |

这里的移植方法是：

1. 从原版 `gtkrc` 提取颜色、圆角、边框宽度、滚动条宽度、菜单和按钮的渐变节点。
2. 用 Clearlooks-Phenix 的 GTK 3 控件骨架还原控件几何、状态和基本排版。
3. 按 `clearlooks_draw_glossy.c` 的绘制顺序把效果拆成 GTK 3 可独立绘制的层：
   透明中心 SVG 只提供外框，四段 Glossy 渐变由 `background-image` 绘制，
   内高光/暗影由多个 `box-shadow` 层绘制，按下时再叠加顶部和左侧 3px 方向
   阴影。
4. 用 `redstar-glossy.css` 把这些层映射到 GTK 3.24 的普通、悬停、按下、禁用
   和选中状态；菜单项、输入框、复选框、单选钮、滚动条、标签页和面板复用
   同一套颜色、边框与渐变参数。
5. 标题栏继续使用原版 Mac4Lin/Metacity PNG 资源；GTK 3 主题只负责窗口内容。
6. MATE Panel 使用原版 `gnome-panel-rss3` 的 6×32 RGBA 像素条，并走 MATE
   原生的 `background/type=image` 合成路径横向重复；原版 Bonobo applet 仍不能
   直接加载到现代 MATE。

这套方法是在 GTK 3 CSS 能力范围内重建 Clearlooks Glossy 的绘制层次，不是
加载原引擎，也不是逐像素 100% 等价。GTK 2 引擎的动态 shade/mix、模糊阴影、
老式边框和图标尺寸会与现代 GTK 3 有差异；MATE Panel 尤其只能近似还原。
## 支持环境

优先支持：

- Ubuntu MATE 22.04 / 24.04
- Debian 12/13 MATE
- 使用 GTK 3.24、Marco、MATE Panel 的现代 MATE 桌面

理论上也适用于其他现代 MATE 发行版，但不同发行版的面板 schema 可能略有差异。
要求：`bash`、`gsettings`、`dconf`、`mate-panel`。

## 安装

先解压，再在终端中进入目录：

```bash
tar xzf redstar-mate-0.3.23.tar.gz
cd redstar-mate-0.3.23

# 只安装资源
bash install.sh

# 安装并应用主题、图标、光标和默认壁纸
bash install.sh --apply

# 安装并同时套用红星式底部 32px 面板
bash install.sh --apply --panel
```

不需要 `root` 或 `sudo`。资源只写入当前用户的
`~/.local/share`、`~/.local/bin` 和 `~/.config`。

如果文件管理器解压后没有执行权限，直接使用 `bash install.sh` 即可，不需要
先 `chmod`。

安装器还会写入用户级面板覆盖：

```text
~/.config/gtk-3.0/redstar-mate-user.css

MATE 外观面板还会使用兼容元主题路径：`~/.themes/RedStar-MATE`。
```

并在已有的 `~/.config/gtk-3.0/gtk.css` 开头加入一个带标记的 `@import`。原有
`gtk.css` 内容会保留；重复安装不会重复追加，卸载时只移除本项目自己的标记块。

## 应用其他壁纸

13 张原版壁纸都在主题设置中注册。也可以用命令指定：

```bash
redstar-mate-apply --wallpaper 1
redstar-mate-apply --wallpaper 13
```

`01`–`13` 对应 `Background01.jpg`–`Background13.jpg`。

## 面板与恢复

原版面板是 GNOME Panel 2.30，使用 GTK 2、GConf 和 Bonobo applet；这些 applet
不能直接装入现代 MATE。因此本包只重建外观和布局。

```bash
# 应用布局（会先备份当前 ~/.config/mate/panel dconf）
redstar-mate-panel

# 恢复最近一次布局
redstar-mate-restore-panel
```

备份位于：

```text
~/.config/redstar-mate/panel-backups/
```

脚本会先停止当前 `mate-panel`，再清空并写入 `/org/mate/panel/`，避免正在运行的
面板立即把旧布局写回。通过 SSH 且没有 `DISPLAY` 时，只写持久化设置，不尝试启动
图形面板；下次进入 MATE 会话即可读取新布局。

如果当前 MATE 版本不兼容布局文件，面板可能没有完全按预期重排；运行
`redstar-mate-restore-panel` 可立即恢复。

## 面板 profile（24px / 32px）

本包提供两套互不覆盖的面板 profile：

```bash
# 原版 MATE 上下双 24px 面板 + 24px RedStar 面板几何
redstar-mate-panel-profile 24

# 红星服务器版底部 32px 面板
redstar-mate-panel-profile 32

# 查看当前 profile
redstar-mate-panel-profile status
```

切换前，当前 profile 的 dconf 面板布局会保存到：

```text
~/.config/redstar-mate/panel-profiles/24.ini
~/.config/redstar-mate/panel-profiles/32.ini
```

因此两套布局各自保留自己的面板尺寸、applet 位置和背景设置，切换时不会互相
覆盖。主题、图标、光标和壁纸资源保持安装状态；通过 SSH 且没有 `DISPLAY` 时，
脚本只写入持久化配置，下一次进入 MATE 会话时生效。

## 卸载

```bash
cd redstar-mate-0.3.23
bash uninstall.sh
```

卸载文件不会自动改回当前桌面主题。需要时可在 MATE 的“外观”和“窗口”设置中
选择其他主题。若要同时删除面板备份和本地配置：

```bash
bash uninstall.sh --purge
```

## 目录结构

```text
redstar-mate-0.3.23/
├── install.sh
├── apply.sh
├── panel-layout.sh
├── panel-profile.sh
├── restore-panel.sh
├── uninstall.sh
├── README.md
├── README.zh-CN.md
├── NOTICE.md
├── NOTICE.en.md
├── LICENSE
├── COPYING.Clearlooks-Phenix
├── CHANGELOG.md
├── VERSION
├── preview/
│   ├── redstar-mate-screenshot.png
│   ├── redstar-mate-panel-24.png
│   └── redstar-mate-widget-factory.png
├── tools/
│   ├── generate-glossy-assets.py
│   ├── generate-preview.py
│   └── gtk-widget-check.py
└── share/
    ├── gtk-3.0/
    │   ├── redstar-mate-user.css
    │   └── redstar-mate-user-24.css
    ├── themes/RedStar-MATE/
    │   ├── index.theme
    │   ├── gtk-2.0/gtkrc
    │   ├── gtk-3.0/
    │   │   ├── gtk.css
    │   │   ├── gtk-widgets.css
    │   │   ├── gtk-widgets-img.css
    │   │   ├── applications.css
    │   │   ├── mate-applications.css
    │   │   ├── redstar-overrides.css
    │   │   ├── settings.ini
    │   │   └── img/
    │   └── metacity-1/
    ├── icons/rss3-oxygen/
    ├── icons/rss3-cursor/
    ├── backgrounds/redstar/Background01.jpg ... Background13.jpg
    ├── pixmaps/
    └── config/
        ├── panel-layout.ini
        └── panel-layout-24.ini
```

## 已知限制

- 这是**用户级视觉包**，不是发行版 ISO 或完整桌面移植。
- 原版面板/菜单的服务器功能没有复刻。
- GTK 3 主题是 Clearlooks-Phenix 骨架加按 GTK 2 引擎顺序生成的边框资源，
  不是可加载的 Clearlooks 二进制引擎。菜单高亮和面板任务按钮已改用 GTK 3
  原生圆角边框；普通按钮仍使用九宫格边框。依赖控件任意尺寸的少数细节仍可能
  与 2013 年版不同。
- 老式 GTK 2 应用会直接使用包内原版 `gtkrc`；GTK 3 应用使用 CSS/图片实现。
- 原版 `rss3` Metacity 边框来自 Mac4Lin，标题栏区域很窄，部分现代客户端装饰窗口
  可能仍会显示自己的 header bar。
- 部分 MATE 版本的 Marco schema 名、面板 applet 类型可能不同；脚本会尽量检测并给出提示。

## 来源与授权

素材来自互联网流传的 `rss3_32_key_gui_20131212.iso`。详见 [NOTICE.md](NOTICE.md)。

- 项目新增脚本和 RSS3 专用覆盖代码：MIT
- Clearlooks-Phenix CSS/图片骨架：GPL-3.0
- 从 ISO 提取的主题、图标、光标、壁纸和标识：版权状态未知

请勿在未确认授权的情况下公开再分发从 ISO 提取的素材。
