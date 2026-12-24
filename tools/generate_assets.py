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
BLOCK_TEXTURES = ASSETS / "textures" / "block"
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


def make_pastry() -> Image.Image:
    """A golden hand pie with three pink pear-filling slits and a blossom on top."""
    g = new_grid()
    body_rows = {
        5: (6, 9),
        6: (4, 11),
        7: (3, 12),
        8: (2, 13),
        9: (2, 13),
        10: (2, 13),
        11: (3, 12),
        12: (3, 12),
        13: (4, 11),
        14: (5, 10),
    }
    mask = {(x, y) for y, (left, right) in body_rows.items() for x in range(left, right + 1)}
    outline = "#6A3C36"
    for y in range(16):
        for x in range(16):
            if (x, y) not in mask:
                continue
            neighbours = ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            if any(n not in mask for n in neighbours):
                put(g, x, y, outline)
                continue
            color = "#F5B45A"
            if y <= 7 and x <= 9:
                color = "#FFD783"
            if y >= 12:
                color = "#DD8B45"
            if y >= 13:
                color = "#C7763E"
            if x >= 10 and y >= 9:
                color = "#E39A4D"
            put(g, x, y, color)

    # Flaky highlights and crimped upper edge.
    fill(g, [(5, 6), (6, 6), (4, 7), (5, 7), (3, 8)], "#FFE7A2")
    for x, y in [(4, 6), (6, 5), (8, 5), (10, 6), (12, 7)]:
        put(g, x, y, "#B96D3C")
    # Three slits showing the pear filling.
    fill(g, [(5, 8), (6, 9), (6, 10)], "#F29A86")
    fill(g, [(8, 8), (9, 9), (9, 10)], "#F29A86")
    fill(g, [(11, 8), (11, 9), (12, 10)], "#F29A86")
    put(g, 6, 9, "#FFD1B0")
    put(g, 9, 9, "#FFD1B0")
    put(g, 11, 9, "#FFD1B0")
    # A tiny blossom and a stray petal make it feel like a Huali pastry.
    fill(g, [(10, 3), (11, 2), (12, 3), (11, 4)], "#FFF8FC")
    put(g, 11, 3, "#FFD76E")
    put(g, 12, 3, "#FFD0E0")
    put(g, 11, 4, "#FFD0E0")
    put(g, 13, 5, "#FFD0E0")
    return grid_to_image(g)


def make_core() -> Image.Image:
    """A pale pear core with two dark seeds, a stem and a blue-green leaf."""
    g = new_grid()
    rows = {
        3: (6, 9),
        4: (5, 10),
        5: (5, 10),
        6: (5, 10),
        7: (6, 9),
        8: (6, 9),
        9: (7, 8),
    }
    mask = {(x, y) for y, (left, right) in rows.items() for x in range(left, right + 1)}
    for y in range(16):
        for x in range(16):
            if (x, y) not in mask:
                continue
            neighbours = ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            if any(n not in mask for n in neighbours):
                put(g, x, y, "#6A4038")
                continue
            color = "#F8E2AC"
            if x <= 6 and y <= 6:
                color = "#FFF2CE"
            if x >= 9 or y >= 8:
                color = "#E5BD7C"
            put(g, x, y, color)
    # Stem.
    for y in range(0, 4):
        put(g, 7, y, "#A87755")
        put(g, 8, y, "#704735")
    put(g, 7, 0, "#C6966C")
    # Leaf.
    fill(g, [(9, 2), (10, 1), (11, 2), (10, 2), (10, 3)], "#4E7F6A")
    fill(g, [(10, 1), (11, 2), (10, 2)], "#8DBD8D")
    put(g, 12, 2, "#35466F")
    put(g, 10, 4, "#35466F")
    # Seeds and a tiny highlight.
    fill(g, [(6, 5), (7, 5), (9, 5), (9, 6), (6, 6)], "#5A3B43")
    put(g, 6, 5, "#8A5A52")
    put(g, 8, 4, "#FFF9E5")
    put(g, 8, 5, "#FFF9E5")
    put(g, 8, 6, "#FFF9E5")
    return grid_to_image(g)


def _leaf(g, x: int, y: int, direction: int, palette: tuple[str, str, str, str]) -> None:
    """Stamp a small four-colour leaf; direction is -1 (left) or +1 (right)."""
    outline, deep, mid, light = palette
    pattern = [
        (0, 0, light), (1, -1, light), (1, 0, mid), (2, -1, mid), (2, 0, deep), (3, 0, outline),
        (1, 1, deep), (2, 1, outline),
    ]
    for dx, dy, color in pattern:
        put(g, x + dx * direction, y + dy, color)


