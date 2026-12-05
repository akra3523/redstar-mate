#!/usr/bin/env python3
"""Generate reproducible Clearlooks Glossy assets for RedStar-MATE.

GTK 2 Clearlooks painted a widget in ordered passes: a frame, an inset
highlight/shadow, a four-stop Glossy fill, and optional pressed overlays.
GTK 3 no longer loads GTK 2 engines.  The replacement therefore keeps the
frame as a tiny transparent SVG and lets GTK 3 CSS paint all fills and inner
shadows natively.

The source engine is clearlooks_draw_glossy.c from gtk-engines.  Palette
values come from RSS3 Glossy/gtk-2.0/gtkrc.
"""
from __future__ import annotations

import colorsys
import shutil
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "share" / "themes" / "RedStar-MATE" / "gtk-3.0" / "img" / "redstar"
OUT.mkdir(parents=True, exist_ok=True)

FRAME_NAMES: set[str] = set()


def rgb(value: str):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def hex_color(r, g, b):
    return "#%02x%02x%02x" % tuple(round(max(0, min(1, v)) * 255) for v in (r, g, b))


def shade(value: str, ratio: float):
    """Port of ge_shade_color(): scale HSB brightness and saturation."""
    h, s, v = colorsys.rgb_to_hsv(*rgb(value))
    s = min(max(s * ratio, 0.0), 1.0)
    v = min(max(v * ratio, 0.0), 1.0)
    return hex_color(*colorsys.hsv_to_rgb(h, s, v))


def mix(a: str, b: str, factor: float):
    """Port of ge_mix_color(); factor is the weight of b."""
    aa, bb = rgb(a), rgb(b)
    return hex_color(*(aa[i] * (1.0 - factor) + bb[i] * factor for i in range(3)))


BG = "#ede9e3"
TEXT = "#000000"
BASE = "#ffffff"
SELECTION = "#5598d7"
BUTTON = shade(BG, 1.05)
BUTTON_HOVER = mix(BUTTON, SELECTION, 0.60)
BUTTON_ACTIVE = shade(BG, 0.90)
# clearlooks_style_realize(): border_normal starts at shade[6] and the
# Glossy button final pass mixes that with the current fill by 0.20.  Hover
# replaces shade[6] with spot[2] (selection * 0.65) on the same render path.
BORDER_NORMAL = mix(shade(BG, 0.475), BUTTON, 0.20)
BORDER_HOVER = mix(shade(SELECTION, 0.65), BUTTON_HOVER, 0.20)
BORDER_ACTIVE = mix(shade(BG, 0.475), BUTTON_ACTIVE, 0.20)
BORDER_DISABLED = shade(BG, 0.70)
MENU_FILL = shade(BG, 1.08)
MENU_HOVER = shade(SELECTION, 1.05)
MENU_BORDER = shade(SELECTION, 0.65)
INSET_SHADOW = shade(BG, 0.93)
INSET_HIGHLIGHT = shade(BG, 1.07)
BUTTON_SHADOW_OUTER = shade(BG, 0.96)
ACTIVE_SHADOW_OUTER = shade(BUTTON_ACTIVE, 0.96)
ENTRY_BORDER = shade(BG, 0.475)
ENTRY_SHADOW = shade(BG, 0.93)
ENTRY_HIGHLIGHT = shade(BG, 1.07)
ENTRY_INNER_SHADOW = mix(BASE, shade(ENTRY_BORDER, 0.925), 0.10)


def write_svg(name: str, body: str):
    (OUT / f"{name}.svg").write_text(body, encoding="utf-8")


def frame(name: str, border: str, radius: float = 3.0):
    """Write a 16x16 transparent-centre 1px frame for border-image."""
    FRAME_NAMES.add(name)
    body = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" '
        'viewBox="0 0 16 16">'
        f'<rect x="0.5" y="0.5" width="15" height="15" rx="{radius:g}" '
        f'fill="none" stroke="{border}" stroke-width="1"/>'
        '</svg>'
    )
    write_svg(name, body)


