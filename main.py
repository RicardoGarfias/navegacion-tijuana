"""
=============================================================
PROYECTO: NAVEGACIÓN URBANA - TIJUANA, B.C.
MAIN — PUNTO DE ENTRADA Y MENÚ INTERACTIVO
=============================================================
Uso:
    python main.py
=============================================================
"""

import sys
import os
import webbrowser

# Agregar src/ al path para poder importar los bloques
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from bloque1_grafo_tijuana   import NODOS, ARISTAS_BASE, construir_grafo
from bloque3_rutas           import (calcular_tres_rutas,
                                     exportar_coordenadas_rutas,
                                     ORIGEN, DESTINO)
from bloque4_desviaciones    import generar_desviaciones_tres_rutas
from bloque5_calles_cerradas import GestorCallesCerradas
from bloque6_visualizacion   import generar_mapa


# Etiquetas de cada ruta para el menú
LABELS = {
    "A": "Ruta 1",
    "B": "Ruta 2",
    "C": "Ruta 3",
}
OPCION_A_CLAVE = {"1": "A", "2": "B", "3": "C"}


# ─────────────────────────────────────────────────────────────────────────────
# MOSTRAR RESUMEN DE UNA RUTA EN CONSOLA
# ─────────────────────────────────────────────────────────────────────────────
def mostrar_resumen(clave, rutas, desviaciones, gestor):
    r    = rutas[clave]
    devs = desviaciones.get(clave, [])
    calles_activas = gestor.listar()

    print(f"\n  {'═'*56}")
    print(f"  {LABELS[clave]}")
    print(f"  {'═'*56}")

    if not r.get("encontrada"):
        print("  ✗ Sin ruta disponible.")
        print("    El corredor está completamente bloqueado.")
        print("    Abre alguna calle cerrada (opción 6) para continuar.")
        return

    print(f"  Nombre de la ruta  : {r.get('etiqueta', LABELS[clave])}")
    print(f"  Distancia total    : {r['distancia']:,.1f} m  "
          f"({r['distancia']/1000:.2f} km)")
    print(f"  Nodos recorridos   : {len(r['ruta'])}")
    print(f"  Desviaciones eval. : {len(devs)}")

    if calles_activas:
        print(f"  Recálculo por cierre: SÍ")
        for a, b in calles_activas:
            na = NODOS[a]["nombre"].split(" - ")[0]
            nb = NODOS[b]["nombre"].split(" - ")[0]
            print(f"    ✗ [{a}↔{b}] {na} ↔ {nb}")
    else:
        print(f"  Recálculo por cierre: No")

    print(f"\n  Secuencia de nodos:")
    for i, nid in enumerate(r["ruta"]):
        nombre = NODOS[nid]["nombre"]
        if nid == ORIGEN:
            tag = "  ← ORIGEN"
        elif nid == DESTINO:
            tag = "  ← DESTINO"
        else:
            tag = ""
        print(f"    {i+1:>2}. [{nid}] {nombre}{tag}")


# ─────────────────────────────────────────────────────────────────────────────
# MENÚ: CERRAR UNA CALLE
# ─────────────────────────────────────────────────────────────────────────────
def menu_cerrar_calle(gestor, grafo):
    print("\n  ── Cerrar una calle ─────────────────────────────────")
    print("  Ingresa los IDs de los dos nodos que forman la calle.")
    print("  Ejemplo:  N04 N05   (Blvd. Insurgentes → Av. Murúa)")
    print(f"  Nodos disponibles: {', '.join(sorted(NODOS.keys()))}")

    entrada = input("\n  IDs de nodo (separados por espacio): ").strip().upper()
    partes  = entrada.split()

    if len(partes) != 2:
        print("  ✗ Error: debes ingresar exactamente dos IDs de nodo.")
        return False

    a, b = partes[0], partes[1]

    if a not in NODOS:
        print(f"  ✗ Error: nodo '{a}' no existe en el grafo.")
        return False
    if b not in NODOS:
        print(f"  ✗ Error: nodo '{b}' no existe en el grafo.")
        return False
    if b not in grafo.get(a, {}):
        print(f"  ✗ Error: no existe conexión directa entre {a} y {b}.")
        return False
    if gestor.esta_cerrada(a, b):
        print(f"  ⚠ Esa calle ya está cerrada.")
        return False

    motivo = input("  Motivo del cierre (Enter para omitir): ").strip()
    if not motivo:
        motivo = "Cierre manual por usuario"

    gestor.cerrar(a, b, motivo=motivo)
    na = NODOS[a]["nombre"].split(" - ")[0]
    nb = NODOS[b]["nombre"].split(" - ")[0]
    print(f"  ✓ Calle cerrada: [{a}] {na}  ↔  [{b}] {nb}")
    return True


