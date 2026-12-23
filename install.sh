#!/bin/sh
# Install bgzip from its GitHub releases:
#   curl -fsSL https://raw.githubusercontent.com/smrdotgg/bgzip/main/install.sh | sh
#
# BGZIP_DIR      where to put it (default: ~/.local/bin)
# BGZIP_VERSION  a release such as v0.2.0 (default: the latest)
set -eu

repo=https://github.com/smrdotgg/bgzip
dir=${BGZIP_DIR:-$HOME/.local/bin}
version=${BGZIP_VERSION:-latest}

die() { echo "bgzip install: $*" >&2; exit 1; }

case "$(uname -s)-$(uname -m)" in
    Linux-x86_64) name=linux-x86_64
        grep -qw avx2 /proc/cpuinfo || die "this build needs a CPU with AVX2 (2013 or newer)" ;;
    Linux-aarch64 | Linux-arm64) name=linux-arm64 ;;
    Darwin-arm64) name=macos-arm64 ;;
    *) die "there is no build for $(uname -s) on $(uname -m); see $repo#build-it-yourself" ;;
esac

if [ "$version" = latest ]; then from=$repo/releases/latest/download; else from=$repo/releases/download/$version; fi
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

file=bgzip-$name.tar.gz
curl -fsSL --retry 3 -o "$tmp/$file" "$from/$file" || die "can't download $from/$file"
curl -fsSL --retry 3 -o "$tmp/SHA256SUMS" "$from/SHA256SUMS" || die "can't download the checksums"
want=$(sed -n "s/^\([0-9a-f]*\)  $file\$/\1/p" "$tmp/SHA256SUMS")
if command -v sha256sum >/dev/null; then got=$(sha256sum "$tmp/$file"); else got=$(shasum -a 256 "$tmp/$file"); fi
[ -n "$want" ] && [ "${got%% *}" = "$want" ] || die "the download doesn't match its checksum"

tar xzf "$tmp/$file" -C "$tmp"
"$tmp/bgzip" --version >/dev/null || die "the program doesn't run here"
mkdir -p "$dir"
mv "$tmp/bgzip" "$dir/bgzip"
echo "Installed $("$dir/bgzip" --version) to $dir/bgzip"

found=$(command -v bgzip || true)
case "$found" in
    "$dir/bgzip") ;;
    "") echo "Add it to your PATH:  export PATH=\"$dir:\$PATH\"" ;;
    *) echo "Note: 'bgzip' still runs $found, which comes first in your PATH." ;;
esac
