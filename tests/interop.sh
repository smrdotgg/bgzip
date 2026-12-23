#!/bin/bash
# Check the built command against the system's gzip, pigz and zstd, both ways.
# tests/interop.sh [BGZIP]
set -u
bin=$(realpath "${1:-build/bgzip}")
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
cd "$dir"
fails=0
checks=0
ok() { checks=$((checks + 1)); if ! eval "$2"; then fails=$((fails + 1)); echo "FAILED: $1"; fi; }
sum() { sha256sum | cut -d' ' -f1; }

# Inputs: empty, tiny, text, binary, noise, runs, and one of several jobs.
: > empty
printf x > one
seq 1 60000 > numbers
cat "$bin" > binary
head -c 700000 /dev/urandom > noise
head -c 3000000 /dev/zero > zeros
{ cat binary numbers noise; for i in 1 2 3 4; do cat binary; seq "$i" 7 900000; done; } > mixed
inputs="empty one numbers binary noise zeros mixed"

# Ours, read by the reference tools.
round_trips() {
    local f want level
    for f in $inputs; do
        want=$(sum < "$f")
        for level in 0 1 3 6 9; do
            ok "gzip -d of $f, level $level" '[ "$("$bin" -c -$level "$f" | gzip -dc | sum)" = "$want" ]'
        done
        for level in 1 2 3 4 5 7 9 12; do
            ok "zstd -d of $f, level $level" '[ "$("$bin" -zc -$level "$f" | zstd -dqc | sum)" = "$want" ]'
        done
        ok "pigz -d of $f" '[ "$("$bin" -c "$f" | pigz -dc | sum)" = "$want" ]'
        ok "zstd -d of $f from a pipe" '[ "$("$bin" -zc < "$f" | zstd -dqc | sum)" = "$want" ]'
        ok "same output for any thread count, $f" '[ "$("$bin" -c -p1 "$f" | sum)" = "$("$bin" -c -p5 "$f" | sum)" ]'
        ok "same zstd output for any thread count, $f" '[ "$("$bin" -zc -1 -p1 "$f" | sum)" = "$("$bin" -zc -1 -p5 "$f" | sum)" ]'
    done
    # Few threads and a pipe: jobs often all finish before the next is read.
    want=$("$bin" -c -p1 < mixed | sum)
    for level in $(seq 20); do
        ok "two threads on a pipe, run $level" '[ "$("$bin" -c -p2 < mixed | sum)" = "$want" ]'
    done
    echo "$checks $fails" > "$dir/.count.$1"
}

# Theirs, read by ours.
reads_theirs() {
    local f want level
    for f in $inputs; do
        want=$(sum < "$f")
        for level in 1 6 9; do
            ok "reading gzip -$level of $f" '[ "$(gzip -c -$level "$f" | "$bin" -dc | sum)" = "$want" ]'
        done
        ok "reading pigz of $f" '[ "$(pigz -c "$f" | "$bin" -dc | sum)" = "$want" ]'
        for level in --fast=3 -1 -3 -7 -15 -19 "-3 --long=24" "-3 --no-check" "-5 -T2" "-3 --no-content-size"; do
            ok "reading zstd $level of $f" '[ "$(zstd -qc $level "$f" | "$bin" -dc | sum)" = "$want" ]'
        done
        ok "reading zstd of $f from a pipe" '[ "$(zstd -qc < "$f" | "$bin" -dc | sum)" = "$want" ]'
    done
    echo "$checks $fails" > "$dir/.count.$1"
}

