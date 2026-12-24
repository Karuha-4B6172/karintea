#!/usr/bin/env python3
"""Static validation for Karin Tea 1.1.0 resources, GitHub files and the built mod jar.

Usage:
    python tools/validate_resources.py
    python tools/validate_resources.py --jar build/libs/karintea-1.21.1-1.1.0.jar
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import struct
import sys
import zipfile
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - Python < 3.11 fallback
    tomllib = None


ROOT = Path(__file__).resolve().parents[1]
RESOURCES = ROOT / "src" / "main" / "resources"
MOD_ID = "karintea"
VERSION = "1.1.0"
ITEMS = ("karin_fruit", "karin_tea", "karin_pastry", "karin_core")
DEFAULT_JAR = ROOT / "build" / "libs" / f"karintea-1.21.1-{VERSION}.jar"


class Validator:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.checks = 0

    def check(self, condition: bool, message: str) -> None:
        self.checks += 1
        if not condition:
            self.errors.append(message)

    def equal(self, actual, expected, message: str) -> None:
        self.check(actual == expected, f"{message}: expected {expected!r}, got {actual!r}")

    def load_json(self, path: Path, base: Path = ROOT) -> dict:
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            where = path.relative_to(base) if path.is_relative_to(base) else path
            self.errors.append(f"Invalid JSON {where}: {exc}")
            return {}


def check_texture(v: Validator, path: Path, expected_size: tuple[int, int]) -> None:
    v.check(path.is_file(), f"Missing texture: {path}")
    if not path.is_file():
        return
    data = path.read_bytes()
    v.check(data.startswith(b"\x89PNG\r\n\x1a\n"), f"Texture is not a PNG: {path}")
    if len(data) >= 24:
        width, height = struct.unpack(">II", data[16:24])
        v.equal((width, height), expected_size, f"Texture dimensions for {path.name}")


def consume_criterion(item_id: str) -> dict:
    return {
        "trigger": "minecraft:consume_item",
        "conditions": {"item": {"items": item_id}},
    }


def validate_source(v: Validator) -> None:
    json_files = sorted(RESOURCES.rglob("*.json"))
    v.check(len(json_files) >= 25, "Expected at least 25 JSON resources")
    for path in json_files:
        v.load_json(path)

    # Mod metadata and current WTFPL license.
    toml_path = RESOURCES / "META-INF" / "neoforge.mods.toml"
    v.check(toml_path.is_file(), "Missing META-INF/neoforge.mods.toml")
    raw_toml = toml_path.read_text(encoding="utf-8")
    for placeholder in (
        "mod_id", "mod_name", "mod_license", "mod_version", "mod_authors",
        "neo_version_range", "minecraft_version_range", "loader_version_range",
    ):
        v.check(f"${{{placeholder}}}" in raw_toml, f"neoforge.mods.toml should expand {placeholder}")
    for stale in ("彩蛋", "21994033", "371437113", "MITNC", "非官方同人"):
        v.check(stale not in raw_toml, f"neoforge.mods.toml still contains removed text: {stale}")

    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    v.check("DO WHAT THE FUCK YOU WANT TO PUBLIC LICENSE" in license_text, "LICENSE must be WTFPL")
    v.check("Version 2, December 2004" in license_text, "LICENSE must be WTFPL 2.0")
    v.check("0. You just DO WHAT THE FUCK YOU WANT TO." in license_text, "LICENSE must retain the WTFPL terms")
    v.check("MITNC" not in license_text, "LICENSE must not still mention MITNC")

    properties = (ROOT / "gradle.properties").read_text(encoding="utf-8")
    v.check("mod_license=WTFPL" in properties, "gradle.properties must declare WTFPL")
    v.check(f"mod_version={VERSION}" in properties, f"gradle.properties must declare version {VERSION}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    v.check(VERSION in readme, "README must mention the current version")
    for term in ("花梨酥", "花梨核", "花梨丛", "生命恢复"):
        v.check(term in readme, f"README should document {term}")
    for stale in ("彩蛋", "21994033", "371437113", "MITNC", "非官方同人"):
        v.check(stale not in readme, f"README still contains removed text: {stale}")

    # GitHub repository files kept by the project.
    for repo_file in (
        ".gitattributes",
        ".editorconfig",
        ".github/workflows/ci.yml",
        ".github/workflows/release.yml",
        ".github/ISSUE_TEMPLATE/bug_report.yml",
        ".github/ISSUE_TEMPLATE/feature_request.yml",
        ".github/PULL_REQUEST_TEMPLATE.md",
    ):
        v.check((ROOT / repo_file).is_file(), f"Missing GitHub repository file {repo_file}")
    ci_text = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    release_text = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
    v.check("runGameTestServer" in ci_text, "CI workflow must run GameTests")
    v.check("validate_resources.py" in ci_text and VERSION in ci_text, "CI workflow must validate the current jar")
    v.check("contents: write" in release_text and "softprops/action-gh-release" in release_text,
            "Release workflow must publish artifacts with release permissions")
    v.check(VERSION in release_text, "Release workflow must reference the current version")
    pr_text = (ROOT / ".github" / "PULL_REQUEST_TEMPLATE.md").read_text(encoding="utf-8")
    v.check("WTFPL 2.0" in pr_text and "MITNC" not in pr_text, "PR template must reflect WTFPL licensing")
    for template in ("ISSUE_TEMPLATE/bug_report.yml", "ISSUE_TEMPLATE/feature_request.yml", "PULL_REQUEST_TEMPLATE.md"):
        template_text = (ROOT / ".github" / template).read_text(encoding="utf-8")
        v.check("彩蛋" not in template_text and "MITNC" not in template_text and "1.0.0" not in template_text,
                f"GitHub template still contains removed wording or old version: {template}")

    # Lang files.
    langs = {}
    for locale in ("zh_cn", "en_us"):
        langs[locale] = v.load_json(RESOURCES / "assets" / MOD_ID / "lang" / f"{locale}.json")
    v.equal(set(langs["zh_cn"]), set(langs["en_us"]), "zh_cn and en_us translation key sets")
    v.equal(langs["zh_cn"].get("item.karintea.karin_fruit"), "花梨", "Chinese fruit name")
    v.equal(langs["zh_cn"].get("item.karintea.karin_tea"), "花梨茶", "Chinese tea name")
    v.equal(langs["zh_cn"].get("item.karintea.karin_pastry"), "花梨酥", "Chinese pastry name")
    v.equal(langs["zh_cn"].get("item.karintea.karin_core"), "花梨核", "Chinese core name")
    v.equal(langs["zh_cn"].get("block.karintea.karin_pear_bush"), "花梨丛", "Chinese bush block name")
    required_keys = [f"item.karintea.{item}" for item in ITEMS]
    required_keys += [
        "block.karintea.karin_pear_bush",
        "tooltip.karintea.karin_tea.effects",
    ]
    for advancement in ("root", "first_pear", "brew_tea", "pastry", "tea_party"):
        required_keys += [
            f"advancements.karintea.{advancement}.title",
            f"advancements.karintea.{advancement}.description",
        ]
    for key in required_keys:
        v.check(key in langs["zh_cn"], f"Missing zh_cn translation key {key}")
        v.check(key in langs["en_us"], f"Missing en_us translation key {key}")
    for removed in (
        "tooltip.karintea.karin_fruit.lore", "tooltip.karintea.karin_fruit.clue",
        "tooltip.karintea.karin_tea.lore", "tooltip.karintea.karin_tea.clue",
    ):
        v.check(removed not in langs["zh_cn"] and removed not in langs["en_us"],
                f"Removed easter-egg translation key is still present: {removed}")
    lang_blob = "\n".join(langs["zh_cn"].values()) + "\n" + "\n".join(langs["en_us"].values())
    for stale in ("彩蛋", "21994033", "371437113", "Easter egg"):
        v.check(stale not in lang_blob, f"Language files still contain removed text: {stale}")

    java_source = "\n".join(path.read_text(encoding="utf-8") for path in (ROOT / "src" / "main" / "java").rglob("*.java"))
    for key in sorted(set(re.findall(r'"((?:tooltip|advancements)\.karintea\.[a-z0-9_.]+)"', java_source))):
        v.check(key in langs["zh_cn"], f"Java references unknown zh_cn translation key {key}")
        v.check(key in langs["en_us"], f"Java references unknown en_us translation key {key}")

    # Item models, block models and textures.
    for item in ITEMS:
        model = v.load_json(RESOURCES / "assets" / MOD_ID / "models" / "item" / f"{item}.json")
        v.equal(model.get("parent"), "minecraft:item/generated", f"Item model parent for {item}")
        v.equal(model.get("textures", {}).get("layer0"), f"{MOD_ID}:item/{item}", f"Item model texture for {item}")
        check_texture(v, RESOURCES / "assets" / MOD_ID / "textures" / "item" / f"{item}.png", (16, 16))
    bush_state = v.load_json(RESOURCES / "assets" / MOD_ID / "blockstates" / "karin_pear_bush.json")
    for age in range(4):
        v.equal(bush_state.get("variants", {}).get(f"age={age}", {}).get("model"),
                f"karintea:block/karin_pear_bush_stage{age}", f"Bush blockstate age {age}")
        block_model = v.load_json(
            RESOURCES / "assets" / MOD_ID / "models" / "block" / f"karin_pear_bush_stage{age}.json"
        )
        v.equal(block_model.get("parent"), "minecraft:block/cross", f"Bush model parent age {age}")
        v.equal(block_model.get("textures", {}).get("cross"),
                f"karintea:block/karin_pear_bush_stage{age}", f"Bush model texture age {age}")
        check_texture(v, RESOURCES / "assets" / MOD_ID / "textures" / "block" / f"karin_pear_bush_stage{age}.png", (16, 16))
    check_texture(v, RESOURCES / "karintea_logo.png", (256, 256))
    pack = v.load_json(RESOURCES / "pack.mcmeta")
    v.equal(pack.get("pack", {}).get("pack_format"), 34, "Resource pack format for Minecraft 1.21.1")

    # Recipes.
    recipe_dir = RESOURCES / "data" / MOD_ID / "recipe"
    fruit_recipe = v.load_json(recipe_dir / "karin_fruit.json")
    v.equal(fruit_recipe.get("type"), "minecraft:crafting_shaped", "Fruit recipe type")
    v.equal(fruit_recipe.get("category"), "food", "Fruit recipe category")
    v.equal(fruit_recipe.get("pattern"), ["SA", "BP"], "Fruit recipe pattern")
    v.equal(fruit_recipe.get("result"), {"id": "karintea:karin_fruit", "count": 2}, "Fruit recipe result")
    v.equal(fruit_recipe.get("key"), {
        "S": {"item": "minecraft:sugar"},
        "A": {"item": "minecraft:apple"},
        "B": {"item": "minecraft:sweet_berries"},
        "P": {"item": "minecraft:pink_petals"},
    }, "Fruit recipe ingredients")

    tea_recipe = v.load_json(recipe_dir / "karin_tea.json")
    v.equal(tea_recipe.get("type"), "minecraft:crafting_shapeless", "Tea recipe type")
    v.equal(tea_recipe.get("category"), "food", "Tea recipe category")
    v.equal(tea_recipe.get("ingredients"),
            [{"item": "karintea:karin_fruit"}, {"item": "minecraft:glass_bottle"}, {"item": "minecraft:sugar"}],
            "Tea recipe ingredients")
    v.equal(tea_recipe.get("result"), {"id": "karintea:karin_tea", "count": 1}, "Tea recipe result")

    core_recipe = v.load_json(recipe_dir / "karin_core.json")
    v.equal(core_recipe.get("type"), "minecraft:crafting_shapeless", "Core recipe type")
    v.equal(core_recipe.get("category"), "misc", "Core recipe category")
    v.equal(core_recipe.get("ingredients"), [{"item": "karintea:karin_fruit"}], "Core recipe ingredients")
    v.equal(core_recipe.get("result"), {"id": "karintea:karin_core", "count": 1}, "Core recipe result")

    pastry_recipe = v.load_json(recipe_dir / "karin_pastry.json")
    v.equal(pastry_recipe.get("type"), "minecraft:crafting_shapeless", "Pastry recipe type")
    v.equal(pastry_recipe.get("category"), "food", "Pastry recipe category")
    v.equal(pastry_recipe.get("ingredients"),
            [{"item": "karintea:karin_fruit"}, {"item": "minecraft:sugar"}, {"item": "minecraft:wheat"}],
            "Pastry recipe ingredients")
    v.equal(pastry_recipe.get("result"), {"id": "karintea:karin_pastry", "count": 2}, "Pastry recipe result")

    # Recipe unlock advancements.
    advancement_dir = RESOURCES / "data" / MOD_ID / "advancement"
    recipe_advancements = {
        "karin_fruit": ("recipes/food/karin_fruit.json", "minecraft:recipes/root"),
        "karin_tea": ("recipes/food/karin_tea.json", "karintea:recipes/food/karin_fruit"),
        "karin_pastry": ("recipes/food/karin_pastry.json", "karintea:recipes/food/karin_fruit"),
        "karin_core": ("recipes/misc/karin_core.json", "karintea:recipes/food/karin_fruit"),
    }
    for recipe, (relative, parent) in recipe_advancements.items():
        adv = v.load_json(advancement_dir / relative)
        v.equal(adv.get("parent"), parent, f"{recipe} recipe advancement parent")
        unlock = adv.get("criteria", {}).get("has_the_recipe", {})
        v.equal(unlock.get("trigger"), "minecraft:recipe_unlocked", f"{recipe} recipe unlock trigger")
        v.equal(unlock.get("conditions", {}).get("recipe"), f"karintea:{recipe}", f"{recipe} recipe unlock target")
        v.check(f"karintea:{recipe}" in adv.get("rewards", {}).get("recipes", []),
                f"{recipe} recipe advancement must reward the recipe")

    # Main visible advancement tree.
    root = v.load_json(advancement_dir / "root.json")
    v.equal(root.get("display", {}).get("icon"), {"id": "karintea:karin_fruit"}, "Root advancement icon")
    v.equal(root.get("display", {}).get("background"),
            "minecraft:textures/gui/advancements/backgrounds/husbandry.png", "Root advancement background")
    v.equal(root.get("display", {}).get("show_toast"), False, "Root advancement toast setting")
    v.equal(root.get("criteria", {}).get("has_karin_fruit", {}).get("trigger"), "minecraft:inventory_changed",
            "Root advancement trigger")
    v.check("parent" not in root, "Root advancement must not have a parent")

    for name, item, parent in (
        ("first_pear", "karin_fruit", "karintea:root"),
        ("brew_tea", "karin_tea", "karintea:root"),
        ("pastry", "karin_pastry", "karintea:root"),
    ):
        adv = v.load_json(advancement_dir / f"{name}.json")
        v.equal(adv.get("parent"), parent, f"{name} advancement parent")
        criteria = adv.get("criteria", {})
        v.check(len(criteria) == 1, f"{name} advancement should have one criterion")
        v.equal(next(iter(criteria.values()), {}), consume_criterion(f"karintea:{item}"),
                f"{name} advancement consume criterion")
        v.equal(adv.get("display", {}).get("frame"), "task", f"{name} advancement frame")

    party = v.load_json(advancement_dir / "tea_party.json")
    v.equal(party.get("parent"), "karintea:brew_tea", "Tea party advancement parent")
    v.equal(party.get("display", {}).get("hidden"), False, "Tea party advancement is visible")
    v.equal(party.get("display", {}).get("frame"), "challenge", "Tea party advancement frame")
    v.equal(party.get("display", {}).get("icon"), {"id": "karintea:karin_tea"}, "Tea party advancement icon")
    v.equal(party.get("criteria", {}).get("ate_karin_fruit"), consume_criterion("karintea:karin_fruit"),
            "Tea party fruit criterion")
    v.equal(party.get("criteria", {}).get("drank_karin_tea"), consume_criterion("karintea:karin_tea"),
            "Tea party tea criterion")
    v.equal(party.get("requirements"), [["ate_karin_fruit"], ["drank_karin_tea"]], "Tea party requirements")
    v.equal(party.get("rewards"), {"experience": 20}, "Tea party reward")

    # Loot table and tags.
    loot = v.load_json(RESOURCES / "data" / MOD_ID / "loot_table" / "blocks" / "karin_pear_bush.json")
    v.equal(loot.get("type"), "minecraft:block", "Bush loot table type")
    entries = loot.get("pools", [{}])[0].get("entries", [])
    v.check(any(entry.get("name") == "karintea:karin_core" for entry in entries),
            "Breaking 花梨丛 must drop 花梨核")

    fox_tag = v.load_json(RESOURCES / "data" / "minecraft" / "tags" / "item" / "fox_food.json")
    v.check("karintea:karin_fruit" in fox_tag.get("values", []), "Fox food tag should include 花梨")
    fruit_tag = v.load_json(RESOURCES / "data" / "c" / "tags" / "item" / "foods" / "fruit.json")
    v.check("karintea:karin_fruit" in fruit_tag.get("values", []), "Common fruit tag should include 花梨")
    foods_tag = v.load_json(RESOURCES / "data" / "c" / "tags" / "item" / "foods.json")
    v.check({"karintea:karin_fruit", "karintea:karin_tea", "karintea:karin_pastry"}.issubset(set(foods_tag.get("values", []))),
            "Common c:foods tag should include the three foods")
    cookie_tag = v.load_json(RESOURCES / "data" / "c" / "tags" / "item" / "foods" / "cookie.json")
    v.check("karintea:karin_pastry" in cookie_tag.get("values", []), "Common cookie tag should include 花梨酥")
    compost = v.load_json(RESOURCES / "data" / "neoforge" / "data_maps" / "item" / "compostables.json")
    for item in ("karin_fruit", "karin_core", "karin_pastry"):
        v.check(f"karintea:{item}" in compost.get("values", {}), f"Compostables data map should include {item}")

    structure = RESOURCES / "data" / MOD_ID / "structure" / "empty.nbt"
    v.check(structure.is_file(), "Missing GameTest structure empty.nbt")
    if structure.is_file():
        v.check(gzip.decompress(structure.read_bytes()).startswith(b"\x0a"), "empty.nbt must start with TAG_Compound")


def validate_jar(v: Validator, jar_path: Path) -> None:
    v.check(jar_path.is_file(), f"Missing built jar: {jar_path}")
    if not jar_path.is_file():
        return
    with zipfile.ZipFile(jar_path) as jar:
        names = set(jar.namelist())
        required = {
            "META-INF/neoforge.mods.toml",
            "pack.mcmeta",
            "karintea_logo.png",
            "com/karintea/KarinTea.class",
            "com/karintea/registry/ModItems.class",
            "com/karintea/registry/ModBlocks.class",
            "com/karintea/block/KarinPearBushBlock.class",
            "com/karintea/item/KarinTeaItem.class",
            "com/karintea/item/KarinCoreItem.class",
            "com/karintea/event/ModEvents.class",
            "assets/karintea/lang/zh_cn.json",
            "assets/karintea/lang/en_us.json",
            "assets/karintea/blockstates/karin_pear_bush.json",
            "assets/karintea/textures/item/karin_fruit.png",
            "assets/karintea/textures/item/karin_tea.png",
            "assets/karintea/textures/item/karin_pastry.png",
            "assets/karintea/textures/item/karin_core.png",
            "assets/karintea/textures/block/karin_pear_bush_stage0.png",
            "assets/karintea/textures/block/karin_pear_bush_stage1.png",
            "assets/karintea/textures/block/karin_pear_bush_stage2.png",
            "assets/karintea/textures/block/karin_pear_bush_stage3.png",
            "data/karintea/recipe/karin_fruit.json",
            "data/karintea/recipe/karin_tea.json",
            "data/karintea/recipe/karin_pastry.json",
            "data/karintea/recipe/karin_core.json",
            "data/karintea/advancement/root.json",
            "data/karintea/advancement/first_pear.json",
            "data/karintea/advancement/brew_tea.json",
            "data/karintea/advancement/pastry.json",
            "data/karintea/advancement/tea_party.json",
            "data/karintea/advancement/recipes/food/karin_fruit.json",
            "data/karintea/advancement/recipes/food/karin_tea.json",
            "data/karintea/advancement/recipes/food/karin_pastry.json",
            "data/karintea/advancement/recipes/misc/karin_core.json",
            "data/karintea/loot_table/blocks/karin_pear_bush.json",
            "data/minecraft/tags/item/fox_food.json",
            "data/c/tags/item/foods.json",
            "data/c/tags/item/foods/fruit.json",
            "data/c/tags/item/foods/cookie.json",
            "data/neoforge/data_maps/item/compostables.json",
        }
        for item in ITEMS:
            required.add(f"assets/karintea/models/item/{item}.json")
        for age in range(4):
            required.add(f"assets/karintea/models/block/karin_pear_bush_stage{age}.json")
        for entry in sorted(required):
            v.check(entry in names, f"Release jar is missing {entry}")
        forbidden = [
            name for name in names
            if name.startswith("com/karintea/gametest/") or name.startswith("data/karintea/structure/")
        ]
        v.check(not forbidden, f"Release jar must not contain development-only files: {forbidden}")
        for name in names:
            if name.endswith(".json"):
                try:
                    json.loads(jar.read(name).decode("utf-8"))
                except Exception as exc:
                    v.errors.append(f"Jar contains invalid JSON {name}: {exc}")
                v.checks += 1

        mods_toml = jar.read("META-INF/neoforge.mods.toml").decode("utf-8")
        v.check("${" not in mods_toml, "Release neoforge.mods.toml still contains unexpanded placeholders")
        v.check('modId = "karintea"' in mods_toml, "Release metadata modId")
        v.check(f'version = "{VERSION}"' in mods_toml, "Release metadata version")
        v.check('logoFile = "karintea_logo.png"' in mods_toml, "Release metadata logo")
        v.check('license = "WTFPL"' in mods_toml, "Release metadata license must be WTFPL")
        for stale in ("彩蛋", "21994033", "371437113", "MITNC"):
            v.check(stale not in mods_toml, f"Release metadata still contains removed text: {stale}")
        if tomllib is not None:
            parsed = tomllib.loads(mods_toml)
            v.equal(parsed.get("license"), "WTFPL", "Parsed release license")
            mods = parsed.get("mods", [])
            v.check(len(mods) == 1 and mods[0].get("modId") == MOD_ID, "Parsed mods array")
            deps = parsed.get("dependencies", {}).get(MOD_ID, [])
            dep_ids = {dep.get("modId") for dep in deps}
            v.check({"neoforge", "minecraft"}.issubset(dep_ids), "Release metadata dependencies")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--jar", type=Path, default=DEFAULT_JAR)
    args = parser.parse_args()

    v = Validator()
    validate_source(v)
    if args.jar.exists():
        validate_jar(v, args.jar)
    else:
        print(f"[skip] Built jar not found yet: {args.jar}")

    if v.errors:
        print(f"FAILED: {len(v.errors)} problem(s) across {v.checks} checks")
        for error in v.errors:
            print(f" - {error}")
        return 1
    print(f"OK: {v.checks} resource and packaging checks passed")
    if args.jar.exists():
        print(f"Checked jar: {args.jar.relative_to(ROOT) if args.jar.is_relative_to(ROOT) else args.jar}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
