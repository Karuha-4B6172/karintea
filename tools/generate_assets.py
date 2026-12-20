#!/usr/bin/env python3
"""Generate the original pixel art and promotional artwork for Karin Tea.

Usage (from the repository root):
    python tools/generate_assets.py

Requires Pillow. All item sprites are authored here from simple pixel layers so
that the source art stays editable and reproducible.
"""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
RESOURCES = ROOT / "src" / "main" / "resources"
ASSETS = RESOURCES / "assets" / "karintea"
ITEM_TEXTURES = ASSETS / "textures" / "item"
DOCS = ROOT / "docs"

TRANSPARENT = (0, 0, 0, 0)

PLUM = "#56384D"
PLUM_SOFT = "#755A70"
BLUE = "#6C91D5"
BLUE_DEEP = "#4B649A"
CREAM = "#FFF8EF"
PINK = "#F6B7CD"


def rgb(value: str) -> tuple[int, int, int, int]:
    value = value.lstrip("#")
    return (int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16), 255)


def new_grid() -> list[list[tuple[int, int, int, int] | None]]:
    return [[None for _ in range(16)] for _ in range(16)]


def put(grid, x: int, y: int, color: tuple[int, int, int, int] | str) -> None:
    if 0 <= x < 16 and 0 <= y < 16:
        grid[y][x] = rgb(color) if isinstance(color, str) else color


def fill(grid, pixels, color: str) -> None:
    for x, y in pixels:
        put(grid, x, y, color)


def grid_to_image(grid, scale: int = 1) -> Image.Image:
    image = Image.new("RGBA", (16, 16), TRANSPARENT)
    for y in range(16):
        for x in range(16):
            if grid[y][x] is not None:
                image.putpixel((x, y), grid[y][x])
    if scale != 1:
        image = image.resize((16 * scale, 16 * scale), Image.Resampling.NEAREST)
    return image


def make_fruit() -> Image.Image:
    """A golden pear with two blue, cat-ear-shaped leaves and a pear blossom."""
    g = new_grid()

    # Blue cat-ear leaves, drawn first so the pear body overlaps their bases.
    leaf_outline = "#33446C"
    leaf_shade = "#5F8DD3"
    leaf_mid = "#86B3F0"
    leaf_light = "#BDD8FA"
    for side in (0, 1):
        def mirror(x: int) -> int:
            return x if side == 0 else 15 - x

        fill(g, [(mirror(x), y) for x, y in [
            (2, 1), (2, 2), (2, 3), (3, 4), (4, 5), (5, 5),
            (5, 4), (5, 3), (4, 2), (3, 2), (3, 3), (4, 4),
        ]], leaf_outline)
        fill(g, [(mirror(x), y) for x, y in [
            (3, 2), (4, 2), (3, 3), (4, 3), (4, 4),
        ]], leaf_mid)
        fill(g, [(mirror(x), y) for x, y in [(3, 2), (4, 2), (3, 3)]], leaf_light)
        fill(g, [(mirror(x), y) for x, y in [(4, 4), (5, 4)]], leaf_shade)

    # Stem: a warm brown pair of columns rising behind the fruit.
    for y in range(0, 5):
        put(g, 7, y, "#A06D50")
        put(g, 8, y, "#704735")
    put(g, 7, 0, "#C08B67")

    # Pear body mask.
    body_rows = {
        4: (6, 9),
        5: (5, 10),
        6: (4, 11),
        7: (4, 11),
        8: (3, 12),
        9: (3, 12),
        10: (3, 12),
        11: (3, 12),
        12: (3, 12),
        13: (4, 11),
        14: (5, 10),
    }
    mask = {(x, y) for y, (left, right) in body_rows.items() for x in range(left, right + 1)}

    outline = "#683D4A"
    base = "#F6B858"
    light = "#FFD97A"
    highlight = "#FFF0AB"
    deep = "#E69749"
    deeper = "#D47D3D"
    blush = "#F49BB0"
    blush_deep = "#E77A94"

    for y in range(16):
        for x in range(16):
            if (x, y) not in mask:
                continue
            neighbours = ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            if any(n not in mask for n in neighbours):
                put(g, x, y, outline)
                continue

            color = base
            if x >= 10 and y >= 7:
                color = deep
            if y >= 12 and x >= 8:
                color = deeper
            if y >= 13 and x >= 7:
                color = deep
            if x <= 6 and 5 <= y <= 10:
                color = light
            if x <= 5 and 7 <= y <= 9:
                color = highlight
            put(g, x, y, color)

    # A crisp cream glint and the two rosy cheeks give the pear its personality.
    fill(g, [(5, 6), (5, 7), (6, 7), (4, 8), (5, 8)], "#FFF3B8")
    fill(g, [(7, 6), (6, 6)], "#FFE48B")
    fill(g, [(5, 10), (6, 10), (5, 11), (6, 11)], blush)
    fill(g, [(5, 11), (6, 11)], blush_deep)
    fill(g, [(10, 10), (9, 10), (10, 11)], blush)
    put(g, 9, 11, blush_deep)

    # A small five-pixel blossom tucked into the right ear leaf.
    blossom_white = "#FFF8FC"
    blossom_pink = "#FFD0E0"
    fill(g, [(11, 3), (10, 4), (12, 4), (11, 5)], blossom_white)
    fill(g, [(12, 4), (11, 5)], blossom_pink)
    put(g, 11, 4, "#FFD76E")
    put(g, 10, 3, blossom_pink)
    put(g, 12, 3, blossom_white)
    put(g, 12, 5, blossom_pink)

    return grid_to_image(g)


