F=bench/corpus/silesia.tar; M=/dev/shm; Z=src/zstd/finder.blood
lscpu | grep -E "Model name|L2|L3"
cp build/bgzip build/head
bash variant.sh ring 's = open("new_finder.txt").read()' $Z
bash variant.sh ring16 's = open("new_finder.txt").read().replace("[u32; 8]", "[u32; 16]").replace("hashes: [0; 8]", "hashes: [0; 16]").replace("AHEAD: u64 = 8", "AHEAD: u64 = 16")' $Z
bash variant.sh long 's = s.replace("if ip - old_long <= window && std.bytes.load_u64_le(data, old_long) == word {", "if std.bytes.load_u64_le(data, old_long) == word && ip - old_long <= window {")' $Z
cp bench/rivals/zstd build/zstd; ls build
race() { w=$1; shift; for r in 1 2 3 4 5; do for b in "$@"; do
  if [ $b = zstd ]; then x="build/zstd -qc $w"; else x="build/$b -z -c $w"; fi
  [[ "$w" == *T1* ]] && [ $b = zstd ] && x="${x/-T1/--single-thread}"; [ $b != zstd ] && x="${x/-T1/-p1}"; x="${x/ -T0/}"; [ $b = zstd ] && [[ "$w" == *T0* ]] && x="$x -T0"
  /usr/bin/time -f "%e %U %S" $x $F > $M/out 2>$M/err; echo "$b $(tail -1 $M/err) $(stat -c %s $M/out)"; done; done | python3 best.py "$w"; }
race "-9 -T1" head ring ring16 zstd
race "-6 -T1" head ring ring16 zstd
race "-12 -T1" head ring ring16 zstd
race "-9 -T0" head ring ring16 zstd
race "-6 -T0" head ring ring16 zstd
race "-3 -T1" head ring long zstd
race "-1 -T1" head ring zstd
race "-3 -T0" head ring long zstd
race "-1 -T0" head ring zstd
