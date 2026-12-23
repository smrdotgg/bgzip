F=bench/corpus/silesia.tar; M=/dev/shm; B=build/bgzip
lscpu | grep -E "Model name|L2|L3|Thread|^CPU\(s\)"
gzip -6c $F > $M/s.gz; $B -zc -3 $F > $M/s.zst
P=$(find /usr/lib /usr/bin -name perf -type f 2>/dev/null | head -1); echo "perf: $P"; $P --version
probe() { name=$1; shift; echo "=== $name"
  for i in 1 2 3 4 5; do /usr/bin/time -f "%e s wall %U user %S sys" "$@" > $M/out; done
  $P record -q -F 4999 -e cpu-clock -o $M/p "$@" > $M/out 2>$M/err || head -3 $M/err
  echo "--- by thread"; $P report -i $M/p --sort tid --stdio 2>$M/err | grep -v "^#" | grep . | head -12
  echo "--- by thread and function"; $P report -i $M/p --sort tid,symbol --percent-limit 0.7 --stdio 2>$M/err | grep -v "^#" | grep . | cut -c1-130 | head -50; }
probe "gzip -d" $B -dc $M/s.gz
probe "zstd -d" $B -dc $M/s.zst
probe "gzip -1" $B -c -1 $F
probe "gzip -1 one thread" $B -c -1 -p1 $F
probe "zstd -1 one thread" $B -zc -1 -p1 $F
