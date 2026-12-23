#!/usr/bin/env python3
"""Compare in-process speeds and sizes of several builds.

bench.py [--rounds N] FILE NAME... -- LABEL=COMMAND...

NAME is a format and level, such as d6 or z3. In each COMMAND, NAME stands for that name and
OPTIONS for how bgzip spells it ("-6", "-z -3"). Commands print "NAME SIZE PACK_MB_S UNPACK_MB_S". Tools take turns within each round, so a slow spell on a
shared machine hits all of them; the best round counts. Prints a Markdown table.
"""
import json
import shlex
import subprocess
import sys


def main():
    args = sys.argv[1:]
    rounds = 3
    if args[0] == "--rounds":
        rounds = int(args[1])
        args = args[2:]
    cut = args.index("--")
    names = args[:cut]
    tools = [(label, shlex.split(command)) for label, command in (t.split("=", 1) for t in args[cut + 1:])]
    best = {}
    for _ in range(rounds):
        for name in names:
            for label, command in tools:
                options = (["-z"] if name[0] == "z" else []) + ["-" + name[1:]]
                words = [w for part in command for w in (options if part == "OPTIONS" else [name if part == "NAME" else part])]
                line = subprocess.run(words, capture_output=True, text=True, check=True).stdout.split()
                size, pack, unpack = int(line[1]), float(line[2]), float(line[3])
                old = best.get((name, label), (size, 0, 0))
                assert old[0] == size, f"{label} {name}: size changed between runs"
                best[name, label] = (size, max(pack, old[1]), max(unpack, old[2]))
    print("| | " + " | ".join(f"{label} size | pack MB/s | unpack MB/s" for label, _ in tools) + " |")
    print("|---|" + "---:|" * (3 * len(tools)))
    for name in names:
        cells = []
        size0, pack0, unpack0 = best[name, tools[0][0]]
        for i, (label, _) in enumerate(tools):
            size, pack, unpack = best[name, label]
            note = ("", "", "") if i == 0 else (
                f" ({size0 / size - 1:+.2%})", f" ({pack0 / pack:.2f}×)", f" ({unpack0 / unpack:.2f}×)")
            cells += [f"{size:,}{note[0]}", f"{pack:.0f}{note[1]}", f"{unpack:.0f}{note[2]}"]
        print(f"| {name} | " + " | ".join(cells) + " |")
    print(f"\nBrackets: {tools[0][0]} relative to that column.")
    with open("bench.json", "w") as f:
        json.dump([{"name": n, "tool": t, "size": s, "pack": p, "unpack": u} for (n, t), (s, p, u) in best.items()], f)


main()
