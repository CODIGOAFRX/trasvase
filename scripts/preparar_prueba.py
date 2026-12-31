"""Crea en la carpeta que se le pase un árbol con los casos feos de Windows. Uso: preparar_prueba.py CARPETA"""
import os, sys, random, subprocess, ctypes
r = os.path.abspath(sys.argv[1]); random.seed(3)
L = lambda *p: "\\\\?\\" + os.path.join(r, *p)
os.makedirs(L(), exist_ok=False)
for d in range(60):
    os.makedirs(L("muchos", f"c{d:02}"))
    for f in range(100):
        open(L("muchos", f"c{d:02}", f"f{f:03}.txt"), "wb").write(random.randbytes(random.randint(0, 9000)))
open(L("grande.bin"), "wb").write(random.randbytes(1 << 20) * 400)
open(L("vacío.dat"), "wb").close()
os.makedirs(L("carpeta vacía"))
for n in ["ñandú y pingüino.txt", "日本語.txt", "emoji 🩸.txt", "con  dos espacios.txt", ".oculto", "MAYÚSCULAS.TXT"]:
    open(L(n), "w", encoding="utf8").write(n)
largo = os.path.join(*["carpeta_con_un_nombre_bastante_largo_%02d" % i for i in range(9)])
os.makedirs(L(largo)); open(L(largo, "fondo.txt"), "w").write("al fondo")
open(L("sololectura.txt"), "w").write("x"); os.chmod(L("sololectura.txt"), 0o444)
open(L("escondido.txt"), "w").write("x"); ctypes.windll.kernel32.SetFileAttributesW(L("escondido.txt"), 2)
open(os.path.join(r, "con_flujo.txt"), "w").write("a"); open(os.path.join(r, "con_flujo.txt:Zone.Identifier"), "w").write("[ZoneTransfer]\nZoneId=3")
subprocess.run(["cmd", "/c", "mklink", "/J", os.path.join(r, "union"), os.path.join(r, "muchos", "c00")], check=True, stdout=subprocess.DEVNULL)
print(sum(len(f) for _, _, f in os.walk(L())))