def wide_frame(name: str, outer: str, border: str, radius: float = 3.0):
    """Rebuild the two visible button passes left by the Glossy engine.

    clearlooks_glossy_draw_button first strokes parentbg*0.96 at 0.5px and
    parentbg*0.92 at 1.5px.  The four-stop fill then starts at 2px, and the
    final mixed border is stroked again at 1.5px, overwriting the second
    shadow.  Drawing all three as independent rings adds a phantom inner
    circle that the GTK 2 engine never exposes.
    """
    FRAME_NAMES.add(name)
    body = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" '
        'viewBox="0 0 16 16">'
        f'<rect x="0.5" y="0.5" width="15" height="15" rx="{radius + 1:g}" '
        f'fill="none" stroke="{outer}" stroke-width="1"/>'
        f'<rect x="1.5" y="1.5" width="13" height="13" rx="{radius:g}" '
        f'fill="none" stroke="{border}" stroke-width="1"/>'
        '</svg>'
    )
    write_svg(name, body)


def entry_frame(name: str, border: str, focus: bool = False, radius: float = 2.0):
    """Rebuild clearlooks_draw_entry() in three 1px passes.

    Pass 1 is Glossy's directional inset, pass 2 is the final border gradient,
    and pass 3 is the faint inner shadow.  The white entry fill and text are
    painted by GTK 3; the SVG centre stays transparent.
    """
    FRAME_NAMES.add(name)
    gradient_bottom = shade(border, 1.32)
    focus_shadow = mix(BASE, shade(border, 1.61), 0.5)
    shadow = focus_shadow if focus else shade(border, 0.925)
    shadow_opacity = '1' if focus else '0.10'
    body = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" '
        'viewBox="0 0 16 16"><defs>'
        '<linearGradient id="inset" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{ENTRY_SHADOW}"/>'
        f'<stop offset="0.48" stop-color="{mix(ENTRY_SHADOW, ENTRY_HIGHLIGHT, 0.45)}"/>'
        f'<stop offset="1" stop-color="{ENTRY_HIGHLIGHT}"/>'
        '</linearGradient>'
        '<linearGradient id="edge" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{border}"/>'
        f'<stop offset="1" stop-color="{gradient_bottom}"/>'
        '</linearGradient></defs>'
        f'<rect x="0.5" y="0.5" width="15" height="15" rx="{radius + 1:g}" '
        'fill="none" stroke="url(#inset)" stroke-width="1"/>'
        f'<rect x="1.5" y="1.5" width="13" height="13" rx="{radius + 1:g}" '
        'fill="none" stroke="url(#edge)" stroke-width="1"/>'
        f'<rect x="2.5" y="2.5" width="11" height="11" rx="{radius:g}" '
        f'fill="none" stroke="{shadow}" stroke-opacity="{shadow_opacity}" '
        'stroke-width="1"/>'
        '</svg>'
    )
    write_svg(name, body)


def toolbar():
    """Four-stop Glossy toolbar fill and its single bottom shade line."""
    body = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="8" height="32" '
        'viewBox="0 0 8 32"><defs>'
        '<linearGradient id="toolbar" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{shade(BG, 1.08)}"/>'
        f'<stop offset="0.5" stop-color="{shade(BG, 1.04)}"/>'
        f'<stop offset="0.5" stop-color="{BG}"/>'
        f'<stop offset="1" stop-color="{shade(BG, 1.04)}"/>'
        '</linearGradient></defs>'
        '<rect width="8" height="32" fill="url(#toolbar)"/>'
        f'<path d="M 0 31.5 H 8" stroke="{shade(BG, 0.82)}" stroke-width="1"/>'
        '</svg>'
    )
    write_svg("toolbar", body)


