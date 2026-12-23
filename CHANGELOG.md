# Changelog

## 0.1.0

First release.

- Compress and uncompress gzip and Zstandard: files, pipes, joined and mixed streams.
- gzip levels 0 to 9 and Zstandard levels 1 to 12.
- Parallel compression whose output doesn't depend on the number of threads.
- Options and exit statuses as in gzip, plus `-z` for Zstandard and `-p` for threads.
