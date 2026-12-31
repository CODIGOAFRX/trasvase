"""Prueba la copia de discos enteros. Necesita administrador y SÓLO usa discos virtuales que crea ella misma.

Uso: python pruebas/discos.py CARPETA_NUEVA        (escribe CARPETA_NUEVA/resultado.txt)

Los discos van sin letra: si no, el Explorador intenta abrirlos y se queja cuando desaparecen.
"""
import ctypes, hashlib, json, os, random, re, subprocess, sys, threading, time, traceback, uuid, winreg

RAIZ = os.path.abspath(sys.argv[1])
AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLI, APP = (os.path.join(AQUI, 'salida', x) for x in ('trasvase-cli.exe', 'Trasvase.exe'))
os.makedirs(RAIZ)  # si ya existe, falla: nunca se mezcla con nada
SAL = open(os.path.join(RAIZ, 'resultado.txt'), 'w', encoding='utf8', buffering=1)
bien = mal = 0
montados = []


def di(*a): print(*a, file=SAL)


def espera(ok, que, extra=''):
    global bien, mal
    if ok: bien += 1
    else: mal += 1
    di('BIEN' if ok else 'MAL ', que, '' if ok else extra)


def ps(orden, falla=True):
    r = subprocess.run(['powershell', '-NoProfile', '-Command', "$ErrorActionPreference='Stop';[Console]::OutputEncoding=[Text.Encoding]::UTF8;" + orden], capture_output=True)
    s = r.stdout.decode('utf8', 'replace').strip()
    if r.returncode and falla: raise RuntimeError(orden + '\n' + s + r.stderr.decode('cp850', 'replace'))
    return s


def diskpart(*lineas):
    f = os.path.join(RAIZ, 'orden.txt')
    open(f, 'w').write('\n'.join(lineas))
    r = subprocess.run(['diskpart', '/s', f], capture_output=True)
    if r.returncode: raise RuntimeError(r.stdout.decode('cp850', 'replace'))


def crear(nombre, megas):
    """Crea y monta un disco virtual. Devuelve su número tras comprobar que es virtual y que es ése."""
    ruta = os.path.join(RAIZ, nombre)
    diskpart(f'create vdisk file="{ruta}" maximum={megas} type=expandable', f'select vdisk file="{ruta}"', 'attach vdisk')
    montados.append(ruta)
    return numero(ruta)


def numero(ruta):
    n = int(ps(f"(Get-DiskImage -ImagePath '{ruta}').Number"))
    d = json.loads(ps(f"Get-Disk -Number {n} | Select-Object @{{n='bus';e={{[string]$_.BusType}}}},Location | ConvertTo-Json"))
    assert d['bus'] == 'File Backed Virtual' and os.path.normcase(d['Location']) == os.path.normcase(ruta), d
    return n


def particiones(n):
    s = ps(f"@(Get-Partition -DiskNumber {n} -ErrorAction SilentlyContinue | Sort-Object Offset | ForEach-Object {{ [pscustomobject]@{{off=$_.Offset;tam=$_.Size;guid=[string]$_.Guid;tipo=[string]$_.GptType;letra=[string]$_.DriveLetter;ruta=[string]($_.AccessPaths | Where-Object {{ $_ -like '\\\\?\\Volume*' }})}} }}) | ConvertTo-Json -Compress")
    d = json.loads(s) if s else []
    return d if isinstance(d, list) else [d]


def cli(*a):
    r = subprocess.run([CLI, *map(str, a)], capture_output=True, timeout=240)
    s = r.stderr.decode('utf8', 'replace').strip()
    di('    ', a[0], '->', s)
    return r.returncode, s


def huellas(raiz, saltar=()):
    d = {}
    for c, _, fs in os.walk(raiz):
        if 'System Volume Information' in c or '$RECYCLE' in c: continue
        for f in fs:
            p = os.path.join(c, f)
            rel = os.path.relpath(p, raiz)
            if rel in saltar: continue
            with open(p, 'rb') as h: d[rel] = hashlib.file_digest(h, 'sha256').hexdigest()
    return d


def letra_c(archivo):
    """A qué partición apunta C: en un registro suelto, según la biblioteca de Microsoft."""
    P = ctypes.c_void_p
    o = ctypes.WinDLL('offreg')
    o.OROpenKey.argtypes = [P, ctypes.c_wchar_p, P]
    o.ORCloseHive.argtypes = [P]
    h, k, b, n = P(), P(), ctypes.create_string_buffer(99), ctypes.c_uint32(99)
    e = o.OROpenHive(ctypes.c_wchar_p(archivo), ctypes.byref(h))
    if e: return f'error {e}'
    e = o.OROpenKey(h, 'MountedDevices', ctypes.byref(k)) or o.ORGetValue(k, None, ctypes.c_wchar_p(r'\DosDevices\C:'), None, b, ctypes.byref(n))
    o.ORCloseHive(h)
    return f'error {e}' if e else b.raw[8:n.value].hex().upper()


