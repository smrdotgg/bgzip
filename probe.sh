F=bench/corpus/silesia.tar; M=/dev/shm
lscpu | grep -E "Model name|L2|L3"
P=$(find /usr/lib /usr/bin -name perf -type f 2>/dev/null | head -1)
who() { $P record -q -F 4999 -e cpu-clock -o $M/p "$@" > $M/out 2>$M/err; $P script -i $M/p -F tid,ip,sym --show-mmap-events 2>/dev/null > $M/script; }
cp bench/rivals/zstd build/zstd
for l in 6 9; do
who build/bgzip -z -c -$l -p1 $F; echo "=== -$l"; python3 count.py build/bgzip < $M/script | cut -c1-90; for f in search_1 Finder.enter parse_lazy; do echo "== $f"; python3 hot.py build/bgzip $f < $M/script; done
who build/zstd -qc --single-thread -$l $F; echo "=== zstd -$l"; python3 count.py build/zstd < $M/script | cut -c1-90; for f in $(nm build/zstd | awk '{print $3}' | grep -E "compressBlock_lazy2?_row$"); do echo "== $f"; python3 hot.py build/zstd $f < $M/script | head -500; done
done
