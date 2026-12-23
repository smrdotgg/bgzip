import sys, collections
c = collections.Counter(); t = collections.Counter(); last = None
for line in sys.stdin:
    w = line.split()
    if not w: continue
    tid, sym = w[0], (w[1] if len(w) > 1 else "?")
    if "$" in sym: sym = sym.split("$")[1].replace("bgzip_bgzip.", "")
    c[tid, sym] += 1; t[tid] += 1
n = sum(t.values()) or 1
for tid, k in t.most_common(8):
    print(f"thread {tid}: {k*100/n:.1f}% of {n} samples")
    for (i, s), m in c.most_common(400):
        if i == tid and m * 100 / n > 0.4: print(f"      {m*100/n:5.1f}%  {s[:90]}")