def make_tea() -> Image.Image:
    """A glass bottle of amber pear tea with a white-cat foam topper and blue bow."""
    g = new_grid()

    glass_outline = "#4D6687"
    glass_shade = "#9CC4E4"
    glass_light = "#DDF2FF"
    liquid = "#F2A75B"
    liquid_light = "#FFD07E"
    liquid_deep = "#D8794B"
    liquid_dark = "#B65F45"
    cream = "#FFF8EE"
    cream_shade = "#F3DDD0"
    pink = "#F3A2B6"
    dark = "#603B4B"
    blue_dark = "#34456E"
    blue_mid = "#5D86D1"
    blue_light = "#9FC4FA"

    # Cork.
    for x in range(6, 10):
        put(g, x, 1, "#B58058" if x in (7, 8) else "#7B5038")
        put(g, x, 2, "#9A694B" if x in (7, 8) else "#6F4635")
    put(g, 7, 1, "#D4A174")

    # Glass rim and neck.
    for y in range(3, 6):
        left, right = (5, 10) if y == 3 else (6, 9)
        for x in range(left, right + 1):
            if x == left or x == right:
                put(g, x, y, glass_outline)
            else:
                put(g, x, y, glass_light if y == 3 else glass_shade)
    put(g, 6, 4, glass_light)
    put(g, 7, 3, "#F5FBFF")

    # Shoulders and round bottle body.
    bottle_rows = {
        6: (5, 10),
        7: (4, 11),
        8: (3, 12),
        9: (3, 12),
        10: (3, 12),
        11: (3, 12),
        12: (3, 12),
        13: (4, 11),
        14: (5, 10),
    }
    mask = {(x, y) for y, (left, right) in bottle_rows.items() for x in range(left, right + 1)}
    for y in range(16):
        for x in range(16):
            if (x, y) not in mask:
                continue
            neighbours = ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            if any(n not in mask for n in neighbours):
                put(g, x, y, glass_outline)
            elif 8 <= y <= 13:
                # Amber tea fills the lower part of the bottle.
                color = liquid
                if y == 8 or (y == 9 and x <= 6):
                    color = liquid_light
                if y >= 12:
                    color = liquid_deep
                if y >= 13:
                    color = liquid_dark
                if x >= 10 and y >= 9:
                    color = liquid_deep if y < 12 else liquid_dark
                put(g, x, y, color)
            else:
                put(g, x, y, glass_shade if y >= 7 else glass_light)

    # Glass glints down the left edge and a tiny one on the right.
    for y in range(8, 12):
        put(g, 4, y, "#F4FBFF" if y in (8, 9) else glass_light)
    put(g, 11, 9, "#FFE3B0")
    put(g, 11, 10, glass_light)

    # White cat-shaped foam resting on the tea surface.
    fill(g, [(6, 8), (9, 8)], cream)
    fill(g, [(5, 9), (6, 9), (7, 9), (8, 9), (9, 9), (10, 9)], cream)
    fill(g, [(5, 10), (6, 10), (7, 10), (8, 10), (9, 10), (10, 10)], cream)
    fill(g, [(6, 11), (7, 11), (8, 11), (9, 11)], cream_shade)
    put(g, 6, 10, dark)
    put(g, 9, 10, dark)
    put(g, 7, 10, pink)
    put(g, 8, 10, pink)
    put(g, 6, 9, cream_shade)
    put(g, 9, 9, cream_shade)
    put(g, 6, 8, cream_shade)
    put(g, 9, 8, cream_shade)

    # Blue ribbon wrapped around the neck, tied in a bow on the left.
    fill(g, [(5, 6), (6, 6), (9, 6), (10, 6)], blue_dark)
    fill(g, [(6, 5), (9, 5)], blue_mid)
    fill(g, [(7, 5), (8, 5)], blue_light)
    fill(g, [(7, 6), (8, 6)], blue_dark)
    # Left bow loop.
    fill(g, [(3, 5), (4, 5), (5, 5), (3, 6), (4, 6), (5, 6)], blue_mid)
    fill(g, [(3, 5), (4, 5)], blue_light)
    put(g, 3, 5, blue_dark)
    put(g, 3, 6, blue_dark)
    put(g, 4, 6, blue_mid)
    put(g, 5, 5, blue_dark)
    put(g, 5, 6, blue_dark)
    # Ribbon tails.
    put(g, 5, 7, blue_mid)
    put(g, 4, 8, blue_dark)
    put(g, 10, 7, blue_mid)
    put(g, 11, 8, blue_dark)

    # A single little pear blossom tucked against the cork.
    fill(g, [(10, 2), (11, 1), (12, 2), (11, 3)], "#FFF8FC")
    put(g, 10, 2, "#FFD0E0")
    put(g, 12, 2, "#FFD0E0")
    put(g, 11, 3, "#FFD0E0")
    put(g, 11, 2, "#FFD76E")

    return grid_to_image(g)


