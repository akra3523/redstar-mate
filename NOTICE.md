# 素材来源与声明

## 源镜像

- 文件名：`rss3_32_key_gui_20131212.iso`
- 来源：互联网流传的镜像文件；本项目仅记录文件名，不主张其再分发授权
- 发行版：鲜红星操作系统 3.0 服务器版，更新版 1
- 架构：i386
- 图形桌面：GNOME 2.28/2.30 深度定制，不是 KDE
- 技术代际：RHEL/CentOS 6 时期

## 提取的 RPM

```text
rss3-themes-0.1-1.RSS3.noarch
rss3-oxygen-icon-0.1.1-1.RSS3.noarch
rss3-cursor-theme-0.1-1.RSS3.noarch
system-gnome-theme-60.0.2-1.RSS3.noarch
redstar-menus-14.0.0-3.RSS3.noarch
redstar-release-server-1.0.0-0.RSS3.noarch
plymouth-theme-redstar-0.8.3-27.RSS3.noarch
gnome-panel-rss3-2.30.2-14.RSS3.i686
launcher-1.0-0.RSS3.i686
```

本包实际归档了以下运行时素材：

- `rss3-themes` 的 `Glossy/gtk-2.0/gtkrc`
- `rss3-themes` 的 `rss3/metacity-1`
- `rss3-themes` 的 `RedStar/Background01.jpg` 至 `Background13.jpg`
- `rss3-oxygen-icon` 的完整 `rss3-oxygen` 图标主题
- `rss3-cursor-theme` 的完整 `rss3-cursor` 光标主题
- `redstar-release-server` 的红星系统标识

## GTK 3 移植代码来源

GTK 3 控件骨架来自 Clearlooks-Phenix：

- 项目：https://github.com/jpfleury/clearlooks-phenix
- 使用提交：`2400d1e94492078d92d7fd11b666fd5f01cd431f`
- 日期：2025-05-25
- 许可证：GNU General Public License v3.0

复制到本包的内容主要是 `gtk-3.0/` 下的 CSS、图片和 `settings.ini`，另附完整
`COPYING.Clearlooks-Phenix`。`redstar-overrides.css` 中针对 RSS3 编写的覆盖规则
与项目新增脚本按 MIT 许可提供，但其运行和分发仍须遵守所依赖骨架的 GPL-3.0 条款。
不要把整个 `gtk-3.0/` 目录单独标成 MIT。

`img/redstar/` 中的 0.3.1 透明中心边框 SVG 和面板资源由本项目脚本
`tools/generate-glossy-assets.py` 生成。0.3.1 不再把填充烘焙进九宫格中心，而是由 GTK 3 CSS 分层绘制。生成依据是 Glossy GTK 2 样式参数以及
Clearlooks 引擎的绘制顺序（Clearlooks 为 LGPL-2.1-or-later）；这些 SVG 是项目
新增的兼容性重绘资源，不包含原引擎二进制代码。

## 原主题归属

- Glossy GTK 2 主题的 `index.theme` 标注作者为
  Daniel Borgmann 与 Andrea Cimitan。
- 原 `rss3` Metacity 主题内部标注为
  “Mac4Lin Metacity ver.0.4a”，作者 ANi，2007 年。
- `rss3-oxygen` 是 Oxygen 图标体系的红星定制版；原 Oxygen 项目版权归 KDE
  contributors。
- 红星壁纸、系统标识及定制图标的权利状态未在 RPM 中明确说明。

## 声明

本项目与朝鲜红星操作系统、GNOME、MATE、KDE 及 Oxygen 项目均无隶属关系。
名称和视觉素材仅用于兼容性标识、桌面研究和复刻展示。

- 项目新增脚本和 RSS3 专用覆盖代码：MIT
- Clearlooks-Phenix CSS/图片：GPL-3.0
- 从 ISO 提取的第三方素材：版权状态未知，不受上述许可证自动覆盖

请仅在合法持有的研究环境中使用；在未确认授权前，不要把本包或其素材用于公开
商业分发。