# Changelog

## 0.3.23 - 2026-12-06

- Added two independent panel profiles: a 24 px profile for the original MATE
  top/bottom panel layout and a 32 px profile for the RedStar Server bottom
  panel.
- Added `redstar-mate-panel-profile` to switch profiles. Before each switch,
  the current `/org/mate/panel/` dconf tree is saved to a profile-specific INI
  file, so customizations in the 24 px and 32 px layouts do not overwrite each
  other.
- Added `redstar-mate-user-24.css`, which imports the common RedStar user sheet
  and adjusts the complete panel applet box model for 24 px: keeping container
  nodes (`#PanelApplet`, `wnck-tasklist`) paddingless/borderless so they do not
  clip task buttons, tightening menubar/clock/show-desktop vertical geometry,
  using the `na-tray-applet` node selector, and overriding `:backdrop` and
  `.flat`/`.toggle` states for the 24 px active/checked task button.
- Rebuilt the 24 px active/checked task-button state with a dark top/left
  inset shadow and a light bottom/right lip instead of inheriting the 32 px
  raised-looking light gradient.
- Added opaque 24 px top and bottom panel strips (`panel-rs-back-24-top.png`,
  `panel-rs-back-24.png`) and updated `panel-profile.sh` to apply them via
  MATE's native `background/type='image'` with `stretch=true`, preventing
  out-of-process `GtkPlug` applets from turning transparent under compositing
  and preventing vertical strip wrapping when fonts expand the panel slightly.
- Synced `share/gtk-3.0` on `install.sh` and `panel-profile.sh`, restarted
  `mate-panel` even when refreshing the active profile, and scoped
  `stop_mate_panel()` to matching `HOME` and `XDG_CONFIG_HOME` sessions.
- Added a bundled 24 px default MATE panel layout and updated the installer,
  uninstaller, and documentation for the new profile command.
- Locked toolbar button padding and border geometry across normal, focus,
  hover, active, checked, and disabled combinations (`.horizontal`,
  `.primary-toolbar`, `.inline-toolbar`, `toolbutton`, Caja, Pluma, Pluma
  print-preview, and `#ToolBar`) so hovering or clicking toolbar icons never
  changes toolbar height.
- Mapped GTK 3 CSD `.titlebutton` controls (`.close`, `.minimize`,
  `.maximize`) to the Mac4Lin tri-color PNG spheres across normal, hover,
  pressed, and `:backdrop` states, and set `org.mate.interface
  gtk-decoration-layout` in `apply.sh` to match `close,minimize,maximize:menu`.
- Preserved white `#ffffff` foreground text on `:backdrop:selected` list rows
  and text selections, styled `popover modelbutton` hover/active states, fixed
  `#clock-applet-button` / `#showdesktop-button` hover borders, added the soft
  blue RSS3 `#caja-extra-view-widget` banner, and updated `GtkSwitch` to the
  Glossy bevel style.
- Updated `install.sh`, `panel-layout.sh`, and `restore-panel.sh` so 24 px vs
  32 px user CSS overrides stay in sync across installs and panel restores
  without restarting `mate-panel` twice.

## 0.3.22 - 2026-12-05

- Corrected the active-window task button against both the RSS3 Clearlooks
  source and the reference screenshot.  0.3.21 replaced the Glossy fill with a
  generic dark-to-light sunken gradient, which was not what the engine draws.
  The button now keeps `bg[ACTIVE] = shade(0.9, bg)` and its normal four-stop
  glossy ramp, then applies only the source's narrow 3 px top/left pressed
  shadow and 1 px bottom/right inset highlight.

## 0.3.21 - 2026-12-05

- Matched Caja's insensitive toolbar icons to the RSS3 reference: the GTK 2
  stock renderer produced a pale, colourless ghost, while GTK 3 only dims the
  original blue artwork.  Disabled Caja toolbar images now use the strongest
  portable GTK 3 dim-plus-opacity treatment.  GTK 3.24 does not implement the
  GTK 4 `-gtk-icon-filter` property.
