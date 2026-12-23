#!/usr/bin/env python3
"""Time whole commands on one file: commands.py [--rounds N] FILE.

Every tool reads FILE and writes to a file in memory. Tools take turns within each round, so a slow
spell on a shared machine hits all of them; the best round counts. For decompression all tools read
the same file, made by GNU gzip or zstd, and what they write is compared with FILE. Prints Markdown
tables and writes the numbers to commands.json. BGZIP and ZSTD name the programs to use.
"""
import filecmp
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

BGZIP = os.environ.get("BGZIP", "build/bgzip")
ZSTD = os.environ.get("ZSTD", "bench/rivals/zstd")
GZIP_LEVELS = (1, 6, 9)
ZSTD_LEVELS = (1, 3, 9)


def compressors():
    """(format, level, threads, tool, command)"""
    for n in GZIP_LEVELS:
        yield "gzip", n, "1", "GNU gzip", ["gzip", "-c", f"-{n}"]
        yield "gzip", n, "1", "pigz", ["pigz", "-c", "-p", "1", f"-{n}"]
        yield "gzip", n, "1", "bgzip", [BGZIP, "-c", "-p", "1", f"-{n}"]
        yield "gzip", n, "all", "pigz", ["pigz", "-c", f"-{n}"]
        yield "gzip", n, "all", "bgzip", [BGZIP, "-c", f"-{n}"]
    for n in ZSTD_LEVELS:
        yield "zstd", n, "1", "zstd", [ZSTD, "-qc", "--single-thread", f"-{n}"]
        yield "zstd", n, "1", "bgzip", [BGZIP, "-zc", "-p", "1", f"-{n}"]
        yield "zstd", n, "all", "zstd", [ZSTD, "-qc", "-T0", f"-{n}"]
        yield "zstd", n, "all", "bgzip", [BGZIP, "-zc", f"-{n}"]


def decompressors():
    """(format, level, tool, command)"""
    yield "gzip", 6, "GNU gzip", ["gzip", "-dc"]
    yield "gzip", 6, "pigz", ["pigz", "-dc"]
    yield "gzip", 6, "bgzip", [BGZIP, "-dc"]
    yield "zstd", 3, "zstd", [ZSTD, "-qdc"]
    yield "zstd", 3, "bgzip", [BGZIP, "-dc"]


def run(command, source, target):
    with open(source, "rb") as i, open(target, "wb") as o:
        start = time.perf_counter()
        subprocess.run(command, stdin=i, stdout=o, check=True)
        return time.perf_counter() - start


def version(command):
    out = subprocess.run(command, capture_output=True, text=True)
    return (out.stdout or out.stderr).splitlines()[0].strip("* ")


def main():
    args = sys.argv[1:]
    rounds = 3
    if args[0] == "--rounds":
        rounds = int(args[1])
        args = args[2:]
    file = args[0]
    size = os.path.getsize(file)
    seconds, sizes = {}, {}
    memory = "/dev/shm" if os.path.isdir("/dev/shm") else None
    with tempfile.TemporaryDirectory(dir=memory) as tmp:
        source, packed, out = (os.path.join(tmp, name) for name in ("source", "packed", "out"))
        shutil.copyfile(file, source)
        run(["gzip", "-c", "-6"], source, os.path.join(tmp, "gzip"))
        run([ZSTD, "-qc", "-3"], source, os.path.join(tmp, "zstd"))
        for _ in range(rounds):
            for *key, command in compressors():
                key = ("pack", *key)
                seconds[key] = min(run(command, source, packed), seconds.get(key, 1e9))
                sizes[key] = os.path.getsize(packed)
            for form, level, tool, command in decompressors():
                key = ("unpack", form, level, "", tool)
                seconds[key] = min(run(command, os.path.join(tmp, form), out), seconds.get(key, 1e9))
                assert filecmp.cmp(source, out, shallow=False), f"{tool} got {form} wrong"
    rows = [dict(zip(("task", "format", "level", "threads", "tool"), key), mb_s=size / 1e6 / s, size=sizes.get(key))
            for key, s in seconds.items()]
    with open("commands.json", "w") as f:
        json.dump({"cpus": os.cpu_count(), "file_size": size, "rows": rows}, f, indent=1)

    print(f"{os.cpu_count()} CPUs; {version(['gzip', '--version'])}, {version(['pigz', '--version'])}, "
          f"{version([ZSTD, '--version'])}, {version([BGZIP, '--version'])}\n")
    for form, first in (("gzip", "GNU gzip"), ("zstd", "zstd")):
        print(f"| {form} | threads | tool | size | MB/s | |\n|---|---|---|---:|---:|---:|")
        for r in (r for r in rows if r["format"] == form):
            base = next(b for b in rows if (b["task"], b["format"], b["level"], b["tool"]) == (r["task"], form, r["level"], first))
            what = f"-{r['level']}" if r["task"] == "pack" else "-d"
            shown = f"{r['size']:,}" if r["size"] else ""
            print(f"| {what} | {r['threads']} | {r['tool']} | {shown} | {r['mb_s']:.0f} | {r['mb_s'] / base['mb_s']:.2f}× |")
        print()


main()
