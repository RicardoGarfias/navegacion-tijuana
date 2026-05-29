"""
=============================================================
PROYECTO: NAVEGACIÓN URBANA - TIJUANA, B.C.
BLOQUE 6: VISUALIZACIÓN CON FOLIUM
=============================================================

DESCRIPCIÓN:
    Genera el archivo HTML interactivo con todas las rutas
    trazadas sobre el mapa real de Tijuana usando folium.

    El mapa incluye:
      - Las 3 rutas principales (Ruta 1, 2, 3) en colores distintos
      - Marcadores de origen (verde) y destino (rojo)
      - Capa de calles cerradas (marcadores rojos X)
      - Panel de información con distancias
      - Leyenda interactiva de capas

    Salida: output/visualizacion_rutas_tijuana.html

DEPENDENCIAS:
    bloque1_grafo_tijuana.py
    bloque2_dijkstra.py
    bloque3_rutas.py
    bloque5_calles_cerradas.py
    Ejecutar desde raíz: python src/bloque6_visualizacion.py
=============================================================
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import folium
from folium.plugins import MeasureControl, MiniMap
from bloque1_grafo_tijuana  import NODOS, ARISTAS_BASE, construir_grafo
from bloque2_dijkstra       import dijkstra
from bloque3_rutas          import calcular_tres_rutas, exportar_coordenadas_rutas, ORIGEN, DESTINO
from bloque5_calles_cerradas import GestorCallesCerradas


# ─────────────────────────────────────────────────────────────────────────────
# CONFIGURACIÓN VISUAL
# ─────────────────────────────────────────────────────────────────────────────
CONFIG = {
    "zoom_inicio"  : 13,
    "centro_mapa"  : [32.4945, -116.9624],   # punto medio entre origen y destino
    "rutas": {
        "A": {"color": "#1a73e8", "nombre": "Ruta 1", "peso": 5},
        "B": {"color": "#ea4335", "nombre": "Ruta 2", "peso": 5},
        "C": {"color": "#34a853", "nombre": "Ruta 3", "peso": 5},
    },
    "color_nodo"       : "#6c757d",
    "color_cerrada"    : "#dc3545",
    "color_origen"     : "#28a745",
    "color_destino"    : "#dc3545",
    "color_desviacion" : "#fd7e14",
}


# ─────────────────────────────────────────────────────────────────────────────
# FUNCIÓN PRINCIPAL DE GENERACIÓN DEL MAPA
# ─────────────────────────────────────────────────────────────────────────────
def generar_mapa(grafo, rutas, coords_rutas, gestor, nodos,
                 total_desviaciones=102,
                 desviaciones=None,
                 desviaciones_gps=None,
                 ruta_salida="output/visualizacion_rutas_tijuana.html"):
    """
    Genera el mapa HTML interactivo con todas las capas del proyecto.
    """

    # ── Inicializar mapa base ─────────────────────────────────────────────
    mapa = folium.Map(
        location=CONFIG["centro_mapa"],
        zoom_start=CONFIG["zoom_inicio"],
        tiles="CartoDB positron",
    )
    # Capa adicional OpenStreetMap (opcional desde el control de capas)
    folium.TileLayer("OpenStreetMap", name="OpenStreetMap").add_to(mapa)

    # ── Mini mapa de referencia ───────────────────────────────────────────
    MiniMap(toggle_display=True).add_to(mapa)

    # ── Herramienta de medición ───────────────────────────────────────────
    MeasureControl(position="bottomleft").add_to(mapa)


    # ═════════════════════════════════════════════════════════════════════
    # CAPA 2 — Las 3 rutas principales (PolyLines)
    # ═════════════════════════════════════════════════════════════════════
    for clave in ["A", "B", "C"]:
        datos_ruta = coords_rutas[clave]
        cfg        = CONFIG["rutas"][clave]
        capa_ruta  = folium.FeatureGroup(
            name=f"{'🔵' if clave=='A' else '🔴' if clave=='B' else '🟢'} {cfg['nombre']}",
            show=True,
        )

        if datos_ruta.get("gps_override"):
            polyline_coords = datos_ruta["polyline"]
        else:
            polyline_coords = [nodos[nid]["coords"] for nid in rutas[clave]["ruta"]]
        folium.PolyLine(
            locations=polyline_coords,
            color=cfg["color"],
            weight=cfg["peso"],
            opacity=0.85,
            tooltip=f"{cfg['nombre']} — {datos_ruta['distancia']/1000:.2f} km",
            popup=folium.Popup(
                f"<b>{cfg['nombre']}</b><br>"
                f"Distancia: <b>{datos_ruta['distancia']:,.0f} m "
                f"({datos_ruta['distancia']/1000:.2f} km)</b><br>"
                f"Nodos: {len(rutas[clave]['ruta'])}",
                max_width=260,
            ),
        ).add_to(capa_ruta)

        capa_ruta.add_to(mapa)


    # ═════════════════════════════════════════════════════════════════════
    # CAPA 2b — Desviaciones alternativas por ruta (ocultas por defecto)
    # ═════════════════════════════════════════════════════════════════════
    emoji  = {"A": "🔵", "B": "🔴", "C": "🟢"}
    numero = {"A": "1",  "B": "2",  "C": "3"}

    # Desviaciones GPS reales (OSMnx) — tienen prioridad visual
    if desviaciones_gps:
        for clave in ["A", "B", "C"]:
            gps_devs = desviaciones_gps.get(clave, [])
            if not gps_devs:
                continue
            cfg = CONFIG["rutas"][clave]
            capa_devs = folium.FeatureGroup(
                name=f"{emoji[clave]} Ruta {numero[clave]} — alternativas GPS ({len(gps_devs)})",
                show=False,
            )
            for i, coords_dev in enumerate(gps_devs, 1):
                folium.PolyLine(
                    locations=coords_dev,
                    color=cfg["color"],
                    weight=2,
                    opacity=0.4,
                    tooltip=f"Alternativa #{i} Ruta {numero[clave]} — calles reales OSM",
                ).add_to(capa_devs)
            capa_devs.add_to(mapa)

    # Desviaciones Dijkstra (grafo simplificado) — fallback si no hay GPS
    elif desviaciones:
        for clave in ["A", "B", "C"]:
            devs = desviaciones.get(clave, [])
            if not devs:
                continue
            cfg = CONFIG["rutas"][clave]
            capa_devs = folium.FeatureGroup(
                name=f"{emoji[clave]} Ruta {numero[clave]} — desviaciones ({len(devs)})",
                show=False,
            )
            for dev in devs:
                coords_dev = [nodos[nid]["coords"] for nid in dev["ruta"]]
                folium.PolyLine(
                    locations=coords_dev,
                    color=cfg["color"],
                    weight=2,
                    opacity=0.35,
                    tooltip=f"Alternativa #{dev['id']} — {dev['distancia']/1000:.2f} km ({dev['tipo']})",
                    popup=folium.Popup(
                        f"<b>Desviacion #{dev['id']} — Ruta {numero[clave]}</b><br>"
                        f"Tipo: {dev['tipo']}<br>"
                        f"Descripcion: {dev['descripcion']}<br>"
                        f"Distancia: {dev['distancia']:,.0f} m ({dev['distancia']/1000:.2f} km)<br>"
                        f"Nodos evaluados: {dev['nodos_eval']}",
                        max_width=280,
                    ),
                ).add_to(capa_devs)
            capa_devs.add_to(mapa)


    # ═════════════════════════════════════════════════════════════════════
    # CAPA 3 — Calles cerradas (usa el estado actual del gestor)
    # ═════════════════════════════════════════════════════════════════════
    capa_cerradas = folium.FeatureGroup(name="🚫 Calles cerradas", show=True)

    ruta_alt = None
    for a, b in gestor.listar():
        lat_a, lon_a = nodos[a]["coords"]
        lat_b, lon_b = nodos[b]["coords"]
        lat_mid = (lat_a + lat_b) / 2
        lon_mid = (lon_a + lon_b) / 2

        # Línea roja punteada sobre la calle cerrada
        folium.PolyLine(
            locations=[[lat_a, lon_a], [lat_b, lon_b]],
            color=CONFIG["color_cerrada"],
            weight=6,
            opacity=0.9,
            dash_array="10 5",
            tooltip=f"🚫 CERRADA: [{a}]↔[{b}]",
        ).add_to(capa_cerradas)

        # Marcador X en el punto medio
        folium.Marker(
            location=[lat_mid, lon_mid],
            icon=folium.DivIcon(
                html='<div style="font-size:18px; color:#dc3545; '
                     'font-weight:bold; text-shadow:1px 1px 2px white;">✖</div>',
                icon_size=(20, 20),
                icon_anchor=(10, 10),
            ),
            popup=folium.Popup(
                f"<b>🚫 Calle Cerrada</b><br>"
                f"[{a}] {nodos[a]['nombre'].split(' - ')[0]}<br>"
                f"↕<br>[{b}] {nodos[b]['nombre'].split(' - ')[0]}",
                max_width=220,
            ),
        ).add_to(capa_cerradas)

    # Ruta recalculada — solo si hay calles cerradas
    if gestor.total_cerradas() > 0:
        ruta_alt = dijkstra(grafo, ORIGEN, DESTINO, gestor.como_set())
        if ruta_alt["encontrada"]:
            coords_alt = [nodos[nid]["coords"] for nid in ruta_alt["ruta"]]
            folium.PolyLine(
                locations=coords_alt,
                color=CONFIG["color_desviacion"],
                weight=4,
                opacity=0.9,
                dash_array="8 4",
                tooltip=f"🔀 Ruta recalculada — {ruta_alt['distancia']/1000:.2f} km",
                popup=folium.Popup(
                    f"<b>🔀 Ruta recalculada</b><br>"
                    f"(con calles cerradas activas)<br>"
                    f"Distancia: {ruta_alt['distancia']:,.0f} m",
                    max_width=220,
                ),
            ).add_to(capa_cerradas)

    capa_cerradas.add_to(mapa)


    # ═════════════════════════════════════════════════════════════════════
    # MARCADORES ESPECIALES — Origen y Destino
    # ═════════════════════════════════════════════════════════════════════
    capa_od = folium.FeatureGroup(name="📍 Origen y Destino", show=True)

    # ORIGEN
    lat_o, lon_o = nodos[ORIGEN]["coords"]
    folium.Marker(
        location=nodos[ORIGEN]["coords"],
        popup=folium.Popup(
            f"<b>🏠 {nodos[ORIGEN]['nombre']}</b><br>"
            f"<b>Tipo:</b> ORIGEN<br>"
            f"<small>lat: {lat_o:.6f}&nbsp;&nbsp;lon: {lon_o:.6f}</small>",
            max_width=260,
        ),
        tooltip="🏠 ORIGEN — Calle Estrella, Sánchez Taboada II",
        icon=folium.Icon(color="green", icon="home", prefix="fa"),
    ).add_to(capa_od)

    # DESTINO
    lat_d, lon_d = nodos[DESTINO]["coords"]
    folium.Marker(
        location=nodos[DESTINO]["coords"],
        popup=folium.Popup(
            f"<b>🎓 {nodos[DESTINO]['nombre']}</b><br>"
            f"<b>Tipo:</b> DESTINO<br>"
            f"<small>lat: {lat_d:.6f}&nbsp;&nbsp;lon: {lon_d:.6f}</small>",
            max_width=260,
        ),
        tooltip="🎓 DESTINO — UABC Campus Tijuana",
        icon=folium.Icon(color="red", icon="graduation-cap", prefix="fa"),
    ).add_to(capa_od)

    capa_od.add_to(mapa)


    # ═════════════════════════════════════════════════════════════════════
    # PANEL DE INFORMACIÓN (esquina superior derecha)
    # ═════════════════════════════════════════════════════════════════════
    dist_alt_str = (
        f"{ruta_alt['distancia']/1000:.2f} km"
        if ruta_alt and ruta_alt["encontrada"]
        else "sin cierres activos"
    )
    info_html = (
        '<div style="'
        'position:fixed;top:10px;right:10px;z-index:1000;background:white;'
        'padding:14px 18px;border-radius:10px;'
        'box-shadow:0 2px 12px rgba(0,0,0,0.2);'
        'font-family:Arial,sans-serif;font-size:13px;min-width:230px;'
        'border-left:5px solid #1a73e8;">'
        "<b style='font-size:14px;'>🗺️ Navegación Urbana — Tijuana</b><br><br>"
        "<b>Origen:</b> Casa (Sánchez Taboada II)<br>"
        "<b>Destino:</b> UABC Campus Tijuana<br><br>"
        "<hr style='margin:6px 0'>"
        "<span style='color:#1a73e8;'>━━</span> <b>Ruta 1</b><br>"
        f"&nbsp;&nbsp;&nbsp;{coords_rutas['A']['distancia']/1000:.2f} km "
        f"· {len(coords_rutas['A']['polyline'])} puntos GPS<br><br>"
        "<span style='color:#ea4335;'>━━</span> <b>Ruta 2</b><br>"
        f"&nbsp;&nbsp;&nbsp;{coords_rutas['B']['distancia']/1000:.2f} km "
        f"· {len(coords_rutas['B']['polyline'])} puntos GPS<br><br>"
        "<span style='color:#34a853;'>━━</span> <b>Ruta 3</b><br>"
        f"&nbsp;&nbsp;&nbsp;{coords_rutas['C']['distancia']/1000:.2f} km "
        f"· {len(coords_rutas['C']['polyline'])} puntos GPS<br><br>"
        "<span style='color:#fd7e14;'>╌╌</span> <b>Ruta recalculada</b><br>"
        f"&nbsp;&nbsp;&nbsp;{dist_alt_str}<br><br>"
        "<hr style='margin:6px 0'>"
        f"<small style='color:#666;'>"
        f"Nodos totales: {len(nodos)}<br>"
        f"Algoritmo: Dijkstra (Haversine)<br>"
        f"Desviaciones evaluadas: {total_desviaciones}"
        "</small></div>"
    )
    mapa.get_root().html.add_child(folium.Element(info_html))


    # ═════════════════════════════════════════════════════════════════════
    # CONTROL DE CAPAS (esquina superior izquierda)
    # ═════════════════════════════════════════════════════════════════════
    folium.LayerControl(position="topleft", collapsed=False).add_to(mapa)


    # ── Guardar HTML ──────────────────────────────────────────────────────
    os.makedirs(os.path.dirname(os.path.abspath(ruta_salida)), exist_ok=True)
    mapa.save(ruta_salida)
    return ruta_salida


# ─────────────────────────────────────────────────────────────────────────────
# EJECUCIÓN
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    grafo        = construir_grafo(NODOS, ARISTAS_BASE)
    rutas        = calcular_tres_rutas(grafo)
    coords_rutas = exportar_coordenadas_rutas(rutas, NODOS)
    gestor       = GestorCallesCerradas()

    # Ejemplo de cierres para visualización de prueba
    gestor.cerrar("N04", "N05", motivo="Obra vial: Blvd. Insurgentes (ejemplo)")
    gestor.cerrar("N10", "N11", motivo="Inundación: Blvd. 2000 (ejemplo)")

    print("=" * 65)
    print("  BLOQUE 6 — VISUALIZACIÓN FOLIUM")
    print("  Origen : Calle Estrella, Sánchez Taboada II")
    print("  Destino: UABC Campus Tijuana")
    print("=" * 65)

    ruta_html = generar_mapa(
        grafo              = grafo,
        rutas              = rutas,
        coords_rutas       = coords_rutas,
        gestor             = gestor,
        nodos              = NODOS,
        total_desviaciones = 102,
        ruta_salida        = "output/visualizacion_rutas_tijuana.html",
    )

    print(f"\n  ✓ Mapa generado exitosamente.")
    print(f"  📂 Archivo: {os.path.abspath(ruta_html)}")
    print(f"\n  Contenido del mapa:")
    print(f"    • {len(NODOS)} nodos del grafo")
    print(f"    • 3 rutas principales (A=azul, B=rojo, C=verde)")
    print(f"    • Ruta recalculada con calles cerradas (naranja)")
    print(f"    • 2 calles cerradas de ejemplo")
    print(f"    • Marcadores origen (🏠) y destino (🎓)")
    print(f"    • Panel informativo + control de capas + minimapa")
    print(f"\n  → Abre 'output/visualizacion_rutas_tijuana.html'")
    print(f"    en tu navegador para ver el mapa interactivo.")
    print("=" * 65)
