#!/bin/sh
# Get what the benchmarks need: `fetch.sh corpus` for the Silesia corpus, `fetch.sh rivals` for
# the C libraries and the `zstd` command that `bgzip` is measured against.
set -eu
cd "$(dirname "$0")"

corpus() {
    sum=0b5ec70c8048321525f820bc1d76429840bd22ee2c7a116175253a0fec2c724d
    [ ! -f corpus/silesia.tar ] || return 0
    mkdir -p corpus/files
    for url in https://sun.aei.polsl.pl/~sdeor/corpus/silesia.zip https://mattmahoney.net/dc/silesia.zip; do
        curl -fsSL --retry 2 -m 300 -o corpus/silesia.zip "$url" && unzip -qo corpus/silesia.zip -d corpus/files && break
        echo "no corpus at $url" >&2
    done
    # Fixed names, order and headers, so that every machine gets the same bytes.
    (cd corpus/files && tar --format=ustar --owner=0 --group=0 --numeric-owner --mode=644 --mtime=@0 \
        -cf ../silesia.tar dickens mozilla mr nci ooffice osdb reymont samba sao webster x-ray xml)
    echo "$sum  corpus/silesia.tar" | sha256sum -c -
    rm -r corpus/files corpus/silesia.zip
}

rivals() {
    [ ! -x rivals/rivals ] || [ ! -x rivals/zstd ] || return 0
    src=$(mktemp -d)
    git clone -q --depth 1 -b v1.27 https://github.com/ebiggers/libdeflate "$src/libdeflate"
    git clone -q --depth 1 -b v1.5.7 https://github.com/facebook/zstd "$src/zstd"
    make -s -C "$src/zstd/lib" libzstd.a -j4
    make -s -C "$src/zstd/programs" zstd -j4
    mkdir -p rivals
    cp "$src/zstd/programs/zstd" rivals/zstd
    cc -O3 -I"$src/libdeflate" -I"$src/zstd/lib" rivals.c "$src"/libdeflate/lib/*.c \
        "$src"/libdeflate/lib/*/*.c "$src/zstd/lib/libzstd.a" -o rivals/rivals
    rm -rf "$src"
}

"$1"
