#!/bin/sh
# Build the release archive for one platform: package.sh NAME
set -eu
blood build -o build/bgzip
strip build/bgzip
mkdir -p dist
tar czf "dist/bgzip-$1.tar.gz" -C build bgzip -C .. LICENSE README.md
ls -l dist
