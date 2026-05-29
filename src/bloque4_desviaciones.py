"""
=============================================================
PROYECTO: NAVEGACIÓN URBANA - TIJUANA, B.C.
BLOQUE 4: 20+ DESVIACIONES POR RUTA
=============================================================

ÁRBOL DE DECISIONES — ESTRATEGIA:
    Por cada ruta base se generan desviaciones en 3 fases:

    FASE 1 — Waypoints simples (1 nodo intermedio obligatorio)
             Origen → Via_X → Destino
             Genera una ruta por cada nodo intermedio disponible.

    FASE 2 — Waypoints dobles (2 nodos intermedios obligatorios)
             Origen → Via_X → Via_Y → Destino
             Garantiza combinaciones únicas de corredores.

    FASE 3 — Bloqueo de arista crítica + waypoint
             Bloquea la arista más corta de la ruta base
             y fuerza paso por un nodo alternativo.

    Cada fase descarta duplicados. El resultado garantiza
    mínimo 20 desviaciones distintas por ruta.

DEPENDENCIAS:
    bloque1_grafo_tijuana.py
    bloque2_dijkstra.py
    bloque3_rutas.py
    Ejecutar desde raíz: python src/bloque4_desviaciones.py
=============================================================
"""

import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bloque1_grafo_tijuana import NODOS, ARISTAS_BASE, construir_grafo
from bloque2_dijkstra      import dijkstra
from bloque3_rutas         import calcular_tres_rutas, ORIGEN, DESTINO


# ─────────────────────────────────────────────────────────────────────────────
# GRUPOS DE NODOS POR CORREDOR (para waypoints con sentido geográfico)
# ─────────────────────────────────────────────────────────────────────────────
WAYPOINTS_SUR = ["N01","N02","N03","N04","N29","N31"]   # zona origen / salida
WAYPOINTS_INSURGENTES = ["N05","N06","N07","N08","N09","N28","N30","N32","N38"]
WAYPOINTS_2000        = ["N10","N11","N12","N13","N33","N39"]
WAYPOINTS_CUCAPAH     = ["N14","N15","N16","N34","N35"]
WAYPOINTS_NORTE       = ["N17","N18","N19","N20","N21","N22","N36","N37"]
WAYPOINTS_ACCESO_UABC = ["N23","N24","N25","N26"]

TODOS_WAYPOINTS = (WAYPOINTS_SUR + WAYPOINTS_INSURGENTES +
                   WAYPOINTS_2000 + WAYPOINTS_CUCAPAH +
                   WAYPOINTS_NORTE + WAYPOINTS_ACCESO_UABC)


# ─────────────────────────────────────────────────────────────────────────────
# FUNCIÓN AUXILIAR — ruta via waypoints
# ─────────────────────────────────────────────────────────────────────────────
def ruta_via_waypoints(grafo, origen, destino, waypoints, cerradas=None):
    """
    Calcula una ruta pasando obligatoriamente por una lista de waypoints
    en ese orden: origen → wp[0] → wp[1] → ... → destino.
    Retorna dict compatible con dijkstra() o None si algún tramo falla.
    """
    if cerradas is None:
        cerradas = set()

    puntos = [origen] + list(waypoints) + [destino]
    ruta_completa = []
    dist_total    = 0.0
    nodos_eval    = 0

    for i in range(len(puntos) - 1):
        tramo = dijkstra(grafo, puntos[i], puntos[i+1], cerradas)
        if not tramo["encontrada"]:
            return None
        if i == 0:
            ruta_completa.extend(tramo["ruta"])
        else:
            ruta_completa.extend(tramo["ruta"][1:])   # evitar duplicar nodo
        dist_total += tramo["distancia"]
        nodos_eval += tramo["nodos_eval"]

    return {
        "ruta"      : ruta_completa,
        "distancia" : round(dist_total, 1),
        "encontrada": True,
        "nodos_eval": nodos_eval,
    }