def aparato(volumen):
    b = ctypes.create_unicode_buffer(300)
    assert ctypes.windll.kernel32.QueryDosDeviceW(volumen.strip('\\').removeprefix('?\\'), b, 300)
    return b.value


def en_hexa(g): return uuid.UUID(g).bytes_le.hex().upper()


CAMBIAN = {'vivo.bin', 'pagefile.sys', 'hiberfil.sys', r'Windows\System32\config\SYSTEM', r'Windows\System32\Recovery\ReAgent.xml',
           r'Windows\System32\config\SYSTEM.LOG1', r'Windows\System32\config\SYSTEM.LOG2'}


def revisar(n, viejas, id_viejo, antes, que, crecida):
    p = particiones(n)
    espera(len(p) == 4, f'{que}: tiene las cuatro particiones', p)
    ide = ps(f'(Get-Disk -Number {n}).Guid')
    espera(ide != id_viejo and not {x['guid'] for x in p} & {x['guid'] for x in viejas}, f'{que}: identificadores nuevos')
    espera([x['tipo'] for x in p] == [x['tipo'] for x in viejas], f'{que}: mismos tipos')
    w = p[2]['ruta']
    ahora = huellas(w, CAMBIAN)
    faltan = [k for k, v in antes.items() if ahora.get(k) != v]
    espera(len(antes) == 700 and not faltan, f'{que}: los {len(antes)} archivos son idénticos', faltan[:5])
    if crecida: espera(p[2]['tam'] > viejas[2]['tam'] + 500 * 2**20 and int(ps(f"(Get-Volume -Path '{w}').Size")) > viejas[2]['tam'], f'{que}: la partición ha crecido')
    for i in (2, 3):
        r = subprocess.run(['chkdsk', p[i]['ruta'].rstrip('\\')], capture_output=True)
        espera(r.returncode == 0, f'{que}: chkdsk de la partición {i + 1} sin errores', r.stdout.decode('cp850', 'replace')[-700:])
    with open(w + 'hiberfil.sys', 'rb') as f: espera(f.read(65536) == bytes(65536), f'{que}: la hibernación llega vacía')
    v = letra_c(w + r'Windows\System32\config\SYSTEM')
    espera(v == en_hexa(p[2]['guid']), f'{que}: C: apunta a la partición nueva', v)
    x = open(w + r'Windows\System32\Recovery\ReAgent.xml', encoding='utf8').read()
    espera(ide.strip('{}').lower() in x and f'offset="{p[3]["off"]}"' in x, f'{que}: la recuperación apunta al disco nuevo', x)
    bcd = p[1]['ruta'] + r'EFI\Microsoft\Boot\BCD'
    dentro = open(bcd, 'rb').read()
    espera(uuid.UUID(p[2]['guid']).bytes_le in dentro and uuid.UUID(viejas[2]['guid']).bytes_le not in dentro, f'{que}: el menú de arranque apunta al disco nuevo')
    m, e = menu(bcd)
    # Cada línea que llevaba al disco viejo tiene que llevar a la misma partición del nuevo.
    va = [(a, b, k) for a, b in zip(MENU, m) for k in (1, 2, 3) if lleva(a[1], VIEJOS[k], 'origen.vhdx')]
    otras = [(a, b) for a, b in zip(MENU, m) if a != b and (a[0] != b[0] or (a, b) not in [(x, y) for x, y, _ in va])]
    espera(e == 0 and len(MENU) > 20 and len(m) == len(MENU) and not otras, f'{que}: Windows lee el menú de arranque entero, con {sum(x[0] == "--" for x in m)} entradas y sin más cambios', f'código {e}; {len(m)} líneas y eran {len(MENU)}; {otras}')
    peor = [(a, b) for a, b, k in va if not lleva(b[1], aparato(p[k]['ruta']), 'destino.vhdx') or lleva(b[1], VIEJOS[k], 'origen.vhdx')]
    espera(any(a[0] == 'osdevice' and k == 2 for a, _, k in va) and any(a[0] == 'device' and k == 1 for a, _, k in va) and not peor,
           f'{que}: las {len(va)} referencias del menú de este Windows llevan al disco nuevo', f'mal: {peor}; miradas: {va}; todas: {[x for x in MENU if "device" in x[0]]}')


VIEJOS = {}


def lleva(valor, disp, vhd): return bool(re.search(re.escape(disp) + r'(?!\d)', valor)) or vhd in valor


MENU = []