# ─────────────────────────────────────────────────────────────────────────────
# MENÚ: ABRIR UNA CALLE CERRADA
# ─────────────────────────────────────────────────────────────────────────────
def menu_abrir_calle(gestor):
    print("\n  ── Abrir calle cerrada ──────────────────────────────")
    calles = gestor.listar()

    if not calles:
        print("  (No hay calles cerradas actualmente)")
        return False

    print("  Calles actualmente cerradas:")
    for i, (a, b) in enumerate(calles, 1):
        na = NODOS[a]["nombre"].split(" - ")[0]
        nb = NODOS[b]["nombre"].split(" - ")[0]
        print(f"    [{i}] {a}↔{b}  —  {na} ↔ {nb}")

    entrada = input(
        "\n  Ingresa el número de la lista  o  los IDs directos (ej: N04 N05): "
    ).strip()

    if entrada.isdigit():
        idx = int(entrada) - 1
        if not (0 <= idx < len(calles)):
            print("  ✗ Número fuera de rango.")
            return False
        a, b = calles[idx]
    else:
        partes = entrada.upper().split()
        if len(partes) != 2:
            print("  ✗ Ingresa exactamente dos IDs de nodo.")
            return False
        a, b = partes[0], partes[1]
        if not gestor.esta_cerrada(a, b):
            print(f"  ✗ La calle {a}↔{b} no está cerrada.")
            return False

    gestor.abrir(a, b, motivo="Reapertura manual por usuario")
    na = NODOS[a]["nombre"].split(" - ")[0]
    nb = NODOS[b]["nombre"].split(" - ")[0]
    print(f"  ✓ Calle abierta: [{a}] {na}  ↔  [{b}] {nb}")
    return True


