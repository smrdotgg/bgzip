# Changelog

## 0.2.0

Faster, with the same formats and options.

- gzip levels 5 to 9 compress faster, most of all 8 and 9: each load from a hash chain now brings
  in four candidates, an idea from libdeflate.
- Zstandard levels 5 to 12 compress a little faster.
- Uncompressing is faster: Zstandard by 5 to 7%, and gzip slightly on some ARM64 processors.
- Compressed files are the same as those from 0.1.0, byte for byte.

## 0.1.0

First release.

- Compress and uncompress gzip and Zstandard: files, pipes, joined and mixed streams.
- gzip levels 0 to 9 and Zstandard levels 1 to 12.
- Parallel compression whose output doesn't depend on the number of threads.
- Options and exit statuses as in gzip, plus `-z` for Zstandard and `-p` for threads.
