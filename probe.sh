F=bench/corpus/silesia.tar; M=/dev/shm; export RUNNER_TEMP
lscpu | grep -E "Model name"
gzip -6c $F > $M/s.gz; build/bgzip -zc -3 $F > $M/s.zst
for r in 0cffaf2 2c7eea5; do git worktree add -q --detach ../w$r $r; (cd ../w$r && blood build --symbols -o $OLDPWD/build/$r | tail -1); done
mkdir -p $M/pgo; blood build --pgo generate=$M/pgo -o build/gen 2>&1 | tail -1
{ tar c /usr/share/doc /usr/share/perl /usr/include 2>/dev/null | head -c 30000000; tar c /usr/bin 2>/dev/null | head -c 30000000; tar c /usr/share/zoneinfo 2>/dev/null | head -c 5000000; } > $M/train
for n in 1 2 4 6 9; do build/gen -c -$n $M/train > $M/t.gz; build/gen -dc $M/t.gz > /dev/null; done
for n in 1 3 6 9 12; do build/gen -zc -$n $M/train > $M/t.zst; build/gen -dc $M/t.zst > /dev/null; done
for p in $(ls -r /usr/lib/llvm-*/bin/llvm-profdata); do echo $p; $p merge -o $M/all.profdata $M/pgo/*.profraw && break; done
[ -f $M/all.profdata ] && blood build --symbols --pgo use=$M/all.profdata -o build/pgo 2>&1 | tail -3
race() { w=$1; shift; for r in 1 2 3 4 5 6 7; do for b in "$@"; do [ -x build/$b ] && /usr/bin/time -f "%e %U" -o $M/time build/$b $w > $M/out && echo "$b $(cat $M/time) $(stat -c %s $M/out)"; done; done | python3 best.py "$w"; }
race "-dc $M/s.gz" bgzip 0cffaf2 pgo
race "-dc $M/s.zst" bgzip 0cffaf2 pgo
race "-c -1 -p1 $F" bgzip 2c7eea5 pgo
race "-c -1 $F" bgzip 2c7eea5 pgo
for w in "-c -6 -p1 $F" "-c -9 $F" "-zc -1 -p1 $F" "-zc -3 -p1 $F" "-zc -3 $F" "-zc -9 $F"; do race "$w" bgzip pgo; done
