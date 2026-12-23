#!/usr/bin/env python3
"""Write a Bench run's numbers into README.md and bench/results.md: report.py RUN VERSION

RUN is the id of a finished run of the Bench workflow that timed whole commands too. Its results
are downloaded with `gh`. In the README, only the text between the two `benchmarks` marks changes.
"""
import datetime
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = "smrdotgg/bgzip"
ARCHES = ("x86_64", "aarch64")


def load(folder):
    """The run's tables as text, and its numbers by architecture."""
    commands, libraries = {}, {}
    for path in sorted(glob.glob(f"{folder}/*/result.md")):
        text = open(path).read().strip().removesuffix("Brackets: bgzip relative to that column.").strip()
        arch, cpu = re.search(r"(x86_64|aarch64), (.*)", text).groups()
        here = os.path.dirname(path)
        if os.path.exists(f"{here}/commands.json"):
            commands[arch] = dict(json.load(open(f"{here}/commands.json")), cpu=cpu, text=text.replace("Commands, ", ""))
        else:
            rows = {(r["name"], r["tool"]): r for r in json.load(open(f"{here}/bench.json"))}
            libraries.setdefault(arch, []).append((text, rows))
    return commands, libraries


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|---|" + "---:|" * (len(head) - 1)]
                     + ["| " + " | ".join(r) + " |" for r in rows])


def readme(commands, libraries):
    def speed(arch, task, form, level, tool, threads):
        found = [r for r in commands[arch]["rows"]
                 if (r["task"], r["format"], r["level"], r["tool"], r["threads"]) == (task, form, level, tool, threads)]
        return found[0] if found else None

    def cell(*key):
        r = speed(*key)
        return f"{r['mb_s']:.0f}" if r else ""

    pack, unpack = [], []
    for form, level, tool, name in (
            ("gzip", 6, "GNU gzip", "GNU gzip -6"), ("gzip", 6, "pigz", "pigz -6"), ("gzip", 6, "bgzip", "**bgzip -6**"),
            ("zstd", 3, "zstd", "zstd -3"), ("zstd", 3, "bgzip", "**bgzip -z -3**")):
        size = speed("x86_64", "pack", form, level, tool, "1")["size"]
        pack.append([name, f"{size / 1e6:.1f} MB"] + [cell(a, "pack", form, level, tool, t) for a in ARCHES for t in ("1", "all")])
    for form, level, tool, name in (
            ("gzip", 6, "GNU gzip", "GNU gzip"), ("gzip", 6, "pigz", "pigz"), ("gzip", 6, "bgzip", "**bgzip**, gzip file"),
            ("zstd", 3, "zstd", "zstd"), ("zstd", 3, "bgzip", "**bgzip**, zstd file")):
        unpack.append([name] + [cell(a, "unpack", form, level, tool, "") for a in ARCHES])
    merged = {a: {k: v for _, rows in libraries[a] for k, v in rows.items()} for a in ARCHES}
    names = sorted({n for n, _ in merged["x86_64"]}, key=lambda n: (n[0], int(n[1:])))
    ratios = []
    for n in names:
        ours, theirs = merged["x86_64"][n, "bgzip"], merged["x86_64"][n, "C"]
        row = [f"{'gzip' if n[0] == 'd' else 'zstd'} -{n[1:]}", f"{ours['size'] / theirs['size'] - 1:+.2%}".replace("-", "−")]
        for what in ("pack", "unpack"):
            row += [f"{merged[a][n, 'bgzip'][what] / merged[a][n, 'C'][what]:.0%}" for a in ARCHES]
        ratios.append(row)
    size, cpus = commands["x86_64"]["file_size"], commands["x86_64"]["cpus"]
    return f"""Speeds are in MB/s of uncompressed data, on the {size / 1e6:.0f} MB
[Silesia corpus](https://sun.aei.polsl.pl/~sdeor/index.php?page=silesia), on GitHub's runners with
{cpus} CPUs: {commands['x86_64']['cpu']} (x86) and {commands['aarch64']['cpu']} (ARM).

**Compressing**

{table(["", "Size", "x86, 1 thread", f"x86, {cpus} CPUs", "ARM, 1 thread", f"ARM, {cpus} CPUs"], pack)}

**Uncompressing**

{table(["", "x86", "ARM"], unpack)}

The best C libraries are still faster. This is bgzip's speed as a share of libdeflate's and libzstd's,
in memory on one thread, with its output size next to theirs. These ran on
other runners, some with other CPUs:

{table(["", "Size", "Compress, x86", "ARM", "Uncompress, x86", "ARM"], ratios)}
"""


def results(commands, libraries, run, version):
    first = f"""# Benchmark results, version {version}

From [this run](https://github.com/{REPO}/actions/runs/{run}) of the
[Bench workflow](../.github/workflows/bench.yml) on GitHub's runners, {datetime.date.today():%-d %B %Y}. The file is
the Silesia corpus as one tar archive, {commands['x86_64']['file_size']:,} bytes. Every number is the best of several
rounds in which the tools take turns. Runners are shared machines, so differences of a few percent
mean nothing. Only compare numbers within one table: each table comes from a different machine.

## Whole commands

Each command reads a file and writes to a file in memory. `×` is relative to the first tool of the
same level. When uncompressing, all but GNU gzip use extra threads for reading or writing.
"""
    second = """## Libraries

Compression and decompression in memory on one thread, against libdeflate 1.27 (`d`, gzip)
and libzstd 1.5.7 (`z`), checksums included. Brackets show bgzip relative to C.
"""
    return "\n".join([first] + [commands[a]["text"] + "\n" for a in ARCHES] + [second]
                     + [text + "\n" for a in ARCHES for text, _ in libraries[a]])


def main():
    run, version = sys.argv[1:]
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(["gh", "run", "download", run, "-R", REPO, "-D", folder], check=True)
        commands, libraries = load(folder)
    path = f"{HERE}/../README.md"
    text = open(path).read()
    begin, end = "<!-- benchmarks: written by bench/report.py -->\n", "<!-- end of benchmarks -->"
    before, rest = text.split(begin)
    after = rest.split(end)[1]
    with open(path, "w") as f:
        f.write(before + begin + readme(commands, libraries) + end + after)
    with open(f"{HERE}/results.md", "w") as f:
        f.write(results(commands, libraries, run, version))


main()
