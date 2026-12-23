F=bench/corpus/silesia.tar; M=/dev/shm
lscpu | grep -E "Model name|L2|L3"
P=$(find /usr/lib /usr/bin -name perf -type f 2>/dev/null | head -1)
who() { $P record -q -F 9999 -e cpu-clock -o $M/p "$@" > $M/out 2>$M/err; $P script -i $M/p -F tid,ip,sym --show-mmap-events 2>/dev/null > $M/script; }
who build/bgzip -z -c -9 -p1 $F; echo "=== -9"; python3 count.py build/bgzip < $M/script | cut -c1-90; for f in search_1 Finder.enter; do python3 hot.py build/bgzip $f < $M/script; done
who build/bgzip -z -c -3 -p1 $F; echo "=== -3"; python3 count.py build/bgzip < $M/script | cut -c1-90; python3 hot.py build/bgzip parse_double < $M/script
cp bench/rivals/zstd build/zstd
who build/zstd -qc --single-thread -9 $F; echo "=== zstd -9"; python3 count.py build/zstd < $M/script | cut -c1-90; f=$(nm build/zstd | grep -o "ZSTD_RowFindBestMatch_noDict_5_4\|ZSTD_compressBlock_lazy2_row" | head -1); for f in $(nm build/zstd | awk '{print $3}' | grep -E "RowFindBestMatch.*5_4|compressBlock_lazy2_row$"); do python3 hot.py build/zstd $f < $M/script | head -400; done
who build/zstd -qc --single-thread -3 $F; echo "=== zstd -3"; python3 count.py build/zstd < $M/script | cut -c1-90; python3 hot.py build/zstd ZSTD_compressBlock_doubleFast < $M/script | head -900