def scrollbar_slider(name: str, horizontal: bool, hover: bool = False):
    """Port clearlooks_glossy_draw_scrollbar_slider() exactly.

    RSS3 enables colorize_scrollbar, so the fill is colors->spot[1]
    (selection * 1.05).  The Glossy override uses 1.25 / 1.16 / 1.08
    highlights, a half-and-half split between shade2 and the base fill, and a
    border mixed 40 percent with the fill.  Keeping this separate from the
    Classic renderer is important: their gradients are visibly different.
    """
    fill = shade(SELECTION, 1.05)
    if hover:
        fill = shade(fill, 1.1)
    highlight = shade(fill, 1.25)
    shade1 = shade(fill, 1.16)
    shade2 = shade(fill, 1.08)
    shade3 = shade(fill, 1.08)
    border = mix(shade(BG, 0.45), fill, 0.4)
    if horizontal:
        width, height = 32, 15
        grad_attr = 'x1="1" y1="1" x2="1" y2="13"'
        body = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}"><defs>'
            f'<linearGradient id="slider" {grad_attr} gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{shade1}"/>'
            f'<stop offset="0.5" stop-color="{shade2}"/>'
            f'<stop offset="0.5" stop-color="{fill}"/>'
            f'<stop offset="1" stop-color="{shade3}"/>'
            '</linearGradient></defs>'
            '<rect x="1" y="1" width="30" height="13" fill="url(#slider)"/>'
            f'<rect x="1.5" y="1.5" width="29" height="12" fill="none" '
            f'stroke="{highlight}" stroke-opacity="0.5"/>'
            f'<rect x="0.5" y="0.5" width="31" height="14" fill="none" '
            f'stroke="{border}"/></svg>\n'
        )
    else:
        width, height = 15, 32
        grad_attr = 'x1="1" y1="1" x2="13" y2="1"'
        body = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}"><defs>'
            f'<linearGradient id="slider" {grad_attr} gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{shade1}"/>'
            f'<stop offset="0.5" stop-color="{shade2}"/>'
            f'<stop offset="0.5" stop-color="{fill}"/>'
            f'<stop offset="1" stop-color="{shade3}"/>'
            '</linearGradient></defs>'
            '<rect x="1" y="1" width="13" height="30" fill="url(#slider)"/>'
            f'<rect x="1.5" y="1.5" width="12" height="29" fill="none" '
            f'stroke="{highlight}" stroke-opacity="0.5"/>'
            f'<rect x="0.5" y="0.5" width="14" height="31" fill="none" '
            f'stroke="{border}"/></svg>\n'
        )
    write_svg(name, body)

