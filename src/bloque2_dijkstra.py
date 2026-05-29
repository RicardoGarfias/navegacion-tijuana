"""
=============================================================
PROYECTO: NAVEGACIÓN URBANA - TIJUANA, B.C.
BLOQUE 2: ALGORITMO DE DIJKSTRA — RUTA ÓPTIMA
=============================================================

DEPENDENCIA:
    Importa el Bloque 1. Ambos archivos deben estar en src/.
    Ejecutar desde la raíz del proyecto:
        python src/bloque2_dijkstra.py
=============================================================
"""

import heapq
import sys
import os
import networkx as nx

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bloque1_grafo_tijuana import (NODOS, ARISTAS_BASE,
                                   construir_grafo, construir_grafo_nx,
                                   haversine)


# ─────────────────────────────────────────────────────────────────────────────
# 1. ALGORITMO DE DIJKSTRA
# ─────────────────────────────────────────────────────────────────────────────
def dijkstra(grafo, origen, destino, calles_cerradas=None):
    """
    Ruta óptima por distancia (metros) entre dos nodos.

    Parámetros:
        grafo           : dict — grafo de adyacencia {nodo: {vecino: peso}}
        origen          : str  — ID nodo inicio  (ej. "N00")
        destino         : str  — ID nodo destino (ej. "N27")
        calles_cerradas : set  — frozensets de aristas bloqueadas

    Retorna dict con:
        distancia  : float — metros totales (inf si no hay ruta)
        ruta       : list  — secuencia de IDs [origen, ..., destino]
        encontrada : bool
        nodos_eval : int   — nodos procesados (eficiencia)
    """
    if calles_cerradas is None:
        calles_cerradas = set()

    cola       = [(0.0, origen)]
    distancias = {nid: float('inf') for nid in grafo}
    distancias[origen] = 0.0
    predecesor = {nid: None for nid in grafo}
    visitados  = set()
    nodos_eval = 0

    while cola:
        dist_actual, nodo_actual = heapq.heappop(cola)

        if nodo_actual in visitados:
            continue
        visitados.add(nodo_actual)
        nodos_eval += 1

        if nodo_actual == destino:
            break

        for vecino, peso in grafo[nodo_actual].items():
            # ── Respetar calles cerradas ──────────────────────────────────
            if frozenset({nodo_actual, vecino}) in calles_cerradas:
                continue
            # ─────────────────────────────────────────────────────────────
            if vecino in visitados:
                continue
            nueva_dist = dist_actual + peso
            if nueva_dist < distancias[vecino]:
                distancias[vecino] = nueva_dist
                predecesor[vecino] = nodo_actual
                heapq.heappush(cola, (nueva_dist, vecino))

    # Reconstruir ruta
    ruta       = []
    encontrada = distancias[destino] < float('inf')
    if encontrada:
        nodo = destino
        while nodo is not None:
            ruta.append(nodo)
            nodo = predecesor[nodo]
        ruta.reverse()

    return {
        "distancia" : round(distancias[destino], 1),
        "ruta"      : ruta,
        "encontrada": encontrada,
        "nodos_eval": nodos_eval,
    }


# ─────────────────────────────────────────────────────────────────────────────
# 2. DIJKSTRA CON NETWORKX — integración oficial de la librería
# ─────────────────────────────────────────────────────────────────────────────
def dijkstra_nx(G_nx, origen, destino, calles_cerradas=None):
    """
    Ruta óptima usando networkx.dijkstra_path sobre un networkx.Graph.
    Complementa la implementación manual de dijkstra() para demostrar
    el uso de la librería networkx requerida por el proyecto.

    Parámetros:
        G_nx           : networkx.Graph devuelto por construir_grafo_nx()
        origen         : str — ID nodo inicio
        destino        : str — ID nodo destino
        calles_cerradas: set de frozensets — aristas bloqueadas

    Retorna el mismo formato dict que dijkstra().
    """
    if calles_cerradas is None:
        calles_cerradas = set()

    # Copiar el grafo y eliminar aristas bloqueadas
    G_temp = G_nx.copy()
    for arista in calles_cerradas:
        a, b = tuple(arista)
        if G_temp.has_edge(a, b):
            G_temp.remove_edge(a, b)

    try:
        ruta = nx.dijkstra_path(G_temp, origen, destino, weight="weight")
        dist = nx.dijkstra_path_length(G_temp, origen, destino, weight="weight")
        return {
            "distancia" : round(dist, 1),
            "ruta"      : ruta,
            "encontrada": True,
            "nodos_eval": len(ruta),
        }
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return {
            "distancia" : float("inf"),
            "ruta"      : [],
            "encontrada": False,
            "nodos_eval": 0,
        }


