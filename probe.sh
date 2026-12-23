F=bench/corpus/silesia.tar; M=/dev/shm; C=src/stream/compress.blood
lscpu | grep -E "Model name|L2|L3"
cp build/bgzip build/j4
v() { bash variant.sh $1 "s = s.replace('window * 4', 'window * $2').replace('window >> params.overlap_shift()', 'window >> (params.overlap_shift() - $3)')" $C; }
v j2 2 0; v j2h 2 1; v j1h 1 1; v j1hh 1 2
cp bench/rivals/zstd build/zstd
race() { w=$1; shift; for r in 1 2 3 4 5; do for b in "$@"; do
  if [ $b = zstd ]; then x="build/zstd -qc $w"; else x="build/$b -z -c $w"; fi
  [[ "$w" == *T1* ]] && [ $b = zstd ] && x="${x/-T1/--single-thread}"; [ $b != zstd ] && x="${x/-T1/-p1}"; x="${x/ -T0/}"; [ $b = zstd ] && [[ "$w" == *T0* ]] && x="$x -T0"
  /usr/bin/time -f "%e %U %S" $x $F > $M/out 2>$M/err; echo "$b $(tail -1 $M/err) $(stat -c %s $M/out)"; done; done | python3 best.py "$w"; }
for w in "-1 -T0" "-3 -T0" "-6 -T0" "-9 -T0" "-12 -T0" "-3 -T1" "-9 -T1"; do race "$w" j4 j2 j2h j1h j1hh zstd; done