def checkout(name: str, kind: str, state: str):
    checked = state in (
        "checked", "mixed", "checked-hover", "mixed-hover",
        "checked-disabled", "mixed-disabled",
    )
    hover = state in ("hover", "checked-hover", "mixed-hover")
    disabled = state in ("disabled", "checked-disabled", "mixed-disabled")
    mixed = state in ("mixed", "mixed-hover", "mixed-disabled")
    if kind == "radio":
        return radio_asset(name, checked, mixed, hover, disabled)
    fill = "#d8e7f3" if hover else BASE
    if disabled:
        fill = shade(BG, 0.98)
    border = shade(BG, 0.665) if disabled else (BORDER_HOVER if hover else "#71706e")
    dot = "#9e9c99" if disabled else TEXT
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 14 14">',
        f'<rect x="0.5" y="0.5" width="13" height="13" rx="1.5" fill="{fill}" stroke="{border}"/>',
    ]
    if hover and not disabled:
        svg.append(
            f'<path d="M 1.5 12 V 2 Q 1.5 1.5 2 1.5 H 12" fill="none" '
            f'stroke="{shade(BG, 1.15)}" stroke-width="1"/>'
        )
    if mixed:
        svg.append(f'<path d="M 3.2 7 H 10.8" stroke="{dot}" stroke-width="2" stroke-linecap="round"/>')
    elif checked:
        svg.append(
            f'<path d="M 3 7.1 L 5.5 9.6 L 10.6 4.1" fill="none" stroke="{dot}" '
            'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    svg.append("</svg>\n")
    write_svg(name, "".join(svg))


def radio_asset(name: str, checked: bool, mixed: bool, hover: bool, disabled: bool):
    fill = "#d8e7f3" if hover else BASE
    if disabled:
        fill = shade(BG, 0.98)
    border = shade(BG, 0.665) if disabled else (BORDER_HOVER if hover else "#71706e")
    dot = "#9e9c99" if disabled else TEXT
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 14 14">',
        f'<circle cx="7" cy="7" r="6.5" fill="{fill}" stroke="{border}"/>',
    ]
    if hover and not disabled:
        svg.append(
            f'<path d="M 2.1 10.7 A 6 6 0 0 1 3.3 2.1" fill="none" '
            f'stroke="{shade(BG, 1.15)}" stroke-width="1"/>'
        )
    if mixed:
        # clearlooks_glossy_draw_radio() paints an indeterminate radio as
        # a short round-capped horizontal bar, not as a normal bullet.
        svg.append(
            f'<path d="M 4.5 7 H 9.5" fill="none" stroke="{dot}" '
            'stroke-width="4" stroke-linecap="round"/>'
        )
    elif checked:
        svg.append(f'<circle cx="7" cy="7" r="3" fill="{dot}"/>')
        if not disabled:
            svg.append('<circle cx="6.2" cy="6.2" r="0.75" fill="#ffffff" fill-opacity="0.5"/>')
    svg.append("</svg>\n")
    write_svg(name, "".join(svg))


def panel_background():
    """Keep the panel backdrop exactly as shipped by gnome-panel-rss3.

    panel-rs-back.png is the original 6x32 RGBA strip extracted from the RSS3
    RPM.  Repeating it horizontally preserves its hard top/bottom edges better
    than a re-drawn 48px SVG.
    """
    source = OUT / "panel-rs-back.png"
    if not source.is_file():
        raise RuntimeError(f"missing original RSS3 panel strip: {source}")
    for stale in ("panel-bottom.svg", "panel-top.svg"):
        path = OUT / stale
        if path.exists():
            path.unlink()


def panel_separator():
    rects = []
    for y in (2, 6, 10, 14, 18, 22):
        rects.append(f'<rect x="0" y="{y}" width="2" height="2" fill="#4f5855" fill-opacity="0.78"/>')
        rects.append(f'<rect x="1" y="{y}" width="1" height="1" fill="#f4f7f5" fill-opacity="0.28"/>')
    write_svg(
        "panel-separator",
        '<svg xmlns="http://www.w3.org/2000/svg" width="2" height="24" viewBox="0 0 2 24">'
        + "".join(rects) + '</svg>\n',
    )


