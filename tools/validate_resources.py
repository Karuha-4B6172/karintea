#!/usr/bin/env python3
"""Static validation for Karin Tea resources and, when present, the built mod jar.

Usage:
    python tools/validate_resources.py
    python tools/validate_resources.py --jar build/libs/karintea-1.21.1-1.0.0.jar
"""

from __future__ import annotations

import argparse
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
ITEMS = ("karin_fruit", "karin_tea")
DEFAULT_JAR = ROOT / "build" / "libs" / "karintea-1.21.1-1.0.0.jar"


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
            self.errors.append(f"Invalid JSON {path.relative_to(base) if path.is_relative_to(base) else path}: {exc}")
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


def validate_source(v: Validator) -> None:
    # Every JSON file under resources must parse.
    json_files = sorted(RESOURCES.rglob("*.json"))
    v.check(len(json_files) >= 11, "Expected at least 11 JSON resources")
    for path in json_files:
        v.load_json(path)

    # Mod metadata.
    toml_path = RESOURCES / "META-INF" / "neoforge.mods.toml"
    v.check(toml_path.is_file(), "Missing META-INF/neoforge.mods.toml")
    raw_toml = toml_path.read_text(encoding="utf-8")
    for placeholder in ("mod_id", "mod_name", "mod_version", "neo_version_range", "minecraft_version_range", "loader_version_range"):
        v.check(f"${{{placeholder}}}" in raw_toml, f"neoforge.mods.toml should expand {placeholder}")
    v.check("21994033" in raw_toml and "371437113" in raw_toml, "Mod credits must keep the two easter-egg references")
    v.check("非官方" in raw_toml, "Mod metadata must identify the project as unofficial")

    # MITNC-1.0 license and GitHub repository readiness.
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    v.check(license_text.startswith("MIT + NO CLAUDE License (MITNC-1.0)\n"), "LICENSE must use the official MITNC-1.0 text")
    v.check("SPDX-License-Identifier: LicenseRef-MITNC-1.0" in license_text, "LICENSE must declare LicenseRef-MITNC-1.0")
    v.check("Copyright (c) 2026 Karin Tea Project" in license_text, "LICENSE must name the project copyright holder")
    v.check("2. NO CLAUDE EXCLUSION AND RESERVATION OF RIGHTS." in license_text, "LICENSE must retain MITNC Section 2")
    v.check("3. DISCLAIMER." in license_text, "LICENSE must retain the MITNC disclaimer")
    properties = (ROOT / "gradle.properties").read_text(encoding="utf-8")
    v.check("mod_license=LicenseRef-MITNC-1.0" in properties, "gradle.properties must declare the MITNC SPDX reference")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    v.check("MITNC-1.0" in readme, "README must name the MITNC-1.0 license")
    v.check("https://github.com/the-shop/mitnc" in readme, "README must link to the upstream MITNC license")
    v.check("source-available" in readme, "README must describe MITNC as source-available")
    for repo_file in (
        ".gitattributes",
        ".editorconfig",
        "CONTRIBUTING.md",
        "CHANGELOG.md",
        "docs/PUBLISHING.md",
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
    v.check("validate_resources.py" in ci_text, "CI workflow must validate resources")
    v.check("contents: write" in release_text and "softprops/action-gh-release" in release_text,
            "Release workflow must publish artifacts with release permissions")

    # Lang files: identical key sets and expected content.
    langs = {}
    for locale in ("zh_cn", "en_us"):
        langs[locale] = v.load_json(RESOURCES / "assets" / MOD_ID / "lang" / f"{locale}.json")
    v.equal(set(langs["zh_cn"]), set(langs["en_us"]), "zh_cn and en_us translation key sets")
    v.equal(langs["zh_cn"].get("item.karintea.karin_fruit"), "花梨", "Chinese fruit name")
    v.equal(langs["zh_cn"].get("item.karintea.karin_tea"), "花梨茶", "Chinese tea name")
    for item in ITEMS:
        v.check(f"item.karintea.{item}" in langs["zh_cn"], f"Missing item name for {item}")
        v.check(f"tooltip.karintea.{item}.lore" in langs["zh_cn"], f"Missing lore tooltip for {item}")
        v.check(f"tooltip.karintea.{item}.clue" in langs["zh_cn"], f"Missing clue tooltip for {item}")
    v.check("21994033" in langs["zh_cn"].get("tooltip.karintea.karin_fruit.clue", ""), "Fruit clue must contain the Bilibili UID")
    v.check("371437113" in langs["zh_cn"].get("tooltip.karintea.karin_tea.clue", ""), "Tea clue must contain the QQ number")
    for key in ("advancements.karintea.tea_party.title", "advancements.karintea.tea_party.description"):
        v.check(key in langs["zh_cn"], f"Missing advancement translation {key}")

    # Any translation keys mentioned in Java should exist in both locales.
    java_source = "\n".join(path.read_text(encoding="utf-8") for path in (ROOT / "src" / "main" / "java").rglob("*.java"))
    for key in sorted(set(re.findall(r'"((?:tooltip|advancements)\.karintea\.[a-z0-9_.]+)"', java_source))):
        v.check(key in langs["zh_cn"], f"Java references unknown zh_cn translation key {key}")
        v.check(key in langs["en_us"], f"Java references unknown en_us translation key {key}")

    # Item models and textures.
    for item in ITEMS:
        model_path = RESOURCES / "assets" / MOD_ID / "models" / "item" / f"{item}.json"
        model = v.load_json(model_path)
        v.equal(model.get("parent"), "minecraft:item/generated", f"Item model parent for {item}")
        v.equal(model.get("textures", {}).get("layer0"), f"{MOD_ID}:item/{item}", f"Item model texture for {item}")
        check_texture(v, RESOURCES / "assets" / MOD_ID / "textures" / "item" / f"{item}.png", (16, 16))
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
    expected_keys = {
        "S": {"item": "minecraft:sugar"},
        "A": {"item": "minecraft:apple"},
        "B": {"item": "minecraft:sweet_berries"},
        "P": {"item": "minecraft:pink_petals"},
    }
    v.equal(fruit_recipe.get("key"), expected_keys, "Fruit recipe ingredients")
    tea_recipe = v.load_json(recipe_dir / "karin_tea.json")
    v.equal(tea_recipe.get("type"), "minecraft:crafting_shapeless", "Tea recipe type")
    v.equal(tea_recipe.get("category"), "food", "Tea recipe category")
    v.equal(
        tea_recipe.get("ingredients"),
        [{"item": "karintea:karin_fruit"}, {"item": "minecraft:glass_bottle"}, {"item": "minecraft:sugar"}],
        "Tea recipe ingredients",
    )
    v.equal(tea_recipe.get("result"), {"id": "karintea:karin_tea", "count": 1}, "Tea recipe result")

    # Recipe unlock advancements.
    advancement_dir = RESOURCES / "data" / MOD_ID / "advancement"
    for item in ITEMS:
        adv = v.load_json(advancement_dir / "recipes" / "food" / f"{item}.json")
        criteria = adv.get("criteria", {})
        v.check("has_the_recipe" in criteria, f"{item} recipe advancement lacks has_the_recipe")
        v.equal(criteria.get("has_the_recipe", {}).get("trigger"), "minecraft:recipe_unlocked", f"{item} recipe unlock trigger")
        v.equal(criteria.get("has_the_recipe", {}).get("conditions", {}).get("recipe"), f"karintea:{item}", f"{item} recipe unlock target")
        v.check(f"karintea:{item}" in adv.get("rewards", {}).get("recipes", []), f"{item} recipe advancement must reward the recipe")
    fruit_adv = v.load_json(advancement_dir / "recipes" / "food" / "karin_fruit.json")
    tea_adv = v.load_json(advancement_dir / "recipes" / "food" / "karin_tea.json")
    v.equal(fruit_adv.get("parent"), "minecraft:recipes/root", "Fruit recipe advancement parent")
    v.equal(tea_adv.get("parent"), "karintea:recipes/food/karin_fruit", "Tea recipe advancement parent")

    # Hidden challenge advancement.
    party = v.load_json(advancement_dir / "tea_party.json")
    v.equal(party.get("parent"), "minecraft:husbandry/root", "Tea party advancement parent")
    v.equal(party.get("display", {}).get("hidden"), True, "Tea party advancement must be hidden")
    v.equal(party.get("display", {}).get("frame"), "challenge", "Tea party advancement frame")
    v.equal(party.get("display", {}).get("icon"), {"id": "karintea:karin_tea"}, "Tea party advancement icon")
    v.equal(party.get("display", {}).get("title"), {"translate": "advancements.karintea.tea_party.title"}, "Tea party title key")
    v.equal(party.get("display", {}).get("description"), {"translate": "advancements.karintea.tea_party.description"}, "Tea party description key")
    v.equal(
        party.get("criteria", {}).get("ate_karin_fruit"),
        {"trigger": "minecraft:consume_item", "conditions": {"item": {"items": "karintea:karin_fruit"}}},
        "Tea party fruit criterion",
    )
    v.equal(
        party.get("criteria", {}).get("drank_karin_tea"),
        {"trigger": "minecraft:consume_item", "conditions": {"item": {"items": "karintea:karin_tea"}}},
        "Tea party tea criterion",
    )
    v.equal(party.get("requirements"), [["ate_karin_fruit"], ["drank_karin_tea"]], "Tea party requires both items")
    v.equal(party.get("rewards"), {"experience": 20}, "Tea party reward")

    # Vanilla / common tags.
    fox_tag = v.load_json(RESOURCES / "data" / "minecraft" / "tags" / "item" / "fox_food.json")
    v.check("karintea:karin_fruit" in fox_tag.get("values", []), "Fox food tag should include 花梨")
    fruit_tag = v.load_json(RESOURCES / "data" / "c" / "tags" / "item" / "foods" / "fruit.json")
    v.check("karintea:karin_fruit" in fruit_tag.get("values", []), "Common fruit food tag should include 花梨")

    # Test structure is gzip-compressed NBT with a compound root.
    structure = RESOURCES / "data" / MOD_ID / "structure" / "empty.nbt"
    v.check(structure.is_file(), "Missing GameTest structure empty.nbt")
    if structure.is_file():
        import gzip

        payload = gzip.decompress(structure.read_bytes())
        v.check(payload.startswith(b"\x0a"), "empty.nbt must start with a TAG_Compound")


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
            "com/karintea/item/KarinTeaItem.class",
            "com/karintea/event/ModEvents.class",
            "assets/karintea/lang/zh_cn.json",
            "assets/karintea/lang/en_us.json",
            "assets/karintea/models/item/karin_fruit.json",
            "assets/karintea/models/item/karin_tea.json",
            "assets/karintea/textures/item/karin_fruit.png",
            "assets/karintea/textures/item/karin_tea.png",
            "data/karintea/recipe/karin_fruit.json",
            "data/karintea/recipe/karin_tea.json",
            "data/karintea/advancement/tea_party.json",
            "data/karintea/advancement/recipes/food/karin_fruit.json",
            "data/karintea/advancement/recipes/food/karin_tea.json",
            "data/minecraft/tags/item/fox_food.json",
            "data/c/tags/item/foods/fruit.json",
        }
        for entry in sorted(required):
            v.check(entry in names, f"Release jar is missing {entry}")
        forbidden = [name for name in names if name.startswith("com/karintea/gametest/") or name == "data/karintea/structure/empty.nbt"]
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
        v.check('version = "1.0.0"' in mods_toml, "Release metadata version")
        v.check('logoFile = "karintea_logo.png"' in mods_toml, "Release metadata logo")
        v.check('license = "LicenseRef-MITNC-1.0"' in mods_toml, "Release metadata license must be LicenseRef-MITNC-1.0")
        if tomllib is not None:
            parsed = tomllib.loads(mods_toml)
            v.equal(parsed.get("license"), "LicenseRef-MITNC-1.0", "Parsed release license")
            mods = parsed.get("mods", [])
            v.check(len(mods) == 1 and mods[0].get("modId") == MOD_ID, "Parsed mods array")
            deps = parsed.get("dependencies", {}).get(MOD_ID, [])
            dep_ids = {dep.get("modId") for dep in deps}
            v.check({"neoforge", "minecraft"}.issubset(dep_ids), "Release metadata dependencies")
        v.check(not any(name.startswith("com/karintea/gametest/") for name in names), "Game tests leaked into release jar")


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
