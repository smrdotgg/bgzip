F=bench/corpus/silesia.tar; M=/dev/shm; Z=src/zstd/finder.blood
lscpu | grep -E "Model name|L2|L3"
cp build/bgzip build/head
bash variant.sh call8 's = open("new_finder.txt").read()' $Z
bash variant.sh call0 's = open("new_finder.txt").read().replace("AHEAD: u64 = 8", "AHEAD: u64 = 0")' $Z
bash variant.sh call16 's = open("new_finder.txt").read().replace("AHEAD: u64 = 8", "AHEAD: u64 = 16")' $Z
bash variant.sh branchy 's = open("branchy.txt").read()' $Z
cp bench/rivals/zstd build/zstd; ls build
race() { w=$1; shift; for r in 1 2 3; do for b in "$@"; do
  if [ $b = zstd ]; then x="build/zstd -qc $w"; else x="build/$b -z -c $w"; fi
  [[ "$w" == *T1* ]] && [ $b = zstd ] && x="${x/-T1/--single-thread}"; [ $b != zstd ] && x="${x/-T1/-p1}"; x="${x/ -T0/}"; [ $b = zstd ] && [[ "$w" == *T0* ]] && x="$x -T0"
  /usr/bin/time -f "%e %U %S" $x $F > $M/out 2>$M/err; echo "$b $(tail -1 $M/err) $(stat -c %s $M/out)"; done; done | python3 best.py "$w"; }
V="head call0 call8 call16 branchy zstd"
for w in "-9 -T1" "-6 -T1" "-12 -T1" "-9 -T0" "-6 -T0" "-12 -T0"; do race "$w" $V; done
two() { for r in 1 2 3 4 5; do for t in 2 4; do /usr/bin/time -f "%e %U %S" build/call8 -z -c $1 -p$t $F > $M/out 2>$M/err; echo "p$t $(tail -1 $M/err) $(stat -c %s $M/out)"; done; done | python3 best.py "threads $1"; }
for l in -1 -3 -6 -9 -12; do two $l; done
