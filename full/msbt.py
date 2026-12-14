import itertools
import struct


def rows(b):
    t = b.index(b"TXT2") + 16

    def u(i):
        return struct.unpack_from("<I", b, i)[0]

    a = [u(t + 4 + 4 * j) for j in range(u(t))] + [u(t - 12)]
    return [b[t + x : t + y] for x, y in itertools.pairwise(a)]


def split(v):
    assert v[-1] == 0
    i = 0
    p = 0
    while i < len(v) - 1:
        if v[i] in (14, 15):
            yield v[p:i].decode()
            p = i + (
                7 + int.from_bytes(v[i + 5 : i + 7], "little") if v[i] == 14 else 5
            )
            yield v[i:p]
            i = p
        else:
            i += 1
    yield v[p:-1].decode()


def make(b, values):
    i = b.index(b"TXT2") + 16
    out = bytearray(b[:i])
    out.extend(struct.pack("<I", len(values)) + bytes(len(values) * 4))
    for j, v in enumerate(values):
        struct.pack_into("<I", out, i + 4 + 4 * j, len(out) - i)
        out.extend(v)
    struct.pack_into("<I", out, i - 12, len(out) - i)
    out.extend(b"\xab" * (-len(out) % 16))
    struct.pack_into("<I", out, 18, len(out))
    assert rows(out) == values
    return out