- Rebuilt the active/checked window-list button as a recessed Clearlooks slot.
  The selected window no longer reuses the light raised four-stop gradient;
  RSS3's `shade(0.9, bg)` fill now has a dark top/left inner shadow and a light
  bottom/right lip from `clearlooks_glossy_draw_inset()`.

## 0.3.20 - 2026-12-05

- Made the scrollbar thumb fill the full 17 px trough content box and
  cleared all four slider margins.  The blue thumb no longer shows the
  beige slit between itself and the trough in either orientation.  The
  19 px outer scrollbar allocation and native disabled steppers are
  unchanged.  The same fill rule is installed at USER priority so Caja's
  sidebar cannot force the thumb back to 13 px.

## 0.3.19 - 2026-12-05

- Removed the 2 px end margins from slider allocations.  GTK now keeps the
  slider flush with the native stepper at the top/bottom or left/right limits,
  while retaining the 2 px perpendicular inset that centres the 15 px slider
  inside the 19 px trough.
- Replaced the stretched 32 px slider bitmap with direct CSS ports of
  `clearlooks_glossy_draw_scrollbar_slider()`.  The previous non-uniform
  scaling widened the 1 px end border into a visible dark cap; the new 1 px
  inset border and 0.5-alpha highlight stay one pixel wide at every thumb
  length.  Normal and prelight use the source's `spot[1]`,
  `shade[7]`/40-percent-mixed border and 1.25 / 1.16 / 1.08 colour ramp.

## 0.3.18 - 2026-12-05

- Restored GTK's native scrollbar steppers so the up/backward stepper becomes
  insensitive at the top and the down/forward stepper at the bottom.  The
  insensitive Cairo arrow uses the RSS3 `darker(@bg_color)` value instead of
  the active black arrow, while the 19 px allocation stays fixed at all three
  positions.
- Removed the extra 19 px trough end margins used by the fixed-artwork
  fallback.  Native steppers, 17 px trough content plus its two 1 px borders,
  and the 15 px thumb now share the same 19 px axis.
- Corrected the trough shadow to the engine's two-pixel shade ramp and kept
  the Glossy 1.16 / 1.08 / fill / 1.08 stepper ramp with the source-derived
  20 percent shade[7] border.  Hover uses the engine's blue `spot[2]` border;
  pressed uses the active fill and border shades.

## 0.3.17 - 2026-12-05

- Fixed scrollbar stepper/trough misalignment.  The imported
  `scrollbar.vertical trough` rule kept `min-width: 14px` and
  `border-width: 0 1px`, producing a 16 px trough inside a 19 px scrollbar,
  while the fixed stepper artwork occupied the full 19 px.  The buttons
  therefore looked 3 px wider and protruded on both sides.
- Raised the final trough content size to 17 px plus its two 1 px borders,
  giving an exact 19 px outer width on vertical scrollbars and 19 px height on
  horizontal scrollbars.  Steppers, trough and thumb now share one axis.

## 0.3.16 - 2026-12-05

- Corrected the scrollbar port to use `clearlooks_glossy_draw_scrollbar_stepper`
  and `clearlooks_glossy_draw_scrollbar_slider`.  0.3.15 had mistakenly used
  the Classic renderer's 1.055 / 1.01 / 0.98 / 0.90 step ramp and its different
  slider highlight stops.
- Regenerated the Glossy steppers with the source's 1.16 / 1.08 / BG / 1.08
  ramp, mixed `shade[7]` border and no Classic-only inner highlight stroke.
- Rebuilt the coloured thumb with the Glossy 1.25 / 1.16 / 1.08 / 1.08
  passes and the 40 percent fill-mixed border.
- Made the trough square to match the source's `radius > 3.0` branch and
  restored the engine's left/top inset shadow and `shade[5]` border.

## 0.3.15 - 2026-12-05

- Replaced GTK's internal scrollbar steppers with fixed 19x19 RSS3 stepper
  images.  GTK 3 allocated an insensitive stepper 23 px wide versus 19 px for
  an active stepper, so CSS min-size could not prevent the top/middle/bottom
  layout shift.