# ─────────────────────────────────────────────────────────────────────────────
# 3. IMPRIMIR RUTA CON NOMBRES DE CALLES
# ─────────────────────────────────────────────────────────────────────────────
def imprimir_ruta(resultado, nodos, etiqueta="Ruta"):
    print(f"\n  {'─'*58}")
    print(f"  {etiqueta}")
    print(f"  {'─'*58}")

    if not resultado["encontrada"]:
        print("  ✗ No se encontró ruta entre estos nodos.")
        return

    for i, nid in enumerate(resultado["ruta"]):
        nombre = nodos[nid]["nombre"]
        lat, lon = nodos[nid]["coords"]
        if i == 0:
            prefijo = "  INICIO →"
        elif i == len(resultado["ruta"]) - 1:
            prefijo = "  FIN    →"
        else:
            prefijo = f"  paso{i:>2} →"
        print(f"{prefijo} [{nid}] {nombre}")
        print(f"           coords: [{lat:.6f}, {lon:.6f}]")

    print(f"\n  Distancia total : {resultado['distancia']:,.1f} m  "
          f"({resultado['distancia']/1000:.2f} km)")
    print(f"  Nodos en ruta   : {len(resultado['ruta'])}")
    print(f"  Nodos evaluados : {resultado['nodos_eval']}")


# ─────────────────────────────────────────────────────────────────────────────
# 3. EXPLORACIÓN DE DESVIACIONES (base para Bloque 4)
# ─────────────────────────────────────────────────────────────────────────────
def explorar_desviaciones(grafo, nodos, origen, destino,
                          calles_cerradas=None, max_desviaciones=25):
    """
    Genera rutas alternativas bloqueando progresivamente
    aristas de la ruta óptima.
    """
    if calles_cerradas is None:
        calles_cerradas = set()

    desviaciones      = []
    resultado_base    = dijkstra(grafo, origen, destino, calles_cerradas)

    if not resultado_base["encontrada"]:
        return desviaciones

    desviaciones.append(resultado_base)
    ruta_base         = resultado_base["ruta"]
    cerradas_acum     = set(calles_cerradas)

    for i in range(len(ruta_base) - 1):
        if len(desviaciones) >= max_desviaciones:
            break
        a, b = ruta_base[i], ruta_base[i + 1]
        cerradas_acum = cerradas_acum | {frozenset({a, b})}
        resultado_alt = dijkstra(grafo, origen, destino, cerradas_acum)
        if (resultado_alt["encontrada"] and
                resultado_alt["ruta"] != resultado_base["ruta"]):
            desviaciones.append(resultado_alt)

    desviaciones.sort(key=lambda r: r["distancia"])
    return desviaciones


# ─────────────────────────────────────────────────────────────────────────────
# 4. EJECUCIÓN Y VERIFICACIÓN
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    grafo    = construir_grafo(NODOS, ARISTAS_BASE)
    grafo_nx = construir_grafo_nx(NODOS, ARISTAS_BASE)

    print("=" * 65)
    print("  BLOQUE 2 — DIJKSTRA (implementacion propia + networkx)")
    print("  Origen : Calle Estrella, Sanchez Taboada II")
    print("  Destino: UABC Campus Tijuana")
    print("=" * 65)

    # ── Prueba 1: Ruta optima — implementacion propia ─────────────────────
    r1 = dijkstra(grafo, "N00", "N27")
    imprimir_ruta(r1, NODOS, "Prueba 1 — dijkstra() propio: N00 → N27")

    # ── Prueba 2: Misma ruta con networkx ────────────────────────────────
    r1_nx = dijkstra_nx(grafo_nx, "N00", "N27")
    print(f"\n  Prueba 2 — dijkstra_nx() con networkx:")
    print(f"    Distancia : {r1_nx['distancia']:,.1f} m")
    print(f"    Ruta      : {' -> '.join(r1_nx['ruta'])}")
    print(f"    Coincide con implementacion propia: "
          f"{r1['ruta'] == r1_nx['ruta']}")

    # ── Prueba 3: Insurgentes cerrado ─────────────────────────────────────
    cerradas = {frozenset({"N04", "N05"})}
    r2    = dijkstra(grafo, "N00", "N27", calles_cerradas=cerradas)
    r2_nx = dijkstra_nx(grafo_nx, "N00", "N27", calles_cerradas=cerradas)
    imprimir_ruta(r2, NODOS,
        "Prueba 3 — Insurgentes N04-N05 bloqueado (implementacion propia)")
    print(f"\n  Verificacion networkx: dist={r2_nx['distancia']:,.1f} m, "
          f"ruta={'OK' if r2['ruta']==r2_nx['ruta'] else 'DIFIERE'}")

    # ── Prueba 4: Desviaciones ────────────────────────────────────────────
    print("\n  Prueba 4 — Exploracion de desviaciones N00->N27:")
    desv = explorar_desviaciones(grafo, NODOS, "N00", "N27", max_desviaciones=6)
    print(f"    Desviaciones encontradas: {len(desv)}")
    for i, d in enumerate(desv):
        print(f"    [{i+1}] {d['distancia']:,.1f} m — "
              f"{len(d['ruta'])} nodos")

    print("\n  Bloque 2 listo.")
    print("  Exporta: dijkstra(), dijkstra_nx(), imprimir_ruta(), explorar_desviaciones()")
    print("=" * 65)
