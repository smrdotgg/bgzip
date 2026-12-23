# hot.py EXE FUNCTION < perf script -F tid,ip,sym --show-mmap-events: where in a function the samples are
import sys, re, subprocess, collections
exe, want = sys.argv[1], sys.argv[2]
names = [l.split(None, 2) for l in subprocess.run(["nm", "-S", exe], capture_output=True, text=True).stdout.splitlines()]
rows = [l.split() for l in subprocess.run(["nm", "-S", exe], capture_output=True, text=True).stdout.splitlines()]
lo, n, full = next((int(r[0], 16), int(r[1], 16), r[3]) for r in rows if len(r) == 4 and want in r[3])
loads = [(int(w[1], 16), int(w[2], 16), int(w[4], 16)) for w in (l.split() for l in subprocess.run(["readelf", "-lW", exe], capture_output=True, text=True).stdout.splitlines()) if w and w[0] == "LOAD"]
maps = []; c = collections.Counter(); total = 0
for line in sys.stdin:
    m = re.search(r"MMAP2? .*\[0x([0-9a-f]+)\(0x([0-9a-f]+)\) @ (0x[0-9a-f]+|0) .*: r-xp (\S+)", line)
    if m:
        if m[4].endswith("/" + exe.split("/")[-1]): maps.append((int(m[1], 16), int(m[2], 16), int(m[3], 16)))
        continue
    w = line.split()
    if len(w) < 2 or not w[0].isdigit() or not re.fullmatch('[0-9a-f]+', w[1]): continue
    total += 1; ip = int(w[1], 16)
    for a, k, off in maps:
        if a <= ip < a + k:
            f = ip - a + off
            for o, v, size in loads:
                if o <= f < o + size and lo <= f - o + v < lo + n: c[f - o + v] += 1
print(f"{want}: {sum(c.values())*100/total:.1f}% of {total} samples")
text = subprocess.run(["objdump", "-d", "--no-show-raw-insn", f"--start-address={lo}", f"--stop-address={lo+n}", exe], capture_output=True, text=True).stdout
for l in text.splitlines():
    m = re.match(r"\s*([0-9a-f]+):\s+(.*)", l)
    if m: print(f"{c[int(m[1], 16)]*100/total:5.2f} {m[1]} {re.sub('<.*[+]', '<', m[2])}" if c[int(m[1], 16)] else f"      {m[1]} {re.sub('<.*[+]', '<', m[2])}")