def _mini_fruit(g, ox: int, oy: int) -> None:
    """A five-by-six golden pear used on the mature bush texture."""
    rows = [
        ".rYr.",
        "rYygr",
        "ryygr",
        "ryggr",
        ".rrr.",
    ]
    colors = {"r": "#6B3D4A", "Y": "#FFE7A0", "y": "#FFD16B", "g": "#E69949"}
    for dy, row in enumerate(rows):
        for dx, char in enumerate(row):
            if char != ".":
                put(g, ox + dx, oy + dy, colors[char])


def make_bush_stage(age: int) -> Image.Image:
    """Four cross-model growth stages for 花梨丛."""
    g = new_grid()
    green = ("#2E473E", "#3F6A54", "#6A9A69", "#A7CE8C")
    blue = ("#33446C", "#5F8DD3", "#8CB8F1", "#C7DFFB")
    stem_dark, stem_light = "#6F4B3A", "#A57655"

    # Main stem and branches.
    top = [11, 7, 4, 2][age]
    for y in range(top, 15):
        put(g, 7, y, stem_light if y % 2 == 0 else stem_dark)
        put(g, 8, y, stem_dark)
    if age >= 1:
        for x, y in [(6, 11), (5, 10), (9, 10), (10, 9), (6, 8), (9, 7)]:
            put(g, x, y, stem_dark)
    if age >= 2:
        for x, y in [(5, 9), (4, 8), (10, 7), (11, 6), (5, 6), (10, 5), (6, 4), (9, 4)]:
            put(g, x, y, stem_dark)
    if age >= 3:
        for x, y in [(4, 7), (11, 5), (3, 10), (12, 9), (6, 2), (9, 2)]:
            put(g, x, y, stem_dark)

    # Leaves, layered from the outside in.
    _leaf(g, 4, 10, 1, green)
    _leaf(g, 10, 10, -1, green)
    _leaf(g, 5, 8, 1, blue)
    _leaf(g, 10, 8, -1, green)
    if age >= 1:
        _leaf(g, 3, 8, 1, green)
        _leaf(g, 11, 6, -1, blue)
        _leaf(g, 5, 5, 1, green)
        _leaf(g, 10, 4, -1, green)
        _leaf(g, 6, 3, -1, blue)
        _leaf(g, 9, 3, 1, green)
    if age >= 2:
        _leaf(g, 2, 6, 1, green)
        _leaf(g, 12, 8, -1, green)
        _leaf(g, 3, 12, 1, blue)
        _leaf(g, 11, 12, -1, green)
        _leaf(g, 6, 1, 1, green)
        _leaf(g, 9, 1, -1, blue)

    # Small pink buds appear at age 2; the mature stage also carries fruit.
    if age >= 2:
        fill(g, [(7, 4), (6, 5), (8, 5)], "#FFD0E0")
        put(g, 7, 5, "#FFF8FC")
        put(g, 7, 4, "#FFD76E")
        fill(g, [(10, 2), (9, 3), (11, 3)], "#FFD0E0")
        put(g, 10, 3, "#FFF8FC")
        put(g, 10, 2, "#FFD76E")
    if age >= 3:
        _mini_fruit(g, 3, 8)
        _mini_fruit(g, 10, 7)
        fill(g, [(12, 3), (11, 4), (13, 4)], "#FFD0E0")
        put(g, 12, 4, "#FFD76E")
        put(g, 4, 4, "#FFF8FC")
        put(g, 5, 4, "#FFD0E0")
        put(g, 4, 5, "#FFD0E0")

    # Ground-level seed husks and a few bright highlights.
    if age == 0:
        fill(g, [(6, 13), (9, 13), (6, 14), (9, 14)], stem_dark)
        put(g, 6, 14, stem_light)
        put(g, 9, 14, stem_light)
    for x, y, color in [(4, 11, "#C7DFFB"), (11, 9, "#C7DFFB"), (7, 9, "#C7DFFB")]:
        if age >= 1:
            put(g, x, y, color)
    return grid_to_image(g)


