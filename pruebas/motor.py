"""Prueba el motor desde fuera, sin fiarse de lo que él dice. Uso: motor.py EXE CARPETA_EN_UN_DISCO CARPETA_EN_OTRO [1|2]
Con 1 o 2 hace sólo una mitad, para lanzar las dos a la vez."""
PARTE = __import__("sys").argv[4] if len(__import__("sys").argv) > 4 else "12"
import ctypes, hashlib, os, random, shutil, subprocess, sys, time
exe, A, B = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
for x in (A, B):
    if os.path.exists(x): sys.exit(f"{x} ya existe: elige carpetas nuevas")
    os.makedirs(x)
random.seed(5); k = ctypes.windll.kernel32; ok = mal = 0
largo = lambda p: "\\\\?\\" + p
def di(nombre, cond, extra=""):
    global ok, mal
    ok += bool(cond); mal += not cond
    print(("  bien  " if cond else "  MAL   ") + nombre, "" if cond else extra)
def tv(*a, **o):
    r = subprocess.run([exe, *a], capture_output=True, text=True, encoding="utf8", timeout=25, **o); return r.returncode, r.stderr
def arbol(n):
    r = os.path.join(A, n)
    for d in range(8):
        os.makedirs(os.path.join(r, f"c{d}"))
        for f in range(25): open(os.path.join(r, f"c{d}", f"f{f}.bin"), "wb").write(random.randbytes(random.randint(0, 5000)))
    open(os.path.join(r, "medio.bin"), "wb").write(random.randbytes(5_000_000))
    for t in ["ñandú 🩸.txt", "日本語.txt", "vacío.dat"]: open(os.path.join(r, t), "w", encoding="utf8").write("" if "vac" in t else t)
    os.makedirs(os.path.join(r, "carpeta vacía"))
    hondo = os.path.join(r, *[f"carpeta_de_nombre_largo_{i:02}" for i in range(10)])
    os.makedirs(largo(hondo)); open(largo(os.path.join(hondo, "fondo.txt")), "w").write("al fondo")
    open(os.path.join(r, "ro.txt"), "w").write("x"); os.chmod(os.path.join(r, "ro.txt"), 0o444)
    open(os.path.join(r, "flujo.txt"), "w").write("a"); open(os.path.join(r, "flujo.txt:Zone.Identifier"), "w").write("ZoneId=3")
    return r
def foto(r):
    s = {}
    def ver(d, rel):
        for e in os.scandir(d):
            q = rel + "/" + e.name
            if os.path.isjunction(e.path): s[q] = "->" + os.readlink(e.path)
            elif e.is_dir(follow_symlinks=False): s[q] = "dir"; ver(e.path, q)
            else: s[q] = (hashlib.sha256(open(e.path, "rb").read()).hexdigest(), int(e.stat().st_mtime), k.GetFileAttributesW(e.path) & 7)
    ver(largo(r), ""); return s
