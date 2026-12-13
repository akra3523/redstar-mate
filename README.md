# RedStar-MATE 0.3.23

[简体中文](README.zh-CN.md) | English

A user-level visual reconstruction of the GNOME 2 desktop found in the
North Korean **Red Star OS 3.0 Server Edition (RSS3, 2013-12-12 update)**,
adapted for modern MATE desktops.

![Actual RedStar-MATE MATE desktop screenshot](preview/redstar-mate-screenshot.png)

> This is a visual and desktop-layout reconstruction, not a port of the original
> GNOME 2/Bonobo/GConf binaries to MATE.
> The package does not contain Red Star server tools and does not give a normal
> MATE system the management features of the original distribution.
> The screenshots below were captured in a real Debian 13 MATE session using this package.

### 24 px Standard MATE Panel Layout

![RedStar-MATE with 24 px top/bottom MATE panels](preview/redstar-mate-panel-24.png)

### GTK 3 Controls (`gtk3-widget-factory`)

![RedStar-MATE in gtk3-widget-factory](preview/redstar-mate-widget-factory.png)

## What Is Reproduced

| Original component | Original content | Treatment in this package |
|---|---|---|
| `rss3-themes` | Glossy GTK 2, Mac4Lin-style Marco/Metacity borders, 13 wallpapers | GTK 2 and the window borders are preserved; Glossy controls are rebuilt with GTK 3 CSS and images |
| `rss3-oxygen-icon` | About 5,500 RSS3 Oxygen icons | Preserved as the `rss3-oxygen` icon theme |
| `rss3-cursor-theme` | RSS3 cursors | Preserved as `rss3-cursor` |
| `gnome-panel-rss3` | Bottom 32 px panel; main menu, window list, notification area, clock | Provides an optional MATE panel layout and RSS3 Glossy panel styling; the current layout is backed up before changes |
| `redstar-release-server` | Red Star system branding | Included as preview/branding material only |
| `redstar-menus` | Custom application menu | Not force-installed over the MATE menu, because it would disrupt modern application categories |

Core visual values are taken from the original `Glossy/gtk-2.0/gtkrc`:

- Background: `#ede9e3`
- Entry/list background: `#ffffff`
- Selection color: `#5598d7`
- Selected text: `#ffffff`
- Tooltip background: `#ffffbf`
- Button/entry borders: about 3 px
- Menu borders: about 2 px
- Scrollbar width: 15 px; minimum thumb length: 30 px
- Corner radii: about 2–4 px, preserving the older Clearlooks feel
- Panel: bottom, 32 px, using the original 6×32 RGBA `panel-rs-back.png` strip as a repeating image
- Window button layout: `close,minimize,maximize:menu`

## How GTK 2 Was Converted to GTK 3