- Kept the engine-derived stepper gradient, 11x11 filled V arrows and
  orientation-specific outer corners in the fixed images.
- Moved the trough inward by 19 px at the scrollbar ends so the static stepper
  artwork occupies the same regions as the GTK 2 widget.
- Preserved the `~/.themes/RedStar-MATE` compatibility copy so MATE Appearance
  can detect and validate the metatheme.

## 0.3.14 - 2026-12-05

- Locked the disabled stepper width and height inside the highest-specificity
  disabled selectors as well.  GTK was allocating the disabled up/down
  steppers one or two pixels narrower than enabled steppers, which changed the
  visible scrollbar box at the top, middle and bottom positions.
- Verified the same fixed 19 px scrollbar width, button surface and 11x11 V
  arrows at all three positions.
- Kept the `~/.themes/RedStar-MATE` metatheme compatibility copy used by MATE
  Appearance, fixing the false "required GTK+ theme is not installed" warning.

## 0.3.13 - 2026-12-05

- Locked scrollbar stepper size in the orientation-specific selectors.  The
  earlier generic `scrollbar button` width was outranked by the imported
  `scrollbar.vertical button` rule, so GTK could allocate disabled and enabled
  steppers with different widths at the top, middle and bottom positions.
- Kept the source-derived 19 px frame, 15 px slider and 11x11 filled V arrows.
- Installed a second copy of the complete metatheme under `~/.themes` because
  MATE Appearance scans system data dirs plus `~/.themes`, but does not scan the
  user XDG data theme directory.
- Updated uninstall handling for the compatibility metatheme path.

## 0.3.12 - 2026-12-05

- Replaced the previous hand-tuned scrollbar approximation with a direct port
  of the RSS3 Clearlooks Glossy scrollbar renderer.
- Matched `GtkRange::slider-width=15`, `stepper-size=15` and the GTK 2
  `xthickness=2` box, producing a 19 px scrollbar frame instead of the prior
  15 px fit.
- Rebuilt steppers from `bg[state]` using the engine's 1.055 / 1.01 / 0.98 /
  0.90 shades at 0 / 30 / 70 / 100 percent.
- Replaced stroked chevrons with the filled 11x11 Cairo path generated by
  `clearlooks_draw_normal_arrow()`.
- Rebuilt the blue thumb from `colorize_scrollbar=TRUE` / `colors->spot[1]`,
  including the square 15 px body, shade[7] border, 0.5-alpha highlight and
  prelight assets.

## 0.3.11 - 2026-12-05

- Replaced GTK 3's fallback Adwaita `pan-*-symbolic` scrollbar arrows with four
  RSS3-drawn chevrons.
- Rebuilt the 15 px scrollbar steppers with the Clearlooks beige four-stop
  gradient, orientation-specific corner radii and the original blue hover
  state.
- Locked both scrollbar stepper presence flags so the arrows remain visible in
  modern GTK 3 applications, and kept the 15 px coloured thumb geometry.
- Re-synchronised the generated panel separator asset with the dotted six-mark
  separator used by the installed theme.

## 0.3.10 - 2026-12-04

- Made ordinary, inactive window-list items frameless and transparent; only
  hover and the active/checked window draw a rounded Clearlooks frame.
- Prevented insensitive menu items and menu-bar items from inheriting the blue
  hover/active background and reset all child label/accelerator rendering.
- Replaced the repeated toolbar hover/active nine-slice frame with a native
  rounded 1 px ring, fixing square corners in the appearance-preview icons.
- Added a real MATE `PanelSeparator` after the main menu and shifted the window
  list right by its 10 px allocation.
- Set `has-arrow=false` on the main-menu object, removing the black arrow drawn
  over the red star.

## 0.3.9 - 2026-12-04

- Corrected disabled menu-item labels and accelerators to the warm mid-grey
  used by the GTK 2 `fg[INSENSITIVE]` / `text[INSENSITIVE]` values.