def scrollbar_arrows():
    """Emit the enabled and insensitive Cairo arrow variants.

    clearlooks_draw_arrow() first paints shade[0] at a half-pixel offset when
    the widget is insensitive, then paints the arrow with
    fg[INSENSITIVE].  Keeping separate assets lets native GTK 3 steppers retain
    their automatic top/bottom sensitivity while reproducing the RSS3 colours.
    """
    paths = {
        "down": (
            "M 0 3.25 L 1 2.25 L 4.085938 5.335938 "
            "C 4.867188 6.117188 6.132812 6.117188 6.914062 5.335938 "
            "L 10 2.25 L 11 3.25 L 5.5 8.75 Z"
        ),
        "left": (
            "M 7.75 0 L 8.75 1 L 5.664062 4.085938 "
            "C 4.882812 4.867188 4.882812 6.132812 5.664062 6.914062 "
            "L 8.75 10 L 7.75 11 L 2.25 5.5 Z"
        ),
        "right": (
            "M 3.25 11 L 2.25 10 L 5.335938 6.914062 "
            "C 6.117188 6.132812 6.117188 4.867188 5.335938 4.085938 "
            "L 2.25 1 L 3.25 0 L 8.75 5.5 Z"
        ),
        "up": (
            "M 11 7.75 L 10 8.75 L 6.914062 5.664062 "
            "C 6.132812 4.882812 4.867188 4.882812 4.085938 5.664062 "
            "L 1 8.75 L 0 7.75 L 5.5 2.25 Z"
        ),
    }
    insensitive = "#a6a39f"
    shadow = shade(BG, 1.15)
    for name, path in paths.items():
        write_svg(
            f"scrollbar-arrow-{name}",
            '<svg xmlns="http://www.w3.org/2000/svg" width="11" height="11" viewBox="0 0 11 11">'
            f'<path fill-rule="nonzero" fill="#000000" d="{path}"/></svg>\n',
        )
        write_svg(
            f"scrollbar-arrow-{name}-disabled",
            '<svg xmlns="http://www.w3.org/2000/svg" width="11" height="11" viewBox="0 0 11 11">'
            f'<path transform="translate(0.5 0.5)" fill-rule="nonzero" fill="{shadow}" d="{path}"/>'
            f'<path fill-rule="nonzero" fill="{insensitive}" d="{path}"/></svg>\n',
        )

