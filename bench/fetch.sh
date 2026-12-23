#!/bin/sh
# Fetch the Silesia corpus and build the C libraries that `bgzip` is measured against.
set -eu
cd "$(dirname "$0")"
mkdir -p corpus rivals

if [ ! -f corpus/silesia.tar ]; then
    curl -fsSL --retry 3 -o corpus/silesia.zip https://mattmahoney.net/dc/silesia.zip
    mkdir -p corpus/files
    unzip -qo corpus/silesia.zip -d corpus/files
    # Plain concatenation behind fixed headers, so that every machine gets the same bytes.
    tar --sort=name --format=ustar --owner=0 --group=0 --numeric-owner --mode=644 --mtime=@0 \
        -cf corpus/silesia.tar -C corpus/files $(ls corpus/files)
    rm -r corpus/files corpus/silesia.zip
fi

if [ ! -x rivals/rivals ]; then
    [ -d rivals/libdeflate ] || git clone -q --depth 1 -b v1.27 https://github.com/ebiggers/libdeflate rivals/libdeflate
    [ -d rivals/zstd ] || git clone -q --depth 1 -b v1.5.7 https://github.com/facebook/zstd rivals/zstd
    make -s -C rivals/zstd/lib libzstd.a -j4
    cc -O3 -Irivals/libdeflate -Irivals/zstd/lib rivals.c \
        rivals/libdeflate/lib/*.c rivals/libdeflate/lib/*/*.c rivals/zstd/lib/libzstd.a -o rivals/rivals
fi
