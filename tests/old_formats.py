#!/usr/bin/env python3
"""Make files in the older formats gzip can still read: old_formats.py FOLDER.

Few systems have the compress command, so this has its own LZW encoder. FOLDER gets text.Z and
others with fewer bits per code and with table resets, and some zip archives.
"""
import os
import random
import struct
import sys
import zipfile
import zlib


def lzw(data, most=16, blocks=True, reset_at=None):
    """What `compress -b most` writes. With `reset_at`, the table starts over after so many codes."""
    out = bytearray(b"\x1f\x9d" + bytes([most | (0x80 if blocks else 0)]))
    group, bits, count, width = 0, 0, 0, 9
    first = 257 if blocks else 256

    def put(code):
        nonlocal group, bits, count
        group |= code << bits
        bits += width
        count += 1
        if count == 8:
            flush(False)

    def flush(end):
        # Codes come in groups of eight, padded when the width changes.
        nonlocal group, bits, count
        size = (bits + 7) // 8 if end else (width if count else 0)
        out.extend(group.to_bytes(size, "little"))
        group, bits, count = 0, 0, 0

    table, following, word, codes = {bytes([i]): i for i in range(256)}, first, b"", 0
    for byte in data:
        longer = word + bytes([byte])
        if longer in table:
            word = longer
            continue
        put(table[word])
        codes += 1
        word = bytes([byte])
        if following < 1 << most:
            table[longer] = following
            following += 1
            # The reader is one entry behind.
            if following > 1 << width and width < most:
                flush(False)
                width += 1
        if reset_at and codes % reset_at == 0:
            put(256)
            flush(False)
            table, following, width = {bytes([i]): i for i in range(256)}, first, 9
    if word:
        put(table[word])
    flush(True)
    return bytes(out)


def main():
    folder = sys.argv[1]
    pick = random.Random(1)
    words = [bytes(pick.choices(b"etaoinshrdlu", k=pick.randint(2, 9))) for _ in range(3000)]
    text = b" ".join(pick.choices(words, k=60000))

    def save(name, data):
        with open(os.path.join(folder, name), "wb") as f:
            f.write(data)
    save("old", text)
    save("old.Z", lzw(text))
    save("bits12.Z", lzw(text, 12))
    save("bits10.Z", lzw(text[:50000], 10))
    save("plain.Z", lzw(text, 14, blocks=False))
    save("resets.Z", lzw(text, 13, reset_at=20000))
    save("runs.Z", lzw(b"a" * 100000 + text[:100] + b"b" * 5000))
    save("nothing.Z", lzw(b""))
    save("short.Z", lzw(text)[:40001])
    save("wrong.Z", lzw(text)[:5000] + bytes(pick.choices(range(256), k=3000)))
    for name, method, members in (("deflated.zip", zipfile.ZIP_DEFLATED, 1), ("stored.zip", zipfile.ZIP_STORED, 1),
                                  ("two.zip", zipfile.ZIP_DEFLATED, 2), ("bzip2.zip", zipfile.ZIP_BZIP2, 1)):
        with zipfile.ZipFile(os.path.join(folder, name), "w", method) as z:
            for i in range(members):
                z.writestr(zipfile.ZipInfo(f"dir/member{i}", (2001, 2, 3, 4, 5, 6)), text, method)
    # A member written to a pipe has its sizes after its data.
    packer = zlib.compressobj(6, zlib.DEFLATED, -15)
    packed = packer.compress(text) + packer.flush()
    head = b"PK\3\4" + struct.pack("<HHHHHIIIHH", 20, 8, 8, 0, 33, 0, 0, 0, 4, 0) + b"pipe"
    sizes = struct.pack("<III", zlib.crc32(text), len(packed), len(text))
    save("piped.zip", head + packed + b"PK\7\x08" + sizes + b"PK\1\2")
    save("piped2.zip", head + packed + sizes + b"PK\1\2")
    data = open(os.path.join(folder, "deflated.zip"), "rb").read()
    save("badcrc.zip", data[:14] + b"XXXX" + data[18:])
    save("cut.zip", data[:20000])


main()
