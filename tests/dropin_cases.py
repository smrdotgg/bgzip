"""The commands dropin.py compares. A case is a command, or a command and marks."""
# ANY is also for where we differ on purpose: the ratio of files with several members, which gzip gets
# wrong, and how soon damage is noticed.
SIZES, STREAM, TTY, ANY = "SIZES", "STREAM", "TTY", "ANY"

GZIP = [
    # Compressing in place.
    "gzip a", "gzip a b c empty", "gzip -k a", "gzip -9 a", "gzip -1 a", "gzip --fast a", "gzip --best a",
    "gzip -n a", "gzip --no-name a", "gzip -N a", "gzip -m a", "gzip -M a", "gzip -T a",
    "gzip a.gz", "gzip t.tgz", "gzip -f a.gz", "gzip nothing", "gzip nothing c", "gzip d", "gzip -r d", "gzip -rk d", ("gzip -rv d", SIZES),
    "gzip link", "gzip -f link", "gzip -k link", "gzip -c link >/dev/null", "gzip b", "gzip hard", "gzip -f hard", "gzip -k hard", "gzip -c hard > /dev/null",
    "gzip -S .foo a", "gzip -S foo a", "gzip --suffix=.foo a", "gzip --suffix .foo a", "gzip -S '' a", "gzip -S .foo a; gzip -d -S .foo a.foo",
    "touch a.gz; gzip a", "gzip -f a", "gzip -fk a b", "gzip -q a", "gzip a 2>/dev/null", "gzip 'sp ace'", "gzip -- -dash", "gzip ./-dash", "gzip -dash",
    ("gzip -v a", SIZES), ("gzip -v a b c empty noise", SIZES), ("gzip -vk c", SIZES), ("gzip -cv a >/dev/null", SIZES), ("gzip -v < a > o.gz", SIZES), ("gzip -rv d", SIZES),
    "gzip -a a", "gzip --ascii a", "gzip --synchronous a", "gzip --rsyncable a", "gzip -b 14 a", "gzip -Z a", "gzip --lzw a",
    "chmod 000 c; gzip c", "chmod 444 a; gzip a", "chmod 4755 a; gzip a", "mkdir ro; cp a ro; chmod 555 ro; gzip ro/a; chmod 755 ro", "gzip /dev/null", "gzip -f /dev/null", "mkfifo p; gzip p",
    "gzip q-gz", "gzip r_z", "gzip s.Z", "gzip -S .foo a.gz", "gzip -q a.gz", "gzip -qa a", "gzip --bits 3 a", "gzip -q d", "gzip -q hard", "gzip -q /dev/null", "gzip -qk a", "ln -s x d/l; gzip -r d", "ln -s e d/l; gzip -r d",
    "chmod 2755 a; gzip a", "chmod 1755 a; gzip a", "gzip -r nothing", "gzip d/", "gzip -r d/", "n=$(printf %0254d 1); cp -p a $n; gzip $n", "gzip -c /proc/version | gzip -d | cksum", "gzip -Nq a", "touch new.gz; mv a new; gzip -v new", ("gzip -qv a", SIZES), ("gzip -vq a", SIZES),
    # Streams.
    ("gzip -c a", STREAM), ("gzip < a", STREAM), ("gzip -c < a", STREAM), ("gzip - < a", STREAM), ("cat a | gzip", STREAM), ("gzip -c a b", STREAM), ("gzip -c a - b < c", STREAM),
    ("gzip -c9n a", STREAM), ("gzip -nc a", STREAM), ("gzip -c nothing a", STREAM), ("gzip < /dev/null", STREAM), ("gzip -cr d", STREAM), "gzip -c a > /dev/full",
    "gzip -c a | head -c 1 | wc -c", ("gzip --stdout a", STREAM), ("gzip --to-stdout a", STREAM), ("gzip -kc a", STREAM), "gzip -c a b | gzip -d | cksum",
    # Uncompressing in place.
    "rm a; gzip -d a.gz", "rm a; gunzip a.gz", "gzip -d a.gz", "gunzip a", "gunzip -k a.gz", "gunzip -f a.gz", "gunzip -fk a.gz", "rm a; gunzip a", "rm a b; gunzip a b", "rm a; gunzip a.gz nothing.gz",
    "gunzip t.tgz", "gunzip s.Z", "gunzip s", "gunzip q-gz", "gunzip r_z", "gunzip odd.xyz", "gunzip -S .xyz odd.xyz", "gunzip -S xyz odd.xyz", "gunzip -S .xyz odd", "gunzip nameless.gz",
    "mv a.gz n.gz; rm a; gunzip -N n.gz", "mv a.gz n.gz; rm a; gunzip -n n.gz", "mv a.gz n.gz; gunzip -N n.gz", "gunzip -N nameless.gz", "gunzip -N t.tgz", "gunzip -vN n.gz; true",
    "gunzip two.gz", "gunzip junk.gz", "gunzip padded.gz", "gunzip cut.gz", ("gunzip bad.gz", ANY), "gunzip crc.gz", "gunzip len.gz", "gunzip -q junk.gz", "gunzip empty", "cp empty e.gz; gunzip e.gz", "cp c c.gz; gunzip c.gz",
    "gunzip nothing", "gunzip d", "gunzip -r d", "gzip -r d; gunzip -r d", ("gzip -r d; gunzip -rv d", SIZES), "rm a; gunzip -v a.gz", "rm a b; gunzip -v a.gz b.gz", "gunzip -vk nameless.gz", ("gunzip -v two.gz", ANY), "ln -s a.gz l.gz; gunzip l.gz", "ln -s a.gz l.gz; gunzip -f l.gz", "ln b.gz h.gz; gunzip h.gz",
    "gunzip -q a.gz", "gunzip b.gz < /dev/null", "printf 'y\\n' | gunzip a.gz", "gunzip noise", "mv noise noise.gz; gunzip noise.gz", "head -c 1 a.gz > o.gz; gunzip o.gz", "head -c 2 a.gz > o.gz; gunzip o.gz", "head -c 12 a.gz > o.gz; gunzip o.gz",
    "printf '\\037\\213\\010\\000' > o.gz; gunzip o.gz", "printf '\\037\\213\\010\\100AAAAAAAAAAAAAA' > o.gz; gzip -tv o.gz", "printf '\\037\\213\\010\\002AAAAAAAAAAAAAA' > o.gz; gzip -tv o.gz", "(printf '\\037\\213\\010\\004\\000\\000\\000\\000\\000\\003\\003\\000abc'; gzip -nc c | tail -c +11) > o.gz; gzip -tv o.gz; gunzip -v o.gz; gunzip o.gz", "printf '\\037\\213\\007\\000AAAAAAAAAAA' > o.gz; gunzip o.gz", "printf '\\037\\213\\010\\040AAAAAAAAAAAAAA' > o.gz; gunzip o.gz",
    "mv a.gz A.GZ; gunzip A.GZ", "mv t.tgz T.TGZ; gunzip T.TGZ", "cp a.gz .gz; gunzip .gz", "cp a.gz d/.gz; gunzip d/.gz", "gunzip -S .foo nothing", "gunzip nothing.gz", "gunzip nothing.foo", "gunzip -S .foo nothing.foo", "gunzip -q nothing", "gunzip -q a", "gunzip -r nothing",
    # Uncompressing streams.
    "zcat a.gz", "zcat a", "zcat a b", "zcat < a.gz", "zcat - < a.gz", "gzip -dc a.gz", "gunzip -c a.gz b.gz", "gunzip < a.gz", "cat a.gz b.gz | gunzip", "zcat two.gz", "zcat junk.gz", "zcat -q junk.gz", "zcat padded.gz", "zcat cut.gz", ("zcat bad.gz | wc -l", ANY), "zcat crc.gz", "zcat len.gz",
    "zcat c", "zcat -f c", "zcat -f a", "zcat -f < c", "zcat -f empty", "zcat -f c a.gz", "gzip -cdf c", "gzip -cdfq noise | cksum", "zcat empty", "zcat < empty", "gunzip < c", "gunzip -c c", "zcat nothing", "zcat nothing a.gz", "zcat d", "zcat -r d; true", "zcat a.zst", "gunzip a.zst", "zcat -v a.gz >/dev/null", "zcat -fv c", "zcat -f junk.gz", "zcat -f < empty", "gzip -df < c", "gunzip -vN < a.gz", "gzip -dcr d", "gzip -k d/x; gzip -tvr d", ("gzip -k d/x; gzip -lr d", SIZES), ("gzip -k d/x; gzip -lvr d", SIZES),
    # Testing and listing.
    "gzip -t a.gz", "gzip -tv a.gz", "gzip -tv a.gz b.gz two.gz", "gzip -t cut.gz", ("gzip -t bad.gz", ANY), "gzip -t crc.gz", "gzip -t len.gz", "gzip -tv crc.gz", "gzip -t junk.gz", "gzip -tv junk.gz", "gzip -t c", "gzip -t a", "gzip -t < a.gz", "gzip -tv < a.gz", "gzip -t nothing", "gzip -t d", "gzip -t empty", "gunzip -t a.gz", "gzip -tr d", "gzip -tk a.gz",
    "gzip -l a.gz", ("gzip -l a.gz b.gz two.gz", ANY), "gzip -l a.gz b.gz", "gzip -lv a.gz", "gzip -lv a.gz b.gz", "gzip -lN a.gz", "gzip -lvN a.gz nameless.gz", "gzip -lq a.gz", "gzip -lqv a.gz b.gz", "gzip -l < a.gz", "gzip -lv < a.gz", "gzip -l a", "gzip -l c", "gzip -l cut.gz", "gzip -l nothing", "gzip -l nothing a.gz", "gzip -l d", "gzip -l t.tgz", "gzip -l empty", "gzip -l junk.gz", "gzip -l", "gunzip -l a.gz", "zcat -l a.gz", "gzip -lr d", "gzip -c empty > z.gz; gzip -l z.gz", ("gzip -c noise > z.gz; gzip -l z.gz", SIZES),
    # The command line.
    ("gzip --help", ANY), ("gzip -h", ANY), ("gzip -V", ANY), ("gzip --version", ANY), ("gzip -L", ANY), ("gzip --license", ANY), "gzip -x", "gzip --nonsense", "gzip --s a", "gzip --std a > /dev/null", "gzip --decomp a.gz -k -f", "gzip --re d", "gzip --suffix", "gzip -S", "gzip --stdout=3 a", "gzip -5x a", "gzip -0 a", "gzip -12 a", "gzip -19 a", "gzip a -k", "gzip a -d", "gzip a -- -k", ("gunzip --help", ANY), ("gunzip --version", ANY), ("zcat --help", ANY), ("zcat --version", ANY), "gunzip -x", "zcat -x",
    ("GZIP=-1 gzip -c a", STREAM), ("GZIP='-9 -n' gzip -c a", STREAM), "GZIP=-d gzip a.gz", "GZIP=-c gzip a", "GZIP=foo gzip a", "GZIP=-q gzip -d junk.gz", "GZIP= gzip a",
    # On a terminal.
    ("gzip -c a", TTY, SIZES, ANY), ("gzip", TTY), ("gzip -d", TTY), ("gunzip", TTY), ("zcat", TTY), ("gunzip -c c", TTY), ("zcat a.gz | head -3", TTY), ("echo n | gunzip a.gz", TTY), ("gunzip a.gz", TTY, "TYPED n\n"), ("gunzip a.gz", TTY, "TYPED y\n"), ("gunzip a.gz b.gz", TTY, "TYPED y\nyes\n"), ("gunzip a.gz", TTY, "TYPED \n"), ("gzip -k a", TTY, "TYPED Y\n"), ("gzip -v < a", TTY),
    # As other programs use it.
    "tar czf t.tar.gz d && tar tzf t.tar.gz", "tar cf - d | gzip | tar xzf - -C /tmp --to-stdout | cksum", "tar --use-compress-program='gzip -9' -cf t.tar.gz d && tar tf t.tar.gz", "zgrep 777 a.gz | head", "zcmp a.gz a", "zdiff a.gz b.gz | head -3", "zless -V >/dev/null; zmore a.gz </dev/null | head -2",
]

