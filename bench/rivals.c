/* Times libdeflate and libzstd in process, the way `bgzip FILE bench` times itself.
 * rivals FILE NAME...   where NAME is d1..d12 (DEFLATE) or z1..z22 (Zstandard) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <libdeflate.h>
#include <zstd.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e9 + t.tv_nsec;
}

int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "rb");
    if (!f) return 1;
    fseek(f, 0, SEEK_END);
    size_t n = ftell(f), room = ZSTD_compressBound(n) + n / 8 + 1000;
    rewind(f);
    char *data = malloc(n), *packed = malloc(room), *back = malloc(n + 64);
    if (fread(data, 1, n, f) != n) return 1;
    for (int i = 2; i < argc; i++) {
        int level = atoi(argv[i] + 1), zstd = argv[i][0] == 'z';
        double pack = 1e18, unpack = 1e18;
        size_t size = 0, got = 0;
        struct libdeflate_compressor *dc = libdeflate_alloc_compressor(zstd ? 1 : level);
        struct libdeflate_decompressor *dd = libdeflate_alloc_decompressor();
        ZSTD_CCtx *zc = ZSTD_createCCtx();
        ZSTD_DCtx *zd = ZSTD_createDCtx();
        ZSTD_CCtx_setParameter(zc, ZSTD_c_compressionLevel, level);
        ZSTD_CCtx_setParameter(zc, ZSTD_c_checksumFlag, 1);
        for (int r = 0; r < 2; r++) {
            double t = now();
            size = zstd ? ZSTD_compress2(zc, packed, room, data, n) : libdeflate_gzip_compress(dc, data, n, packed, room);
            t = now() - t;
            if (t < pack) pack = t;
        }
        for (int r = 0; r < 3; r++) {
            double t = now();
            if (zstd) got = ZSTD_decompressDCtx(zd, back, n, packed, size);
            else libdeflate_gzip_decompress(dd, packed, size, back, n, &got);
            t = now() - t;
            if (t < unpack) unpack = t;
        }
        if (got != n || memcmp(back, data, n)) { printf("%s WRONG\n", argv[i]); return 1; }
        printf("%s %zu %.1f %.1f\n", argv[i], size, n * 1e3 / pack, n * 1e3 / unpack);
        fflush(stdout);
        libdeflate_free_compressor(dc);
        libdeflate_free_decompressor(dd);
        ZSTD_freeCCtx(zc);
        ZSTD_freeDCtx(zd);
    }
    return 0;
}
