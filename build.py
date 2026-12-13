"""Build a reproducible Peanuts Native overlay with Python 3.10+."""
import hashlib
import json
from pathlib import Path
import struct
import zipfile

ROOT = Path(__file__).resolve().parent
PREFIX = "Ukrainian/romfs/regionUS/USen/message/ui/"
FILES = ("Dialog", "GameOver", "Operation", "SystemMenu", "Title")


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return dict(pairs)


def read(folder, name):
    return json.loads((ROOT / folder / (name + ".json")).read_text("utf-8"),
                      object_pairs_hook=unique)


def compile_msbt(layout, strings):
    header = bytearray.fromhex(layout["header"])
    if header[:10] != b"MsgStdBn\xff\xfe" or header[-16:-12] != b"TXT2":
        raise ValueError("Invalid MSBT template")
    entries = layout["entries"]
    keys = [key for key in entries if isinstance(key, str)]
    if set(keys) != strings.keys() or len(keys) != len(strings):
        raise ValueError(f"Label mismatch: {set(keys) ^ strings.keys()}")
    body = bytearray(4 + 4 * len(entries))
    struct.pack_into("<I", body, 0, len(entries))
    for index, entry in enumerate(entries):
        struct.pack_into("<I", body, 4 + 4 * index, len(body))
        if isinstance(entry, str):
            text = strings[entry]
            if not text.strip() or any(ord(c) < 32 and c != "\n" for c in text):
                raise ValueError(f"Invalid text for {entry}")
            body.extend(text.encode("utf-8") + b"\0")
        else:
            body.extend(bytes.fromhex(entry["fixed"]))
    struct.pack_into("<I", header, len(header) - 12, len(body))
    data = header + body + b"\xab" * (-len(body) % 16)
    struct.pack_into("<I", data, 18, len(data))
    return bytes(data)


def build(target):
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w") as archive:
        for name in FILES:
            data = compile_msbt(read("layout", name), read("translations", name))
            info = zipfile.ZipInfo(PREFIX + name + ".msbt")
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    target.with_suffix(".zip.sha256").write_text(f"{digest}  {target.name}\n", "ascii")


if __name__ == "__main__":
    build(ROOT / "dist/Ukrainian.zip")