- Fixed checked and mixed checkbox/radio hover assets so their indicator mark
  remains visible while the pointer is over the control.
- Locked notebook tab padding, margin and border geometry across normal,
  hover, checked, focus and backdrop states, eliminating tab-size jumps.
- Reset the `wnck-tasklist` container and panel outlines so no black strip is
  drawn above the task buttons.
- Set task buttons to the original 24 px content, 1 px border, 3 px corner
  radius and symmetric 3 px panel margins, with only a top inset highlight.

## 0.3.8 - 2026-12-04

- Removed the legacy 1 px `PanelToplevel.horizontal.bottom > grid` border from
  the effective theme cascade.  MATE was allocating a 33 px panel while
  compositing the native 32 px RSS3 strip, which shifted applet backgrounds
  down one row and repeated a black row at the bottom.
- Normalized the first opaque row of both `panel-rs-back.png` copies from pure
  black to the reference edge colour `#323332`.  The remaining 31 rows are
  unchanged, so the panel gradient and task-button artwork keep their shape.
- This is a geometry fix only; titlebar assets and the 0.3.7 menu highlight are
  unchanged.

## 0.3.7 - 2026-12-04

- Rebuilt menubar and menu-item highlights with a native 1 px GTK 3 border,
  3 px corner radius and the Clearlooks four-stop blue gradient.  GTK 3 does
  not clip a repeated `border-image` to `border-radius`, which is why the
  previous menu highlight looked square and heavier than the RSS3 original.
- Removed the nine-slice frame from MATE window-list buttons.  Its repeated
  seams looked like a broken dark border at 32 px panel height.
- Added a managed USER-priority `~/.config/gtk-3.0/redstar-mate-user.css`
  override so wnck task buttons retain 5 px vertical margins, 1 px borders and
  rounded corners despite the applet's application-priority padding reset.
- `install.sh` preserves an existing user `gtk.css`; `uninstall.sh` removes
  only the marked RedStar-MATE import block and its own override file.

## 0.3.6 - 2026-12-04

- Removed the remaining internal `GtkFrame` border from Caja and Pluma
  statusbars, so only the Clearlooks dark rule and its 1.4x highlight remain
  above the beige status surface.
- Kept all toolbar contents, button ordering and panel applet ordering unchanged;
  this release changes visual CSS only.

## 0.3.5 - 2026-12-04

- Repaired MATE 1.27 panel placement using position + relative-to-edge.
- Completed the GTK 3 Clearlooks Glossy content pass: statusbar, frames,
  paned grips, progress/scale, combos/spinbuttons, views, tooltips, Caja
  path/sidebar and Pluma tabs/statusbar.
- Forced regular coloured toolbar icons without changing toolbar order.

## 0.3.4 - 2026-12-04

- Fixed menu checkbox and radio indicators that were still taking the legacy
  Clearlooks-Phenix 10–11 px PNG path. The RSS3 `GtkCheckButton::indicator-size`
  value of 14 px now wins for normal, hover, disabled, checked and mixed states.
- Added Glossy mixed-radio assets. GTK 3 `:indeterminate` now renders the
  engine's rounded horizontal bar instead of reusing a normal checked dot.
- Preserved the original Marco/Metacity titlebar PNGs; GTK 3 CSS only rebuilds
  the window content, which is why the outer frame and inner widgets differ in
  fidelity.
- Documented the GTK 2 engine → GTK 3 `GtkStyleContext`/CSS mapping and the
  remaining MATE Panel applet-structure limitations.

## 0.3.3 - 2026-12-04

- Replaced the menubar's real one-pixel bottom border with an inset box shadow,
  matching `clearlooks_draw_menubar2()` without changing the widget's outer
  height.
- Rebuilt the toolbar fill as a runtime four-stop gradient and moved the
  `shade[3]` rule inside the allocation. This removes the vertical stretching
  caused by the fixed 32 px SVG and matches `clearlooks_glossy_draw_toolbar()`.
- Changed the MATE Panel layout from `background/type=none` to MATE's native
  image compositor and pointed it at the original installed 6x32 RGBA strip.
