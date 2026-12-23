# Benchmark results, version 0.3.0

From [this run](https://github.com/smrdotgg/bgzip/actions/runs/51253193527) of the
[Bench workflow](../.github/workflows/bench.yml) on GitHub's runners, 23 December 2026. The file is
the Silesia corpus as one tar archive, 211,957,760 bytes. Every number is the best of several
rounds in which the tools take turns. Runners are shared machines, so differences of a few percent
mean nothing. Only compare numbers within one table: each table comes from a different machine.

## Whole commands

Each command reads a file and writes to a file in memory. `×` is relative to the first tool of the
same level. When uncompressing, all but GNU gzip use extra threads for reading or writing.

### x86_64, INTEL(R) XEON(R) PLATINUM 8573C

4 CPUs; gzip 1.12, pigz 2.8, Zstandard CLI (64-bit) v1.5.7, by Yann Collet, bgzip 0.3.0

| gzip | threads | tool | size | MB/s | |
|---|---|---|---:|---:|---:|
| -1 | 1 | GNU gzip | 77,388,554 | 81 | 1.00× |
| -1 | 1 | pigz | 77,281,792 | 101 | 1.25× |
| -1 | 1 | bgzip | 74,037,581 | 176 | 2.16× |
| -1 | all | pigz | 77,188,223 | 275 | 3.39× |
| -1 | all | bgzip | 74,037,581 | 493 | 6.08× |
| -6 | 1 | GNU gzip | 68,238,516 | 28 | 1.00× |
| -6 | 1 | pigz | 68,246,969 | 33 | 1.15× |
| -6 | 1 | bgzip | 67,496,021 | 83 | 2.92× |
| -6 | all | pigz | 68,246,969 | 97 | 3.42× |
| -6 | all | bgzip | 67,496,021 | 218 | 7.68× |
| -9 | 1 | GNU gzip | 67,651,205 | 12 | 1.00× |
| -9 | 1 | pigz | 67,666,170 | 13 | 1.10× |
| -9 | 1 | bgzip | 66,708,259 | 44 | 3.73× |
| -9 | all | pigz | 67,666,170 | 44 | 3.67× |
| -9 | all | bgzip | 66,708,259 | 118 | 9.91× |
| -d |  | GNU gzip |  | 178 | 1.00× |
| -d |  | pigz |  | 286 | 1.61× |
| -d |  | bgzip |  | 756 | 4.25× |

| zstd | threads | tool | size | MB/s | |
|---|---|---|---:|---:|---:|
| -1 | 1 | zstd | 73,206,785 | 396 | 1.00× |
| -1 | 1 | bgzip | 73,369,674 | 341 | 0.86× |
| -1 | all | zstd | 73,292,046 | 793 | 2.00× |
| -1 | all | bgzip | 73,369,674 | 810 | 2.04× |
| -3 | 1 | zstd | 66,497,695 | 242 | 1.00× |
| -3 | 1 | bgzip | 66,632,047 | 231 | 0.95× |
| -3 | all | zstd | 66,217,816 | 479 | 1.98× |
| -3 | all | bgzip | 66,632,047 | 443 | 1.83× |
| -9 | 1 | zstd | 59,249,114 | 62 | 1.00× |
| -9 | 1 | bgzip | 59,362,437 | 42 | 0.68× |
| -9 | all | zstd | 59,183,787 | 129 | 2.08× |
| -9 | all | bgzip | 59,362,437 | 94 | 1.51× |
| -d |  | zstd |  | 911 | 1.00× |
| -d |  | bgzip |  | 911 | 1.00× |

### aarch64, Neoverse-N2

4 CPUs; gzip 1.12, pigz 2.8, Zstandard CLI (64-bit) v1.5.7, by Yann Collet, bgzip 0.3.0

| gzip | threads | tool | size | MB/s | |
|---|---|---|---:|---:|---:|
| -1 | 1 | GNU gzip | 77,388,554 | 90 | 1.00× |
| -1 | 1 | pigz | 77,281,792 | 113 | 1.25× |
| -1 | 1 | bgzip | 74,037,581 | 226 | 2.50× |
| -1 | all | pigz | 77,188,223 | 420 | 4.65× |
| -1 | all | bgzip | 74,037,581 | 864 | 9.57× |
| -6 | 1 | GNU gzip | 68,238,516 | 35 | 1.00× |
| -6 | 1 | pigz | 68,246,969 | 37 | 1.06× |
| -6 | 1 | bgzip | 67,496,021 | 91 | 2.60× |
| -6 | all | pigz | 68,246,969 | 144 | 4.15× |
| -6 | all | bgzip | 67,496,021 | 352 | 10.09× |
| -9 | 1 | GNU gzip | 67,651,205 | 14 | 1.00× |
| -9 | 1 | pigz | 67,666,170 | 15 | 1.04× |
| -9 | 1 | bgzip | 66,708,259 | 50 | 3.50× |
| -9 | all | pigz | 67,666,170 | 59 | 4.10× |
| -9 | all | bgzip | 66,708,259 | 194 | 13.58× |
| -d |  | GNU gzip |  | 212 | 1.00× |
| -d |  | pigz |  | 430 | 2.03× |
| -d |  | bgzip |  | 903 | 4.26× |

| zstd | threads | tool | size | MB/s | |
|---|---|---|---:|---:|---:|
| -1 | 1 | zstd | 73,206,785 | 419 | 1.00× |
| -1 | 1 | bgzip | 73,369,674 | 343 | 0.82× |
| -1 | all | zstd | 73,292,046 | 1296 | 3.09× |
| -1 | all | bgzip | 73,369,674 | 1270 | 3.03× |
| -3 | 1 | zstd | 66,497,695 | 175 | 1.00× |
| -3 | 1 | bgzip | 66,632,047 | 151 | 0.86× |
| -3 | all | zstd | 66,217,816 | 623 | 3.57× |
| -3 | all | bgzip | 66,632,047 | 517 | 2.96× |
| -9 | 1 | zstd | 59,249,114 | 51 | 1.00× |
| -9 | 1 | bgzip | 59,362,437 | 32 | 0.62× |
| -9 | all | zstd | 59,183,787 | 184 | 3.62× |
| -9 | all | bgzip | 59,362,437 | 111 | 2.18× |
| -d |  | zstd |  | 979 | 1.00× |
| -d |  | bgzip |  | 875 | 0.89× |

## Libraries

Compression and decompression in memory on one thread, against libdeflate 1.27 (`d`, gzip)
and libzstd 1.5.7 (`z`), checksums included. Brackets show bgzip relative to C.

### x86_64, Intel(R) Xeon(R) 6973P-C

| | bgzip size | pack MB/s | unpack MB/s | C size | pack MB/s | unpack MB/s |
|---|---:|---:|---:|---:|---:|---:|
| d1 | 74,037,563 | 212 | 940 | 73,505,457 (+0.72%) | 254 (0.84×) | 988 (0.95×) |
| d6 | 67,496,003 | 96 | 961 | 67,510,720 (-0.02%) | 132 (0.73×) | 1058 (0.91×) |
| d9 | 66,708,241 | 52 | 944 | 66,715,487 (-0.01%) | 63 (0.82×) | 1039 (0.91×) |

### x86_64, AMD EPYC 7763 64-Core Processor

| | bgzip size | pack MB/s | unpack MB/s | C size | pack MB/s | unpack MB/s |
|---|---:|---:|---:|---:|---:|---:|
| z1 | 73,327,759 | 308 | 982 | 73,191,105 (+0.19%) | 394 (0.78×) | 1116 (0.88×) |
| z3 | 66,600,391 | 165 | 878 | 66,132,376 (+0.71%) | 216 (0.76×) | 999 (0.88×) |

### x86_64, INTEL(R) XEON(R) PLATINUM 8573C

| | bgzip size | pack MB/s | unpack MB/s | C size | pack MB/s | unpack MB/s |
|---|---:|---:|---:|---:|---:|---:|
| z6 | 61,494,696 | 71 | 1090 | 61,231,298 (+0.43%) | 103 (0.69×) | 1155 (0.94×) |
| z9 | 59,294,193 | 42 | 1068 | 59,073,917 (+0.37%) | 69 (0.61×) | 1044 (1.02×) |
| z12 | 58,121,235 | 24 | 1047 | 57,910,162 (+0.36%) | 37 (0.63×) | 1032 (1.01×) |

### aarch64, Neoverse-N2

| | bgzip size | pack MB/s | unpack MB/s | C size | pack MB/s | unpack MB/s |
|---|---:|---:|---:|---:|---:|---:|
| d1 | 74,037,563 | 241 | 977 | 73,505,457 (+0.72%) | 258 (0.93×) | 1077 (0.91×) |
| d6 | 67,496,003 | 93 | 1012 | 67,510,720 (-0.02%) | 119 (0.78×) | 1149 (0.88×) |
| d9 | 66,708,241 | 51 | 1001 | 66,715,487 (-0.01%) | 60 (0.84×) | 1146 (0.87×) |

### aarch64, Neoverse-N2

| | bgzip size | pack MB/s | unpack MB/s | C size | pack MB/s | unpack MB/s |
|---|---:|---:|---:|---:|---:|---:|
| z1 | 73,327,759 | 377 | 1262 | 73,191,105 (+0.19%) | 481 (0.78×) | 1302 (0.97×) |
| z3 | 66,600,391 | 169 | 1059 | 66,132,376 (+0.71%) | 207 (0.82×) | 1098 (0.96×) |

### aarch64, Neoverse-V3

| | bgzip size | pack MB/s | unpack MB/s | C size | pack MB/s | unpack MB/s |
|---|---:|---:|---:|---:|---:|---:|
| z6 | 61,494,696 | 100 | 1264 | 61,231,298 (+0.43%) | 120 (0.83×) | 1218 (1.04×) |
| z9 | 59,294,193 | 53 | 1295 | 59,073,917 (+0.37%) | 75 (0.71×) | 1259 (1.03×) |
| z12 | 58,121,235 | 28 | 1289 | 57,910,162 (+0.36%) | 39 (0.72×) | 1291 (1.00×) |