ZSTD = []

# Older formats. The archives' sizes on disk and gzip's idea of their checksums don't matter.
OLD = ["old.Z", "bits12.Z", "bits10.Z", "plain.Z", "resets.Z", "runs.Z", "nothing.Z", "short.Z", "wrong.Z"]
ZIP = ["deflated.zip", "stored.zip", "piped.zip", "two.zip", "bzip2.zip", "badcrc.zip", "cut.zip"]
for name in OLD + ZIP:
    GZIP += [f"zcat old/{name} | cksum", f"zcat < old/{name} | cksum", f"gzip -tv old/{name}", f"gunzip -S .zip -f old/{name}",
             f"gunzip -S .zip -fk old/{name}", (f"gzip -lv old/{name}", SIZES), (f"gunzip -S .zip -fv old/{name}", SIZES)]
GZIP += ["cat old/old.Z a.gz | zcat | cksum", "cat a.gz old/old.Z | zcat | cksum", "cat old/deflated.zip a.gz | zcat | cksum"]

# With and without an output file in the way.
GZIP += [(f"rm *.gz; {c}" if isinstance(c, str) else (f"rm *.gz; {c[0]}", *c[1:]))
         for c in GZIP[:GZIP.index("touch new.gz; mv a new; gzip -v new")] if (c if isinstance(c, str) else c[0]).startswith("gzip ")]

CASES = GZIP + ZSTD