def save_item_sprites() -> tuple[Image.Image, Image.Image]:
    ITEM_TEXTURES.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)
    fruit = make_fruit()
    tea = make_tea()
    fruit.save(ITEM_TEXTURES / "karin_fruit.png")
    tea.save(ITEM_TEXTURES / "karin_tea.png")
    return fruit, tea


def make_preview(fruit: Image.Image, tea: Image.Image) -> None:
    """A pixel-art contact sheet used while editing the sprites."""
    scale = 16
    width, height = 560, 330
    image = Image.new("RGBA", (width, height), "#F5F0E8")
    draw = ImageDraw.Draw(image)
    for x in range(0, width, scale):
        for y in range(0, height, scale):
            if (x // scale + y // scale) % 2 == 0:
                draw.rectangle((x, y, x + scale - 1, y + scale - 1), fill="#EDE5DA")
    image.alpha_composite(fruit.resize((256, 256), Image.Resampling.NEAREST), (24, 40))
    image.alpha_composite(tea.resize((256, 256), Image.Resampling.NEAREST), (288, 40))
    image.save(DOCS / "asset_preview.png")


def vertical_gradient(size: tuple[int, int], top: str, bottom: str) -> Image.Image:
    width, height = size
    top_color = rgb(top)
    bottom_color = rgb(bottom)
    strip = Image.new("RGBA", (1, height))
    for y in range(height):
        t = y / max(1, height - 1)
        strip.putpixel(
            (0, y),
            tuple(round(top_color[i] * (1 - t) + bottom_color[i] * t) for i in range(4)),
        )
    return strip.resize((width, height), Image.Resampling.NEAREST)


def load_font(size: int, kind: str = "bold") -> ImageFont.FreeTypeFont:
    """Load a nice system font, with cross-platform fallbacks."""
    candidates = {
        "display": [
            "C:/Windows/Fonts/STXINWEI.TTF",
            "C:/Windows/Fonts/FZSTK.TTF",
            "C:/Windows/Fonts/STKAITI.TTF",
            "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        ],
        "bold": [
            "C:/Windows/Fonts/msyhbd.ttc",
            "C:/Windows/Fonts/simhei.ttf",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        ],
        "regular": [
            "C:/Windows/Fonts/msyh.ttc",
            "C:/Windows/Fonts/simsun.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        ],
        "serif": [
            "C:/Windows/Fonts/georgiab.ttf",
            "C:/Windows/Fonts/georgia.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        ],
        "sans": [
            "C:/Windows/Fonts/segoeuib.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ],
    }
    for candidate in candidates[kind]:
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default(size)


def text_center(draw: ImageDraw.ImageDraw, cx: float, y: float, text: str, font, fill: str) -> None:
    box = draw.textbbox((0, 0), text, font=font)
    draw.text((cx - (box[2] - box[0]) / 2, y), text, font=font, fill=fill)


def draw_tracked(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    text: str,
    font,
    fill: str,
    spacing: float,
) -> float:
    start = x
    for character in text:
        draw.text((x, y), character, font=font, fill=fill)
        x += draw.textlength(character, font=font) + spacing
    return x - start


def draw_blossom(draw: ImageDraw.ImageDraw, cx: float, cy: float, radius: float, color, center) -> None:
    import math

    for i in range(5):
        angle = math.radians(-90 + i * 72)
        px = cx + math.cos(angle) * radius * 0.65
        py = cy + math.sin(angle) * radius * 0.65
        draw.ellipse((px - radius * 0.58, py - radius * 0.58, px + radius * 0.58, py + radius * 0.58), fill=color)
    draw.ellipse((cx - radius * 0.32, cy - radius * 0.32, cx + radius * 0.32, cy + radius * 0.32), fill=center)


def paste_sprite(
    base: Image.Image,
    sprite: Image.Image,
    x: int,
    y: int,
    scale: int,
    shadow: bool = True,
) -> None:
    if shadow:
        layer = Image.new("RGBA", base.size, TRANSPARENT)
        d = ImageDraw.Draw(layer)
        d.ellipse((x + scale, y + 14 * scale - 5, x + 15 * scale, y + 14 * scale + 10), fill=(68, 65, 100, 48))
        base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(scale * 0.65)))
    base.alpha_composite(sprite.resize((16 * scale, 16 * scale), Image.Resampling.NEAREST), (x, y))


def make_logo(fruit: Image.Image, tea: Image.Image) -> Image.Image:
    """Render the 256px mod-list logo at 2x, then add crisp item sprites."""
    size = 512
    image = vertical_gradient((size, size), "#C9E0FC", "#FFF2E8")
    overlay = Image.new("RGBA", (size, size), TRANSPARENT)
    od = ImageDraw.Draw(overlay)
    od.ellipse((72, 176, 486, 560), fill=(255, 250, 231, 195))
    od.ellipse((-150, 220, 150, 580), fill=(173, 207, 255, 95))
    od.ellipse((370, -90, 640, 170), fill=(255, 213, 229, 100))
    # Faint oversized cat ears behind the items: a quiet nod to the reference.
    od.polygon([(114, 286), (164, 170), (242, 286)], fill=(255, 255, 255, 82))
    od.polygon([(398, 286), (348, 170), (270, 286)], fill=(255, 255, 255, 82))
    image.alpha_composite(overlay.filter(ImageFilter.GaussianBlur(2)))

    d = ImageDraw.Draw(image)
    draw_blossom(d, 58, 112, 20, (255, 255, 255, 185), (255, 215, 118, 205))
    draw_blossom(d, 456, 370, 17, (246, 183, 205, 150), (255, 239, 190, 200))
    draw_blossom(d, 68, 424, 11, (255, 255, 255, 175), (255, 215, 118, 185))
    for x, y, r in [(430, 92, 5), (462, 126, 3), (80, 202, 4), (445, 442, 4)]:
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 215))

    title_font = load_font(132, "display")
    d.text((256, 116), "花梨茶", font=title_font, fill=PLUM, anchor="mm", stroke_width=2, stroke_fill="#FFF9F3")
    english_font = load_font(24, "serif")
    text = "KARIN TEA"
    total = sum(d.textlength(c, font=english_font) for c in text) + 10 * (len(text) - 1)
    draw_tracked(d, 256 - total / 2, 191, text, english_font, BLUE_DEEP, 10)
    line_y = 222
    d.line((154, line_y, 206, line_y), fill="#A9BFE5", width=3)
    d.line((306, line_y, 358, line_y), fill="#A9BFE5", width=3)

    # Downsample the painted background, then paste the pixel-perfect sprites.
    final = image.resize((256, 256), Image.Resampling.LANCZOS)
    paste_sprite(final, fruit, 9, 116, 7, shadow=True)
    paste_sprite(final, tea, 137, 116, 7, shadow=True)
    border = ImageDraw.Draw(final)
    border.rounded_rectangle((4, 4, 251, 251), radius=25, outline=(255, 255, 255, 220), width=3)
    border.rounded_rectangle((7, 7, 248, 248), radius=23, outline=(126, 157, 211, 75), width=1)
    return final


def make_banner(fruit: Image.Image, tea: Image.Image) -> Image.Image:
    """The 1280x640 hero image used at the top of the README."""
    width, height = 1280, 640
    image = vertical_gradient((width, height), "#FFF7EF", "#E4EEFF")
    overlay = Image.new("RGBA", (width, height), TRANSPARENT)
    od = ImageDraw.Draw(overlay)
    od.ellipse((720, -210, 1430, 520), fill=(255, 255, 255, 170))
    od.ellipse((820, 250, 1380, 810), fill=(255, 224, 232, 115))
    od.ellipse((-180, 430, 430, 870), fill=(192, 217, 255, 100))
    image.alpha_composite(overlay.filter(ImageFilter.GaussianBlur(4)))

    d = ImageDraw.Draw(image)
    # Small blossoms and sparkles in the margins.
    draw_blossom(d, 662, 78, 21, (255, 255, 255, 220), (255, 212, 111, 235))
    draw_blossom(d, 1196, 96, 17, (246, 183, 205, 190), (255, 240, 194, 230))
    draw_blossom(d, 694, 556, 12, (246, 183, 205, 160), (255, 240, 194, 215))
    for x, y, r in [(720, 172, 4), (1228, 562, 4), (650, 430, 3), (1214, 266, 3)]:
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 235))

    # Left column: metadata pill, title, subtitle and description.
    pill_font = load_font(19, "sans")
    pill_text = "MINECRAFT 1.21.1   ·   NEOFORGE"
    pill_w = int(d.textlength(pill_text, font=pill_font)) + 48
    d.rounded_rectangle((76, 58, 76 + pill_w, 102), radius=22, fill="#FFFFFF", outline="#C6D8F3", width=2)
    d.text((100, 80), pill_text, font=pill_font, fill=BLUE_DEEP, anchor="lm")

    title_font = load_font(148, "display")
    d.text((68, 108), "花梨茶", font=title_font, fill=PLUM, stroke_width=1, stroke_fill="#FFFDF9")
    eng_font = load_font(30, "serif")
    draw_tracked(d, 86, 280, "KARIN TEA", eng_font, "#7C6C8C", 8)
    d.line((334, 297, 538, 297), fill="#C5B5CD", width=2)
    d.ellipse((542, 293, 550, 301), fill=PINK)

    tag_font = load_font(39, "bold")
    d.text((80, 331), "一壶清甜，两份彩蛋。", font=tag_font, fill="#5C4056")
    body_font = load_font(24, "regular")
    d.text((82, 402), "把带着花香的梨装进玻璃瓶，", font=body_font, fill="#766576")
    d.text((82, 440), "再悄悄收下一场花梨茶话会。", font=body_font, fill="#766576")

    chip_font = load_font(20, "bold")
    chips = [("食物 · 花梨", "#FFF0D8", "#A76538"), ("饮品 · 花梨茶", "#E6F0FF", "#4B6EAE"), ("隐藏成就", "#FCE5EE", "#9B5172")]
    chip_x = 82
    for label, bg, fg in chips:
        chip_w = int(d.textlength(label, font=chip_font)) + 36
        d.rounded_rectangle((chip_x, 502, chip_x + chip_w, 544), radius=16, fill=bg)
        d.text((chip_x + 18, 523), label, font=chip_font, fill=fg, anchor="lm")
        chip_x += chip_w + 12

    footer_font = load_font(17, "regular")
    d.text((80, 596), "彩蛋线索  ·  bilibili UID 21994033  ·  QQ 371437113", font=footer_font, fill="#8E8197")
    d.text((1198, 596), "非官方同人作品", font=footer_font, fill="#8E8197", anchor="ra")

    # Right column: a soft display card with both pixel-art items.
    shadow = Image.new("RGBA", (width, height), TRANSPARENT)
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((748, 74, 1218, 584), radius=44, fill=(91, 110, 158, 42))
    image.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(22)))
    card = Image.new("RGBA", (width, height), TRANSPARENT)
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((748, 56, 1218, 566), radius=44, fill=(255, 255, 255, 188), outline=(255, 255, 255, 245), width=3)
    # Inner sky panel.
    cd.rounded_rectangle((774, 82, 1192, 448), radius=34, fill=(221, 237, 255, 190))
    image.alpha_composite(card)
    d = ImageDraw.Draw(image)
    d.ellipse((794, 112, 1172, 438), fill="#FFF9EE")
    d.arc((794, 112, 1172, 438), 198, 320, fill="#D3E3FA", width=5)

    paste_sprite(image, fruit, 790, 126, 12, shadow=True)
    paste_sprite(image, tea, 966, 146, 12, shadow=True)
    name_font = load_font(29, "bold")
    small_font = load_font(15, "serif")
    text_center(d, 886, 359, "花梨", name_font, PLUM)
    text_center(d, 1054, 359, "花梨茶", name_font, PLUM)
    text_center(d, 886, 400, "HUALI PEAR", small_font, "#8A7795")
    text_center(d, 1054, 400, "HUALI TEA", small_font, "#8A7795")

    # A small banner inside the card pointing at the hidden advancement.
    hidden_text = "隐藏成就  ·  花梨茶话会"
    hidden_font = load_font(21, "bold")
    hidden_w = int(d.textlength(hidden_text, font=hidden_font)) + 52
    d.rounded_rectangle((983 - hidden_w / 2, 484, 983 + hidden_w / 2, 532), radius=24, fill="#FBE4ED")
    d.text((983, 508), hidden_text, font=hidden_font, fill="#95506F", anchor="mm")
    return image