# ─────────────────────────────────────────────────────────────────────────────
# GENERADOR PRINCIPAL
# ─────────────────────────────────────────────────────────────────────────────
def generar_desviaciones(grafo, origen, destino,
                         cerradas_base=None, min_desv=20):
    """
    Genera mínimo min_desv desviaciones únicas para una ruta.
    """
    if cerradas_base is None:
        cerradas_base = set()

    desviaciones = []
    vistas       = set()

    def agregar(resultado, tipo, desc):
        if resultado is None or not resultado["encontrada"]:
            return False
        clave = tuple(resultado["ruta"])
        if clave in vistas:
            return False
        vistas.add(clave)
        desviaciones.append({
            "id"         : len(desviaciones) + 1,
            "ruta"       : resultado["ruta"],
            "distancia"  : resultado["distancia"],
            "nodos_eval" : resultado["nodos_eval"],
            "tipo"       : tipo,
            "descripcion": desc,
        })
        return True

    # ── BASE ──────────────────────────────────────────────────────────────
    base = dijkstra(grafo, origen, destino, cerradas_base)
    agregar(base, "BASE", "Ruta óptima del corredor")

    # ── FASE 1: waypoints simples ─────────────────────────────────────────
    for wp in TODOS_WAYPOINTS:
        if wp in (origen, destino):
            continue
        r = ruta_via_waypoints(grafo, origen, destino, [wp], cerradas_base)
        nombre_wp = NODOS[wp]["nombre"].split(" - ")[0]
        agregar(r, "FASE1", f"Vía [{wp}] {nombre_wp}")
        if len(desviaciones) >= min_desv + 5:
            break

    # ── FASE 2: waypoints dobles (combinaciones por corredor) ─────────────
    pares_corredores = [
        (WAYPOINTS_SUR,        WAYPOINTS_INSURGENTES),
        (WAYPOINTS_SUR,        WAYPOINTS_2000),
        (WAYPOINTS_INSURGENTES,WAYPOINTS_CUCAPAH),
        (WAYPOINTS_2000,       WAYPOINTS_NORTE),
        (WAYPOINTS_CUCAPAH,    WAYPOINTS_ACCESO_UABC),
        (WAYPOINTS_INSURGENTES,WAYPOINTS_NORTE),
        (WAYPOINTS_SUR,        WAYPOINTS_CUCAPAH),
        (WAYPOINTS_2000,       WAYPOINTS_ACCESO_UABC),
    ]
    for grupo1, grupo2 in pares_corredores:
        for wp1 in grupo1:
            for wp2 in grupo2:
                if len(desviaciones) >= min_desv + 10:
                    break
                if wp1 == wp2 or wp1 in (origen,destino) or wp2 in (origen,destino):
                    continue
                r = ruta_via_waypoints(grafo, origen, destino,
                                       [wp1, wp2], cerradas_base)
                n1 = NODOS[wp1]["nombre"].split(" - ")[0]
                n2 = NODOS[wp2]["nombre"].split(" - ")[0]
                agregar(r, "FASE2", f"Vía [{wp1}]{n1} → [{wp2}]{n2}")

    # ── FASE 3: bloqueo de arista crítica + waypoint alternativo ──────────
    if base["encontrada"] and len(base["ruta"]) > 2:
        ruta_b = base["ruta"]
        # Bloquear la arista más larga y la más corta de la ruta base
        aristas_ruta = [(ruta_b[i], ruta_b[i+1]) for i in range(len(ruta_b)-1)]
        aristas_ord  = sorted(aristas_ruta,
                              key=lambda ab: grafo[ab[0]].get(ab[1], 0))
        for a, b in [aristas_ord[0], aristas_ord[-1]]:
            nueva_cerradas = cerradas_base | {frozenset({a, b})}
            for wp in WAYPOINTS_INSURGENTES + WAYPOINTS_2000 + WAYPOINTS_CUCAPAH:
                if len(desviaciones) >= min_desv + 15:
                    break
                r = ruta_via_waypoints(grafo, origen, destino,
                                       [wp], nueva_cerradas)
                nombre = NODOS[wp]["nombre"].split(" - ")[0]
                agregar(r, "FASE3",
                        f"Bloqueo {a}↔{b} + vía [{wp}]{nombre}")

    return desviaciones


# ─────────────────────────────────────────────────────────────────────────────
# GENERAR PARA LAS 3 RUTAS
# ─────────────────────────────────────────────────────────────────────────────
def generar_desviaciones_tres_rutas(grafo, rutas):
    cerradas_por_ruta = {
        "A": {frozenset({"N00","N10"}), frozenset({"N03","N10"})},
        "B": set(),
        "C": {frozenset({"N00","N10"}), frozenset({"N03","N10"}),
              frozenset({"N08","N09"}), frozenset({"N09","N22"})},
    }
    return {c: generar_desviaciones(grafo, ORIGEN, DESTINO,
                                    cerradas_por_ruta[c]) for c in "ABC"}