- Corrected the relocatable background child schema to
  `org.mate.panel.toplevel.background` so the panel image key can be set.
  The CSS image remains only as a fallback when the panel layout is not applied.
- Made the GTK widget probe use `Gtk.IconSize.LARGE_TOOLBAR`, matching GTK 3's
  default toolbar icon size instead of the probe's previous 16 px choice.

## 0.3.2 - 2026-12-04

- Corrected the Glossy button frame to match the engine's paint order. The
  second parent-background shadow is overwritten by the final mixed border;
  it must not survive as a third independent ring.
- Changed widget backgrounds to `border-box`. The four-stop fill now reaches
  the frame's inner edge instead of leaving a one-pixel padding-box gap.
- Kept the original 6x32 `panel-rs-back.png` strip and restored the panel
  height to 32 px. The previous 48 px gradient was an incorrect approximation.
- Removed the duplicate toolbar highlight and bottom border; the toolbar now
  uses only the four-stop fill and one `shade[3]` bottom line from
  `clearlooks_glossy_draw_toolbar()`.

## 0.3.1 - 2026-12-04

- Replaced the 0.3.0 filled nine-slice widget assets with transparent-centre
  frame SVGs. GTK 3 now paints the Glossy four-stop fill and inset bevel in
  separate CSS layers instead of stretching a baked centre image.
- Removed `border-image ... fill` from every widget state. This fixes the white
  cores, doubled inner frames, and blue-outline/white-centre menu hover seen in
  the installed 0.3.0 theme.
- Rebuilt MATE Panel as a 48 px shell from the reference crop: 1 px dark top
  edge, a 43 px silver gradient, a 4 px #0f0f0f bottom band, and a subtle
  screen-width shade toward the right. Child grids and applets stay transparent.
- Documented MATE Panel as an approximation rather than a GTK 2/Bonobo engine
  equivalent, and corrected stale 32 px deployment instructions.


## 0.3.0 - 2026-12-04

- Rebuilt the RSS3 Glossy widget layer as 32 nine-slice SVG assets generated
  from the Clearlooks GTK 2 drawing order: outer bevel, inset fill, glossy
  four-stop gradient, then pressed top/left shading.
- Added `redstar-glossy.css` and imported it after the legacy Clearlooks-Phenix
  overrides so buttons, entries, menus, toolbars, tree headers, scrollbars,
  checks, radios, notebook tabs and MATE Panel use the generated engine layer.
- Fixed MATE Panel painting on the actual `PanelToplevel` root instead of only
  its child grid, and kept panel applets transparent while preserving framed
  window-list buttons.
- Corrected checked and mixed disabled controls by generating their missing
  insensitive and hover assets.
- Re-applied the `[general]` dconf panel layout and documented the stale root
  `[/]` keys that previously left both top and bottom panels active.

## 0.2.0 - 2026-12-04

- Replaced the approximate GTK 3 stylesheet with the complete Clearlooks-Phenix
  GTK 3 widget engine, including its CSS and image assets.
- Added `redstar-overrides.css` with Glossy/RSS3 button, menu, entry, toolbar,
  notebook, treeview, scrollbar, Caja, Pluma, and MATE Panel styling.
- Added full-width RSS3-style MATE Panel gradients and hard bottom edge.
- Fixed the panel layout dconf root from `[/]` to `[general]`.
- Stop the running panel before restoring dconf so it cannot overwrite the
  new layout.
- Added the Clearlooks-Phenix GPL-3.0 notice and source attribution.

## 0.1.0 - 2026-12-04

- Initial MATE visual reconstruction of the RSS3 3.0 server desktop.
- Added a GTK 3 compatibility theme based on the original Glossy palette.
- Preserved the original GTK 2 theme, Mac4Lin/Metacity frame, icon theme,
  cursor theme, and 13 Red Star wallpapers.
- Added an optional, backed-up MATE bottom-panel layout.
- Added user-local install, apply, restore, and uninstall scripts.
- Added wallpaper registration for the MATE appearance chooser.