def menu(store):
    """Lo que entiende bcdedit, línea a línea: (nombre, valor), y «--» por cada entrada."""
    r = subprocess.run(['bcdedit', '/store', store, '/enum', 'all'], capture_output=True)
    v = []
    for l in r.stdout.decode('cp850', 'replace').splitlines():
        if l.startswith('---'): v.append(('--', ''))
        elif l.strip(): v.append(tuple((l.split(None, 1) + [''])[:2]))
    return v, r.returncode


def main():
    assert ctypes.windll.shell32.IsUserAnAdmin(), 'Hace falta administrador'
    # --- Un disco como el de un portátil
    o = crear('origen.vhdx', 2560)
    diskpart(f'select disk {o}', 'convert gpt', 'create partition efi size=100', 'format fs=fat32 quick', 'create partition primary size=1500', 'gpt attributes=0x8000000000000000', 'format fs=ntfs quick label=Windows',
             'create partition primary size=300', 'gpt attributes=0x8000000000000000', 'format fs=ntfs quick label=Recuperar', 'set id=de94bba4-06d1-4d40-a16a-bfd50179d6ac')
    viejas = particiones(o)
    ide = ps(f'(Get-Disk -Number {o}).Guid')
    efi, win, rec = (x['ruta'] for x in viejas[1:])
    az = random.Random(7)
    for i in range(700):
        c = os.path.join(win, f'carpeta {i % 23}', f'año {i % 5}')
        os.makedirs(c, exist_ok=True)
        with open(os.path.join(c, f'archivo {i}.dat'), 'wb') as f: f.write(az.randbytes(az.choice([0, 1, 700, 5000, 70_000, 900_000])))
    for f, n in (('pagefile.sys', 60), ('hiberfil.sys', 40)):
        with open(win + f, 'wb') as h: h.write(b'HIBR' + az.randbytes(2**20 * n - 4))
    with open(rec + 'winre.wim', 'wb') as h: h.write(az.randbytes(2**20 * 20))
    for d in (r'Windows\System32\config', r'Windows\System32\Recovery'): os.makedirs(win + d)
    open(win + r'Windows\System32\Recovery\ReAgent.xml', 'w', encoding='utf8').write(f'<WindowsRE><WinreLocation path="\\Recovery" id="0" offset="{viejas[3]["off"]}" guid="{ide}"/></WindowsRE>')
    # Una copia del registro de este ordenador, con sus permisos y su tamaño reales. Se borra al acabar.
    sis = win + r'Windows\System32\config\SYSTEM'
    subprocess.run(['reg', 'save', r'HKLM\SYSTEM', sis, '/y'], check=True, capture_output=True)
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r'SYSTEM\MountedDevices') as k: mia = winreg.QueryValueEx(k, r'\DosDevices\C:')[0][8:]
    dentro = open(sis, 'rb').read().replace(mia, uuid.UUID(viejas[2]['guid']).bytes_le)
    open(sis, 'wb').write(dentro)
    assert letra_c(sis) == en_hexa(viejas[2]['guid']), letra_c(sis)
    di('Registro de', os.path.getsize(sis) // 2**20, 'MB')
    # Un menú de arranque suelto, en un archivo: no toca el de este ordenador.
    os.makedirs(efi + r'EFI\Microsoft\Boot')
    bcd = os.path.join(RAIZ, 'BCD')
    def b(*a): return subprocess.run(['bcdedit', *a], check=True, capture_output=True).stdout.decode('cp850')
    b('/export', bcd)  # copia del menú de verdad: sólo lo lee
    # Las entradas de este Windows, pero apuntando al disco de prueba: como si se hubiera instalado en él.
    real = json.loads(ps("$p = Get-Partition -DriveLetter C; $d = $p | Get-Disk; @{disco=$d.Guid; partes=@($d | Get-Partition | ForEach-Object { @{guid=[string]$_.Guid; tipo=[string]$_.GptType; letra=[string]$_.DriveLetter; tam=$_.Size} })} | ConvertTo-Json -Depth 4"))
    dentro = open(bcd, 'rb').read()
    pares = [(real['disco'], ide)]
    for x in real['partes']:
        t = x['tipo'].lower()
        if x['letra'] == 'C': pares.append((x['guid'], viejas[2]['guid']))
        elif 'c12a7328' in t: pares.append((x['guid'], viejas[1]['guid']))
        elif 'de94bba4' in t: pares.append((x['guid'], viejas[3]['guid']))
    for x, y in pares:
        di('    ', dentro.count(uuid.UUID(x).bytes_le), 'referencias cambiadas en el menú')
        dentro = dentro.replace(uuid.UUID(x).bytes_le, uuid.UUID(y).bytes_le)
    open(bcd, 'wb').write(dentro)
    subprocess.run(['cmd', '/c', 'copy', '/b', bcd, efi + r'EFI\Microsoft\Boot\BCD'], check=True, capture_output=True)
    VIEJOS.update({k: aparato(viejas[k]['ruta']) for k in (1, 2, 3)})
    MENU.extend(menu(efi + r'EFI\Microsoft\Boot\BCD')[0])
    antes = huellas(win, CAMBIAN)
    di('Origen preparado:', len(antes), 'archivos')

    # --- Clonar con el origen en uso
    d = crear('destino.vhdx', 3584)
    diskpart(f'select disk {d}', 'convert gpt', 'create partition primary', 'gpt attributes=0x8000000000000000', 'format fs=ntfs quick label=Viejo')
    vol = particiones(d)[-1]['ruta']
    open(vol + 'mio.txt', 'w').write('no me borres')
    abierto = open(vol + 'mio.txt', 'r+')
    c, s = cli('clonar', APP, o, d)
    espera(c == 1 and 'abierto' in s, 'si el destino tiene algo abierto, no se borra', s)
    espera(abierto.read() == 'no me borres', 'y lo que tenía sigue ahí')
    abierto.close()

    parar = threading.Event()
    def escribir():
        with open(win + 'vivo.bin', 'wb') as f:
            while not parar.is_set():
                f.seek(az.randrange(50) * 2**20)
                f.write(os.urandom(2**20))
                f.flush()
                os.fsync(f.fileno())
                time.sleep(0.02)
    h = threading.Thread(target=escribir)
    h.start()
    try: c, s = cli('clonar-estirando', APP, o, d)
    finally:
        parar.set()
        h.join()
    espera(c == 0 and ' 1000 celdas' in s, 'clona con el origen escribiéndose sin parar', s)
    if c == 0: revisar(d, viejas, ide, antes, 'clon', True)
    espera(ps(f'(Get-Disk -Number {o}).OperationalStatus') == 'Online' and ps(f'(Get-Disk -Number {d}).OperationalStatus') == 'Online', 'los dos discos conviven conectados')
    espera(huellas(win, CAMBIAN) == antes, 'el origen no ha cambiado')

    # --- Cortar a medias, sobre el clon que ya estaba bien
    c, s = cli('clonar-cortando', APP, o, d)
    espera(c == 1 and s.startswith('cancelado'), 'se puede cancelar a medias', s)
    espera(particiones(d) == [], 'un disco a medias se queda vacío, no con pinta de entero', particiones(d))

    # --- Un disco pequeño
    q = crear('pequeno.vhdx', 1024)
    c, s = cli('clonar', APP, o, q)
    espera(c == 1 and 'pequeño' in s, 'no empieza si no cabe', s)

    # --- Imagen en un archivo y vuelta a un disco
    img = os.path.join(RAIZ, 'imagen.vhdx')
    c, s = cli('guardar', APP, o, img)
    espera(c == 0 and os.path.exists(img) and not os.path.exists(os.path.join(RAIZ, 'imagen.a-medias.vhdx')), 'guarda el disco en un archivo', s)
    if c == 0:
        di('     la imagen ocupa', os.path.getsize(img) // 2**20, 'MB')
        c2, s2 = cli('guardar', APP, o, img)
        espera(c2 == 1 and 'Ya existe' in s2, 'no pisa una imagen que ya existe', s2)
        c, s = cli('recuperar', APP, img, d)
        espera(c == 0, 'recupera la imagen en un disco', s)
        if c == 0: revisar(d, viejas, ide, antes, 'recuperado', True)
    espera(not [x for x in os.listdir(r'C:\Windows\Temp') if x.startswith('Trasvase-')], 'no deja carpetas de montaje')
    espera(ps("(Get-CimInstance Win32_ShadowCopy | Measure-Object).Count") == COPIAS, 'no deja instantáneas olvidadas')


COPIAS = ps("(Get-CimInstance Win32_ShadowCopy | Measure-Object).Count", False)
try: main()
except BaseException: 
    mal += 1
    di('MAL  la prueba se ha roto\n' + traceback.format_exc())
finally:
    for r in montados + [os.path.join(RAIZ, 'imagen.vhdx')]:
        try: ps(f"Dismount-DiskImage -ImagePath '{r}' | Out-Null", False)
        except Exception as e: di('al desmontar', r, e)
    # Dentro hay una copia del registro de este ordenador: no se queda aquí. Sólo se borra lo que se ha creado.
    for f in ['origen.vhdx', 'destino.vhdx', 'pequeno.vhdx', 'imagen.vhdx', 'imagen.a-medias.vhdx', 'orden.txt', 'BCD', 'BCD.LOG', 'BCD.LOG1', 'BCD.LOG2']:
        for _ in range(20):
            try: os.remove(os.path.join(RAIZ, f))
            except FileNotFoundError: pass
            except OSError:
                time.sleep(0.5)
                continue
            break
    di('Queda:', os.listdir(RAIZ))
    di(f'{bien} bien, {mal} mal')
    di('FIN')
    SAL.close()
