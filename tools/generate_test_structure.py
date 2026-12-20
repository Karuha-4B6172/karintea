#!/usr/bin/env python3
"""Write the tiny empty structure used by the NeoForge GameTestServer run."""

from __future__ import annotations

import gzip
import struct
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "src" / "main" / "resources" / "data" / "karintea" / "structure" / "empty.nbt"

TAG_END = 0
TAG_INT = 3
TAG_STRING = 8
TAG_LIST = 9
TAG_COMPOUND = 10


def tag_string(name: str, value: str) -> bytes:
    encoded = value.encode("utf-8")
    return bytes([TAG_STRING]) + struct.pack(">H", len(name)) + name.encode("utf-8") + struct.pack(">H", len(encoded)) + encoded


def tag_int(name: str, value: int) -> bytes:
    return bytes([TAG_INT]) + struct.pack(">H", len(name)) + name.encode("utf-8") + struct.pack(">i", value)


def tag_list(name: str, element_type: int, payloads: list[bytes]) -> bytes:
    return (
        bytes([TAG_LIST])
        + struct.pack(">H", len(name))
        + name.encode("utf-8")
        + bytes([element_type])
        + struct.pack(">i", len(payloads))
        + b"".join(payloads)
    )


def named_compound(name: str, payload: bytes) -> bytes:
    return bytes([TAG_COMPOUND]) + struct.pack(">H", len(name)) + name.encode("utf-8") + payload + bytes([TAG_END])


def main() -> None:
    # StructureTemplate format for Minecraft 1.21.1 (data version 3955): a 3x3x3 box of air.
    palette_entry = tag_string("Name", "minecraft:air") + bytes([TAG_END])
    root = (
        tag_int("DataVersion", 3955)
        + tag_list("size", TAG_INT, [struct.pack(">i", 3), struct.pack(">i", 3), struct.pack(">i", 3)])
        + tag_list("palette", TAG_COMPOUND, [palette_entry])
        + tag_list("blocks", TAG_COMPOUND, [])
        + tag_list("entities", TAG_COMPOUND, [])
    )
    data = named_compound("", root)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_bytes(gzip.compress(data, mtime=0))
    print(f"Wrote {OUTPUT.relative_to(ROOT)} ({OUTPUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