# Streams put together, padded, cut short and damaged.
odd_streams() {
    gzip -c numbers > n.gz
    zstd -qc numbers > n.zst
    local two; two=$(cat numbers numbers | sum)
    ok "two gzip members" '[ "$(cat n.gz n.gz | "$bin" -dc | sum)" = "$two" ]'
    ok "two zstd frames" '[ "$(cat n.zst n.zst | "$bin" -dc | sum)" = "$two" ]'
    ok "gzip then zstd" '[ "$(cat n.gz n.zst | "$bin" -dc | sum)" = "$two" ]'
    ok "a skippable frame" '[ "$({ printf "\x53\x2a\x4d\x18\x05\x00\x00\x00abcde"; cat n.zst; } | "$bin" -dc | sum)" = "$(sum < numbers)" ]'
    ok "zero padding" '{ cat n.gz; head -c 9000 /dev/zero; } | "$bin" -t'
    { cat n.gz; echo junk; } > junk.gz
    ok "trailing junk warns" '[ "$("$bin" -dc junk.gz 2>/dev/null | sum)" = "$(sum < numbers)" ]; "$bin" -t junk.gz 2>/dev/null; [ $? = 2 ]'
    local f cut
    for f in n.gz n.zst; do
        for cut in 1 3 5 9 20 1000 50000; do
            ok "$f cut to $cut bytes" '! head -c $cut $f | "$bin" -t 2>/dev/null'
        done
        ok "$f without its last byte" '! head -c -1 $f | "$bin" -t 2>/dev/null'
        for cut in 40 5000 60000; do
            ok "$f damaged at $cut" '! { head -c $cut $f; printf "\xa5\x5a\xa5"; tail -c +$((cut + 4)) $f; } | "$bin" -t 2>/dev/null'
        done
    done
    ok "plain text is refused" '! "$bin" -dc < numbers 2>/dev/null'
    ok "a window over the limit is refused" '! head -c 300000000 /dev/zero | zstd -qc --long=28 | "$bin" -t 2>/dev/null'
    ok "and allowed when asked for" 'head -c 300000000 /dev/zero | zstd -qc --long=28 | "$bin" -t --memory 28'
    echo "$checks $fails" > "$dir/.count.$1"
}

# Uncompressing with and without a thread that writes: the same data, faults and statuses.
writing() {
    gzip -c mixed > m.gz
    zstd -qc mixed > m.zst
    { head -c 900000 m.gz; printf "\xa5\x5a\xa5"; tail -c +900004 m.gz; } > bad-m.gz
    { head -c 900000 m.zst; printf "\xa5\x5a\xa5"; tail -c +900004 m.zst; } > bad-m.zst
    head -c 900000 m.gz > cut-m.gz
    head -c 900000 m.zst > cut-m.zst
    local f p status want; want=$(cat mixed mixed | sum)
    for p in 1 2 5; do
        ok "gzip and zstd together, $p threads" '[ "$(cat m.gz m.zst | "$bin" -dc -p$p | sum)" = "$want" ]'
        for f in m.gz m.zst; do
            ok "$f as a file, $p threads" '[ "$("$bin" -dc -p$p $f | sum)" = "$(sum < mixed)" ]'
            ok "$f when the reader leaves, $p threads" '[ "$("$bin" -dc -p$p $f 2>/dev/null | head -c 9 | sum)" = "$(head -c 9 mixed | sum)" ]'
            [ ! -e /dev/full ] || ok "$f with no room, $p threads" \
                'said=$("$bin" -dc -p$p $f 2>&1 >/dev/full); [ $? = 1 ] && [ "$(echo "$said" | grep -c "stdout: No space")" = 1 ]'
        done
        for f in bad-m.gz bad-m.zst cut-m.gz cut-m.zst; do
            "$bin" -dc -p$p $f > "$f.$p" 2> "$f.$p.said"
            status=$?
            ok "$f fails, $p threads" '[ $status = 1 ]'
            ok "$f gives the same data and message, $p threads" 'cmp -s $f.1 $f.$p && cmp -s $f.1.said $f.$p.said && [ -s $f.1.said ]'
        done
    done
    echo "$checks $fails" > "$dir/.count.$1"
}