def save_item_sprites() -> dict[str, Image.Image]:
    ITEM_TEXTURES.mkdir(parents=True, exist_ok=True)
    BLOCK_TEXTURES.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)
    sprites = {
        "fruit": make_fruit(),
        "tea": make_tea(),
        "pastry": make_pastry(),
        "core": make_core(),
    }
    for name, sprite in sprites.items():
        sprite.save(ITEM_TEXTURES / f"karin_{name}.png")
    for age in range(4):
        make_bush_stage(age).save(BLOCK_TEXTURES / f"karin_pear_bush_stage{age}.png")
    return sprites


def make_preview(sprites: dict[str, Image.Image]) -> None:
    """A pixel-art contact sheet used while editing the sprites."""
    scale = 12
    width, height = 1080, 520
    image = Image.new("RGBA", (width, height), "#F5F0E8")
    draw = ImageDraw.Draw(image)
    for x in range(0, width, scale):
        for y in range(0, height, scale):
            if (x // scale + y // scale) % 2 == 0:
                draw.rectangle((x, y, x + scale - 1, y + scale - 1), fill="#EDE5DA")
    for index, name in enumerate(("fruit", "tea", "pastry", "core")):
        image.alpha_composite(sprites[name].resize((192, 192), Image.Resampling.NEAREST), (22 + index * 212, 24))
    for age in range(4):
        image.alpha_composite(make_bush_stage(age).resize((192, 192), Image.Resampling.NEAREST), (22 + age * 212, 268))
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


def make_banner(sprites: dict[str, Image.Image]) -> Image.Image:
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
    d.text((80, 331), "种一棵花梨，泡一壶暖茶。", font=tag_font, fill="#5C4056")
    body_font = load_font(24, "regular")
    d.text((82, 402), "花梨丛可以反复采收，花梨茶暖身提神，", font=body_font, fill="#766576")
    d.text((82, 440), "花梨酥则是随身的下午茶。", font=body_font, fill="#766576")

    chip_font = load_font(20, "bold")
    chips = [("可种植", "#EAF6E8", "#4E7A56"), ("暖身增益", "#E6F0FF", "#4B6EAE"), ("新点心", "#FFF0D8", "#A76538")]
    chip_x = 82
    for label, bg, fg in chips:
        chip_w = int(d.textlength(label, font=chip_font)) + 36
        d.rounded_rectangle((chip_x, 502, chip_x + chip_w, 544), radius=16, fill=bg)
        d.text((chip_x + 18, 523), label, font=chip_font, fill=fg, anchor="lm")
        chip_x += chip_w + 12

    footer_font = load_font(17, "regular")
    d.text((80, 596), "MINECRAFT 1.21.1  ·  NEOFORGE  ·  VERSION 1.1.0", font=footer_font, fill="#8E8197")
    d.text((1198, 596), "花梨茶话 / KARIN TEA", font=footer_font, fill="#8E8197", anchor="ra")

    # Right column: a soft display card with both pixel-art items.
    shadow = Image.new("RGBA", (width, height), TRANSPARENT)
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((748, 74, 1218, 584), radius=44, fill=(91, 110, 158, 42))
    image.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(22)))
    card = Image.new("RGBA", (width, height), TRANSPARENT)
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((748, 56, 1218, 566), radius=44, fill=(255, 255, 255, 188), outline=(255, 255, 255, 245), width=3)
    # Inner sky panel.
    cd.rounded_rectangle((774, 82, 1192, 468), radius=34, fill=(221, 237, 255, 190))
    image.alpha_composite(card)
    d = ImageDraw.Draw(image)
    d.ellipse((794, 104, 1172, 458), fill="#FFF9EE")
    d.arc((794, 104, 1172, 458), 198, 320, fill="#D3E3FA", width=5)

    paste_sprite(image, sprites["fruit"], 806, 88, 7, shadow=True)
    paste_sprite(image, sprites["tea"], 984, 88, 7, shadow=True)
    paste_sprite(image, sprites["pastry"], 806, 264, 7, shadow=True)
    paste_sprite(image, sprites["core"], 984, 264, 7, shadow=True)
    name_font = load_font(25, "bold")
    small_font = load_font(13, "serif")
    for cx, y, zh, en in [
        (862, 202, "花梨", "HUALI PEAR"),
        (1040, 202, "花梨茶", "HUALI TEA"),
        (862, 378, "花梨酥", "HUALI PASTRY"),
        (1040, 378, "花梨核", "HUALI CORE"),
    ]:
        text_center(d, cx, y, zh, name_font, PLUM)
        text_center(d, cx, y + 34, en, small_font, "#8A7795")

    # A small banner inside the card summarising the update.
    update_text = "可种植  ·  暖身增益  ·  新点心"
    update_font = load_font(20, "bold")
    update_w = int(d.textlength(update_text, font=update_font)) + 52
    d.rounded_rectangle((983 - update_w / 2, 492, 983 + update_w / 2, 538), radius=23, fill="#FBE4ED")
    d.text((983, 515), update_text, font=update_font, fill="#95506F", anchor="mm")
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