def vanilla_icon_jar() -> Path | None:
    candidates = sorted((ROOT / "build" / "moddev" / "artifacts").glob("neoforge-*-client-extra-*.jar"))
    return candidates[0] if candidates else None


def load_vanilla_icons(names: list[str]) -> dict[str, Image.Image]:
    jar = vanilla_icon_jar()
    icons: dict[str, Image.Image] = {}
    if jar is None:
        return icons
    with zipfile.ZipFile(jar) as archive:
        for name in names:
            path = f"assets/minecraft/textures/item/{name}.png"
            try:
                icons[name] = Image.open(io.BytesIO(archive.read(path))).convert("RGBA")
            except KeyError:
                pass
    return icons


def make_recipes(fruit: Image.Image, tea: Image.Image) -> Image.Image:
    """A clean recipe sheet using our sprites and, when available, vanilla ingredient icons."""
    width, height = 1280, 760
    image = Image.new("RGBA", (width, height), "#FAF4EC")
    overlay = Image.new("RGBA", (width, height), TRANSPARENT)
    od = ImageDraw.Draw(overlay)
    od.ellipse((900, -240, 1500, 360), fill=(219, 234, 255, 170))
    od.ellipse((-200, 500, 360, 1000), fill=(255, 222, 233, 125))
    image.alpha_composite(overlay.filter(ImageFilter.GaussianBlur(5)))
    d = ImageDraw.Draw(image)

    d.text((64, 50), "合成配方", font=load_font(66, "display"), fill=PLUM)
    d.text((68, 132), "CRAFTING RECIPES  ·  只需原版工作台", font=load_font(20, "bold"), fill="#887592")
    draw_blossom(d, 1198, 86, 24, "#F8C6D8", "#FFE59A")
    d.line((68, 171, 1212, 171), fill="#E4D5CB", width=2)

    card_fill = "#FFFEFB"
    card_outline = "#E7D9D0"
    for box in [(52, 200, 624, 704), (656, 200, 1228, 704)]:
        shadow = Image.new("RGBA", (width, height), TRANSPARENT)
        ImageDraw.Draw(shadow).rounded_rectangle((box[0], box[1] + 10, box[2], box[3] + 10), radius=34, fill=(96, 78, 96, 32))
        image.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(image)
    for box in [(52, 200, 624, 704), (656, 200, 1228, 704)]:
        d.rounded_rectangle(box, radius=34, fill=card_fill, outline=card_outline, width=2)

    icons = load_vanilla_icons(["sugar", "apple", "sweet_berries", "pink_petals", "glass_bottle"])

    # Card 1: shaped 2x2 recipe for two pears.
    d.rounded_rectangle((84, 226, 182, 268), radius=21, fill="#FFF0D8")
    d.text((133, 247), "配方 01", font=load_font(20, "bold"), fill="#A76538", anchor="mm")
    d.text((200, 228), "花梨", font=load_font(42, "display"), fill=PLUM)
    d.text((316, 247), "× 2", font=load_font(30, "serif"), fill="#B27646")

    cell = 82
    gap = 6
    grid_x, grid_y = 104, 326
    grid = [
        ["sugar", "apple", None],
        ["sweet_berries", "pink_petals", None],
        [None, None, None],
    ]
    fallback = {
        "sugar": "糖",
        "apple": "苹果",
        "sweet_berries": "甜浆果",
        "pink_petals": "花簇",
    }
    for row in range(3):
        for col in range(3):
            x = grid_x + col * (cell + gap)
            y = grid_y + row * (cell + gap)
            d.rounded_rectangle((x, y, x + cell, y + cell), radius=12, fill="#F2E8DD", outline="#DCCDBE", width=2)
            ingredient = grid[row][col]
            if ingredient:
                if ingredient in icons:
                    icon = icons[ingredient].resize((58, 58), Image.Resampling.NEAREST)
                    image.alpha_composite(icon, (x + 12, y + 12))
                else:
                    label = fallback[ingredient]
                    d.text((x + cell / 2, y + cell / 2), label, font=load_font(20, "bold"), fill="#7C5A55", anchor="mm")
    # Arrow.
    arrow_y = grid_y + (3 * cell + 2 * gap) // 2
    d.line((398, arrow_y, 448, arrow_y), fill="#BFAFBC", width=5)
    d.polygon([(446, arrow_y - 10), (462, arrow_y), (446, arrow_y + 10)], fill="#BFAFBC")
    paste_sprite(image, fruit, 478, 364, 5, shadow=False)
    d.text((518, 466), "花梨", font=load_font(28, "bold"), fill=PLUM, anchor="mm")
    d.text((518, 498), "× 2", font=load_font(23, "serif"), fill="#B27646", anchor="mm")
    d.text((104, 596), "在 3×3 合成格中按 2×2 摆放：", font=load_font(21, "bold"), fill="#6D586D")
    d.text((104, 630), "上排 糖 → 苹果  ·  下排 甜浆果 → 粉红色花簇", font=load_font(21, "regular"), fill="#877386")
    d.text((104, 664), "这个 2×2 图案可以在合成格内平移。", font=load_font(19, "regular"), fill="#A08E9C")

    # Card 2: shapeless recipe for one bottle of tea.
    d.rounded_rectangle((688, 226, 786, 268), radius=21, fill="#E7F0FF")
    d.text((737, 247), "配方 02", font=load_font(20, "bold"), fill="#4B6EAE", anchor="mm")
    d.text((804, 228), "花梨茶", font=load_font(42, "display"), fill=PLUM)
    d.text((962, 247), "× 1", font=load_font(30, "serif"), fill="#5D7BB5")

    d.text((708, 310), "无序合成", font=load_font(23, "bold"), fill="#5D7BB5")
    d.text((826, 313), "三个材料放进任意格子即可", font=load_font(20, "regular"), fill="#95849A")
    # Ingredient chips.
    ingredient_names = [("karin_fruit", fruit, "花梨"), ("glass_bottle", icons.get("glass_bottle"), "玻璃瓶"), ("sugar", icons.get("sugar"), "糖")]
    chip_x = 702
    chip_y = 384
    for index, (key, icon, label) in enumerate(ingredient_names):
        d.rounded_rectangle((chip_x, chip_y, chip_x + 92, chip_y + 108), radius=16, fill="#F2E8DD", outline="#DCCDBE", width=2)
        if icon is not None:
            sprite = icon.resize((64, 64), Image.Resampling.NEAREST)
            image.alpha_composite(sprite, (chip_x + 14, chip_y + 8))
        else:
            d.text((chip_x + 46, chip_y + 38), label, font=load_font(22, "bold"), fill="#7C5A55", anchor="mm")
        d.text((chip_x + 46, chip_y + 88), label, font=load_font(18, "bold"), fill="#7C5A55", anchor="mm")
        chip_x += 102
        if index < 2:
            d.text((chip_x - 6, chip_y + 44), "+", font=load_font(28, "serif"), fill="#B4A2B2", anchor="mm")
            chip_x += 22
    # Arrow down and the result.
    result_y = 530
    d.line((730, 534, 730, 582), fill="#BFAFBC", width=5)
    d.polygon([(720, 580), (730, 596), (740, 580)], fill="#BFAFBC")
    paste_sprite(image, tea, 700, 598, 4, shadow=False)
    d.text((784, 618), "花梨茶", font=load_font(30, "bold"), fill=PLUM, anchor="lm")
    d.text((784, 654), "花梨 + 玻璃瓶 + 糖", font=load_font(20, "regular"), fill="#877386", anchor="lm")
    d.text((784, 682), "食物值 3 · 饱和度 3 · 可随时饮用", font=load_font(16, "regular"), fill="#95849A", anchor="lm")
    d.rounded_rectangle((996, 600, 1198, 648), radius=22, fill="#E7F0FF")
    d.text((1097, 624), "饮用后归还玻璃瓶", font=load_font(19, "bold"), fill="#4B6EAE", anchor="mm")

    d.text((640, 728), "KARIN TEA  ·  花梨与花梨茶均为彩蛋性质内容", font=load_font(18, "regular"), fill="#A08E9C", anchor="mm")
    return image


def main() -> None:
    fruit, tea = save_item_sprites()
    make_preview(fruit, tea)
    logo = make_logo(fruit, tea)
    logo.save(RESOURCES / "karintea_logo.png")
    make_banner(fruit, tea).save(DOCS / "banner.png")
    make_recipes(fruit, tea).save(DOCS / "recipes.png")


if __name__ == "__main__":
    main()
