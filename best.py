import sys, os
best = {}
for line in sys.stdin:
    b, wall, user, sys_, size = line.split()
    old = best.get(b, (9e9, 9e9, 0)); best[b] = (min(old[0], float(wall)), min(old[1], float(user) + float(sys_)), size)
print(sys.argv[1].replace("bench/corpus/", "").replace("/dev/shm/", ""))
for b, (w, u, s) in best.items(): print(f"   {b:8} {w:.2f} s wall  {u:.2f} s cpu  {s}")