GTK 3.14 and later no longer support the GTK 2 `engine "clearlooks"` API, so
the original `gtkrc` cannot be passed directly to a modern MATE installation.
The GTK 3 [2→3 migration guide](https://docs.gtk.org/gtk3/migrating-2to3.html)
described a theming path based on `GtkStyleContext` + `GtkThemingEngine`, with
GTK 2 `detail` strings replaced by CSS nodes, regions, and style classes.
However, [`GtkThemingEngine`](https://docs.gtk.org/gtk3/class.ThemingEngine.html)
was deprecated, and maintaining a private binary engine for MATE 1.27/GTK 3.24
is not practical. This project therefore uses the
[official CSS provider approach](https://docs.gtk.org/gtk3/css-overview.html)
to rebuild the Clearlooks drawing layers.

| GTK 2 / Clearlooks | GTK 3 implementation |
|---|---|
| `engine "clearlooks" { style = GLOSSY }` | Layered CSS in `redstar-glossy.css` |
| `xthickness` / `ythickness` | `border` / `padding` / `min-width` / `min-height` |
| `bg[NORMAL]`, `bg[PRELIGHT]`, etc. | `background-color` with `:hover` / `:active` / `:disabled` |
| Rounded frames drawn by the engine | Transparent-center SVG plus a `border-image` nine-slice |
| Four-stop Glossy ramp | `background-image: linear-gradient(...)` |
| Inner highlight, inner shadow, pressed directional shadow | `box-shadow` and additional gradient layers |
| `GtkCheckButton::indicator-size = 14` | Indicator `min-width`/`min-height: 14px` plus `-gtk-icon-source` |
| `toolbarstyle` / `menubarstyle` / `detail` strings | Widget CSS nodes, pseudo-classes, and style classes |
| Original 10–11 px GTK 2 menu PNGs | A unified 14 px Glossy SVG path, avoiding legacy selector overrides |

The conversion process is:

1. Extract colors, corner radii, border widths, scrollbar dimensions, and menu/button gradient stops from the original `gtkrc`.
2. Use the Clearlooks-Phenix GTK 3 widget skeleton for geometry, states, and basic layout.
3. Split the effects into layers that GTK 3 can draw independently, following the drawing order in `clearlooks_draw_glossy.c`: transparent-center SVGs provide the outer frames, `background-image` draws the four-stop Glossy ramp, multiple `box-shadow` layers provide inner highlights and shadows, and pressed states add the original 3 px top/left directional shadow.
4. Map those layers through `redstar-glossy.css` for GTK 3.24 normal, hover, active, disabled, and selected states. Menu items, entries, check boxes, radio buttons, scrollbars, notebook tabs, and the panel share the same colors, borders, and gradient parameters.
5. Keep the original Mac4Lin/Metacity PNG assets for window decorations; the GTK 3 theme handles only the window contents.
6. For MATE Panel, use the original `gnome-panel-rss3` 6×32 RGBA strip through MATE's native `background/type=image` compositing path. The original Bonobo applets still cannot be loaded directly into modern MATE.

This is a reconstruction of the Clearlooks Glossy drawing layers within the
limits of GTK 3 CSS. It is not a loadable copy of the old engine, and it is not
a pixel-perfect 100% equivalent. Dynamic GTK 2 shade/mix operations, blurred
shadows, older border conventions, and icon sizes can differ in GTK 3. MATE
Panel in particular can only be approximated.

## Supported Systems

Primary targets:

- Ubuntu MATE 22.04 / 24.04
- Debian 12/13 MATE
- Modern MATE desktops using GTK 3.24, Marco, and MATE Panel

Other modern MATE distributions should work in principle, but panel schemas
may differ between distributions.

Requirements: `bash`, `gsettings` (usually provided with GLib), `dconf`, and
`mate-panel`.

## Installation

Extract the archive and enter the directory:

```bash
tar xzf redstar-mate-0.3.23.tar.gz
cd redstar-mate-0.3.23

# Install resources only
bash install.sh

# Install and apply the theme, icons, cursor, and default wallpaper
bash install.sh --apply

# Install and also apply the Red Star-style 32 px bottom panel
bash install.sh --apply --panel
```

`root`/`sudo` are not required. Resources are written only under the current
user's `~/.local/share`, `~/.local/bin`, and `~/.config`.

If the file manager strips executable permissions during extraction, run the
scripts with `bash`; there is no need to `chmod` them first.

The installer also writes a user-level panel override:

```text
~/.config/gtk-3.0/redstar-mate-user.css
```

For MATE Appearance, a compatibility metatheme copy is installed at:

```text
~/.themes/RedStar-MATE
```

The installer adds a marked `@import` block at the beginning of an existing
`~/.config/gtk-3.0/gtk.css`. Existing `gtk.css` content is preserved. Repeated
installations do not duplicate the import, and the uninstaller removes only
the marked block owned by this project.

## Applying Other Wallpapers

All 13 original wallpapers are registered in the theme. They can also be
selected explicitly:

```bash
redstar-mate-apply --wallpaper 1
redstar-mate-apply --wallpaper 13
```

`01`–`13` correspond to `Background01.jpg`–`Background13.jpg`.

## Panel and Recovery

The original panel is GNOME Panel 2.30, built on GTK 2, GConf, and Bonobo
applets. Those applets cannot be installed directly into modern MATE, so this
package reconstructs only the appearance and layout.

```bash
# Apply the layout; the current ~/.config/mate/panel dconf state is backed up first
redstar-mate-panel

# Restore the most recent layout
redstar-mate-restore-panel
```

Backups are stored in:

```text
~/.config/redstar-mate/panel-backups/
```

The script first stops the running `mate-panel`, then clears and writes
`/org/mate/panel/` so the live panel cannot immediately write the old layout
back. When invoked over SSH without `DISPLAY`, it writes the persistent settings
only and does not try to start a graphical panel; the next MATE session reads
the new layout.

If the current MATE version is incompatible with the layout file, the panel may
not rearrange exactly as expected. Run `redstar-mate-restore-panel` to restore
the previous layout.

## Panel Profiles (24 px / 32 px)

The package includes two independent panel profiles:

```bash
# Original MATE top/bottom 24 px panels with 24 px RedStar panel geometry
redstar-mate-panel-profile 24

# Red Star Server bottom 32 px panel
redstar-mate-panel-profile 32

# Show the active profile
redstar-mate-panel-profile status
```

Before switching, the active profile's panel dconf layout is saved to:

```text
~/.config/redstar-mate/panel-profiles/24.ini
~/.config/redstar-mate/panel-profiles/32.ini
```

Each profile therefore keeps its own panel sizes, applet positions, and
background settings. Switching profiles does not overwrite the other one. The
theme, icons, cursor, and wallpapers remain installed. When invoked over SSH
without `DISPLAY`, the script writes persistent settings only; they take effect
at the next MATE login.

## Uninstall

```bash
cd redstar-mate-0.3.23
bash uninstall.sh
```

Uninstalling files does not automatically restore the current desktop theme.
If needed, select another theme in MATE's Appearance and Window settings. To
also remove panel backups and local configuration:

```bash
bash uninstall.sh --purge
```

## Repository Layout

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

## Known Limitations

- This is a **user-level visual package**, not a distribution ISO or a complete
  desktop-environment port.
- The server-management features of the original panel and menus are not
  reproduced.
- The GTK 3 theme is the Clearlooks-Phenix skeleton plus border assets and CSS
  generated from the GTK 2 engine drawing order. It is not a loadable
  Clearlooks binary engine. Menu highlights and panel task buttons use native
  GTK 3 rounded borders; ordinary buttons still use nine-slice assets. A few
  details for controls with arbitrary sizes may differ from the 2013 original.
- Legacy GTK 2 applications use the original `gtkrc`; GTK 3 applications use
  CSS and image assets.
- The original `rss3` Metacity border comes from Mac4Lin. Its titlebar area is
  narrow, and some modern client-side-decorated windows may still show their
  own header bar.
- Marco schema names and panel applet types can differ between MATE versions.
  The scripts try to detect the available schemas and report problems.

## Source and Licensing

The material is derived from the `rss3_32_key_gui_20131212.iso` image
circulated on the internet. See [NOTICE.en.md](NOTICE.en.md) for details and a
component-level provenance list.

- New project scripts and RSS3-specific override code: MIT
- Clearlooks-Phenix CSS and image skeleton: GPL-3.0
- Themes, icons, cursors, wallpapers, and branding extracted from the ISO:
  copyright status unclear

Do not redistribute the extracted ISO assets unless you have confirmed the
relevant rights. The repository is published for compatibility research and
desktop-preservation work, not as a claim of ownership over those assets.
