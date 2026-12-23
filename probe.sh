F=bench/corpus/silesia.tar; M=/dev/shm; export RUNNER_TEMP
lscpu | grep -E "Model name"
gzip -6c $F > $M/s.gz; build/bgzip -zc -3 $F > $M/s.zst
Q=src/deflate/quick.blood; D=src/deflate.blood; C=src/stream/chunks.blood
(git worktree add -q --detach ../old HEAD~2 2>/dev/null || true)
bash variant.sh bits14 's=s.replace("FAST_BITS: u64 = 15","FAST_BITS: u64 = 14").replace("FAST_SIZE: u64 = 32_768","FAST_SIZE: u64 = 16_384")' $D
bash variant.sh bits13 's=s.replace("FAST_BITS: u64 = 15","FAST_BITS: u64 = 13").replace("FAST_SIZE: u64 = 32_768","FAST_SIZE: u64 = 8_192")' $D
bash variant.sh nolen 's=s.replace("let length = if x != 0 { x.trailing_zeros() >> 3 } else { 8 + (y.trailing_zeros() >> 3) }","let short = x.trailing_zeros() >> 3\n        let length = short + ((y.trailing_zeros() >> 3) & (0 - (short >> 3)))")' $Q
bash variant.sh chunk1 's=s.replace("CHUNK_OUT: u64 = 3 << 20","CHUNK_OUT: u64 = 1 << 20")' $C
bash variant.sh chunk2 's=s.replace("CHUNK_OUT: u64 = 3 << 20","CHUNK_OUT: u64 = 3 << 19")' $C
mkdir -p $M/pgo; blood build --pgo generate=$M/pgo -o build/gen 2>&1 | tail -1
{ tar c /usr/share/doc /usr/share/perl /usr/include 2>/dev/null | head -c 30000000; tar c /usr/bin 2>/dev/null | head -c 30000000; tar c /usr/share/zoneinfo 2>/dev/null | head -c 5000000; } > $M/train
for n in 1 2 4 6 9; do build/gen -c -$n $M/train > $M/t.gz; build/gen -dc $M/t.gz > /dev/null; done
for n in 1 3 6 9 12; do build/gen -zc -$n $M/train > $M/t.zst; build/gen -dc $M/t.zst > /dev/null; done
$(ls /usr/lib/llvm-*/bin/llvm-profdata | head -1) merge -o $M/all.profdata $M/pgo/*.profraw && blood build --symbols --pgo use=$M/all.profdata -o build/pgo 2>&1 | tail -3
ls build
race() { w=$1; shift; for r in 1 2 3 4 5 6 7; do for b in "$@"; do [ -x build/$b ] && /usr/bin/time -f "%e %U" -o $M/time build/$b $w > $M/out && echo "$b $(cat $M/time) $(stat -c %s $M/out)"; done; done | python3 best.py "$w"; }
race "-c -1 -p1 $F" bgzip bits14 bits13 nolen pgo
race "-c -1 $F" bgzip bits14 bits13 nolen pgo
race "-dc $M/s.gz" bgzip chunk1 chunk2 pgo
race "-dc $M/s.zst" bgzip pgo
for w in "-c -6 -p1 $F" "-c -9 $F" "-zc -1 -p1 $F" "-zc -3 -p1 $F" "-zc -3 $F" "-zc -9 $F"; do race "$w" bgzip pgo; done
