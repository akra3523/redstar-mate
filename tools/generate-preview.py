from __future__ import annotations

"""Generate the RedStar-MATE documentation preview from bundled RSS3 assets."""

import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent.parent
W, H = 1600, 900
FOOTER_H = 64
ASSET = ROOT / "share"
FONT_CANDIDATES = {
    "regular": [
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\segoeui.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ],
    "bold": [
        r"C:\Windows\Fonts\msyhbd.ttc",
        r"C:\Windows\Fonts\segoeuib.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ],
}


def font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    for candidate in FONT_CANDIDATES["bold" if bold else "regular"]:
        path = Path(candidate)
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def cover(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    image = image.convert("RGB")
    scale = max(size[0] / image.width, size[1] / image.height)
    resized = image.resize(
        (math.ceil(image.width * scale), math.ceil(image.height * scale)),
        Image.Resampling.LANCZOS,
    )
    left = (resized.width - size[0]) // 2
    top = (resized.height - size[1]) // 2
    return resized.crop((left, top, left + size[0], top + size[1]))


def vertical_gradient(size: tuple[int, int], colors: list[tuple[int, int, int]]) -> Image.Image:
    strip = Image.new("RGB", (1, len(colors)), colors[0])
    px = strip.load()
    for y, color in enumerate(colors):
        px[0, y] = color
    return strip.resize(size, Image.Resampling.BILINEAR)


def icon(rel: str, size: int) -> Image.Image | None:
    path = ROOT / rel
    if not path.exists():
        return None
    image = Image.open(path).convert("RGBA")
    image.thumbnail((size, size), Image.Resampling.LANCZOS)
    return image


def paste_center(base: Image.Image, overlay: Image.Image | None, box: tuple[int, int, int, int]) -> None:
    if overlay is None:
        return
    x = box[0] + (box[2] - box[0] - overlay.width) // 2
    y = box[1] + (box[3] - box[1] - overlay.height) // 2
    base.alpha_composite(overlay, (x, y))


def text_with_shadow(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    value: str,
    fnt: ImageFont.ImageFont,
    fill=(255, 255, 255, 255),
    shadow=(0, 0, 0, 190),
    anchor: str | None = None,
    radius: int = 1,
) -> None:
    x, y = xy
    for dx, dy in ((radius, 0), (-radius, 0), (0, radius), (0, -radius), (radius, radius)):
        draw.text((x + dx, y + dy), value, font=fnt, fill=shadow, anchor=anchor)
    draw.text((x, y), value, font=fnt, fill=fill, anchor=anchor)


def rounded_panel(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    radius: int,
    fill,
    outline=None,
    width: int = 1,
) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def draw_desktop(base: Image.Image) -> None:
    draw = ImageDraw.Draw(base, "RGBA")
    desktop_items = [
        ("share/icons/rss3-oxygen/64x64/places/user-home.png", "主文件夹"),
        ("share/icons/rss3-oxygen/64x64/devices/drive-harddisk.png", "文件系统"),
        ("share/icons/rss3-oxygen/64x64/places/user-trash.png", "回收站"),
    ]
    label_font = font(14, bold=True)
    x0, y0 = 1408, 34
    for i, (asset, label) in enumerate(desktop_items):
        y = y0 + i * 104
        if i == 0:
            rounded_panel(draw, (x0 - 18, y - 7, x0 + 112, y + 83), 4, (255, 255, 255, 34), (255, 255, 255, 58))
        img = icon(asset, 64)
        paste_center(base, img, (x0, y, x0 + 64, y + 64))
        text_with_shadow(draw, (x0 + 32, y + 75), label, label_font, anchor="mm", radius=1)


def draw_window(base: Image.Image) -> None:
    draw = ImageDraw.Draw(base, "RGBA")
    x, y, w, h = 176, 84, 1170, 664

    shadow = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((35, 35, w + 45, h + 45), radius=10, fill=(0, 0, 0, 105))
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    base.alpha_composite(shadow, (x - 40, y - 26))

    # Mac4Lin/Metacity outer frame.
    rounded_panel(draw, (x, y, x + w, y + h), 6, (200, 200, 200, 255), (126, 126, 126, 230), 1)
    titlebar = vertical_gradient(
        (w - 6, 23),
        [(231, 231, 231), (207, 207, 207), (203, 203, 203), (194, 194, 194)],
    ).convert("RGBA")
    mask = Image.new("L", titlebar.size, 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle((0, 0, titlebar.width, 31), radius=5, fill=255)
    base.paste(titlebar, (x + 3, y + 1), mask)
    draw.line((x + 4, y + 24, x + w - 5, y + 24), fill=(145, 145, 145, 255), width=1)
    draw.line((x + 4, y + 2, x + w - 5, y + 2), fill=(245, 245, 245, 220), width=1)

    # Buttons use the original 16x23 Mac4Lin pixmaps.
    button_specs = [
        ("button-menu-focused.png", -92),
        ("button-maximize-focused.png", -72),
        ("button-minimize-focused.png", -52),
        ("button-close-focused.png", -32),
    ]
    for filename, offset in button_specs:
        button = Image.open(ASSET / "themes/RedStar-MATE/metacity-1" / filename).convert("RGBA")
        button.thumbnail((18, 23), Image.Resampling.LANCZOS)
        base.alpha_composite(button, (x + w + offset, y + 1))

    title_font = font(13, bold=True)
    draw.text((x + w // 2 - 52, y + 4), "主文件夹 — 文件管理器", font=title_font, fill=(18, 18, 18, 255))
    draw.text((x + w // 2 - 51, y + 5), "主文件夹 — 文件管理器", font=title_font, fill=(238, 238, 238, 85))

    # Inner client area.
    cx0, cy0, cx1, cy1 = x + 3, y + 24, x + w - 3, y + h - 7
    draw.rectangle((cx0, cy0, cx1, cy1), fill=(237, 233, 227, 255))
    draw.rectangle((x, y + h - 7, x + w, y + h), fill=(200, 200, 200, 255))
    draw.line((x + 4, y + h - 7, x + w - 5, y + h - 7), fill=(231, 231, 231, 255), width=1)

    # Menubar.
    menubar_h = 28
    menu_grad = vertical_gradient((cx1 - cx0, menubar_h), [(248, 246, 242), (231, 227, 221)]).convert("RGBA")
    base.paste(menu_grad, (cx0, cy0))
    draw.line((cx0, cy0 + menubar_h - 1, cx1, cy0 + menubar_h - 1), fill=(181, 177, 171, 255))
    menu_font = font(13)
    mx = cx0 + 14
    for label in ["文件", "编辑", "查看", "转到", "书签", "帮助"]:
        draw.text((mx, cy0 + 5), label, font=menu_font, fill=(34, 34, 34, 255))
        mx += draw.textlength(label, font=menu_font) + 20

    # Toolbar and location entry.
    ty = cy0 + menubar_h
    toolbar_h = 48
    toolbar_grad = vertical_gradient((cx1 - cx0, toolbar_h), [(246, 243, 238), (226, 221, 214)]).convert("RGBA")
    base.paste(toolbar_grad, (cx0, ty))
    draw.line((cx0, ty + toolbar_h - 1, cx1, ty + toolbar_h - 1), fill=(170, 165, 158, 255))

    toolbar_icons = [
        "share/icons/rss3-oxygen/22x22/actions/go-previous.png",
        "share/icons/rss3-oxygen/22x22/actions/go-next.png",
        "share/icons/rss3-oxygen/22x22/actions/go-up.png",
        "share/icons/rss3-oxygen/22x22/places/user-home.png",
    ]
    bx = cx0 + 10
    for i, rel in enumerate(toolbar_icons):
        b = (bx, ty + 11, bx + 28, ty + 39)
        if i == 0:
            rounded_panel(draw, b, 3, (255, 255, 255, 100), (150, 145, 138, 180), 1)
        paste_center(base, icon(rel, 22), b)
        bx += 30
    draw.line((bx + 4, ty + 9, bx + 4, ty + 39), fill=(175, 170, 163, 255), width=1)

    path_box = (bx + 15, ty + 9, cx1 - 58, ty + 39)
    rounded_panel(draw, path_box, 2, (255, 255, 255, 255), (148, 143, 136, 255), 1)
    home = icon("share/icons/rss3-oxygen/16x16/places/user-home.png", 16)
    if home:
        base.alpha_composite(home, (path_box[0] + 7, path_box[1] + 7))
    draw.text((path_box[0] + 31, path_box[1] + 5), "/home/user", font=font(13), fill=(24, 24, 24, 255))
    search = icon("share/icons/rss3-oxygen/22x22/actions/system-search.png", 20)
    paste_center(base, search, (cx1 - 48, ty + 11, cx1 - 8, ty + 39))

    # Main content area.
    content_y = ty + toolbar_h
    status_h = 27
    content_bottom = cy1 - status_h
    sidebar_w = 218
    draw.rectangle((cx0, content_y, cx0 + sidebar_w, content_bottom), fill=(226, 222, 216, 255))
    draw.rectangle((cx0 + sidebar_w, content_y, cx1, content_bottom), fill=(255, 255, 255, 255))
    draw.line((cx0 + sidebar_w, content_y, cx0 + sidebar_w, content_bottom), fill=(165, 160, 153, 255))

    side_title_font = font(11, bold=True)
    side_font = font(13)
    draw.text((cx0 + 14, content_y + 12), "位置", font=side_title_font, fill=(92, 88, 83, 255))
    side_items = [
        ("share/icons/rss3-oxygen/22x22/places/user-home.png", "主文件夹", True),
        ("share/icons/rss3-oxygen/22x22/places/user-desktop.png", "桌面", False),
        ("share/icons/rss3-oxygen/22x22/places/folder-documents.png", "文档", False),
        ("share/icons/rss3-oxygen/22x22/places/folder-download.png", "下载", False),
        ("share/icons/rss3-oxygen/22x22/places/folder-pictures.png", "图片", False),
        ("share/icons/rss3-oxygen/22x22/places/folder-music.png", "音乐", False),
        ("share/icons/rss3-oxygen/22x22/places/folder-video.png", "视频", False),
        ("share/icons/rss3-oxygen/22x22/places/user-trash.png", "回收站", False),
        ("share/icons/rss3-oxygen/22x22/devices/drive-harddisk.png", "文件系统", False),
    ]
    sy = content_y + 34
    for rel, label, selected in side_items:
        row = (cx0 + 7, sy, cx0 + sidebar_w - 7, sy + 28)
        if selected:
            grad = vertical_gradient((row[2] - row[0], row[3] - row[1]), [(111, 169, 218), (63, 128, 184)]).convert("RGBA")
            mask = Image.new("L", grad.size, 0)
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, grad.width - 1, grad.height - 1), radius=3, fill=255)
            base.paste(grad, (row[0], row[1]), mask)
        paste_center(base, icon(rel, 20), (row[0] + 5, row[1], row[0] + 29, row[3]))
        draw.text((row[0] + 34, row[1] + 6), label, font=side_font, fill=(255, 255, 255, 255) if selected else (35, 34, 32, 255))
        sy += 31

    # Folder view.
    view_x0 = cx0 + sidebar_w + 1
    draw.text((view_x0 + 18, content_y + 13), "主文件夹", font=font(17, bold=True), fill=(35, 35, 35, 255))
    draw.text((view_x0 + 18, content_y + 39), "8 个项目", font=side_font, fill=(100, 96, 91, 255))

    items = [
        ("folder-documents.png", "文档"),
        ("folder-pictures.png", "图片"),
        ("folder-music.png", "音乐"),
        ("folder-video.png", "视频"),
        ("folder-download.png", "下载"),
        ("folder.png", "公共"),
        ("user-desktop.png", "桌面"),
        ("folder-templates.png", "模板"),
    ]
    item_font = font(12)
    start_x = view_x0 + 42
    start_y = content_y + 88
    col_w, row_h = 146, 132
    for i, (name, label) in enumerate(items):
        col, row = i % 4, i // 4
        ix = start_x + col * col_w
        iy = start_y + row * row_h
        if i == 0:
            rounded_panel(draw, (ix - 18, iy - 7, ix + 96, iy + 111), 4, (224, 237, 248, 255), (111, 160, 202, 255), 1)
        image = icon(f"share/icons/rss3-oxygen/64x64/places/{name}", 64)
        paste_center(base, image, (ix, iy, ix + 64, iy + 64))
        draw.text((ix + 32, iy + 75), label, font=item_font, fill=(24, 24, 24, 255), anchor="mm")

    # Status bar.
    status_y = content_bottom
    status_grad = vertical_gradient((cx1 - cx0, status_h), [(235, 232, 227), (219, 215, 209)]).convert("RGBA")
    base.paste(status_grad, (cx0, status_y))
    draw.line((cx0, status_y, cx1, status_y), fill=(167, 162, 155, 255))
    draw.text((cx0 + 12, status_y + 5), "8 个项目，剩余空间 21.4 GB", font=font(11), fill=(68, 65, 61, 255))


def draw_panel(base: Image.Image) -> None:
    draw = ImageDraw.Draw(base, "RGBA")
    y = H - 32
    panel = vertical_gradient(
        (W, 32),
        [(244, 241, 236), (230, 226, 220), (211, 207, 201), (221, 217, 211)],
    ).convert("RGBA")
    base.alpha_composite(panel, (0, y))
    draw.line((0, y, W, y), fill=(112, 108, 103, 255), width=1)
    draw.line((0, y + 1, W, y + 1), fill=(255, 255, 255, 180), width=1)

    # Application menu.
    menu_box = (0, y + 1, 139, H - 1)
    menu_bg = vertical_gradient((139, 30), [(250, 248, 244), (227, 223, 217)]).convert("RGBA")
    base.alpha_composite(menu_bg, (0, y + 1))
    draw.line((138, y + 3, 138, H - 3), fill=(167, 162, 156, 255))
    start = icon("share/icons/rss3-oxygen/32x32/places/start-here.png", 25)
    paste_center(base, start, (7, y + 3, 39, H - 3))
    draw.text((44, y + 7), "应用程序", font=font(13, bold=True), fill=(33, 31, 29, 255))

    # Window list.
    wx = 151
    task1 = (wx, y + 3, wx + 176, H - 3)
    task_grad = vertical_gradient((176, 26), [(103, 163, 214), (61, 126, 181)]).convert("RGBA")
    mask = Image.new("L", task_grad.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 175, 25), radius=3, fill=255)
    base.paste(task_grad, (task1[0], task1[1]), mask)
    draw.text((task1[0] + 11, task1[1] + 5), "主文件夹 — 文件管理器", font=font(12), fill=(255, 255, 255, 255))
    task2 = (wx + 184, y + 3, wx + 286, H - 3)
    rounded_panel(draw, task2, 3, (235, 232, 227, 255), (184, 180, 174, 255), 1)
    draw.text((task2[0] + 10, task2[1] + 5), "终端", font=font(12), fill=(39, 37, 35, 255))

    # Notification area.
    tray_x = W - 288
    for i, rel in enumerate([
        "share/icons/rss3-oxygen/22x22/status/audio-volume-medium.png",
        "share/icons/rss3-oxygen/22x22/devices/network-wireless-connected-100.png",
        "share/icons/rss3-oxygen/22x22/status/battery-100.png",
    ]):
        box = (tray_x + i * 29, y + 4, tray_x + i * 29 + 24, H - 4)
        rounded_panel(draw, box, 2, (236, 233, 228, 255), (194, 190, 184, 255), 1)
        paste_center(base, icon(rel, 19), box)
    draw.line((W - 194, y + 6, W - 194, H - 6), fill=(163, 158, 152, 255))
    draw.text((W - 178, y + 7), "12月4日  星期五  20:36", font=font(12), fill=(31, 30, 28, 255))


def draw_footer(base: Image.Image) -> None:
    draw = ImageDraw.Draw(base, "RGBA")
    fy = H
    draw.rectangle((0, fy, W, fy + FOOTER_H), fill=(21, 26, 32, 255))
    draw.rectangle((0, fy, W, fy + 3), fill=(176, 41, 48, 255))
    logo = icon("share/pixmaps/redstar-logo-white.png", 38)
    if logo:
        base.alpha_composite(logo, (24, fy + 14))
    draw.text((82, fy + 9), "RedStar-MATE 0.1.0  ·  视觉复刻效果示意图", font=font(18, bold=True), fill=(246, 246, 246, 255))
    draw.text(
        (82, fy + 35),
        "基于 RSS3 原版壁纸、图标、光标与窗口边框素材合成；不是原机图。",
        font=font(12),
        fill=(179, 185, 192, 255),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "preview" / "redstar-mate-preview.png")
    args = parser.parse_args()

    background = cover(Image.open(ASSET / "backgrounds/redstar/Background01.jpg"), (W, H))
    # Slight darkening keeps white desktop labels readable without hiding the wallpaper.
    scrim = Image.new("RGBA", (W, H), (0, 17, 35, 34))
    base = Image.alpha_composite(background.convert("RGBA"), scrim)

    draw_desktop(base)
    draw_window(base)
    draw_panel(base)
    canvas = Image.new("RGBA", (W, H + FOOTER_H), (21, 26, 32, 255))
    canvas.alpha_composite(base, (0, 0))
    draw_footer(canvas)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(args.output, "PNG", optimize=True)
    print(f"Wrote {args.output} ({canvas.width}x{canvas.height})")


if __name__ == "__main__":
    main()

