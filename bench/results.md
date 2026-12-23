# Benchmark results, version 0.1.0

From [this run](https://github.com/smrdotgg/bgzip/actions/runs/51220817206) of the
[Bench workflow](../.github/workflows/bench.yml) on GitHub's runners, 23 December 2026. The file is
the Silesia corpus as one tar archive, 211,957,760 bytes. Every number is the best of several
rounds in which the tools take turns. Runners are shared machines, so differences of a few percent
mean nothing. Only compare numbers within one table: each table comes from a different machine.

## Whole commands

Each command reads a file and writes to a file in memory. `×` is relative to the first tool of the
same level. When uncompressing, pigz and zstd use extra threads for reading and writing.

### x86_64, AMD EPYC 9V74 80-Core Processor

4 CPUs; gzip 1.12, pigz 2.8, Zstandard CLI (64-bit) v1.5.7, by Yann Collet, bgzip 0.1.0

| gzip | threads | tool | size | MB/s | |
|---|---|---|---:|---:|---:|
| -1 | 1 | GNU gzip | 77,388,554 | 93 | 1.00× |
| -1 | 1 | pigz | 77,281,792 | 110 | 1.18× |
| -1 | 1 | bgzip | 74,037,581 | 187 | 2.02× |
| -1 | all | pigz | 77,188,223 | 303 | 3.27× |
| -1 | all | bgzip | 74,037,581 | 534 | 5.75× |
| -6 | 1 | GNU gzip | 68,238,516 | 29 | 1.00× |
| -6 | 1 | pigz | 68,246,969 | 31 | 1.09× |
| -6 | 1 | bgzip | 67,496,021 | 73 | 2.55× |
| -6 | all | pigz | 68,246,969 | 99 | 3.42× |
| -6 | all | bgzip | 67,496,021 | 205 | 7.12× |
| -9 | 1 | GNU gzip | 67,651,205 | 12 | 1.00× |
| -9 | 1 | pigz | 67,666,170 | 13 | 1.07× |
| -9 | 1 | bgzip | 66,708,259 | 29 | 2.43× |
| -9 | all | pigz | 67,666,170 | 45 | 3.74× |
| -9 | all | bgzip | 66,708,259 | 90 | 7.54× |
| -d |  | GNU gzip |  | 193 | 1.00× |
| -d |  | pigz |  | 361 | 1.87× |
| -d |  | bgzip |  | 628 | 3.25× |

| zstd | threads | tool | size | MB/s | |
|---|---|---|---:|---:|---:|
| -1 | 1 | zstd | 73,206,785 | 414 | 1.00× |
| -1 | 1 | bgzip | 73,369,674 | 338 | 0.82× |
| -1 | all | zstd | 73,292,046 | 846 | 2.04× |
| -1 | all | bgzip | 73,369,674 | 813 | 1.96× |
| -3 | 1 | zstd | 66,497,695 | 239 | 1.00× |
| -3 | 1 | bgzip | 66,632,047 | 211 | 0.88× |
| -3 | all | zstd | 66,217,816 | 470 | 1.96× |
| -3 | all | bgzip | 66,632,047 | 484 | 2.02× |
| -9 | 1 | zstd | 59,249,114 | 64 | 1.00× |
| -9 | 1 | bgzip | 59,362,437 | 40 | 0.62× |
| -9 | all | zstd | 59,183,787 | 128 | 1.99× |
| -9 | all | bgzip | 59,362,437 | 79 | 1.23× |
| -d |  | zstd |  | 1031 | 1.00× |
| -d |  | bgzip |  | 705 | 0.68× |

### aarch64, Neoverse-N2

4 CPUs; gzip 1.12, pigz 2.8, Zstandard CLI (64-bit) v1.5.7, by Yann Collet, bgzip 0.1.0

| gzip | threads | tool | size | MB/s | |
|---|---|---|---:|---:|---:|
| -1 | 1 | GNU gzip | 77,388,554 | 90 | 1.00× |
| -1 | 1 | pigz | 77,281,792 | 113 | 1.25× |
| -1 | 1 | bgzip | 74,037,581 | 221 | 2.45× |
| -1 | all | pigz | 77,188,223 | 421 | 4.67× |
| -1 | all | bgzip | 74,037,581 | 846 | 9.38× |
| -6 | 1 | GNU gzip | 68,238,516 | 35 | 1.00× |
| -6 | 1 | pigz | 68,246,969 | 37 | 1.06× |
| -6 | 1 | bgzip | 67,496,021 | 84 | 2.42× |
| -6 | all | pigz | 68,246,969 | 144 | 4.14× |
| -6 | all | bgzip | 67,496,021 | 326 | 9.37× |
| -9 | 1 | GNU gzip | 67,651,205 | 14 | 1.00× |
| -9 | 1 | pigz | 67,666,170 | 15 | 1.04× |
| -9 | 1 | bgzip | 66,708,259 | 37 | 2.60× |
| -9 | all | pigz | 67,666,170 | 59 | 4.11× |
| -9 | all | bgzip | 66,708,259 | 146 | 10.22× |
| -d |  | GNU gzip |  | 209 | 1.00× |
| -d |  | pigz |  | 430 | 2.05× |
| -d |  | bgzip |  | 705 | 3.36× |

| zstd | threads | tool | size | MB/s | |
|---|---|---|---:|---:|---:|
| -1 | 1 | zstd | 73,206,785 | 418 | 1.00× |
| -1 | 1 | bgzip | 73,369,674 | 347 | 0.83× |
| -1 | all | zstd | 73,292,046 | 1284 | 3.07× |
| -1 | all | bgzip | 73,369,674 | 1264 | 3.03× |
| -3 | 1 | zstd | 66,497,695 | 163 | 1.00× |
| -3 | 1 | bgzip | 66,632,047 | 153 | 0.94× |
| -3 | all | zstd | 66,217,816 | 601 | 3.69× |
| -3 | all | bgzip | 66,632,047 | 515 | 3.16× |
| -9 | 1 | zstd | 59,249,114 | 49 | 1.00× |
| -9 | 1 | bgzip | 59,362,437 | 27 | 0.56× |
| -9 | all | zstd | 59,183,787 | 174 | 3.54× |
| -9 | all | bgzip | 59,362,437 | 93 | 1.88× |
| -d |  | zstd |  | 966 | 1.00× |
| -d |  | bgzip |  | 708 | 0.73× |

## Libraries

Compression and decompression in memory on one thread, against libdeflate 1.27 (`d`, raw DEFLATE)
and libzstd 1.5.7 (`z`). Brackets show bgzip relative to C.

### x86_64, AMD EPYC 9V45 96-Core Processor

| | bgzip size | pack MB/s | unpack MB/s | C size | pack MB/s | unpack MB/s |
|---|---:|---:|---:|---:|---:|---:|
| d1 | 74,037,563 | 242 | 913 | 73,505,457 (+0.72%) | 296 (0.82×) | 1206 (0.76×) |
| d6 | 67,496,003 | 100 | 961 | 67,510,720 (-0.02%) | 158 (0.63×) | 1299 (0.74×) |
| d9 | 66,708,241 | 42 | 945 | 66,715,487 (-0.01%) | 78 (0.53×) | 1268 (0.74×) |

### x86_64, AMD EPYC 9V45 96-Core Processor

| | bgzip size | pack MB/s | unpack MB/s | C size | pack MB/s | unpack MB/s |
|---|---:|---:|---:|---:|---:|---:|
| z1 | 73,327,759 | 520 | 1577 | 73,191,105 (+0.19%) | 616 (0.85×) | 1864 (0.85×) |
| z3 | 66,600,391 | 310 | 1422 | 66,132,376 (+0.71%) | 388 (0.80×) | 1680 (0.85×) |

### x86_64, AMD EPYC 7763 64-Core Processor

| | bgzip size | pack MB/s | unpack MB/s | C size | pack MB/s | unpack MB/s |
|---|---:|---:|---:|---:|---:|---:|
| z6 | 61,494,696 | 52 | 811 | 61,231,298 (+0.43%) | 86 (0.61×) | 1043 (0.78×) |
| z9 | 59,294,193 | 31 | 841 | 59,073,917 (+0.37%) | 56 (0.55×) | 1071 (0.79×) |
| z12 | 58,121,235 | 15 | 848 | 57,910,162 (+0.36%) | 27 (0.54×) | 1096 (0.77×) |

### aarch64, Neoverse-N2

| | bgzip size | pack MB/s | unpack MB/s | C size | pack MB/s | unpack MB/s |
|---|---:|---:|---:|---:|---:|---:|
| d1 | 74,037,563 | 236 | 907 | 73,505,457 (+0.72%) | 258 (0.91×) | 1083 (0.84×) |
| d6 | 67,496,003 | 86 | 934 | 67,510,720 (-0.02%) | 119 (0.73×) | 1154 (0.81×) |
| d9 | 66,708,241 | 38 | 927 | 66,715,487 (-0.01%) | 60 (0.63×) | 1150 (0.81×) |

### aarch64, Neoverse-N2

| | bgzip size | pack MB/s | unpack MB/s | C size | pack MB/s | unpack MB/s |
|---|---:|---:|---:|---:|---:|---:|
| z1 | 73,327,759 | 380 | 1227 | 73,191,105 (+0.19%) | 484 (0.79×) | 1309 (0.94×) |
| z3 | 66,600,391 | 172 | 1025 | 66,132,376 (+0.71%) | 211 (0.82×) | 1106 (0.93×) |

### aarch64, Neoverse-N2

| | bgzip size | pack MB/s | unpack MB/s | C size | pack MB/s | unpack MB/s |
|---|---:|---:|---:|---:|---:|---:|
| z6 | 61,494,696 | 63 | 1026 | 61,231,298 (+0.43%) | 91 (0.69×) | 1110 (0.92×) |
| z9 | 59,294,193 | 34 | 936 | 59,073,917 (+0.37%) | 59 (0.57×) | 1063 (0.88×) |
| z12 | 58,121,235 | 17 | 889 | 57,910,162 (+0.36%) | 28 (0.63×) | 1010 (0.88×) |
