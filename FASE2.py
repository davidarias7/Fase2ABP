"""Cálculos de la Fase 2: cercha plana isostática por equilibrio nodal (A·X = b).

Formato de cercha.txt (decimales con punto, # para comentarios):
*NUDOS
# id  x  y  Cx  Cy  ApoyoX  ApoyoY
*BARRAS
# id  nudo_inicial  nudo_final
"""
import re
import numpy as np

TOL = 1e-6


def _leer(ruta):
    try:
        with open(ruta, encoding="utf-8-sig") as f:
            lineas = f.read().splitlines()
    except UnicodeDecodeError:
        with open(ruta, encoding="latin-1") as f:
            lineas = f.read().splitlines()
    nudos, barras, seccion = [], [], None
    for n, linea in enumerate(lineas, 1):
        linea = linea.split("#")[0].strip()
        if not linea:
            continue
        if linea.startswith("*"):
            seccion = linea[1:].strip().upper()
            if seccion not in ("NUDOS", "NODOS", "BARRAS"):
                raise ValueError(f"Línea {n}: sección desconocida {linea}")
            continue
        if re.split(r"[\s,;]+", linea)[0].upper() in ("NUDO", "NODO", "BARRA", "ID"):
            continue  # fila de títulos de las columnas
        if seccion is None:
            raise ValueError(f"Línea {n}: falta *NUDOS o *BARRAS antes de los datos")
        try:
            v = [float(c) for c in re.split(r"[\s,;]+", linea) if c]
        except ValueError:
            raise ValueError(f"Línea {n}: hay un dato que no es número ({linea})")
        esperados = 3 if seccion == "BARRAS" else 7
        if len(v) != esperados:
            raise ValueError(f"Línea {n}: se esperaban {esperados} datos y hay {len(v)}")
        enteros = v if seccion == "BARRAS" else [v[0]]
        if any(x != int(x) for x in enteros):
            raise ValueError(f"Línea {n}: los números de nudo y barra deben ser enteros")
        (barras if seccion == "BARRAS" else nudos).append(v)
    if not nudos or not barras:
        raise ValueError("El archivo necesita las secciones *NUDOS y *BARRAS con datos")
    return nudos, barras


def _resolver(ruta):
    nudos, barras = _leer(ruta)
    idx = {}
    for i, nd in enumerate(nudos):
        if int(nd[0]) in idx:
            raise ValueError(f"Nudo duplicado: {int(nd[0])}")
        if nd[5] not in (0, 1) or nd[6] not in (0, 1):
            raise ValueError(f"Nudo {int(nd[0])}: ApoyoX y ApoyoY deben ser 0 o 1")
        idx[int(nd[0])] = i

    j, m = len(nudos), len(barras)
    apoyos = [(i, eje) for i, nd in enumerate(nudos) for eje in (0, 1) if nd[5 + eje] == 1]
    r = len(apoyos)

    geom, pares, ids = [], set(), set()
    for b, a, c in barras:
        b, a, c = int(b), int(a), int(c)
        if a not in idx or c not in idx:
            raise ValueError(f"Barra {b}: usa un nudo que no existe")
        if b in ids or frozenset((a, c)) in pares:
            raise ValueError(f"Barra duplicada: {b} (nudos {a}-{c})")
        ids.add(b)
        pares.add(frozenset((a, c)))
        dx = nudos[idx[c]][1] - nudos[idx[a]][1]
        dy = nudos[idx[c]][2] - nudos[idx[a]][2]
        L = float(np.hypot(dx, dy))
        if L < TOL:
            raise ValueError(f"Barra {b}: tiene longitud cero")
        geom.append(dict(barra=b, n1=a, n2=c, L=L, cos=dx / L, sen=dy / L))

    GH = m + r - 2 * j
    if GH < 0:
        raise ValueError(f"Es un mecanismo (m + r - 2j = {GH})")
    if GH > 0:
        raise ValueError(f"Es hiperestática (m + r - 2j = {GH}), debe ser isostática")

    A = np.zeros((2 * j, 2 * j))
    for k, g in enumerate(geom):
        for nudo, signo in ((g["n1"], 1), (g["n2"], -1)):
            A[2 * idx[nudo], k] = signo * g["cos"]
            A[2 * idx[nudo] + 1, k] = signo * g["sen"]
    for k, (i, eje) in enumerate(apoyos):
        A[2 * i + eje, m + k] = 1.0
    if np.linalg.matrix_rank(A) < 2 * j:
        raise ValueError("La cercha es inestable (mecanismo): la matriz A es singular")

    cargas = np.array([[nd[3], nd[4]] for nd in nudos]).ravel()
    X = np.linalg.solve(A, -cargas)

    fuerzas = []
    for g, F in zip(geom, X[:m]):
        F = float(F)
        estado = "TRACCIÓN" if F > TOL else ("COMPRESIÓN" if F < -TOL else "FUERZA CERO")
        fuerzas.append(dict(barra=g["barra"], n1=g["n1"], n2=g["n2"], fuerza_kN=F, estado=estado))
    reacciones = [dict(nudo=int(nudos[i][0]), direccion="XY"[eje], valor_kN=float(v))
                  for (i, eje), v in zip(apoyos, X[m:])]

    # Equilibrio global: cargas + reacciones
    total = np.array([[nd[3], nd[4]] for nd in nudos], dtype=float)
    for (i, eje), v in zip(apoyos, X[m:]):
        total[i, eje] += v
    SMo = sum(nd[1] * fy - nd[2] * fx for nd, (fx, fy) in zip(nudos, total))
    equilibrio = dict(max_residuo_nodal=float(np.abs(A @ X + cargas).max()),
                      SFx=float(total[:, 0].sum()), SFy=float(total[:, 1].sum()), SMo=float(SMo))

    return dict(exito=True, error="", dictamen="Cercha isostática y en equilibrio",
                nodos=nudos, geom=geom, fuerzas=fuerzas, reacciones=reacciones,
                equilibrio=equilibrio, j=j, m=m, r=r, GH=GH, det_A=float(np.linalg.det(A)))


def analizar_cercha(ruta):
    try:
        return _resolver(ruta)
    except (ValueError, OSError) as e:
        return dict(exito=False, error=str(e), dictamen="RECHAZADO")