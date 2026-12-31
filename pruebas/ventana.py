"""Maneja la ventana de Trasvase sin ratón ni pantalla: le manda mensajes sólo a ella.
Uso: ventana.py EXE CARPETA_DE_CAPTURAS paso paso ...   Pasos: esperar:s  ver:nombre  pulsar:x,y  escribir:texto  rueda:x,y,n  tam:w,h  tecla:n
Las coordenadas son puntos de la ventana. Si ya hay una abierta por este script, la reutiliza; «cerrar» la cierra."""
import ctypes, ctypes.wintypes as w, os, struct, subprocess, sys, time, zlib
u, g = ctypes.windll.user32, ctypes.windll.gdi32; u.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
for f in ("GetDC", "GetWindowDC"): getattr(u, f).restype = ctypes.c_void_p
g.CreateCompatibleDC.restype = g.CreateCompatibleBitmap.restype = g.SelectObject.restype = ctypes.c_void_p
def hallar(pid=None):
    r = []
    def cb(h, _):
        p = w.DWORD(); u.GetWindowThreadProcessId(w.HWND(h), ctypes.byref(p)); b = ctypes.create_unicode_buffer(80); u.GetWindowTextW(w.HWND(h), b, 80)
        if b.value == "Trasvase" and u.IsWindowVisible(w.HWND(h)) and (pid is None or p.value == pid): r.append(h)
        return True
    u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)(cb), 0); return r[0] if r else None
exe, dst = sys.argv[1], sys.argv[2]; h = hallar()
if not h:
    p = subprocess.Popen([exe], creationflags=8); t = time.time()
    while not (h := hallar(p.pid)):
        if time.time() - t > 15 or p.poll() is not None: sys.exit(f"no se abre la ventana (código {p.poll()})")
        time.sleep(.1)
    print(f"abierta en {time.time() - t:.1f} s"); time.sleep(1)
H = w.HWND(h); esc = u.GetDpiForWindow(H) / 96
def ver(n):
    r = w.RECT(); u.GetClientRect(H, ctypes.byref(r)); W, A = r.right, r.bottom; d = u.GetDC(None); m = g.CreateCompatibleDC(ctypes.c_void_p(d)); b = g.CreateCompatibleBitmap(ctypes.c_void_p(d), W, A)
    g.SelectObject(ctypes.c_void_p(m), ctypes.c_void_p(b)); u.PrintWindow(H, ctypes.c_void_p(m), 3)
    i = struct.pack("<IiiHHIIiiII", 40, W, -A, 1, 32, 0, 0, 0, 0, 0, 0); buf = ctypes.create_string_buffer(W * A * 4); g.GetDIBits(ctypes.c_void_p(m), ctypes.c_void_p(b), 0, A, buf, i, 0)
    q = bytearray(buf.raw); q[0::4], q[2::4] = q[2::4], q[0::4]; q[3::4] = b"\xff" * (W * A)
    ch = lambda t, x: struct.pack(">I", len(x)) + t + x + struct.pack(">I", zlib.crc32(t + x)); z = zlib.compress(b"".join(b"\0" + bytes(q[y * W * 4:(y + 1) * W * 4]) for y in range(A)), 3)
    open(os.path.join(dst, n + ".png"), "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", W, A, 8, 6, 0, 0, 0)) + ch(b"IDAT", z) + ch(b"IEND", b"")); print(n, W, A, "escala", esc)
pt = lambda x, y: (int(y * esc) << 16) | int(x * esc)
for a in sys.argv[3:]:
    k, _, v = a.partition(":")
    if k == "esperar": time.sleep(float(v))
    elif k == "ver": ver(v)
    elif k == "tam": W, A = map(int, v.split(",")); u.SetWindowPos(H, None, 0, 0, int(W * esc) + 16, int(A * esc) + 39, 0x16); time.sleep(.5)
    elif k in ("pulsar", "sobre"):
        x, y = map(float, v.split(",")); l = pt(x, y); u.PostMessageW(H, 0x200, 0, l); time.sleep(.08)
        if k == "pulsar": u.PostMessageW(H, 0x201, 1, l); time.sleep(.06); u.PostMessageW(H, 0x202, 0, l); time.sleep(.45)
    elif k == "escribir":
        for c in v: u.PostMessageW(H, 0x102, ord(c), 0); time.sleep(.012)
        time.sleep(.3)
    elif k == "tecla": u.PostMessageW(H, 0x100, int(v), 0); u.PostMessageW(H, 0x101, int(v), 0); time.sleep(.2)
    elif k == "rueda":
        x, y, n = v.split(","); r = w.POINT(int(float(x) * esc), int(float(y) * esc)); u.ClientToScreen(H, ctypes.byref(r)); u.PostMessageW(H, 0x20A, (int(n) * 120 & 0xFFFF) << 16, (r.y << 16) | (r.x & 0xFFFF)); time.sleep(.6)
    elif k == "cerrar": u.PostMessageW(H, 0x10, 0, 0); time.sleep(1.5); print("cerrada" if not hallar() else "SIGUE ABIERTA")
