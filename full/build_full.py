"""Validate a translation or apply it locally to the matching game dump."""

import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

import fonts
import msbt

ROOT = Path(__file__).resolve().parent
MESSAGES = Path("regionUS/USen/message")
FONT_DIR = Path("regionEU/common/ui")


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("Duplicate key")
    return dict(pairs)


def read(path):
    return json.loads(path.read_text("utf-8"), object_pairs_hook=unique)


def validate():
    manifest = read(ROOT / "manifest.json")
    paths = {
        p.relative_to(ROOT / "text").with_suffix("").as_posix()
        for p in (ROOT / "text").rglob("*.json")
    }
    if paths != set(manifest):
        raise ValueError(paths ^ set(manifest))
    for name, spec in manifest.items():
        edits = read(ROOT / "text" / (name + ".json"))
        if edits.keys() != spec["parts"].keys():
            raise ValueError(name)
        for index, parts in edits.items():
            text = "".join(parts)
            if (
                not isinstance(parts, list)
                or len(parts) != spec["parts"][index]
                or not text.strip()
                or re.search(r"[\x00-\x09\x0b-\x1f]", text)
                or re.findall("[\ue000-\uf8ff]", text) != spec["icons"].get(index, [])
            ):
                raise ValueError(f"Invalid message {name} #{index}")
    return manifest


def translate(source, edits):
    values = msbt.rows(source)
    for index, parts in edits.items():
        i = int(index)
        codes = list(msbt.split(values[i]))[1::2]
        if len(parts) != len(codes) + 1:
            raise ValueError(index)
        values[i] = (
            b"".join(t.encode() + code for t, code in zip(parts, codes + [b""])) + b"\0"
        )
        if list(msbt.split(values[i]))[1::2] != codes:
            raise ValueError(f"Control mismatch in {index}")
    result = msbt.make(source, values)
    if msbt.rows(result) != values:
        raise ValueError("Message round trip failed")
    return result


def build(romfs, output, manifest):
    files = {}
    for name, spec in manifest.items():
        path = MESSAGES / (name + ".msbt")
        data = (romfs / path).read_bytes()
        if hashlib.sha256(data).hexdigest() != spec["sha256"]:
            raise ValueError(f"Expected US English v196608 data for {path}")
        files[path] = translate(data, read(ROOT / "text" / (name + ".json")))
    for name in ("Location", "Heading", "Boss"):
        # The dedicated European boss font lacks several Cyrillic letters.
        src = "Heading" if name == "Boss" else name
        files[Path("regionUS/common/ui") / (name + ".bffnt")] = fonts.patch(
            (romfs / FONT_DIR / (src + ".bffnt")).read_bytes()
        )
    with zipfile.ZipFile(output, "w") as archive:
        for path, data in sorted(files.items()):
            info = zipfile.ZipInfo("Ukrainian/romfs/" + path.as_posix())
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--romfs", type=Path, help="Extracted base + v196608 RomFS")
    parser.add_argument("--output", type=Path, default=Path("Ukrainian-Full.zip"))
    args = parser.parse_args()
    manifest = validate()
    print(sum(len(s["parts"]) for s in manifest.values()), "messages validated")
    if args.romfs:
        build(args.romfs, args.output, manifest)
        print(args.output)