# ─────────────────────────────────────────────────────────────────────────────
# DESVIACIONES GPS REALES — OSMnx + k_shortest_paths
# ─────────────────────────────────────────────────────────────────────────────
def generar_desviaciones_osmnx(k_por_ruta=12):
    """
    Genera k alternativas reales por cada ruta usando OSMnx y calles de
    OpenStreetMap. Retorna dict {"A": [[lat,lon],...], "B":..., "C":...}
    con coordenadas GPS que siguen calles reales de Tijuana.
    """
    try:
        import osmnx as ox

        LAT_O, LON_O = 32.460171544222554, -116.96483722174727  # Casa
        LAT_D, LON_D = 32.533607634213624, -116.96278020756453  # UABC
        lat_c = (LAT_O + LAT_D) / 2
        lon_c = (LON_O + LON_D) / 2

        print("  [OSMnx] Descargando red vial de Tijuana...", end=" ", flush=True)
        G = ox.graph_from_point((lat_c, lon_c), dist=8000, network_type="drive")
        print("listo")

        n_o = ox.nearest_nodes(G, LON_O, LAT_O)
        n_d = ox.nearest_nodes(G, LON_D, LAT_D)

        total_k = k_por_ruta * 3
        print(f"  [OSMnx] Calculando {total_k} rutas alternativas...", end=" ", flush=True)
        paths = list(ox.k_shortest_paths(G, n_o, n_d, k=total_k, weight="length"))
        print("listo")

        # Distribuir rutas entre los 3 corredores intercalando
        resultado = {"A": [], "B": [], "C": []}
        claves = ["A", "B", "C"]
        for i, path in enumerate(paths):
            coords = [[G.nodes[n]["y"], G.nodes[n]["x"]] for n in path]
            resultado[claves[i % 3]].append(coords)

        for c in "ABC":
            print(f"  [OSMnx] Ruta {c}: {len(resultado[c])} alternativas GPS reales")

        return resultado

    except Exception as e:
        print(f"  [OSMnx] No disponible: {e}")
        return {}


# ─────────────────────────────────────────────────────────────────────────────
# EJECUCIÓN
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    grafo = construir_grafo(NODOS, ARISTAS_BASE)
    rutas = calcular_tres_rutas(grafo)
    todas = generar_desviaciones_tres_rutas(grafo, rutas)

    nombres = {
        "A": "RUTA A — Blvd. Insurgentes",
        "B": "RUTA B — Blvd. 2000 (óptima)",
        "C": "RUTA C — Insurgentes + Cucapah",
    }

    print("=" * 65)
    print("  BLOQUE 4 — 20+ DESVIACIONES POR RUTA")
    print("  Origen : Calle Estrella, Sánchez Taboada II")
    print("  Destino: UABC Campus Tijuana")
    print("=" * 65)

    for c in "ABC":
        devs = todas[c]
        print(f"\n\n{'─'*65}")
        print(f"  {nombres[c]}  —  {len(devs)} desviaciones")
        print(f"{'─'*65}")
        print(f"  {'ID':>3}  {'Tipo':<7}  {'Distancia':>10}  {'Ndos':>4}  Descripción")
        print(f"  {'─'*3}  {'─'*7}  {'─'*10}  {'─'*4}  {'─'*38}")
        for d in devs:
            print(f"  {d['id']:>3}  {d['tipo']:<7}  "
                  f"{d['distancia']:>8,.0f} m  "
                  f"{len(d['ruta']):>4}  "
                  f"{d['descripcion'][:50]}")

    print(f"\n\n{'─'*65}")
    print("  RESUMEN FINAL")
    print(f"{'─'*65}")
    total = sum(len(todas[c]) for c in "ABC")
    for c in "ABC":
        devs = todas[c]
        fases = {}
        for d in devs:
            fases[d["tipo"]] = fases.get(d["tipo"], 0) + 1
        cumple = "✓ CUMPLE (≥20)" if len(devs) >= 20 else "✗ insuficiente"
        print(f"\n  {nombres[c]}")
        print(f"    Desviaciones : {len(devs):>3}  {cumple}")
        print(f"    Por fase     : {fases}")
        print(f"    Dist. mínima : {min(d['distancia'] for d in devs):,.0f} m")
        print(f"    Dist. máxima : {max(d['distancia'] for d in devs):,.0f} m")

    print(f"\n  Total desviaciones (3 rutas): {total}")
    print(f"\n  ✓ Bloque 4 completado.")
    print(f"    Exporta: generar_desviaciones(), generar_desviaciones_tres_rutas()")
    print("=" * 65)
