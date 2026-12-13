import struct
import tempfile
import unittest
import zipfile
from pathlib import Path

import build


class TestMod(unittest.TestCase):
    def test_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "Ukrainian.zip"
            build.build(path)
            first = path.read_bytes()
            build.build(path)
            self.assertEqual(first, path.read_bytes())
            with zipfile.ZipFile(path) as archive:
                self.assertEqual(archive.namelist(),
                                 [build.PREFIX + f + ".msbt" for f in build.FILES])
                for name in build.FILES:
                    data = archive.read(build.PREFIX + name + ".msbt")
                    self.assertEqual(len(data) % 16, 0)
                    self.assertEqual(struct.unpack_from("<I", data, 18)[0], len(data))
                    pos = 32
                    for _ in range(struct.unpack_from("<H", data, 14)[0]):
                        size = struct.unpack_from("<I", data, pos + 4)[0]
                        if data[pos:pos+4] == b"TXT2":
                            text = data[pos+16:pos+16+size]
                            break
                        pos += 16 + ((size + 15) // 16) * 16
                    else:
                        self.fail("Missing TXT2")
                    count = struct.unpack_from("<I", text)[0]
                    offsets = [*struct.unpack_from(f"<{count}I", text, 4), len(text)]
                    entries = build.read("layout", name)["entries"]
                    self.assertEqual(count, len(entries))
                    strings = build.read("translations", name)
                    for i, key in enumerate(entries):
                        expected = (strings[key].encode() + b"\0" if isinstance(key, str)
                                    else bytes.fromhex(key["fixed"]))
                        self.assertEqual(text[offsets[i]:offsets[i+1]], expected)

    def test_invalid(self):
        layout = build.read("layout", "Title")
        for bad in ("", "abc\0", "\x0e"):
            strings = build.read("translations", "Title")
            strings[next(iter(strings))] = bad
            with self.assertRaises(ValueError):
                build.compile_msbt(layout, strings)
        with self.assertRaises(ValueError):
            build.compile_msbt(layout, {})
