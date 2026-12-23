# Changelog

## 0.2.0

Faster, with the same formats and options.

- gzip levels 8 and 9 compress about 30 to 45% faster, and 5 and 6 up to 12%: each load from a hash
  chain now brings in four candidates, an idea from libdeflate. Level 2 is 7% slower on ARM64.
- Zstandard levels 5 to 12 compress up to 7% faster.
- Uncompressing writes on a second thread, unless `-p 1` is given. Together with a faster decoder
  that makes Zstandard files uncompress 20 to 40% faster, and gzip files 15 to 25%.
- Compressed files are the same as those from 0.1.0, byte for byte.

## 0.1.0

First release.

- Compress and uncompress gzip and Zstandard: files, pipes, joined and mixed streams.
- gzip levels 0 to 9 and Zstandard levels 1 to 12.
- Parallel compression whose output doesn't depend on the number of threads.
- Options and exit statuses as in gzip, plus `-z` for Zstandard and `-p` for threads.
