#!/bin/sh
# Get what the benchmarks need: `fetch.sh corpus` for the Silesia corpus, `fetch.sh rivals` for
# the C libraries and the `zstd` command that `bgzip` is measured against, and `fetch.sh tools` for
# the other fast programs (Linux only; needs cmake, and nasm on x86-64).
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
    git clone -q --depth 1 -b v1.6.0 https://github.com/facebook/zstd "$src/zstd"
    make -s -C "$src/zstd/lib" libzstd.a -j4
    make -s -C "$src/zstd/programs" zstd -j4
    mkdir -p rivals
    cp "$src/zstd/programs/zstd" rivals/zstd
    cc -O3 -I"$src/libdeflate" -I"$src/zstd/lib" rivals.c "$src"/libdeflate/lib/*.c \
        "$src"/libdeflate/lib/*/*.c "$src/zstd/lib/libzstd.a" -o rivals/rivals
    rm -rf "$src"
}

tools() {
    [ ! -e tools/done ] || return 0
    src=$(mktemp -d)
    mkdir -p tools
    get() { git -c advice.detachedHead=false clone -q --depth 1 -b "$1" "https://github.com/$2" "$src/$3"; }
    # What a build prints only matters if it fails.
    quietly() { "$@" >"$src/log" 2>&1 || { tail -40 "$src/log"; exit 1; }; }

    get v1.27 ebiggers/libdeflate libdeflate
    quietly cmake -S "$src/libdeflate" -B "$src/libdeflate/build" -DCMAKE_BUILD_TYPE=Release
    quietly cmake --build "$src/libdeflate/build" -j4 --target libdeflate-gzip
    find "$src/libdeflate/build" -name libdeflate-gzip -type f -exec cp {} tools/ \;

    get 2.3.3 zlib-ng/zlib-ng zlib-ng
    quietly cmake -S "$src/zlib-ng" -B "$src/zlib-ng/build" -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF
    quietly cmake --build "$src/zlib-ng/build" -j4 --target minigzip
    find "$src/zlib-ng/build" -name minigzip -type f -exec cp {} tools/ \;

    get v2.32.1 intel/isa-l isa-l
    quietly make -C "$src/isa-l" -f Makefile.unx -j4 progs
    cp "$src/isa-l/programs/igzip" tools/

    get v1.6.0 facebook/zstd zstd
    quietly make -C "$src/zstd/contrib/pzstd" -j4 pzstd
    cp "$src/zstd/contrib/pzstd/pzstd" tools/

    case $(uname -m) in
        x86_64) sum=a5a8db410a0fae951d21c52647f8de9b6fefa4d7825a7ebe0644496f410b2a3d ;;
        *) sum=e4bb5c2d5fb2d9c63f7de4c22643414febbfccbf2d110e71324f0ad2bfefb8bd ;;
    esac
    name=rapidgzip-0.17.0-linux-$(uname -m).tar.gz
    curl -fsSL -o "$src/$name" "https://github.com/mxmlnkn/rapidgzip/releases/download/rapidgzip-v0.17.0/$name"
    echo "$sum  $src/$name" | sha256sum -c -
    mkdir "$src/rapidgzip"
    tar xzf "$src/$name" -C "$src/rapidgzip"
    find "$src/rapidgzip" -name rapidgzip -type f -exec cp {} tools/ \;

    for name in libdeflate-gzip minigzip igzip pzstd rapidgzip; do [ -x "tools/$name" ]; done
    touch tools/done
    rm -rf "$src"
}

"$1"
