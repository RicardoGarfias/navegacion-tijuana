"""
=============================================================
PROYECTO: NAVEGACIÓN URBANA - TIJUANA, B.C.
BLOQUE 5: INTEGRACIÓN DE CALLES CERRADAS
=============================================================

DESCRIPCIÓN:
    Implementa el módulo de calles cerradas tal como fue
    presentado en clase. El sistema:

      1. Define un conjunto de calles cerradas (aristas bloqueadas).
      2. Expone funciones para agregar, quitar y consultar cierres.
      3. Se integra con Dijkstra (Bloque 2) para recalcular
         automáticamente sin errores de nodo sin salida.
      4. Prueba los 3 escenarios de cierre más comunes:
           - Cierre por obra vial
           - Cierre por accidente
           - Cierre múltiple simultáneo
      5. En cada escenario compara la ruta original vs la
         ruta recalculada, mostrando el detalle del cambio.

BLOQUE DE CALLES CERRADAS (código base de clase):
    La clase GestorCallesCerradas encapsula la lógica
    del bloque compartido en clase, adaptada al grafo
    real de Tijuana de este proyecto.

DEPENDENCIAS:
    bloque1_grafo_tijuana.py
    bloque2_dijkstra.py
    bloque3_rutas.py
    Ejecutar desde raíz: python src/bloque5_calles_cerradas.py
=============================================================
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bloque1_grafo_tijuana import NODOS, ARISTAS_BASE, construir_grafo
from bloque2_dijkstra      import dijkstra, imprimir_ruta
from bloque3_rutas         import calcular_tres_rutas, ORIGEN, DESTINO


# ═════════════════════════════════════════════════════════════════════════════
# BLOQUE DE CALLES CERRADAS — código base integrado de clase
# ═════════════════════════════════════════════════════════════════════════════
class GestorCallesCerradas:
    """
    Gestiona el conjunto de calles cerradas del sistema de navegación.
    Una calle cerrada es una arista bloqueada representada como
    frozenset({nodo_a, nodo_b}).

    Métodos principales:
        cerrar(a, b)          — bloquea la calle entre a y b
        abrir(a, b)           — desbloquea la calle entre a y b
        esta_cerrada(a, b)    — consulta si una calle está bloqueada
        listar()              — devuelve todas las calles cerradas
        como_set()            — devuelve el set para pasar a dijkstra()
        resetear()            — elimina todos los cierres activos
    """

    def __init__(self):
        self._cerradas = set()       # conjunto de frozenset({a, b})
        self._historial = []         # registro de operaciones

    # ── Operaciones básicas ───────────────────────────────────────────────
    def cerrar(self, nodo_a, nodo_b, motivo="sin especificar"):
        """Cierra la calle entre nodo_a y nodo_b."""
        arista = frozenset({nodo_a, nodo_b})
        if arista not in self._cerradas:
            self._cerradas.add(arista)
            self._historial.append(
                {"accion": "CERRAR", "arista": (nodo_a, nodo_b), "motivo": motivo}
            )

    def abrir(self, nodo_a, nodo_b, motivo="reapertura"):
        """Abre la calle entre nodo_a y nodo_b."""
        arista = frozenset({nodo_a, nodo_b})
        if arista in self._cerradas:
            self._cerradas.discard(arista)
            self._historial.append(
                {"accion": "ABRIR", "arista": (nodo_a, nodo_b), "motivo": motivo}
            )

    def esta_cerrada(self, nodo_a, nodo_b):
        """Retorna True si la calle está cerrada."""
        return frozenset({nodo_a, nodo_b}) in self._cerradas

    def listar(self):
        """Retorna lista de tuplas (nodo_a, nodo_b) cerradas."""
        return [tuple(sorted(a)) for a in self._cerradas]

    def como_set(self):
        """Retorna el set de frozensets para pasar a dijkstra()."""
        return set(self._cerradas)

    def resetear(self):
        """Elimina todos los cierres activos."""
        self._cerradas.clear()
        self._historial.append({"accion": "RESET", "arista": None, "motivo": "reset total"})

    def total_cerradas(self):
        return len(self._cerradas)

    def imprimir_estado(self):
        print(f"\n  Estado actual del gestor de calles cerradas:")
        print(f"  Calles bloqueadas: {self.total_cerradas()}")
        if self._cerradas:
            for a, b in self.listar():
                print(f"    ✗ [{a}] {NODOS[a]['nombre'].split(' - ')[0]}"
                      f"  ↔  [{b}] {NODOS[b]['nombre'].split(' - ')[0]}")
        else:
            print("    (ninguna)")


# ═════════════════════════════════════════════════════════════════════════════
# FUNCIÓN: COMPARAR RUTA ORIGINAL VS RECALCULADA
# ═════════════════════════════════════════════════════════════════════════════
def comparar_rutas(grafo, origen, destino, gestor, etiqueta_escenario):
    """
    Calcula la ruta sin cierres y con los cierres activos del gestor,
    luego imprime la comparación detallada.
    """
    print(f"\n  {'═'*58}")
    print(f"  ESCENARIO: {etiqueta_escenario}")
    print(f"  {'═'*58}")

    gestor.imprimir_estado()

    # Ruta sin cierres (referencia)
    ruta_libre = dijkstra(grafo, origen, destino, set())

    # Ruta con cierres activos
    ruta_cerrada = dijkstra(grafo, origen, destino, gestor.como_set())

    print(f"\n  ── Ruta sin cierres (referencia) ──────────────────────")
    if ruta_libre["encontrada"]:
        print(f"     Secuencia : {' → '.join(ruta_libre['ruta'])}")
        print(f"     Distancia : {ruta_libre['distancia']:,.1f} m  "
              f"({ruta_libre['distancia']/1000:.2f} km)")
    else:
        print("     ✗ Sin ruta disponible")

    print(f"\n  ── Ruta recalculada CON cierres ───────────────────────")
    if ruta_cerrada["encontrada"]:
        print(f"     Secuencia : {' → '.join(ruta_cerrada['ruta'])}")
        print(f"     Distancia : {ruta_cerrada['distancia']:,.1f} m  "
              f"({ruta_cerrada['distancia']/1000:.2f} km)")

        # Nodos nuevos que aparecen en la ruta recalculada
        nodos_originales = set(ruta_libre["ruta"])
        nodos_nuevos = [n for n in ruta_cerrada["ruta"]
                        if n not in nodos_originales]

        # Nodos que se evitaron
        nodos_evitados = [n for n in ruta_libre["ruta"]
                          if n not in set(ruta_cerrada["ruta"])]

        delta = ruta_cerrada["distancia"] - ruta_libre["distancia"]
        print(f"\n  ── Análisis del cambio ────────────────────────────────")
        print(f"     Distancia adicional : +{delta:,.1f} m  (+{delta/1000:.2f} km)")
        print(f"     Nodos evitados      : {nodos_evitados if nodos_evitados else 'ninguno'}")
        print(f"     Nodos nuevos en ruta: {nodos_nuevos if nodos_nuevos else 'ninguno'}")
        if nodos_nuevos:
            for n in nodos_nuevos:
                print(f"       + [{n}] {NODOS[n]['nombre']}")
    else:
        print("     ✗ No se encontró ruta alternativa.")
        print("     ⚠ Demasiadas calles cerradas — reducir bloqueos.")

    return ruta_cerrada


# ═════════════════════════════════════════════════════════════════════════════
# EJECUCIÓN — 3 ESCENARIOS DE PRUEBA
# ═════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    grafo  = construir_grafo(NODOS, ARISTAS_BASE)
    gestor = GestorCallesCerradas()

    print("=" * 65)
    print("  BLOQUE 5 — CALLES CERRADAS")
    print("  Origen : Calle Estrella, Sánchez Taboada II")
    print("  Destino: UABC Campus Tijuana")
    print("=" * 65)

    # ─────────────────────────────────────────────────────────────────────
    # ESCENARIO 1 — Cierre por obra vial en Blvd. Insurgentes
    # (arista N06↔N07: Insurgentes Clínica 27 → Lázaro Cárdenas)
    # ─────────────────────────────────────────────────────────────────────
    gestor.resetear()
    gestor.cerrar("N06", "N07",
                  motivo="Obra vial: reparación de pavimento Blvd. Insurgentes")
    comparar_rutas(grafo, ORIGEN, DESTINO, gestor,
                   "Obra vial — Blvd. Insurgentes (N06↔N07) cerrado")

    # ─────────────────────────────────────────────────────────────────────
    # ESCENARIO 2 — Accidente en Blvd. 2000
    # (arista N11↔N12: Blvd. 2000 Paseo Cochimíes → Lázaro Cárdenas)
    # ─────────────────────────────────────────────────────────────────────
    gestor.resetear()
    gestor.cerrar("N11", "N12",
                  motivo="Accidente vehicular: Blvd. 2000 km 3")
    comparar_rutas(grafo, ORIGEN, DESTINO, gestor,
                   "Accidente — Blvd. 2000 (N11↔N12) cerrado")

    # ─────────────────────────────────────────────────────────────────────
    # ESCENARIO 3 — Cierre múltiple simultáneo
    # Insurgentes y Blvd. 2000 bloqueados en tramo medio → debe usar Cucapah
    # ─────────────────────────────────────────────────────────────────────
    gestor.resetear()
    gestor.cerrar("N07", "N08", motivo="Marcha civil: Blvd. Insurgentes")
    gestor.cerrar("N11", "N12", motivo="Inundación: Blvd. 2000")
    gestor.cerrar("N09", "N16", motivo="Cierre por remodelación: conexión Insurgentes/Cucapah")
    comparar_rutas(grafo, ORIGEN, DESTINO, gestor,
                   "Cierre múltiple — Insurgentes + Blvd. 2000 + conexión Cucapah")

    # ─────────────────────────────────────────────────────────────────────
    # ESCENARIO 4 — Cierre en acceso final a UABC
    # (arista N26↔N27: Acceso UABC cerrado → entrada alterna)
    # ─────────────────────────────────────────────────────────────────────
    gestor.resetear()
    gestor.cerrar("N26", "N27",
                  motivo="Evento universitario: Acceso principal UABC cerrado")
    comparar_rutas(grafo, ORIGEN, DESTINO, gestor,
                   "Evento UABC — Acceso principal (N26↔N27) cerrado")

    # ─────────────────────────────────────────────────────────────────────
    # HISTORIAL DE OPERACIONES
    # ─────────────────────────────────────────────────────────────────────
    print(f"\n\n{'─'*65}")
    print("  HISTORIAL DE OPERACIONES DEL GESTOR")
    print(f"{'─'*65}")
    for i, op in enumerate(gestor._historial, 1):
        if op["arista"]:
            a, b = op["arista"]
            print(f"  {i:>3}. [{op['accion']}] {a}↔{b}  —  {op['motivo']}")
        else:
            print(f"  {i:>3}. [{op['accion']}]  —  {op['motivo']}")

    print(f"\n  ✓ Bloque 5 completado.")
    print(f"    Exporta: GestorCallesCerradas, comparar_rutas()")
    print("=" * 65)
