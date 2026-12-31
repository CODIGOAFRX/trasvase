"""Dibuja el icono de Trasvase en todos los tamaños. Sin dependencias: PNG a mano dentro de un ICO."""
import struct, zlib
def png(n):
    px = [[(0, 0, 0, 0)] * n for _ in range(n)]
    def r(x0, y0, x1, y1, c):
        for y in range(round(y0 * n), round(y1 * n)):
            for x in range(round(x0 * n), round(x1 * n)): px[y][x] = c
    r(0, 0, 1, 1, (12, 12, 12, 255))
    g, w, b = (58, 58, 58, 255), (250, 250, 250, 255), (124, 156, 255, 255)
    r(.1875, .1875, .46875, .8125, g); r(.53125, .1875, .8125, .8125, g)
    r(.1875, .625, .46875, .8125, w); r(.53125, .5, .8125, .8125, w); r(.53125, .3125, .8125, .4375, b)
    raw = b"".join(b"\0" + b"".join(bytes(p) for p in f) for f in px)
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", n, n, 8, 6, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw, 9)) + ch(b"IEND", b"")
T = [16, 24, 32, 48, 64, 128, 256]; P = [png(n) for n in T]; o = 6 + 16 * len(T); cab = struct.pack("<HHH", 0, 1, len(T))
for n, p in zip(T, P): cab += struct.pack("<BBBBHHII", n % 256, n % 256, 0, 0, 1, 32, len(p), o); o += len(p)
open("recursos/trasvase.ico", "wb").write(cab + b"".join(P)); open("recursos/trasvase.png", "wb").write(P[-1])
