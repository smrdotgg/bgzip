F=bench/corpus/silesia.tar; M=/dev/shm; export RUNNER_TEMP
lscpu | grep -E "Model name|L2|L3"
P=$(find /usr/lib /usr/bin -name perf -type f 2>/dev/null | head -1)
Z=src/zstd/finder.blood
bash variant.sh aligned 's=s.replace("TOUCH: bool = true","TOUCH: bool = false").replace("GATHER: bool = true","GATHER: bool = false")' $Z
bash variant.sh touch 's=s.replace("GATHER: bool = true","GATHER: bool = false")' $Z
bash variant.sh gather 's=s.replace("TOUCH: bool = true","TOUCH: bool = false")' $Z
bash variant.sh plain 's=s.replace("TOUCH: bool = true","TOUCH: bool = false").replace("GATHER: bool = true","GATHER: bool = false").replace("@align(64)\n","")' $Z
bash variant.sh ahead16 's=s.replace("AHEAD: u64 = 8","AHEAD: u64 = 16")' $Z
ln -s $PWD/bench/rivals/zstd build/zstd; ls build
race() { w=$1; shift; for r in 1 2 3 4 5; do for b in "$@"; do [ -x build/$b ] && /usr/bin/time -f "%e %U %S" -o $M/time build/$b $w > $M/out && echo "$b $(cat $M/time) $(stat -c %s $M/out)"; done; done | python3 best.py "$w"; }
race "-z -c -9 -p1 $F" plain aligned touch gather bgzip ahead16
race "-z -c -9 $F" plain aligned touch gather bgzip ahead16
race "-z -c -6 $F" plain aligned touch gather bgzip ahead16
race "-z -c -12 $F" plain bgzip
race "-qc --single-thread -9 $F" zstd; race "-qc -T0 -9 $F" zstd; race "-qc -T0 -6 $F" zstd; race "-qc -T0 -12 $F" zstd; race "-qc -T0 -3 $F" zstd; race "-qc --single-thread -3 $F" zstd
race "-z -c -3 $F" bgzip; race "-z -c -3 -p1 $F" bgzip
who() { $P record -q -F 4999 -e cpu-clock -o $M/p "$@" > $M/out 2>$M/err; $P script -i $M/p -F tid,ip,sym --show-mmap-events 2>/dev/null > $M/script; }
who build/bgzip -z -c -3 $F; echo "=== ours -3"; python3 count.py build/bgzip < $M/script | cut -c1-90
who build/zstd -qc -T0 -3 $F; echo "=== theirs -3"; python3 count.py build/zstd < $M/script | cut -c1-90
who build/plain -z -c -9 -p1 $F; echo "=== plain -9"; python3 count.py build/plain < $M/script | cut -c1-90; for f in search_1 Finder.enter; do python3 hot.py build/plain $f < $M/script; done
who build/bgzip -z -c -9 -p1 $F; echo "=== all -9"; python3 count.py build/bgzip < $M/script | cut -c1-90; for f in search_1 Finder.enter; do python3 hot.py build/bgzip $f < $M/script; done
who build/bgzip -z -c -3 -p1 $F; echo "=== -3 one thread"; python3 count.py build/bgzip < $M/script | cut -c1-90; python3 hot.py build/bgzip parse_double < $M/script