# ─────────────────────────────────────────────────────────────────────────────
# PUNTO DE ENTRADA PRINCIPAL
# ─────────────────────────────────────────────────────────────────────────────
def main():
    print("=" * 60)
    print("  NAVEGACIÓN URBANA — TIJUANA, B.C.")
    print("  Patrones de Comportamiento de Datos")
    print("=" * 60)
    print("\n  Inicializando sistema...")

    grafo  = construir_grafo(NODOS, ARISTAS_BASE)
    gestor = GestorCallesCerradas()

    print("  Calculando 3 rutas principales...", end=" ", flush=True)
    rutas = calcular_tres_rutas(grafo)
    print("listo")

    print("  Generando desviaciones (>=20 por ruta)...", end=" ", flush=True)
    desviaciones = generar_desviaciones_tres_rutas(grafo, rutas)
    print("listo")

    # Alternativas GPS: KML reales para Ruta A + rutas cruzadas para B y C
    coords_rutas_temp = exportar_coordenadas_rutas(rutas, NODOS)
    _alt_kml = {}
    _kml_json = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "alternativas_kml.json")
    if os.path.exists(_kml_json):
        import json as _json
        with open(_kml_json) as _f:
            _alt_kml = _json.load(_f)
    desviaciones_gps = {
        "A": _alt_kml.get("A", []),
        "B": [coords_rutas_temp["A"]["polyline"], coords_rutas_temp["C"]["polyline"]],
        "C": [coords_rutas_temp["A"]["polyline"], coords_rutas_temp["B"]["polyline"]],
    }

    total_devs = sum(len(desviaciones[c]) for c in "ABC")

    print(f"\n  Origen : {NODOS[ORIGEN]['nombre']}")
    print(f"  Destino: {NODOS[DESTINO]['nombre']}")
    print(f"  Nodos en grafo : {len(NODOS)}")
    print(f"  Aristas totales: {len(ARISTAS_BASE)}")
    print(f"  Total desviaciones evaluadas: {total_devs}")
    print(f"\n  {'─'*55}")
    print(f"  {'Ruta':<40} {'km':>6}  {'Nodos':>5}  {'Desv.':>5}")
    print(f"  {'─'*55}")
    for c in "ABC":
        r = rutas[c]
        n_devs = len(desviaciones[c])
        km = r["distancia"] / 1000 if r.get("encontrada") else 0
        nds = len(r["ruta"]) if r.get("encontrada") else 0
        print(f"  {LABELS[c]:<40} {km:>6.2f}  {nds:>5}  {n_devs:>5}")

    # ── BUCLE DEL MENÚ ────────────────────────────────────────────────────────
    while True:
        print(f"\n{'─'*60}")
        print("  MENÚ PRINCIPAL")
        if gestor.total_cerradas():
            print(f"  ⚠ Calles cerradas activas: {gestor.total_cerradas()}")
            for a, b in gestor.listar():
                na = NODOS[a]["nombre"].split(" - ")[0]
                print(f"    ✗ [{a}↔{b}] {na}")
        print(f"{'─'*60}")
        print("  [1] Ver Ruta 1")
        print("  [2] Ver Ruta 2")
        print("  [3] Ver Ruta 3")
        print("  [4] Ver todas las rutas")
        print("  [5] Cerrar una calle")
        print("  [6] Abrir calle cerrada previamente")
        print("  [7] Generar mapa HTML y salir")
        print("  [8] Salir sin generar mapa")

        opcion = input("\n  Selecciona una opción [1-8]: ").strip()

        # ── Ver una ruta específica ───────────────────────────────────────────
        if opcion in ("1", "2", "3"):
            clave = OPCION_A_CLAVE[opcion]
            mostrar_resumen(clave, rutas, desviaciones, gestor)

        # ── Ver todas las rutas ───────────────────────────────────────────────
        elif opcion == "4":
            for clave in ["A", "B", "C"]:
                mostrar_resumen(clave, rutas, desviaciones, gestor)

        # ── Cerrar una calle ──────────────────────────────────────────────────
        elif opcion == "5":
            cambiado = menu_cerrar_calle(gestor, grafo)
            if cambiado:
                print("\n  Recalculando las 3 rutas con la nueva restricción...",
                      end=" ", flush=True)
                rutas = calcular_tres_rutas(grafo,
                                            extra_cerradas=gestor.como_set())
                print("listo")
                print("  Resumen actualizado:")
                for c in "ABC":
                    r = rutas[c]
                    if r.get("encontrada"):
                        print(f"    {LABELS[c]}: {r['distancia']/1000:.2f} km, "
                              f"{len(r['ruta'])} nodos")
                    else:
                        print(f"    {LABELS[c]}: ✗ sin ruta disponible")

        # ── Abrir una calle cerrada ───────────────────────────────────────────
        elif opcion == "6":
            cambiado = menu_abrir_calle(gestor)
            if cambiado:
                print("\n  Recalculando las 3 rutas sin la restricción...",
                      end=" ", flush=True)
                rutas = calcular_tres_rutas(grafo,
                                            extra_cerradas=gestor.como_set())
                print("listo")

        # ── Generar mapa HTML y salir ─────────────────────────────────────────
        elif opcion == "7":
            print("\n  Generando mapa HTML interactivo...")
            try:
                coords_rutas = exportar_coordenadas_rutas(rutas, NODOS)
                ruta_html = generar_mapa(
                    grafo              = grafo,
                    rutas              = rutas,
                    coords_rutas       = coords_rutas,
                    gestor             = gestor,
                    nodos              = NODOS,
                    total_desviaciones = total_devs,
                    desviaciones       = desviaciones,
                    desviaciones_gps   = desviaciones_gps,
                    ruta_salida        = "output/visualizacion_rutas_tijuana.html",
                )
                abs_path = os.path.abspath(ruta_html)
                print(f"  ✓ Mapa guardado en:")
                print(f"    {abs_path}")
                print("  → Abriendo en el navegador...")
                webbrowser.open(f"file:///{abs_path.replace(os.sep, '/')}")
            except Exception as e:
                print(f"  ✗ Error al generar el mapa: {e}")
            print("\n  ¡Hasta luego!")
            break

        # ── Salir sin generar mapa ────────────────────────────────────────────
        elif opcion == "8":
            print("\n  ¡Hasta luego!")
            break

        # ── Opción inválida ───────────────────────────────────────────────────
        else:
            print("  ✗ Opción inválida. Por favor elige un número del 1 al 8.")


if __name__ == "__main__":
    main()
