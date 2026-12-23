#!/usr/bin/env python3
"""Compare bgzip, under the names gzip, gunzip, zcat and zstd, with the real tools.

dropin.py [-v] [BGZIP] [PATTERN]

Each case is a shell command. It runs twice, in twin folders: once with the system's tools and once
with links to BGZIP in front of them on the PATH. The exit status, both output streams and the files
left behind (name, kind, mode, time, content) must be the same. Compressed files may differ in their
bytes, so those are compared by what the real tools make of them.

The tools to follow are gzip 1.12 and zstd 1.5.5. Others have other messages, so with those some cases
differ. To use the ones in /usr/bin: PATH=/usr/bin:$PATH tests/dropin.py
"""
import concurrent.futures
import hashlib
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile

NAMES = ("gzip", "gunzip", "zcat", "zstd", "unzstd", "zstdcat", "zstdmt")
SIZES = "SIZES"      # sizes and ratios of what was compressed here may differ
STREAM = "STREAM"    # standard output is compressed data
TTY = "TTY"          # run on a terminal
ANY = "ANY"          # what is printed is each program's own business
TYPED = "TYPED "     # followed by what is typed on the terminal

SETUP = r"""
umask 022
seq 1 20000 > a; seq 5 3 9000 > b; printf 'hello\n' > c; : > empty
head -c 100000 /dev/urandom > noise
mkdir -p d/e; cp a d/x; cp b d/e/y
gzip -k a b; zstd -qk a b
gzip -c a | cat > nameless.gz
{ cat a.gz; printf junk; } > junk.gz; { cat a.gz; head -c 600 /dev/zero; } > padded.gz
head -c 5000 a.gz > cut.gz; { head -c 9000 a.gz; printf 'XXXX'; tail -c +9005 a.gz; } > bad.gz
{ head -c -8 a.gz; printf 'XXXX'; tail -c 4 a.gz; } > crc.gz; { head -c -4 a.gz; printf 'XXXX'; } > len.gz
cat a.gz b.gz > two.gz; cp a.gz t.tgz; cp a.gz s.Z; cp a.gz q-gz; cp a.gz r_z; cp a.gz odd.xyz
head -c 3000 a.zst > cut.zst; { head -c 3000 a.zst; printf 'XXXX'; tail -c +3005 a.zst; } > bad.zst
cat a.zst b.zst > two.zst; { cat a.zst; printf junk; } > junk.zst; cp a.zst t.tzst
cat a | zstd -q > piped.zst; zstd --long=28 -qc < a > big28.zst
ln -s a link; ln b hard; cp a "sp ace"; cp a -- -dash
chmod 640 a; chmod 600 b.gz
touch -d '2001-02-03 04:05:06.789 UTC' a b c d/x a.gz a.zst two.gz nameless.gz
"""


def snapshot(folder):
    """Every file under `folder`: name to what can be compared."""
    seen = {}
    for base, dirs, files in os.walk(folder):
        for name in dirs + files:
            path = os.path.join(base, name)
            info = os.lstat(path)
            entry = [stat.filemode(info.st_mode), int(info.st_mtime) if info.st_mtime < 1.2e9 else "new"]
            if stat.S_ISREG(info.st_mode):
                os.chmod(path, 0o600)       # some are left unreadable
                data = open(path, "rb").read()
                entry.append(content(data))
                if info.st_size >= 1 << 20 and info.st_blocks * 512 < info.st_size / 2:
                    entry.append("with holes")
            elif stat.S_ISLNK(info.st_mode):
                entry.append(os.readlink(path))
            seen[os.path.relpath(path, folder)] = entry
    return seen


def content(data):
    """The data itself, or what's in it if it's compressed."""
    for magic, tool in ((b"\x1f\x8b", "gzip"), (b"\x28\xb5\x2f\xfd", "zstd")):
        if data.startswith(magic):
            out = subprocess.run([f"/usr/bin/{tool}", "-dqc"], input=data, capture_output=True)
            head = b""
            if tool == "gzip":      # the flags, time, level and system, and the name
                head = data[:10] + (data[10:].split(b"\0")[0] if len(data) > 10 and data[3] & 8 else b"")
            return (tool, out.returncode, head, out.stdout)
    return data


