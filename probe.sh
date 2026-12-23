F=bench/corpus/silesia.tar; M=/dev/shm; B=build/bgzip
lscpu | grep -E "Model name|L2|L3|Thread|^CPU\(s\)"
gzip -6c $F > $M/s.gz; $B -zc -3 $F > $M/s.zst
P=$(find /usr/lib /usr/bin -name perf -type f 2>/dev/null | head -1); echo "perf: $P"; $P --version
probe() { name=$1; shift; echo "=== $name"
  for i in 1 2 3 4 5; do /usr/bin/time -f "%e s wall %U user %S sys" "$@" > $M/out; done
  $P record -q -F 4999 -e cpu-clock -o $M/p "$@" > $M/out 2>$M/err || head -3 $M/err
  ls -l $M/p; cat $M/err | head -5
  $P script -i $M/p -F tid,ip,sym --show-mmap-events 2>$M/err | python3 count.py $B; head -5 $M/err; }
probe "gzip -d" $B -dc $M/s.gz
probe "zstd -d" $B -dc $M/s.zst
probe "gzip -1" $B -c -1 $F
probe "gzip -1 one thread" $B -c -1 -p1 $F
probe "zstd -1 one thread" $B -zc -1 -p1 $F
echo "=== guided by a profile"
mkdir -p $M/pgo; blood build --pgo generate=$M/pgo -o build/gen 2>&1 | tail -3
{ tar c /usr/share/doc /usr/share/perl /usr/include 2>/dev/null | head -c 30000000; tar c /usr/bin 2>/dev/null | head -c 30000000; tar c /usr/share/zoneinfo 2>/dev/null | head -c 5000000; } > $M/train
for n in 1 2 4 6 9; do build/gen -c -$n $M/train > $M/t.gz; build/gen -dc $M/t.gz > /dev/null; done
for n in 1 3 6 9 12; do build/gen -zc -$n $M/train > $M/t.zst; build/gen -dc $M/t.zst > /dev/null; done
ls -la $M/pgo | head; blood build --help 2>&1 | grep -i pgo | head -3
if command -v llvm-profdata >/dev/null; then echo has profdata; fi
blood build --pgo use=$M/pgo -o build/pgo 2>&1 | tail -5
for w in "-dc $M/s.gz" "-dc $M/s.zst" "-c -1 $F" "-c -1 -p1 $F" "-c -6 $F" "-c -6 -p1 $F" "-zc -1 $F" "-zc -3 $F" "-zc -3 -p1 $F" "-zc -9 $F"; do for b in bgzip pgo bgzip pgo bgzip pgo; do [ -x build/$b ] && /usr/bin/time -f "$b $w %e wall %U user" build/$b $w > $M/out; done 2>&1 | sort | awk '{k=$1; if(!(k in m)||$(NF-3)<m[k]) {m[k]=$(NF-3); l[k]=$0}} END{for(k in l) print l[k]}' | sort; done
