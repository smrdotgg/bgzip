#!/usr/bin/env python3
"""Time whole commands on one file: commands.py [--rounds N] [--only TASK] [--also NAME=PATH]... FILE.

Every tool reads FILE and writes to a file in memory. Tools take turns within each round, so a slow
spell on a shared machine hits all of them; the best round counts. What takes longer than SLOW seconds
only runs once. For decompression all tools read
the same file, made by GNU gzip or zstd, and what they write is compared with FILE. What they compress
is uncompressed once and compared too. Prints Markdown tables and writes the numbers to commands.json.
BGZIP and ZSTD name the programs to use; `--also` adds another build of bgzip. The programs that
`fetch.sh tools` gets take part if they're there. TASK is `pack` or `unpack`.
"""
import argparse
import filecmp
import json
import os
import shutil
import subprocess
import tempfile
import time

OURS = [("bgzip", os.environ.get("BGZIP", "build/bgzip"))]
ZSTD = os.environ.get("ZSTD", "bench/rivals/zstd")
TOOLS = "bench/tools"
SLOW = 8
GZIP_LEVELS = (1, 6, 9)
ZSTD_LEVELS = (1, 3, 9)


def others():
    """Like `compressors`, for programs whose levels don't match those of gzip and zstd."""
    cpus = str(os.cpu_count())
    for n in (0, 1, 2, 3):
        yield "gzip", n, "1", "igzip", [f"{TOOLS}/igzip", "-c", f"-{n}"]
        yield "gzip", n, "all", "igzip", [f"{TOOLS}/igzip", "-c", "-T", cpus, f"-{n}"]
    for n in (1, 6, 9, 12):
        yield "gzip", n, "1", "libdeflate-gzip", [f"{TOOLS}/libdeflate-gzip", "-c", f"-{n}"]
    for n in (1, 6, 9):
        yield "gzip", n, "1", "minigzip (zlib-ng)", [f"{TOOLS}/minigzip", f"-{n}"]
    for n in (1, 3, 9):
        yield "zstd", n, "all", "pzstd", [f"{TOOLS}/pzstd", "-qc", "-p", cpus, f"-{n}"]


def compressors():
    """(format, level, threads, tool, command)"""
    yield from (row for row in others() if os.path.exists(row[-1][0]))
    for n in GZIP_LEVELS:
        yield "gzip", n, "1", "GNU gzip", ["gzip", "-c", f"-{n}"]
        yield "gzip", n, "1", "pigz", ["pigz", "-c", "-p", "1", f"-{n}"]
        for name, path in OURS:
            yield "gzip", n, "1", name, [path, "-c", "-p", "1", f"-{n}"]
        yield "gzip", n, "all", "pigz", ["pigz", "-c", f"-{n}"]
        for name, path in OURS:
            yield "gzip", n, "all", name, [path, "-c", f"-{n}"]
    for n in ZSTD_LEVELS:
        yield "zstd", n, "1", "zstd", [ZSTD, "-qc", "--single-thread", f"-{n}"]
        for name, path in OURS:
            yield "zstd", n, "1", name, [path, "-zc", "-p", "1", f"-{n}"]
        yield "zstd", n, "all", "zstd", [ZSTD, "-qc", "-T0", f"-{n}"]
        for name, path in OURS:
            yield "zstd", n, "all", name, [path, "-zc", f"-{n}"]


def decompressors():
    """(format, level, tool, command)"""
    yield "gzip", 6, "GNU gzip", ["gzip", "-dc"]
    yield "gzip", 6, "pigz", ["pigz", "-dc"]
    for name, path in OURS:
        yield "gzip", 6, name, [path, "-dc"]
    if os.path.exists(TOOLS):
        yield "gzip", 6, "igzip", [f"{TOOLS}/igzip", "-dc"]
        yield "gzip", 6, "libdeflate-gzip", [f"{TOOLS}/libdeflate-gzip", "-dc"]
        yield "gzip", 6, "minigzip (zlib-ng)", [f"{TOOLS}/minigzip", "-d"]
        # Reads files in parallel, but not standard input.
        yield "gzip", 6, "rapidgzip", [f"{TOOLS}/rapidgzip", "-dc", "FILE"]
        yield "zstd", 3, "pzstd", [f"{TOOLS}/pzstd", "-qdc"]
    yield "zstd", 3, "zstd", [ZSTD, "-qdc"]
    for name, path in OURS:
        yield "zstd", 3, name, [path, "-dc"]