def tidy(text, folder, marks):
    if ANY in marks:
        return b""
    text = text.replace(folder.encode(), b"DIR").replace(b"\r\n", b"\n")
    # zstd's usage and the names of the programs.
    text = re.sub(rb"(Incorrect parameters \n)[^\0]*", rb"\1", text)
    text = re.sub(rb"\*\*\* .*Zstandard CLI .*\*\*\*\n", b"*** Zstandard CLI ***\n", text)
    if SIZES in marks:
        text = re.sub(rb"-?\d+(\.\d+)?", b"N", text)
        text = re.sub(rb" +", b" ", text)
        text = re.sub(rb"N [KMG]?i?B", b"N B", text)
    return text


def run(template, command, marks, ours):
    with tempfile.TemporaryDirectory(prefix="dropin-") as top:
        folder = os.path.join(top, "w")
        shutil.copytree(template, folder, symlinks=True)
        # copytree breaks hard links
        os.remove(f"{folder}/hard"); os.link(f"{folder}/b", f"{folder}/hard")
        env = dict(os.environ, LC_ALL="C", TZ="UTC", TERM="dumb")
        for name in ("GZIP", "ZSTD_CLEVEL", "ZSTD_NBTHREADS"):
            env.pop(name, None)
        if ours:
            env["PATH"] = f"{ours}:{env['PATH']}"
        words = ["bash", "-c", command]
        if TTY in marks:
            words = ["script", "-qec", command, "/dev/null"]
            env["SHELL"] = "/bin/bash"
        typed = "".join(m[len(TYPED):] for m in marks if m.startswith(TYPED)).encode()
        stdin = {"input": typed} if TTY in marks else {"stdin": subprocess.DEVNULL}
        try:
            got = subprocess.run(words, cwd=folder, env=env, capture_output=True, timeout=60, **stdin)
        except subprocess.TimeoutExpired:
            return {"status": "timed out"}
        out = content(got.stdout) if STREAM in marks else tidy(got.stdout, folder, marks)
        for line in typed.splitlines():     # its echo may come early or late
            out = out.replace(line + b"\n", b"", 1)
        return {"status": got.returncode, "stdout": out, "stderr": tidy(got.stderr, folder, marks), "files": snapshot(folder)}


def short(value):
    """Readable, with a digest in place of anything long."""
    if isinstance(value, (list, tuple)):
        return " ".join(short(v) for v in value)
    if isinstance(value, bytes) and len(value) > 600:
        return f"<{len(value)} bytes, {hashlib.md5(value).hexdigest()[:6]}, {value[:20]!r}>"
    return repr(value)


def differences(real, ours):
    for key in ("status", "stdout", "stderr"):
        if real.get(key) != ours.get(key):
            yield f"{key}:\n      real {short(real.get(key))}\n      ours {short(ours.get(key))}"
    a, b = real.get("files", {}), ours.get("files", {})
    for name in sorted(a.keys() | b.keys()):
        if a.get(name) != b.get(name):
            yield f"file {name}:\n      real {short(a.get(name))}\n      ours {short(b.get(name))}"


def main():
    args = [a for a in sys.argv[1:] if a != "-v"]
    verbose = "-v" in sys.argv
    binary = os.path.realpath(args[0] if args else "build/bgzip")
    pattern = args[1] if len(args) > 1 else ""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from dropin_cases import CASES
    with tempfile.TemporaryDirectory(prefix="dropin-") as top:
        template, links = f"{top}/template", f"{top}/bin"
        os.mkdir(template); os.mkdir(links)
        os.mkdir(f"{template}/old")
        subprocess.run([sys.executable, f"{sys.path[0]}/old_formats.py", f"{template}/old"], check=True)
        subprocess.run(["bash", "-ec", SETUP], cwd=template, check=True, env=dict(os.environ, LC_ALL="C"))
        for name in NAMES:
            os.symlink(binary, f"{links}/{name}")
        for name in ("gzip", "zstd"):
            told = subprocess.run([name, "--version"], capture_output=True, text=True).stdout
            print(f"against {shutil.which(name)}: {told.splitlines()[0]}")
        cases = [(c, ()) if isinstance(c, str) else (c[0], c[1:]) for c in CASES]
        cases = [c for c in cases if re.search(pattern, c[0])]

        def check(case):
            return case[0], list(differences(run(template, *case, None), run(template, *case, links)))
        failed = 0
        with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as pool:
            for command, found in pool.map(check, cases):
                if found:
                    failed += 1
                    print(f"DIFFERS: {command}")
                    for line in found:
                        print("   ", line)
                elif verbose:
                    print(f"same: {command}")
    print(f"{len(cases)} commands, {failed} differ")
    sys.exit(failed > 0)


main()