j = os.path.join
if "1" in PARTE:
    print("Copiar", flush=True); r = arbol("uno"); d = j(B, "uno"); afuera = j(A, "afuera"); os.makedirs(afuera); open(j(afuera, "no_tocar.txt"), "w").write("vivo")
    subprocess.run(["cmd", "/c", "mklink", "/J", j(r, "union"), afuera], check=True, stdout=subprocess.DEVNULL)
    c, e = tv("copiar", r, d); F = foto(r); di("copia idéntica (contenido, fechas, marcas y enlaces)", c == 0 and foto(d) == F, e)
    di("conserva los flujos ocultos", open(j(d, "flujo.txt:Zone.Identifier")).read() == "ZoneId=3")
    print("Comparar"); p = j(d, "c3", "f3.bin"); t = os.stat(p); b = bytearray(open(p, "rb").read() or b"z"); b[len(b) // 2] ^= 1; open(p, "wb").write(b); os.utime(p, ns=(t.st_atime_ns, t.st_mtime_ns))
    c, e = tv("comparar", r, d); di("caza un solo bit cambiado con la misma fecha y tamaño", c == 1 and "distintos 1," in e and "f3.bin" in e, e)
    os.remove(j(d, "c1", "f1.bin")); open(j(d, "de_mas.txt"), "w").write("1"); c, e = tv("comparar", r, d); di("dice cuál falta y cuántos sobran", "faltan 1," in e and "sobran 1" in e and "c1\\f1.bin" in e, e)
    antes = foto(d); tv("comparar", r, d); di("comparar no escribe nada", foto(d) == antes)
    c, e = tv("copiar", r, d); di("copia lo que falta y no pisa lo distinto", os.path.exists(j(d, "c1", "f1.bin")) and open(p, "rb").read() == bytes(b) and "distintos 1," in e, e)
    c, e = tv("sustituir", r, d); di("sustituye también el que sólo cambia por dentro", c == 0 and {k: v for k, v in foto(d).items() if k != "/de_mas.txt"} == foto(r), e)
    print("Archivo abierto por otro programa"); r = arbol("dos"); h = k.CreateFileW(j(r, "medio.bin"), 0x80000000, 0, None, 3, 0, None)
    c, e = tv("copiar", r, j(B, "dos")); di("lo dice y copia los demás", c == 1 and "medio.bin: Otro programa lo tiene abierto" in e and "fallos 1," in e and "pendientes 0" in e, e)
    F = foto_ = None; c, e = tv("mudar", r, j(B, "dos")); di("no muda y el original sigue en su sitio", c == 1 and not os.path.isjunction(r) and os.path.isdir(r) and not os.path.exists(r + ".trasvase-original"), e); k.CloseHandle(h)
    print("Mudar"); r = arbol("tres"); d = j(B, "tres"); F = foto(r); c, e = tv("mudar", r, d)
    di("la ruta de siempre lleva al otro disco", c == 0 and os.path.isjunction(r) and foto(r) == F, e); di("el original sigue guardado y entero", foto(r + ".trasvase-original") == F)
    di("no deja mudar dos veces", tv("mudar", r, d)[0] == 1)
    open(j(r, "c0", "nuevo.txt"), "w").write("escrito después"); open(j(r, "c0", "f0.bin"), "wb").write(b"cambiado"); c, e = tv("devolver", r, d)
    di("vuelve con los cambios hechos después", c == 0 and not os.path.isjunction(r) and open(j(r, "c0", "nuevo.txt")).read() == "escrito después" and open(j(r, "c0", "f0.bin"), "rb").read() == b"cambiado", e)
    r = arbol("tresb"); d = j(B, "tresb"); os.makedirs(d); open(j(d, "ro.txt"), "w").write("mío"); c, e = tv("mudar", r, d); di("no mezcla con lo que ya hubiera en el destino", c == 1 and open(j(d, "ro.txt")).read() == "mío" and not os.path.isjunction(r), e)
    print("Liberar"); r = arbol("cuatro"); d = j(B, "cuatro"); subprocess.run(["cmd", "/c", "mklink", "/J", j(r, "union"), afuera], check=True, stdout=subprocess.DEVNULL); F = foto(r); tv("mudar", r, d); g = r + ".trasvase-original"
    os.remove(j(d, "c2", "f2.bin")); c, e = tv("liberar", r, d); di("no borra el original si falta algo en el disco nuevo", c == 1 and os.path.exists(j(g, "c2", "f2.bin")), e)
    shutil.copy2(j(g, "c2", "f2.bin"), j(d, "c2", "f2.bin")); c, e = tv("liberar", r, d); di("borra el original y todo sigue funcionando", c == 0 and not os.path.exists(g) and foto(r) == F, e); di("no entra en los enlaces al borrar", open(j(afuera, "no_tocar.txt")).read() == "vivo")
    c, e = tv("devolver", r, d); di("también vuelve después de liberar", c == 0 and not os.path.isjunction(r) and foto(r) == F, e)
if "2" in PARTE:
    print("Corte a mitad"); r = arbol("cinco"); open(j(r, "gordo.bin"), "wb").write(random.randbytes(1 << 20) * 300); d = j(B, "cinco"); entero = False
    # Si copia los 300 MB antes del corte, no se ha probado nada: se borra y se corta antes. Con el nombre final y sin estar entero, es un fallo.
    for pausa in (.15, .05, 0, 0, 0):
        p = subprocess.Popen([exe, "copiar", r, d], stderr=subprocess.DEVNULL)
        for _ in range(2000):
            time.sleep(.002)
            if os.path.exists(j(d, "gordo.bin.trasvase-parcial")) or os.path.exists(j(d, "gordo.bin")): break
        time.sleep(pausa); p.kill(); p.wait(); q = j(d, "gordo.bin"); entero = os.path.exists(q) and open(q, "rb").read() == open(j(r, "gordo.bin"), "rb").read()
        if not entero: break
        shutil.rmtree(d)
    di("a medias nunca parece terminado", not entero and not os.path.exists(q), "no he podido cortarla a tiempo" if entero else "tiene el nombre final y no está entero")
    c, e = tv("copiar", r, d); di("al repetir, termina lo que faltaba", c == 0 and foto(d) == foto(r), e); di("no deja restos provisionales", not [x for x in foto(d) if "parcial" in x])
    print("Sin sitio"); r = j(A, "seis"); os.makedirs(r); q = j(r, "hueco.bin"); open(q, "w").close(); subprocess.run(["fsutil", "sparse", "setflag", q], stdout=subprocess.DEVNULL); h = k.CreateFileW(q, 0x40000000, 0, None, 3, 0, None)
    # Nada de truncate(): en Windows escribe los 900 GB de ceros. Esto sólo mueve el final del archivo.
    k.SetFilePointerEx(ctypes.c_void_p(h), ctypes.c_longlong(900 << 30), None, 0); k.SetEndOfFile(ctypes.c_void_p(h)); k.CloseHandle(ctypes.c_void_p(h))
    if os.path.getsize(q) != 900 << 30: sys.exit("no he podido crear el archivo hueco")
    c, e = tv("copiar", r, j(B, "seis")); di("lo dice antes de empezar", c == 1 and "faltan" in e and not os.path.exists(j(B, "seis")), e); os.remove(q)
    print("Ya movida a mano"); os.makedirs(j(B, "siete")); open(j(B, "siete", "a.txt"), "w").write("a"); c, e = tv("enlazar", j(A, "siete"), j(B, "siete")); di("crea el enlace que faltaba", c == 0 and open(j(A, "siete", "a.txt")).read() == "a", e)
    os.makedirs(j(A, "ocho")); open(j(A, "ocho", "x"), "w").close(); c, e = tv("enlazar", j(A, "ocho"), j(B, "siete")); di("no pisa una carpeta con cosas", c == 1 and os.path.exists(j(A, "ocho", "x")), e)
    print("Frenos"); u = os.environ["USERPROFILE"]
    for x in ["C:\\", "C:\\Windows", "C:\\Windows\\System32", "C:\\Users", "C:\\Program Files", u, u + "\\AppData", u + "\\AppData\\Local"]: c, e = tv("mudar", x, "D:\\pruebas-freno\\x"); di("no muda " + x, c == 1 and "no: " in e and not os.path.exists("D:\\pruebas-freno"), e)
print(f"\n{ok} bien, {mal} mal"); sys.exit(mal > 0)