# Files in place.
in_place() {
    mkdir work && cd work
    cp ../numbers a && chmod 640 a && touch -d '2020-02-03 04:05:06 UTC' a
    local want; want=$(sum < a)
    ok "compress in place" '"$bin" a && [ ! -e a ] && [ -e a.gz ] && gzip -t a.gz'
    ok "keeps mode and time" '[ "$(stat -c "%a %Y" a.gz)" = "640 1580702706" ]'
    ok "uncompress in place" '"$bin" -d a.gz && [ ! -e a.gz ] && [ "$(sum < a)" = "$want" ]'
    ok "mode and time survive" '[ "$(stat -c "%a %Y" a)" = "640 1580702706" ]'
    ok "keep with zstd" '"$bin" -zk a && [ -e a ] && zstd -tq a.zst'
    ok "no overwriting" '! "$bin" -zk a 2>/dev/null; "$bin" -zkf a'
    ok "already compressed" '! "$bin" -z a.zst 2>/dev/null; [ -e a.zst ]'
    ok "uncompress over a file needs -f" '! "$bin" -d a.zst 2>/dev/null; "$bin" -df a.zst && [ ! -e a.zst ]'
    ok "gzip restores the name" '"$bin" -k a && mv a.gz b.gz && rm -f a && gzip -dN b.gz && [ "$(sum < a)" = "$want" ]'
    ok "so do we" 'gzip -k a && mv a.gz b.gz && rm a && "$bin" -dN b.gz && [ "$(sum < a)" = "$want" ]'
    ok "a stored path is not followed" 'printf "\x1f\x8b\x08\x08\0\0\0\0\0\x03../up\0\x03\0\0\0\0\0\0\0\0\0" > c.gz; "$bin" -dN c.gz && [ -e up ] && [ ! -e ../up ]'
    ok "-n leaves the name out" '! "$bin" -nc a | head -c 40 | tail -c +11 | grep -qa "^a"'
    ok "missing file" '! "$bin" nothing 2>/dev/null'
    ok "a bad file leaves nothing" 'gzip -c a | head -c 5000 > bad.gz; ! "$bin" -d bad.gz 2>/dev/null; [ -e bad.gz ] && [ "$(ls | grep -c bad)" = 1 ]'
    mkdir -p tree/sub && cp a tree/x && cp a tree/sub/y
    ok "recursive" '"$bin" -r tree && [ -e tree/x.gz ] && [ -e tree/sub/y.gz ] && "$bin" -dr tree && [ "$(sum < tree/sub/y)" = "$want" ]'
    ok "list" 'gzip -kf a; "$bin" -l a.gz | tail -1 | grep -qE "^ +$(stat -c %s a.gz) +$(stat -c %s a) +[0-9.]+% a$"'
    # macOS file systems only take UTF-8 names.
    [ "$(uname)" = Darwin ] || ok "odd names" 'cp a -- "-w $(printf "\xff")" && "$bin" -- "-w $(printf "\xff")" && [ -e "-w $(printf "\xff").gz" ]'
    cd ..
    echo "$checks $fails" > "$dir/.count.$1"
}

