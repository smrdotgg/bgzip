# bgzip

gzip and Zstandard, both compression and decompression, written from scratch in
[Blood](https://blood-lang.org). It has no C code and no unsafe blocks: every array access is
bounds-checked, unless the compiler proves that it can't fail.

[Install](#install) · [In place of gzip and zstd](#in-place-of-gzip-and-zstd) · [Use](#use) · [Benchmarks](#benchmarks) · [How it works](#how-it-works)

It reads and writes the standard formats, so `gzip`, `pigz`, `zstd` and `bgzip` can open each
other's files. Started as `gzip` or `zstd`, it behaves like that program.

## Install

```sh
curl -fsSL https://raw.githubusercontent.com/smrdotgg/bgzip/main/install.sh | sh
```

| Platform | Needs |
|---|---|
| Linux x86-64 | glibc 2.25 (Ubuntu 18.04, Debian 10, RHEL 8 or newer) and a CPU with AVX2 |
| Linux ARM64 | glibc 2.25 |
| macOS on Apple silicon | macOS 15 or newer |

The script checks the download against its SHA-256 sum and puts one file in `~/.local/bin`. To
choose another place or version:

```sh
curl -fsSL https://raw.githubusercontent.com/smrdotgg/bgzip/main/install.sh | BGZIP_DIR=/usr/local/bin BGZIP_VERSION=v0.3.0 sh
```

You can also take an archive from the [releases page](https://github.com/smrdotgg/bgzip/releases).

htslib, a genomics library, has a different program that is also called `bgzip`. If you use it,
install this one into a directory of its own.

## In place of gzip and zstd

The program goes by the name it's started with. As `gzip`, `gunzip` or `zcat` it takes GNU gzip's
options, and as `zstd`, `unzstd`, `zstdcat` or `zstdmt` those of Meta's zstd. Output, messages, prompts
and exit statuses are the same too, so scripts, `tar` and other programs needn't know. To install it
with links for all of these names:

```sh
curl -fsSL https://raw.githubusercontent.com/smrdotgg/bgzip/main/install.sh | BGZIP_LINKS=yes sh
```

They take effect where `~/.local/bin` comes before `/usr/bin` in your `PATH`. To go back, delete the links.

[`tests/dropin.py`](tests/dropin.py) runs over a thousand commands with the real program and with this
one, and compares everything they print and every file they leave. It follows gzip 1.12 and zstd 1.5.5, the ones in
Ubuntu 24.04. Of what newer zstds added, it takes `--max`, `--jobsize` and sizes in G.

What's different:

- Compressed files have other bytes and slightly other sizes.
- It uses every CPU by default. `zstd -T1` and `bgzip -p 1` don't.
- zstd's levels from 13 up give what level 12 does, for now, and `--fast` what level 1 does.
- `zstd --train` isn't there yet, nor are `--format=xz`, `lzma` and `lz4`. Dictionaries themselves work.
- Of the old formats gzip reads, `.Z` and `.zip` work but `pack` and `lzh` don't.
- `gzip -l` shows the right size and ratio for files of several members.

## Use

Under its own name the program has gzip's options, some of pigz's, and `-z` for Zstandard.

```sh
bgzip notes.txt             # notes.txt.gz replaces notes.txt
bgzip -z -9 -k notes.txt    # notes.txt.zst, and keep notes.txt
bgzip -d notes.txt.gz       # uncompress; the format is detected
tar c src | bgzip -z > src.tar.zst
bgzip -b big.tar            # time compression and decompression in memory
```

gzip has levels 0 to 9 and Zstandard 1 to 12. Compression uses every CPU, or as many threads as
`-p` says, and the output is the same for any number of threads. Uncompressing uses one thread, and
one more to write unless `-p 1` is given. `bgzip --help` lists the rest.

## Benchmarks

<!-- benchmarks: written by bench/report.py -->
Speeds are in MB/s of uncompressed data, on the 212 MB
[Silesia corpus](https://sun.aei.polsl.pl/~sdeor/index.php?page=silesia), on GitHub's runners with
4 CPUs: AMD EPYC 7763 64-Core Processor (x86) and Neoverse-V3 (ARM).

**Compressing**

|  | Size | x86, 1 thread | x86, 4 CPUs | ARM, 1 thread | ARM, 4 CPUs |
|---|---:|---:|---:|---:|---:|
| GNU gzip -6 | 68.2 MB | 26 |  | 35 |  |
| pigz -6 | 68.2 MB | 27 | 86 | 37 | 145 |
| **bgzip -6** | 67.5 MB | 75 | 167 | 106 | 414 |
| zstd -3 | 66.5 MB | 187 | 349 | 323 | 1048 |
| **bgzip -z -3** | 66.6 MB | 161 | 362 | 297 | 1000 |

**Uncompressing**

|  | x86 | ARM |
|---|---:|---:|
| GNU gzip | 167 | 209 |
| pigz | 324 | 427 |
| **bgzip**, gzip file | 664 | 939 |
| zstd | 881 | 1107 |
| **bgzip**, zstd file | 766 | 1097 |

The best C libraries are still faster. This is bgzip's speed as a share of libdeflate's and libzstd's,
in memory on one thread, with its output size next to theirs. These ran on
other runners, some with other CPUs:

|  | Size | Compress, x86 | ARM | Uncompress, x86 | ARM |
|---|---:|---:|---:|---:|---:|
| gzip -1 | +0.72% | 84% | 93% | 81% | 86% |
| gzip -6 | −0.02% | 73% | 78% | 79% | 84% |
| gzip -9 | −0.01% | 82% | 84% | 79% | 83% |
| zstd -1 | +0.19% | 77% | 79% | 86% | 97% |
| zstd -3 | +0.71% | 77% | 87% | 87% | 99% |
| zstd -6 | +0.43% | 70% | 84% | 90% | 104% |
| zstd -9 | +0.37% | 62% | 70% | 92% | 103% |
| zstd -12 | +0.36% | 61% | 73% | 91% | 101% |
<!-- end of benchmarks -->

[All results](bench/results.md) has the other levels, the versions and the method. To repeat them,
run the [Bench workflow](.github/workflows/bench.yml) in a fork, or time a file of your own with
`bgzip -b`.

## How it works

- **Inflate** decodes from tables whose entries hold all that a symbol needs, and takes several
  symbols from each 64-bit load.
- **Deflate** cuts the input into 1 MiB jobs like pigz. Each job sees the 32 KiB before it and
  ends on a byte boundary, so the jobs' outputs can be joined. The hash chains, lazy matching and
  block splitting follow libdeflate's design.
- **Zstandard decompression** handles everything in the format. Large windows go through a ring
  buffer.
- **Zstandard compression** has three match finders: one hash table for levels 1 and 2, two for 3
  and 4, and a SIMD search of hash rows with lazy matching from 5 up. The parameters follow
  the reference encoder's levels. `--long` and `--patch-from` add a finder that samples the data by
  a rolling hash and so can look back much further.
- **CRC-32 and xxHash64** come from Blood's standard library. Everything read is checked.

`src/stream/` runs these on files and pipes with a fixed amount of memory.

## Tests

`blood test --release` runs the unit tests. `tests/interop.sh` then exchanges files with the
system's `gzip`, `pigz` and `zstd` in both directions and compares SHA-256 sums. It also tries
damaged and cut-off files. `tests/dropin.py` compares the command with the ones it stands in for.
[CI](https://github.com/smrdotgg/bgzip/actions/workflows/ci.yml) runs the first two on Linux x86-64, Linux
ARM64 and macOS, and the last on Linux.

## Build it yourself

You need [Blood](https://blood-lang.org) 0.0.19.

```sh
git clone https://github.com/smrdotgg/bgzip && cd bgzip
blood build -o build/bgzip
```

On x86-64 the program needs AVX2 by default. For an older CPU, build with `BLOOD_CPU=generic`.

## Thanks

To the authors of [libdeflate](https://github.com/ebiggers/libdeflate) and
[Zstandard](https://github.com/facebook/zstd), whose designs this follows in many places. The
code here is new.

[MIT license](LICENSE)