def _ingredient_slot(
    image: Image.Image,
    x: int,
    y: int,
    width: int,
    height: int,
    icon: Image.Image | None,
    label: str | None = None,
    icon_size: int = 48,
) -> None:
    d = ImageDraw.Draw(image)
    d.rounded_rectangle((x, y, x + width, y + height), radius=13, fill="#F2E8DD", outline="#DCCDBE", width=2)
    if icon is not None:
        icon_y = y + 6 if label else y + (height - icon_size) // 2
        image.alpha_composite(
            icon.resize((icon_size, icon_size), Image.Resampling.NEAREST),
            (x + (width - icon_size) // 2, icon_y),
        )
    if label:
        d.text((x + width / 2, y + height - 15), label, font=load_font(15, "bold"), fill="#7C5A55", anchor="mm")


def _arrow_right(draw: ImageDraw.ImageDraw, x1: int, x2: int, y: int) -> None:
    draw.line((x1, y, x2 - 12, y), fill="#BFAFBC", width=5)
    draw.polygon([(x2 - 14, y - 10), (x2, y), (x2 - 14, y + 10)], fill="#BFAFBC")


def _arrow_down(draw: ImageDraw.ImageDraw, x: int, y1: int, y2: int) -> None:
    draw.line((x, y1, x, y2 - 12), fill="#BFAFBC", width=5)
    draw.polygon([(x - 10, y2 - 14), (x, y2), (x + 10, y2 - 14)], fill="#BFAFBC")


def make_recipes(sprites: dict[str, Image.Image]) -> Image.Image:
    """A clean four-recipe sheet using our sprites and, when available, vanilla ingredient icons."""
    width, height = 1280, 1140
    image = Image.new("RGBA", (width, height), "#FAF4EC")
    overlay = Image.new("RGBA", (width, height), TRANSPARENT)
    od = ImageDraw.Draw(overlay)
    od.ellipse((900, -240, 1500, 360), fill=(219, 234, 255, 170))
    od.ellipse((-200, 500, 360, 1000), fill=(255, 222, 233, 125))
    image.alpha_composite(overlay.filter(ImageFilter.GaussianBlur(5)))
    d = ImageDraw.Draw(image)

    d.text((64, 46), "合成配方", font=load_font(66, "display"), fill=PLUM)
    d.text((68, 128), "CRAFTING RECIPES  ·  只需原版工作台", font=load_font(20, "bold"), fill="#887592")
    draw_blossom(d, 1198, 84, 24, "#F8C6D8", "#FFE59A")
    d.line((68, 168, 1212, 168), fill="#E4D5CB", width=2)

    boxes = [
        (52, 196, 624, 628),
        (656, 196, 1228, 628),
        (52, 656, 624, 1088),
        (656, 656, 1228, 1088),
    ]
    for box in boxes:
        shadow = Image.new("RGBA", (width, height), TRANSPARENT)
        ImageDraw.Draw(shadow).rounded_rectangle(
            (box[0], box[1] + 10, box[2], box[3] + 10), radius=32, fill=(96, 78, 96, 32)
        )
        image.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(image)
    for box in boxes:
        d.rounded_rectangle(box, radius=32, fill="#FFFEFB", outline="#E7D9D0", width=2)

    icons = load_vanilla_icons(["sugar", "apple", "sweet_berries", "pink_petals", "glass_bottle", "wheat"])
    fruit, tea, pastry, core = sprites["fruit"], sprites["tea"], sprites["pastry"], sprites["core"]

    # Card 1: shaped 2x2 recipe for two pears.
    d.rounded_rectangle((84, 218, 170, 254), radius=18, fill="#FFF0D8")
    d.text((127, 236), "配方 01", font=load_font(18, "bold"), fill="#A76538", anchor="mm")
    d.text((186, 214), "花梨", font=load_font(38, "display"), fill=PLUM)
    d.text((300, 232), "× 2", font=load_font(25, "serif"), fill="#B27646")
    cell, gap = 68, 5
    grid_x, grid_y = 96, 288
    grid = [
        ["sugar", "apple", None],
        ["sweet_berries", "pink_petals", None],
        [None, None, None],
    ]
    fallback = {"sugar": "糖", "apple": "苹果", "sweet_berries": "甜浆果", "pink_petals": "花簇"}
    for row in range(3):
        for col in range(3):
            x = grid_x + col * (cell + gap)
            y = grid_y + row * (cell + gap)
            ingredient = grid[row][col]
            if ingredient:
                _ingredient_slot(image, x, y, cell, cell, icons.get(ingredient), icon_size=46)
                if ingredient not in icons:
                    d = ImageDraw.Draw(image)
                    d.text((x + cell / 2, y + cell / 2), fallback[ingredient], font=load_font(15, "bold"),
                           fill="#7C5A55", anchor="mm")
            else:
                d = ImageDraw.Draw(image)
                d.rounded_rectangle((x, y, x + cell, y + cell), radius=13, fill="#F2E8DD", outline="#DCCDBE", width=2)
    arrow_y = grid_y + (3 * cell + 2 * gap) // 2
    _arrow_right(d, 332, 388, arrow_y)
    paste_sprite(image, fruit, 408, 350, 5, shadow=False)
    d = ImageDraw.Draw(image)
    d.text((448, 446), "花梨", font=load_font(24, "bold"), fill=PLUM, anchor="mm")
    d.text((448, 474), "× 2", font=load_font(20, "serif"), fill="#B27646", anchor="mm")
    d.text((96, 532), "在 3×3 合成格中按 2×2 摆放：", font=load_font(19, "bold"), fill="#6D586D")
    d.text((96, 562), "上排 糖 → 苹果  ·  下排 甜浆果 → 粉红色花簇", font=load_font(18, "regular"), fill="#877386")
    d.text((96, 590), "2×2 图案可以在合成格内平移。", font=load_font(16, "regular"), fill="#A08E9C")

    # Card 2: shapeless recipe for one bottle of tea.
    d.rounded_rectangle((688, 218, 774, 254), radius=18, fill="#E7F0FF")
    d.text((731, 236), "配方 02", font=load_font(18, "bold"), fill="#4B6EAE", anchor="mm")
    d.text((790, 214), "花梨茶", font=load_font(38, "display"), fill=PLUM)
    d.text((928, 232), "× 1", font=load_font(25, "serif"), fill="#5D7BB5")
    d.text((700, 286), "无序合成", font=load_font(21, "bold"), fill="#5D7BB5")
    d.text((820, 289), "三个材料放进任意格子", font=load_font(18, "regular"), fill="#95849A")
    tea_ingredients = [
        (fruit, "花梨"),
        (icons.get("glass_bottle"), "玻璃瓶"),
        (icons.get("sugar"), "糖"),
    ]
    chip_x = 696
    for index, (icon, label) in enumerate(tea_ingredients):
        _ingredient_slot(image, chip_x, 334, 86, 98, icon, label, icon_size=52)
        d = ImageDraw.Draw(image)
        if icon is None:
            d.text((chip_x + 43, 360), label, font=load_font(18, "bold"), fill="#7C5A55", anchor="mm")
        chip_x += 86
        if index < 2:
            d.text((chip_x + 10, 370), "+", font=load_font(25, "serif"), fill="#B4A2B2", anchor="mm")
            chip_x += 20
    _arrow_down(d, 730, 444, 496)
    paste_sprite(image, tea, 698, 502, 4, shadow=False)
    d = ImageDraw.Draw(image)
    d.text((782, 514), "花梨茶", font=load_font(28, "bold"), fill=PLUM, anchor="lm")
    d.text((782, 548), "花梨 + 玻璃瓶 + 糖", font=load_font(18, "regular"), fill="#877386", anchor="lm")
    d.text((782, 576), "生命恢复 I 6 秒 · 速度 I 30 秒", font=load_font(16, "regular"), fill="#95849A", anchor="lm")
    d.rounded_rectangle((1018, 502, 1184, 542), radius=20, fill="#E7F0FF")
    d.text((1101, 522), "归还玻璃瓶", font=load_font(17, "bold"), fill="#4B6EAE", anchor="mm")

    # Card 3: core recipe and the farming loop.
    d.rounded_rectangle((84, 678, 170, 714), radius=18, fill="#EAF6E8")
    d.text((127, 696), "配方 03", font=load_font(18, "bold"), fill="#4E7A56", anchor="mm")
    d.text((186, 674), "花梨核", font=load_font(38, "display"), fill=PLUM)
    d.text((318, 692), "× 1", font=load_font(25, "serif"), fill="#5F8565")
    d.text((96, 746), "无序合成", font=load_font(21, "bold"), fill="#5F8565")
    d.text((214, 749), "把一颗花梨变成可以种下的果核", font=load_font(18, "regular"), fill="#95849A")
    _ingredient_slot(image, 116, 804, 92, 108, fruit, "花梨", icon_size=64)
    d = ImageDraw.Draw(image)
    _arrow_right(d, 230, 304, 858)
    paste_sprite(image, core, 330, 798, 6, shadow=False)
    d = ImageDraw.Draw(image)
    d.text((378, 906), "花梨核", font=load_font(26, "bold"), fill=PLUM, anchor="mm")
    d.text((378, 936), "× 1", font=load_font(21, "serif"), fill="#5F8565", anchor="mm")
    bush = make_bush_stage(3)
    paste_sprite(image, bush, 474, 790, 6, shadow=False)
    d = ImageDraw.Draw(image)
    d.text((522, 896), "花梨丛", font=load_font(19, "bold"), fill="#4E7A56", anchor="mm")
    d.text((96, 966), "种在耕地上，等待花梨丛长大。", font=load_font(20, "bold"), fill="#6D586D")
    d.text((96, 1000), "成熟后右键采收 2–3 个花梨，花梨丛回到幼年继续生长；", font=load_font(16, "regular"), fill="#877386")
    d.text((96, 1028), "骨粉可以加速生长，破坏花梨丛会返还一颗花梨核。", font=load_font(16, "regular"), fill="#877386")

    # Card 4: pastry recipe.
    d.rounded_rectangle((688, 678, 774, 714), radius=18, fill="#FFF0D8")
    d.text((731, 696), "配方 04", font=load_font(18, "bold"), fill="#A76538", anchor="mm")
    d.text((790, 674), "花梨酥", font=load_font(38, "display"), fill=PLUM)
    d.text((928, 692), "× 2", font=load_font(25, "serif"), fill="#B27646")
    d.text((700, 746), "无序合成", font=load_font(21, "bold"), fill="#A76538")
    d.text((820, 749), "花梨 + 糖 + 小麦", font=load_font(18, "regular"), fill="#95849A")
    pastry_ingredients = [
        (fruit, "花梨"),
        (icons.get("sugar"), "糖"),
        (icons.get("wheat"), "小麦"),
    ]
    chip_x = 696
    for index, (icon, label) in enumerate(pastry_ingredients):
        _ingredient_slot(image, chip_x, 796, 86, 98, icon, label, icon_size=52)
        d = ImageDraw.Draw(image)
        if icon is None:
            d.text((chip_x + 43, 822), label, font=load_font(18, "bold"), fill="#7C5A55", anchor="mm")
        chip_x += 86
        if index < 2:
            d.text((chip_x + 10, 832), "+", font=load_font(25, "serif"), fill="#B4A2B2", anchor="mm")
            chip_x += 20
    _arrow_down(d, 730, 906, 958)
    paste_sprite(image, pastry, 698, 962, 5, shadow=False)
    d = ImageDraw.Draw(image)
    d.text((790, 976), "花梨酥", font=load_font(28, "bold"), fill=PLUM, anchor="lm")
    d.text((790, 1010), "花梨 + 糖 + 小麦 → 2 个", font=load_font(18, "regular"), fill="#877386", anchor="lm")
    d.text((790, 1038), "快速食用 · 6 饥饿值 · 8.4 饱和度", font=load_font(16, "regular"), fill="#95849A", anchor="lm")
    d.rounded_rectangle((1024, 962, 1184, 1002), radius=20, fill="#FFF0D8")
    d.text((1104, 982), "0.8 秒食用", font=load_font(17, "bold"), fill="#A76538", anchor="mm")

    d.text((640, 1114), "KARIN TEA  ·  花梨、花梨茶、花梨核与花梨酥", font=load_font(17, "regular"), fill="#A08E9C", anchor="mm")
    return image


def main() -> None:
    sprites = save_item_sprites()
    make_preview(sprites)
    logo = make_logo(sprites["fruit"], sprites["tea"])
    logo.save(RESOURCES / "karintea_logo.png")
    make_banner(sprites).save(DOCS / "banner.png")
    make_recipes(sprites).save(DOCS / "recipes.png")


if __name__ == "__main__":
    main()
