# share of samples per thread and function, from `perf script -F tid,ip,sym --show-mmap-events`
import sys, collections, subprocess, bisect, re
exe = sys.argv[1]
syms = sorted((int(a, 16), n) for a, t, n in (l.split(None, 2) for l in subprocess.run(["nm", exe], capture_output=True, text=True).stdout.splitlines() if len(l.split()) > 2) if t in "tTwW")
keys = [a for a, _ in syms]
loads = [(int(w[1], 16), int(w[2], 16), int(w[4], 16)) for w in (l.split() for l in subprocess.run(["readelf", "-lW", exe], capture_output=True, text=True).stdout.splitlines()) if w and w[0] == "LOAD"]
maps = []; c = collections.Counter(); t = collections.Counter()
def name(ip):
    for a, n, off in maps:
        if a <= ip < a + n:
            f = ip - a + off
            for o, v, size in loads:
                if o <= f < o + size:
                    i = bisect.bisect(keys, f - o + v) - 1
                    s = syms[i][1].strip()
                    return s.split("$")[1].replace("bgzip_bgzip.", "") if "$" in s else s
    return "?"
for line in sys.stdin:
    m = re.search(r"MMAP2? .*\[0x([0-9a-f]+)\(0x([0-9a-f]+)\) @ (0x[0-9a-f]+|0) .*: r-xp (\S+)", line)
    if m:
        if m[4].endswith("/bgzip"): maps.append((int(m[1], 16), int(m[2], 16), int(m[3], 16)))
        continue
    w = line.split()
    if len(w) < 2 or not w[0].isdigit(): continue
    sym = w[2] if len(w) > 2 else "?"
    if sym in ("[unknown]", "?"): sym = name(int(w[1], 16))
    c[w[0], sym] += 1; t[w[0]] += 1
n = sum(t.values()) or 1
for tid, k in t.most_common(8):
    print(f"thread {tid}: {k*100/n:.1f}% of {n} samples")
    for (i, s), m in c.most_common(600):
        if i == tid and m * 100 / n > 0.35: print(f"      {m*100/n:5.1f}%  {s[:90]}")