def scrollbar_step_assets():
    """Render the 19x19 stepper surfaces from the Glossy engine.

    clearlooks_glossy_draw_scrollbar_stepper() paints the fill with
    bg[state] shaded by 1.16 / 1.08 / fill / 1.08.  Its border is
    shade[7] mixed 20 percent with the fill, except in the prelight state
    where the engine replaces that border with spot[2].

    These assets intentionally do not contain the arrow.  GTK 3 still owns
    stepper sensitivity, so the arrow is supplied separately as a CSS icon;
    this keeps the disabled arrow grey while the surface stays pixel-stable.
    """
    arrows = {
        "up": "M 11 7.75 L 10 8.75 L 6.914062 5.664062 C 6.132812 4.882812 4.867188 4.882812 4.085938 5.664062 L 1 8.75 L 0 7.75 L 5.5 2.25 Z",
        "down": "M 0 3.25 L 1 2.25 L 4.085938 5.335938 C 4.867188 6.117188 6.132812 6.117188 6.914062 5.335938 L 10 2.25 L 11 3.25 L 5.5 8.75 Z",
        "left": "M 7.75 0 L 8.75 1 L 5.664062 4.085938 C 4.882812 4.867188 4.882812 6.132812 5.664062 6.914062 L 8.75 10 L 7.75 11 L 2.25 5.5 Z",
        "right": "M 3.25 11 L 2.25 10 L 5.335938 6.914062 C 6.117188 6.132812 6.117188 4.867188 5.335938 4.085938 L 2.25 1 L 3.25 0 L 8.75 5.5 Z",
    }
    fill_paths = {
        "up": "M 4 1 H 15 A 3 3 0 0 1 18 4 V 18 H 1 V 4 A 3 3 0 0 1 4 1 Z",
        "down": "M 1 1 H 18 V 15 A 3 3 0 0 1 15 18 H 4 A 3 3 0 0 1 1 15 Z",
        "left": "M 4 1 H 18 V 18 H 4 A 3 3 0 0 1 1 15 V 4 A 3 3 0 0 1 4 1 Z",
        "right": "M 1 1 H 15 A 3 3 0 0 1 18 4 V 15 A 3 3 0 0 1 15 18 H 1 Z",
    }
    border_paths = {
        "up": "M 3.5 0.5 H 15.5 A 3 3 0 0 1 18.5 3.5 V 18.5 H 0.5 V 3.5 A 3 3 0 0 1 3.5 0.5 Z",
        "down": "M 0.5 0.5 H 18.5 V 15.5 A 3 3 0 0 1 15.5 18.5 H 3.5 A 3 3 0 0 1 0.5 15.5 Z",
        "left": "M 3.5 0.5 H 18.5 V 18.5 H 3.5 A 3 3 0 0 1 0.5 15.5 V 3.5 A 3 3 0 0 1 3.5 0.5 Z",
        "right": "M 0.5 0.5 H 15.5 A 3 3 0 0 1 18.5 3.5 V 15.5 A 3 3 0 0 1 15.5 18.5 H 0.5 Z",
    }
    states = {
        "normal": (BG, mix(shade(BG, 0.45), BG, 0.2)),
        "hover": (shade(BG, 1.02), shade(SELECTION, 0.65)),
        "active": (shade(BG, 0.90), mix(shade(BG, 0.45), shade(BG, 0.90), 0.2)),
        "disabled": (BG, mix(shade(BG, 0.45), BG, 0.2)),
    }
    for direction in ("up", "down", "left", "right"):
        grad = 'x1="0" y1="0" x2="19" y2="0"' if direction in ("up", "down") else 'x1="0" y1="0" x2="0" y2="19"'
        for state, (fill, border) in states.items():
            body = (
                '<svg xmlns="http://www.w3.org/2000/svg" width="19" height="19" viewBox="0 0 19 19">'
                '<defs><linearGradient id="step" ' + grad + ' gradientUnits="userSpaceOnUse">'
                f'<stop offset="0" stop-color="{shade(fill, 1.16)}"/>'
                f'<stop offset="0.5" stop-color="{shade(fill, 1.08)}"/>'
                f'<stop offset="0.5" stop-color="{fill}"/>'
                f'<stop offset="1" stop-color="{shade(fill, 1.08)}"/>'
                '</linearGradient></defs>'
                f'<path d="{fill_paths[direction]}" fill="url(#step)"/>'
                f'<path d="{border_paths[direction]}" fill="none" stroke="{border}" stroke-width="1"/>'
                '</svg>\n'
            )
            write_svg(f"scrollbar-step-bg-{direction}-{state}", body)
        # Compatibility asset used by the 0.3.15 fixed-stepper fallback.
        body = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="19" height="19" viewBox="0 0 19 19">'
            '<defs><linearGradient id="step" ' + grad + ' gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{shade(BG, 1.16)}"/>'
            f'<stop offset="0.5" stop-color="{shade(BG, 1.08)}"/>'
            f'<stop offset="0.5" stop-color="{BG}"/>'
            f'<stop offset="1" stop-color="{shade(BG, 1.08)}"/>'
            '</linearGradient></defs>'
            f'<path d="{fill_paths[direction]}" fill="url(#step)"/>'
            f'<path d="{border_paths[direction]}" fill="none" stroke="{mix(shade(BG, 0.45), BG, 0.2)}" stroke-width="1"/>'
            f'<g transform="translate(4,4)"><path fill-rule="nonzero" fill="#000000" d="{arrows[direction]}"/></g>'
            '</svg>\n'
        )
        write_svg(f"scrollbar-step-{direction}", body)

def verify_frames():
    import xml.etree.ElementTree as ET

    for name in sorted(FRAME_NAMES):
        path = OUT / f"{name}.svg"
        text = path.read_text(encoding="utf-8")
        root = ET.fromstring(text)
        shapes = [node for node in root.iter() if node.tag.rsplit('}', 1)[-1] in ("rect", "path", "circle")]
        if not shapes:
            raise RuntimeError(f"{name}: frame has no edge geometry")
        for shape in shapes:
            if shape.get("fill", "none") != "none":
                raise RuntimeError(f"{name}: frame paints a fill instead of only an edge")
        if 'stroke-width="1"' not in text:
            raise RuntimeError(f"{name}: frame does not contain a 1px edge")
        if '<rect x="0" y="0" width="16" height="16"' in text:
            raise RuntimeError(f"{name}: frame contains a baked centre rectangle")


