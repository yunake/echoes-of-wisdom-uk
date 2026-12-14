import struct


def patch(data):
    b = bytearray(data)
    idx = b.rindex(b"CMAP")
    assert len(b) == idx + struct.unpack_from("<I", b, idx + 4)[0]
    lookup = {}
    for pos in range(b.index(b"CMAP"), idx):
        if b[pos : pos + 4] != b"CMAP":
            continue
        a, z, method = struct.unpack_from("<III", b, pos + 8)
        assert method == 1
        for j, g in enumerate(struct.unpack_from(f"<{z - a + 1}H", b, pos + 24)):
            if g != 65535:
                lookup[chr(a + j)] = g
    table = {chr(c): g for c, g in struct.iter_unpack("<II", b[idx + 28 :])}
    lookup.update(table)
    for target, source in zip("іІїЇґҐєЄ’", "iIïIгГеЕ'"):
        if source in lookup:
            table[target] = lookup[source]
        else:
            print("missing", target)
    b[idx + 24 :] = struct.pack("<I", len(table)) + b"".join(
        struct.pack("<II", ord(c), g) for c, g in sorted(table.items())
    )
    struct.pack_into("<I", b, idx + 4, len(b) - idx)
    struct.pack_into("<I", b, 12, len(b))
    return b