# What tests/dropin.py doesn't compare: under gzip's and zstd's names, in a folder of its own.
as_others() {
    mkdir others && cd others || return
    local name d i f with
    for name in gzip gunzip zstd; do ln -s "$bin" $name; done
    d=$(pwd)
    zstd_c() { "$d/zstd" -qc "$@"; }
    zstd_d() { "$d/zstd" -dqc "$@"; }

    # Dictionaries of both kinds, long matches and patches, both ways.
    mkdir many
    for i in $(seq 1000 1400); do
        echo "{\"id\": $i, \"user\": \"name$((i % 7))\", \"tags\": [\"red\", \"blue$((i % 5))\"], \"score\": $((i * 37 % 1009))}" > many/$i
    done
    zstd -q --train many/* -o trained --maxdict=4096 2>/dev/null
    cat many/10* > raw
    for with in trained raw ../numbers; do
        for f in many/1399 ../mixed ../empty; do
            for i in 1 3 6; do
                ok "zstd reads $f with dictionary $with, level $i" 'zstd_c -$i -D $with $f | zstd -dqc -D $with | cmp -s - $f'
                ok "we read $f with dictionary $with, level $i" 'zstd -qc -$i -D $with $f | zstd_d -D $with | cmp -s - $f'
            done
        done
    done
    ok "a dictionary helps" '[ $(zstd_c -D trained many/1399 | wc -c) -lt $(($(zstd_c many/1399 | wc -c) * 2 / 3)) ]'
    ok "the wrong dictionary is noticed" '! zstd_c -D trained raw | "$d/zstd" -dqc -D raw >/dev/null 2>&1'
    { cat ../mixed ../noise; echo new; cat ../mixed; } > longer
    ok "zstd reads long matches" 'zstd_c --long longer | zstd -dqc | cmp -s - longer'
    ok "long matches help" '[ $(zstd_c --long longer | wc -c) -lt $(($(zstd_c longer | wc -c) * 2 / 3)) ]'
    ok "zstd reads our patch" 'zstd_c --patch-from=../mixed longer > p.zst && zstd -dqc --patch-from=../mixed p.zst | cmp -s - longer'
    ok "the patch is small" '[ $(wc -c < p.zst) -lt 1000000 ]'
    ok "we read its patch" 'zstd -qc --patch-from=../mixed longer | zstd_d --patch-from=../mixed | cmp -s - longer'

    # Options that came after the version of zstd we follow.
    ok "takes --max" 'zstd_c --max longer | zstd -dqc | cmp -s - longer'
    ok "takes --jobsize" 'zstd_c --jobsize=2M longer | zstd -dqc | cmp -s - longer && ! zstd_c --jobsize=2X longer >/dev/null 2>&1'
    ok "takes sizes in G" 'zstd_c longer | zstd_d --memory=1GiB | cmp -s - longer && zstd_c longer | zstd_d -M2G | cmp -s - longer'

    # A change to the input leaves the output well after it as it was.
    { head -c 1000000 longer; echo inserted; tail -c +1000001 longer; } > changed
    for name in gzip zstd; do
        "$d/$name" -qc --rsyncable longer > a.$name
        "$d/$name" -qc --rsyncable changed > b.$name
        # Without the checksum and size at the end.
        ok "--rsyncable for $name" '[ "$(tail -c 1000000 a.$name | head -c 999980 | sum)" = "$(tail -c 1000000 b.$name | head -c 999980 | sum)" ]'
    done

    # A signal removes the unfinished file, and the process ends of it.
    for i in INT TERM HUP; do
        for name in gzip zstd; do
            ok "$name stops for SIG$i" '[ "$(python3 -c "$interrupt" "$d/$name" $i)" = "True False" ]'
        done
    done

    # Only root can give files away.
    if [ "$(uname)" = Linux ] && sudo -n true 2>/dev/null; then
        cp ../numbers owned && sudo -n chown 12:34 owned && sudo -n chmod 640 owned
        ok "keeps the owner" 'sudo -n "$d/gzip" owned && [ "$(stat -c "%u %g %a" owned.gz)" = "12 34 640" ]'
        ok "keeps it when uncompressing" 'sudo -n "$d/gunzip" owned.gz && [ "$(stat -c "%u %g %a" owned)" = "12 34 640" ]'
        ok "zstd keeps it" 'sudo -n "$d/zstd" -q owned && [ "$(stat -c "%u %g %a" owned.zst)" = "12 34 640" ]'
    fi
    cd ..
    echo "$checks $fails" > "$dir/.count.$1"
}

# Start a program on a large file, send it a signal once it writes, and tell whether it ended of that
# and whether it left anything.
interrupt='
import os, signal, subprocess, sys, time
sent = getattr(signal, "SIG" + sys.argv[2])
with open("big", "wb") as f: f.truncate(3 << 30)
out = "big" + (".gz" if sys.argv[1].endswith("gzip") else ".zst")
p = subprocess.Popen([sys.argv[1], "-k", "-9", "big"], stderr=subprocess.DEVNULL, preexec_fn=lambda: signal.signal(sent, signal.SIG_DFL))
while not os.path.exists(out) and p.poll() is None: time.sleep(0.01)
time.sleep(0.05)
p.send_signal(sent)
print(p.wait() == -sent, os.path.exists(out))
'

n=0
for part in round_trips reads_theirs odd_streams writing in_place as_others; do n=$((n + 1)); $part $n & done
wait
checks=0
for i in 1 2 3 4 5 6; do
    read -r c f < ".count.$i" || { echo "part $i didn't finish"; f=1; c=0; }
    checks=$((checks + c)); fails=$((fails + f))
done
echo "$checks checks, $fails failed"
[ "$fails" = 0 ]
