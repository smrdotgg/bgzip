# Benchmark results, version 0.2.0

From [this run](https://github.com/smrdotgg/bgzip/actions/runs/51233180778) of the
[Bench workflow](../.github/workflows/bench.yml) on GitHub's runners, 23 December 2026. The file is
the Silesia corpus as one tar archive, 211,957,760 bytes. Every number is the best of several
rounds in which the tools take turns. Runners are shared machines, so differences of a few percent
mean nothing. Only compare numbers within one table: each table comes from a different machine.

## Whole commands

Each command reads a file and writes to a file in memory. `×` is relative to the first tool of the
same level. When uncompressing, all but GNU gzip use extra threads for reading or writing.

### x86_64, AMD EPYC 7763 64-Core Processor

4 CPUs; gzip 1.12, pigz 2.8, Zstandard CLI (64-bit) v1.5.7, by Yann Collet, bgzip 0.2.0

| gzip | threads | tool | size | MB/s | |
|---|---|---|---:|---:|---:|
| -1 | 1 | GNU gzip | 77,388,554 | 80 | 1.00× |
| -1 | 1 | pigz | 77,281,792 | 90 | 1.12× |
| -1 | 1 | bgzip | 74,037,581 | 173 | 2.15× |
| -1 | all | pigz | 77,188,223 | 241 | 2.99× |
| -1 | all | bgzip | 74,037,581 | 447 | 5.55× |
| -6 | 1 | GNU gzip | 68,238,516 | 26 | 1.00× |
| -6 | 1 | pigz | 68,246,969 | 27 | 1.05× |
| -6 | 1 | bgzip | 67,496,021 | 75 | 2.85× |
| -6 | all | pigz | 68,246,969 | 86 | 3.27× |
| -6 | all | bgzip | 67,496,021 | 167 | 6.38× |
| -9 | 1 | GNU gzip | 67,651,205 | 11 | 1.00× |
| -9 | 1 | pigz | 67,666,170 | 11 | 1.03× |
| -9 | 1 | bgzip | 66,708,259 | 42 | 3.84× |
| -9 | all | pigz | 67,666,170 | 39 | 3.55× |
| -9 | all | bgzip | 66,708,259 | 90 | 8.21× |
| -d |  | GNU gzip |  | 167 | 1.00× |
| -d |  | pigz |  | 324 | 1.94× |
| -d |  | bgzip |  | 664 | 3.96× |

| zstd | threads | tool | size | MB/s | |
|---|---|---|---:|---:|---:|
| -1 | 1 | zstd | 73,206,785 | 328 | 1.00× |
| -1 | 1 | bgzip | 73,369,674 | 284 | 0.87× |
| -1 | all | zstd | 73,292,046 | 623 | 1.90× |
| -1 | all | bgzip | 73,369,674 | 615 | 1.88× |
| -3 | 1 | zstd | 66,497,695 | 187 | 1.00× |
| -3 | 1 | bgzip | 66,632,047 | 161 | 0.86× |
| -3 | all | zstd | 66,217,816 | 349 | 1.86× |
| -3 | all | bgzip | 66,632,047 | 362 | 1.93× |
| -9 | 1 | zstd | 59,249,114 | 50 | 1.00× |
| -9 | 1 | bgzip | 59,362,437 | 34 | 0.68× |
| -9 | all | zstd | 59,183,787 | 98 | 1.96× |
| -9 | all | bgzip | 59,362,437 | 64 | 1.30× |
| -d |  | zstd |  | 881 | 1.00× |
| -d |  | bgzip |  | 766 | 0.87× |

### aarch64, Neoverse-V3

4 CPUs; gzip 1.12, pigz 2.8, Zstandard CLI (64-bit) v1.5.7, by Yann Collet, bgzip 0.2.0

| gzip | threads | tool | size | MB/s | |
|---|---|---|---:|---:|---:|
| -1 | 1 | GNU gzip | 77,388,554 | 95 | 1.00× |
| -1 | 1 | pigz | 77,281,792 | 119 | 1.25× |
| -1 | 1 | bgzip | 74,037,581 | 244 | 2.57× |
| -1 | all | pigz | 77,188,223 | 444 | 4.69× |
| -1 | all | bgzip | 74,037,581 | 929 | 9.80× |
| -6 | 1 | GNU gzip | 68,238,516 | 35 | 1.00× |
| -6 | 1 | pigz | 68,246,969 | 37 | 1.05× |
| -6 | 1 | bgzip | 67,496,021 | 106 | 3.01× |
| -6 | all | pigz | 68,246,969 | 145 | 4.11× |
| -6 | all | bgzip | 67,496,021 | 414 | 11.71× |
| -9 | 1 | GNU gzip | 67,651,205 | 14 | 1.00× |
| -9 | 1 | pigz | 67,666,170 | 15 | 1.03× |
| -9 | 1 | bgzip | 66,708,259 | 55 | 3.77× |
| -9 | all | pigz | 67,666,170 | 59 | 4.07× |
| -9 | all | bgzip | 66,708,259 | 213 | 14.73× |
| -d |  | GNU gzip |  | 209 | 1.00× |
| -d |  | pigz |  | 427 | 2.04× |
| -d |  | bgzip |  | 939 | 4.49× |

| zstd | threads | tool | size | MB/s | |
|---|---|---|---:|---:|---:|
| -1 | 1 | zstd | 73,206,785 | 496 | 1.00× |
| -1 | 1 | bgzip | 73,369,674 | 429 | 0.86× |
| -1 | all | zstd | 73,292,046 | 1394 | 2.81× |
| -1 | all | bgzip | 73,369,674 | 1539 | 3.11× |
| -3 | 1 | zstd | 66,497,695 | 323 | 1.00× |
| -3 | 1 | bgzip | 66,632,047 | 297 | 0.92× |
| -3 | all | zstd | 66,217,816 | 1048 | 3.24× |
| -3 | all | bgzip | 66,632,047 | 1000 | 3.09× |
| -9 | 1 | zstd | 59,249,114 | 66 | 1.00× |
| -9 | 1 | bgzip | 59,362,437 | 48 | 0.72× |
| -9 | all | zstd | 59,183,787 | 231 | 3.50× |
| -9 | all | bgzip | 59,362,437 | 155 | 2.35× |
| -d |  | zstd |  | 1107 | 1.00× |
| -d |  | bgzip |  | 1097 | 0.99× |

## Libraries

Compression and decompression in memory on one thread, against libdeflate 1.27 (`d`, gzip)
and libzstd 1.5.7 (`z`), checksums included. Brackets show bgzip relative to C.

### x86_64, Intel(R) Xeon(R) 6975P-C

| | bgzip size | pack MB/s | unpack MB/s | C size | pack MB/s | unpack MB/s |
|---|---:|---:|---:|---:|---:|---:|
| d1 | 74,037,563 | 205 | 802 | 73,505,457 (+0.72%) | 243 (0.84×) | 990 (0.81×) |
| d6 | 67,496,003 | 93 | 826 | 67,510,720 (-0.02%) | 126 (0.73×) | 1046 (0.79×) |
| d9 | 66,708,241 | 49 | 815 | 66,715,487 (-0.01%) | 60 (0.82×) | 1032 (0.79×) |

### x86_64, AMD EPYC 9V74 80-Core Processor

| | bgzip size | pack MB/s | unpack MB/s | C size | pack MB/s | unpack MB/s |
|---|---:|---:|---:|---:|---:|---:|
| z1 | 73,327,759 | 366 | 1193 | 73,191,105 (+0.19%) | 474 (0.77×) | 1391 (0.86×) |
| z3 | 66,600,391 | 215 | 1079 | 66,132,376 (+0.71%) | 278 (0.77×) | 1239 (0.87×) |

### x86_64, Intel(R) Xeon(R) 6975P-C

| | bgzip size | pack MB/s | unpack MB/s | C size | pack MB/s | unpack MB/s |
|---|---:|---:|---:|---:|---:|---:|
| z6 | 61,494,696 | 79 | 1204 | 61,231,298 (+0.43%) | 112 (0.70×) | 1345 (0.90×) |
| z9 | 59,294,193 | 46 | 1170 | 59,073,917 (+0.37%) | 74 (0.62×) | 1267 (0.92×) |
| z12 | 58,121,235 | 24 | 1134 | 57,910,162 (+0.36%) | 39 (0.61×) | 1252 (0.91×) |

### aarch64, Neoverse-N2

| | bgzip size | pack MB/s | unpack MB/s | C size | pack MB/s | unpack MB/s |
|---|---:|---:|---:|---:|---:|---:|
| d1 | 74,037,563 | 240 | 938 | 73,505,457 (+0.72%) | 258 (0.93×) | 1084 (0.86×) |
| d6 | 67,496,003 | 93 | 970 | 67,510,720 (-0.02%) | 120 (0.78×) | 1155 (0.84×) |
| d9 | 66,708,241 | 51 | 965 | 66,715,487 (-0.01%) | 60 (0.84×) | 1157 (0.83×) |

### aarch64, Neoverse-N2

| | bgzip size | pack MB/s | unpack MB/s | C size | pack MB/s | unpack MB/s |
|---|---:|---:|---:|---:|---:|---:|
| z1 | 73,327,759 | 382 | 1269 | 73,191,105 (+0.19%) | 485 (0.79×) | 1307 (0.97×) |
| z3 | 66,600,391 | 174 | 1075 | 66,132,376 (+0.71%) | 200 (0.87×) | 1090 (0.99×) |

### aarch64, Neoverse-V3

| | bgzip size | pack MB/s | unpack MB/s | C size | pack MB/s | unpack MB/s |
|---|---:|---:|---:|---:|---:|---:|
| z6 | 61,494,696 | 102 | 1262 | 61,231,298 (+0.43%) | 121 (0.84×) | 1217 (1.04×) |
| z9 | 59,294,193 | 54 | 1291 | 59,073,917 (+0.37%) | 76 (0.70×) | 1260 (1.03×) |
| z12 | 58,121,235 | 28 | 1289 | 57,910,162 (+0.36%) | 38 (0.73×) | 1272 (1.01×) |