def main():
    # Transparent frames only.  No frame asset may paint its own centre.
    wide_frame("button-normal-frame", BUTTON_SHADOW_OUTER, BORDER_NORMAL, 3)
    wide_frame("button-hover-frame", BUTTON_SHADOW_OUTER, BORDER_HOVER, 3)
    wide_frame("button-active-frame", ACTIVE_SHADOW_OUTER, BORDER_ACTIVE, 3)
    wide_frame("button-insensitive-frame", BUTTON_SHADOW_OUTER, BORDER_DISABLED, 3)
    entry_frame("entry-normal-frame", ENTRY_BORDER, focus=False, radius=2)
    entry_frame("entry-focus-frame", shade(SELECTION, 0.65), focus=True, radius=2)
    frame("menubar-hover-frame", MENU_BORDER, 2)
    frame("menuitem-hover-frame", MENU_BORDER, 3)
    frame("tree-header-frame", BORDER_NORMAL, 0)
    frame("notebook-tab-frame", shade(BG, 0.70), 3)
    frame("notebook-tab-active-frame", BORDER_HOVER, 3)

    toolbar()
    scrollbar_slider("scrollbar-slider-horizontal", True, False)
    scrollbar_slider("scrollbar-slider-vertical", False, False)
    scrollbar_slider("scrollbar-slider-horizontal-hover", True, True)
    scrollbar_slider("scrollbar-slider-vertical-hover", False, True)
    scrollbar_arrows()
    scrollbar_step_assets()
    checkout("checkbox-unchecked", "checkbox", "normal")
    checkout("checkbox-unchecked-hover", "checkbox", "hover")
    checkout("checkbox-checked", "checkbox", "checked")
    checkout("checkbox-checked-hover", "checkbox", "checked-hover")
    checkout("checkbox-mixed", "checkbox", "mixed")
    checkout("checkbox-insensitive", "checkbox", "disabled")
    checkout("checkbox-checked-insensitive", "checkbox", "checked-disabled")
    checkout("checkbox-mixed-hover", "checkbox", "mixed-hover")
    checkout("checkbox-mixed-insensitive", "checkbox", "mixed-disabled")
    checkout("radio-unchecked", "radio", "normal")
    checkout("radio-unchecked-hover", "radio", "hover")
    checkout("radio-checked", "radio", "checked")
    checkout("radio-checked-hover", "radio", "checked-hover")
    checkout("radio-insensitive", "radio", "disabled")
    checkout("radio-checked-insensitive", "radio", "checked-disabled")
    checkout("radio-mixed", "radio", "mixed")
    checkout("radio-mixed-hover", "radio", "mixed-hover")
    checkout("radio-mixed-insensitive", "radio", "mixed-disabled")
    panel_background()
    panel_separator()

    verify_frames()
    manifest = (
        "Generated from Clearlooks GTK 2 clearlooks_draw_glossy.c.\n"
        "Frame SVGs are transparent-centre strokes; GTK 3 CSS paints fills.\n"
        "panel-rs-back.png is an unmodified 6x32 strip from gnome-panel-rss3.\n"
        "Key source colors:\n"
        f"  background={BG}\n  button={BUTTON}\n  button_hover={BUTTON_HOVER}\n"
        f"  button_active={BUTTON_ACTIVE}\n  selection={SELECTION}\n"
        f"  menu={MENU_FILL}\n  menu_hover={MENU_HOVER}\n"
    )
    (OUT / "SOURCE.txt").write_text(manifest, encoding="utf-8")
    print(f"Wrote {len(list(OUT.glob('*.svg')))} SVG assets to {OUT}")
    print(f"Verified {len(FRAME_NAMES)} transparent-centre frame assets")


if __name__ == "__main__":
    main()