def run(command, source, target):
    with open(source, "rb") as i, open(target, "wb") as o:
        command = [source if word == "FILE" else word for word in command]
        start = time.perf_counter()
        subprocess.run(command, stdin=i, stdout=o, check=True)
        return time.perf_counter() - start


def version(command):
    out = subprocess.run(command, capture_output=True, text=True)
    return (out.stdout or out.stderr).splitlines()[0].strip("* ")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--only", choices=("pack", "unpack"))
    parser.add_argument("--also", action="append", default=[])
    args = parser.parse_args()
    OURS.extend(a.split("=", 1) for a in args.also)
    file, rounds = args.file, args.rounds
    size = os.path.getsize(file)
    seconds, sizes = {}, {}
    memory = "/dev/shm" if os.path.isdir("/dev/shm") else None
    with tempfile.TemporaryDirectory(dir=memory) as tmp:
        source, packed, out = (os.path.join(tmp, name) for name in ("source", "packed", "out"))
        shutil.copyfile(file, source)
        run(["gzip", "-c", "-6"], source, os.path.join(tmp, "gzip"))
        run([ZSTD, "-qc", "-3"], source, os.path.join(tmp, "zstd"))
        for _ in range(rounds):
            for *key, command in compressors() if args.only != "unpack" else ():
                key = ("pack", *key)
                if seconds.get(key, 0) > SLOW:
                    continue
                seconds[key] = min(run(command, source, packed), seconds.get(key, 1e9))
                if key not in sizes:
                    run(["gzip", "-dc"] if key[1] == "gzip" else [ZSTD, "-qdc"], packed, out)
                    assert filecmp.cmp(source, out, shallow=False), f"{key} packed it wrong"
                sizes[key] = os.path.getsize(packed)
            for form, level, tool, command in decompressors() if args.only != "pack" else ():
                key = ("unpack", form, level, "", tool)
                seconds[key] = min(run(command, os.path.join(tmp, form), out), seconds.get(key, 1e9))
                assert filecmp.cmp(source, out, shallow=False), f"{tool} got {form} wrong"
    rows = [dict(zip(("task", "format", "level", "threads", "tool"), key), mb_s=size / 1e6 / s, size=sizes.get(key))
            for key, s in seconds.items()]
    with open("commands.json", "w") as f:
        json.dump({"cpus": os.cpu_count(), "file_size": size, "rows": rows}, f, indent=1)

    print(f"{os.cpu_count()} CPUs; {version(['gzip', '--version'])}, {version(['pigz', '--version'])}, "
          f"{version([ZSTD, '--version'])}, {version([OURS[0][1], '--version'])}\n")
    for form, first in (("gzip", "GNU gzip"), ("zstd", "zstd")):
        print(f"| {form} | threads | tool | size | MB/s | |\n|---|---|---|---:|---:|---:|")
        for r in sorted((r for r in rows if r["format"] == form),
                        key=lambda r: (r["task"], r["threads"] != "1", r["level"], r["mb_s"])):
            # For levels that the first tool lacks, its nearest one.
            base = min((b for b in rows if (b["task"], b["format"], b["tool"]) == (r["task"], form, first)),
                       key=lambda b: (abs(b["level"] - r["level"]), b["threads"]))
            what = f"-{r['level']}" if r["task"] == "pack" else "-d"
            shown = f"{r['size']:,}" if r["size"] else ""
            print(f"| {what} | {r['threads']} | {r['tool']} | {shown} | {r['mb_s']:.0f} | {r['mb_s'] / base['mb_s']:.2f}× |")
        print()


main()
