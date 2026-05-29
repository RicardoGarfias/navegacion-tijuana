"""
=============================================================
PROYECTO: NAVEGACIÓN URBANA - TIJUANA, B.C.
BLOQUE 1: DEFINICIÓN DEL GRAFO BASE CON NODOS REALES
=============================================================

DESCRIPCIÓN:
    Grafo de adyacencia ponderado con 28 nodos reales trazados
    sobre las vialidades que conectan Sánchez Taboada II con la
    UABC Campus Tijuana. Vialidades principales cubiertas:
      - Blvd. Insurgentes
      - Blvd. 2000 (Manuel J. Clouthier)
      - Blvd. Cucapah
      - Calzada Universidad
      - Blvd. Lázaro Cárdenas
      - Blvd. Federico Benítez
      - Blvd. Díaz Ordaz
      - Av. Murúa / Paseo Cochimíes
=============================================================
"""

import math
import networkx as nx


# ─────────────────────────────────────────────────────────────────────────────
# 1. NODOS — coordenadas reales [latitud, longitud]
# ─────────────────────────────────────────────────────────────────────────────
NODOS = {

    # ── ORIGEN ───────────────────────────────────────────────────────────────
    "N00": {"nombre": "ORIGEN - Casa (Sánchez Taboada II)",
            "coords": [32.460171544222554, -116.96483722174727]},

    # ── CALLES LOCALES SALIDA DEL ORIGEN ─────────────────────────────────────
    "N01": {"nombre": "Calle Canopo - Sánchez Taboada II",
            "coords": [32.4580, -116.9670]},
    "N02": {"nombre": "Calle Luna - Sánchez Taboada II",
            "coords": [32.4565, -116.9655]},
    "N03": {"nombre": "Av. Camino Verde - Acceso Sánchez Taboada",
            "coords": [32.4600, -116.9640]},

    # ── BLVD. INSURGENTES ────────────────────────────────────────────────────
    "N04": {"nombre": "Blvd. Insurgentes - Entrada desde S.Taboada",
            "coords": [32.4660, -116.9620]},
    "N05": {"nombre": "Blvd. Insurgentes - Av. Murúa",
            "coords": [32.4740, -116.9600]},
    "N06": {"nombre": "Blvd. Insurgentes - Clínica 27 IMSS",
            "coords": [32.4840, -116.9590]},
    "N07": {"nombre": "Blvd. Insurgentes - Blvd. Lázaro Cárdenas",
            "coords": [32.4950, -116.9580]},
    "N08": {"nombre": "Blvd. Insurgentes - Blvd. Federico Benítez",
            "coords": [32.5060, -116.9575]},
    "N09": {"nombre": "Blvd. Insurgentes - Parque Morelos",
            "coords": [32.5150, -116.9570]},

    # ── BLVD. 2000 (Manuel J. Clouthier) ─────────────────────────────────────
    "N10": {"nombre": "Blvd. 2000 - Acceso desde S.Taboada",
            "coords": [32.4650, -116.9700]},
    "N11": {"nombre": "Blvd. 2000 - Av. Paseo Cochimíes",
            "coords": [32.4760, -116.9690]},
    "N12": {"nombre": "Blvd. 2000 - Blvd. Lázaro Cárdenas",
            "coords": [32.4880, -116.9680]},
    "N13": {"nombre": "Blvd. 2000 - Blvd. Cucapah",
            "coords": [32.5000, -116.9665]},

    # ── BLVD. CUCAPAH ────────────────────────────────────────────────────────
    "N14": {"nombre": "Blvd. Cucapah - Blvd. 2000",
            "coords": [32.5000, -116.9665]},
    "N15": {"nombre": "Blvd. Cucapah - Blvd. Lázaro Cárdenas",
            "coords": [32.5050, -116.9630]},
    "N16": {"nombre": "Blvd. Cucapah - Blvd. Federico Benítez",
            "coords": [32.5120, -116.9610]},

    # ── BLVD. LÁZARO CÁRDENAS ────────────────────────────────────────────────
    "N17": {"nombre": "Blvd. Lázaro Cárdenas - Insurgentes",
            "coords": [32.4950, -116.9580]},
    "N18": {"nombre": "Blvd. Lázaro Cárdenas - Blvd. 2000",
            "coords": [32.4880, -116.9680]},
    "N19": {"nombre": "Blvd. Lázaro Cárdenas - Cucapah",
            "coords": [32.5050, -116.9630]},

    # ── BLVD. FEDERICO BENÍTEZ ───────────────────────────────────────────────
    "N20": {"nombre": "Blvd. Federico Benítez - Insurgentes",
            "coords": [32.5060, -116.9575]},
    "N21": {"nombre": "Blvd. Federico Benítez - Cucapah",
            "coords": [32.5120, -116.9610]},
    "N22": {"nombre": "Blvd. Federico Benítez - Díaz Ordaz",
            "coords": [32.5180, -116.9595]},

    # ── BLVD. DÍAZ ORDAZ ─────────────────────────────────────────────────────
    "N23": {"nombre": "Blvd. Díaz Ordaz - Federico Benítez",
            "coords": [32.5180, -116.9595]},
    "N24": {"nombre": "Blvd. Díaz Ordaz - Calzada Universidad",
            "coords": [32.5240, -116.9590]},

    # ── CALZADA UNIVERSIDAD / ACCESO UABC ────────────────────────────────────
    "N25": {"nombre": "Calzada Universidad - Blvd. Díaz Ordaz",
            "coords": [32.5240, -116.9590]},
    "N26": {"nombre": "Calzada Universidad - Acceso UABC",
            "coords": [32.5290, -116.9587]},

    # ── DESTINO ───────────────────────────────────────────────────────────────
    "N27": {"nombre": "DESTINO - UABC Campus Tijuana",
            "coords": [32.533607634213624, -116.96278020756453]},
}


# ─────────────────────────────────────────────────────────────────────────────
# 2. FUNCIÓN HAVERSINE — distancia en metros
# ─────────────────────────────────────────────────────────────────────────────
def haversine(coord1, coord2):
    R = 6371000
    lat1, lon1 = math.radians(coord1[0]), math.radians(coord1[1])
    lat2, lon2 = math.radians(coord2[0]), math.radians(coord2[1])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    return round(6371000 * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a)), 1)


# ─────────────────────────────────────────────────────────────────────────────
# 3. ARISTAS — conexiones reales entre nodos (bidireccionales)
# ─────────────────────────────────────────────────────────────────────────────
ARISTAS_BASE = [

    # ── Salida del origen hacia vialidades principales ────────────────────────
    ("N00", "N01"),   # Calle Estrella → Calle Canopo
    ("N00", "N02"),   # Calle Estrella → Calle Luna
    ("N00", "N03"),   # Calle Estrella → Av. Camino Verde
    ("N01", "N04"),   # Calle Canopo → Blvd. Insurgentes
    ("N02", "N04"),   # Calle Luna → Blvd. Insurgentes
    ("N03", "N10"),   # Av. Camino Verde → Blvd. 2000
    ("N00", "N10"),   # Calle Estrella → Blvd. 2000 (acceso directo)

    # ── Blvd. Insurgentes (columna vertebral norte) ───────────────────────────
    ("N04", "N05"),   # Insurgentes: entrada → Av. Murúa
    ("N05", "N06"),   # Insurgentes: Murúa → Clínica 27
    ("N06", "N07"),   # Insurgentes: Clínica 27 → Lázaro Cárdenas
    ("N07", "N08"),   # Insurgentes: Lázaro Cárdenas → Federico Benítez
    ("N08", "N09"),   # Insurgentes: Federico Benítez → Parque Morelos
    ("N09", "N22"),   # Insurgentes → Díaz Ordaz (conexión norte)

    # ── Blvd. 2000 (ruta paralela) ────────────────────────────────────────────
    ("N10", "N11"),   # 2000: acceso → Paseo Cochimíes
    ("N11", "N12"),   # 2000: Cochimíes → Lázaro Cárdenas
    ("N12", "N13"),   # 2000: Lázaro Cárdenas → Cucapah

    # ── Blvd. Cucapah (conector este) ────────────────────────────────────────
    ("N13", "N14"),   # mismo nodo, redundancia para claridad
    ("N14", "N15"),   # Cucapah: 2000 → Lázaro Cárdenas
    ("N15", "N16"),   # Cucapah: Lázaro Cárdenas → Federico Benítez
    ("N16", "N22"),   # Cucapah: Federico Benítez → Díaz Ordaz

    # ── Blvd. Lázaro Cárdenas (conector horizontal sur) ──────────────────────
    ("N07", "N17"),   # Insurgentes ↔ Lázaro Cárdenas
    ("N17", "N18"),   # Lázaro Cárdenas: Insurgentes → 2000
    ("N18", "N12"),   # Lázaro Cárdenas: 2000 (mismo nodo N12/N18)
    ("N17", "N19"),   # Lázaro Cárdenas: Insurgentes → Cucapah
    ("N19", "N15"),   # Lázaro Cárdenas: Cucapah (mismo nodo N15/N19)

    # ── Blvd. Federico Benítez (conector horizontal norte) ───────────────────
    ("N08", "N20"),   # Insurgentes ↔ Federico Benítez
    ("N20", "N21"),   # Federico Benítez: Insurgentes → Cucapah
    ("N21", "N16"),   # Federico Benítez ↔ Cucapah
    ("N21", "N22"),   # Federico Benítez → Díaz Ordaz

    # ── Blvd. Díaz Ordaz → Calzada Universidad ────────────────────────────────
    ("N22", "N23"),   # Federico Benítez ↔ Díaz Ordaz
    ("N23", "N24"),   # Díaz Ordaz → Calzada Universidad
    ("N24", "N25"),   # misma intersección
    ("N25", "N26"),   # Calzada Universidad: Díaz Ordaz → Acceso UABC
    ("N26", "N27"),   # Acceso UABC → DESTINO UABC Campus

    # ── Conexiones cruzadas adicionales (desviaciones) ────────────────────────
    ("N05", "N11"),   # Insurgentes/Murúa ↔ Blvd. 2000/Cochimíes
    ("N06", "N12"),   # Insurgentes/Clínica27 ↔ 2000/Lázaro Cárdenas
    ("N09", "N16"),   # Insurgentes/Parque Morelos ↔ Cucapah/Benítez
]


# ─────────────────────────────────────────────────────────────────────────────
# 4. CONSTRUIR GRAFO — dos representaciones
# ─────────────────────────────────────────────────────────────────────────────
def construir_grafo(nodos, aristas):
    """Grafo de adyacencia como diccionario {nodo: {vecino: peso_metros}}."""
    grafo = {nid: {} for nid in nodos}
    for a, b in aristas:
        dist = haversine(nodos[a]["coords"], nodos[b]["coords"])
        grafo[a][b] = dist
        grafo[b][a] = dist
    return grafo


def construir_grafo_nx(nodos, aristas):
    """
    Grafo networkx.Graph ponderado con los mismos nodos y aristas.
    Cada nodo lleva atributos: nombre, lat, lon.
    Cada arista lleva atributo: weight (distancia en metros, Haversine).
    Compatible con nx.dijkstra_path() y nx.shortest_path().
    """
    G = nx.Graph()
    for nid, datos in nodos.items():
        G.add_node(nid,
                   nombre=datos["nombre"],
                   lat=datos["coords"][0],
                   lon=datos["coords"][1])
    for a, b in aristas:
        dist = haversine(nodos[a]["coords"], nodos[b]["coords"])
        G.add_edge(a, b, weight=dist)
    return G


# ─────────────────────────────────────────────────────────────────────────────
# 5. VERIFICACIÓN
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    grafo    = construir_grafo(NODOS, ARISTAS_BASE)
    grafo_nx = construir_grafo_nx(NODOS, ARISTAS_BASE)

    print("=" * 65)
    print("  BLOQUE 1 — GRAFO DE TIJUANA (dict + networkx)")
    print("  Origen : Calle Estrella, Sanchez Taboada II")
    print("  Destino: UABC Campus Tijuana")
    print("=" * 65)
    print(f"\n  Total nodos   : {len(NODOS)}")
    print(f"  Total aristas : {len(ARISTAS_BASE)} ({len(ARISTAS_BASE)*2} dirs)")

    dist_total = haversine(NODOS["N00"]["coords"], NODOS["N27"]["coords"])
    print(f"  Distancia lineal: {dist_total:.0f} m ({dist_total/1000:.2f} km)")

    print("\n  Grafo networkx.Graph:")
    print(f"    Nodos   : {grafo_nx.number_of_nodes()}")
    print(f"    Aristas : {grafo_nx.number_of_edges()}")
    print(f"    Conectado : {nx.is_connected(grafo_nx)}")
    print(f"    Densidad  : {nx.density(grafo_nx):.4f}")

    print("\n  Vecinos del ORIGEN (N00):")
    for v, d in sorted(grafo["N00"].items(), key=lambda x: x[1]):
        print(f"   {v} | {NODOS[v]['nombre']:<48} | {d:>8.1f} m")

    print("\n  Conectividad (BFS):")
    visitados = set()
    cola = ["N00"]
    while cola:
        actual = cola.pop(0)
        if actual not in visitados:
            visitados.add(actual)
            for vecino in grafo[actual]:
                if vecino not in visitados:
                    cola.append(vecino)
    print(f"   Alcanzables: {len(visitados)} / {len(NODOS)}")
    no_alc = set(NODOS.keys()) - visitados
    if no_alc:
        print(f"   No alcanzados: {no_alc}")
    else:
        print("   Todos los nodos son alcanzables.")

    print("\n  Bloque 1 listo.")
    print("=" * 65)


# ─────────────────────────────────────────────────────────────────────────────
# EXTENSIÓN — Nodos adicionales para soporte de 20+ desviaciones (Bloque 4)
# ─────────────────────────────────────────────────────────────────────────────
NODOS_EXTRA = {
    "N28": {"nombre": "Av. Murúa - Col. Aviación",
            "coords": [32.4720, -116.9640]},
    "N29": {"nombre": "Calle Ganaderos - Sánchez Taboada",
            "coords": [32.4610, -116.9680]},
    "N30": {"nombre": "Blvd. Insurgentes - Col. Castillo",
            "coords": [32.4800, -116.9605]},
    "N31": {"nombre": "Blvd. 2000 - Col. Lomas del Valle",
            "coords": [32.4700, -116.9710]},
    "N32": {"nombre": "Paseo Cochimíes - Blvd. Insurgentes",
            "coords": [32.4760, -116.9620]},
    "N33": {"nombre": "Blvd. Lázaro Cárdenas - Col. Hipódromo",
            "coords": [32.4920, -116.9650]},
    "N34": {"nombre": "Blvd. Cucapah - Col. El Lago",
            "coords": [32.5030, -116.9650]},
    "N35": {"nombre": "Av. Paseo del Lago - Cucapah",
            "coords": [32.5070, -116.9620]},
    "N36": {"nombre": "Blvd. Federico Benítez - Col. Otay",
            "coords": [32.5140, -116.9600]},
    "N37": {"nombre": "Calle Galileo - Díaz Ordaz",
            "coords": [32.5200, -116.9592]},
    "N38": {"nombre": "Blvd. Insurgentes - Glorieta Centenario",
            "coords": [32.5100, -116.9568]},
    "N39": {"nombre": "Blvd. 2000 - Acceso Otay",
            "coords": [32.4950, -116.9700]},
}

NODOS.update(NODOS_EXTRA)

ARISTAS_EXTRA = [
    # Nuevas conexiones de salida del origen
    ("N00", "N29"),   # Calle Estrella → Calle Ganaderos
    ("N29", "N10"),   # Ganaderos → Blvd. 2000
    ("N29", "N04"),   # Ganaderos → Insurgentes

    # Conexiones internas Insurgentes
    ("N05", "N28"),   # Insurgentes/Murúa → Av. Murúa Col. Aviación
    ("N28", "N32"),   # Av. Murúa → Paseo Cochimíes
    ("N32", "N11"),   # Paseo Cochimíes → Blvd. 2000
    ("N06", "N30"),   # Insurgentes Clínica 27 → Castillo
    ("N30", "N33"),   # Castillo → Lázaro Cárdenas Hipódromo
    ("N04", "N31"),   # Insurgentes entrada → Blvd. 2000 Lomas
    ("N31", "N11"),   # Blvd. 2000 Lomas → Cochimíes

    # Conexiones Blvd. 2000 y Cucapah
    ("N39", "N12"),   # Blvd. 2000 Acceso Otay → Lázaro Cárdenas
    ("N39", "N13"),   # Blvd. 2000 Acceso Otay → Cucapah
    ("N12", "N33"),   # Blvd. 2000/Lázaro → Hipódromo
    ("N33", "N17"),   # Hipódromo → Lázaro Cárdenas principal
    ("N34", "N14"),   # Cucapah El Lago → Cucapah/2000
    ("N34", "N15"),   # Cucapah El Lago → Cucapah/Lázaro
    ("N35", "N15"),   # Paseo del Lago → Cucapah/Lázaro
    ("N35", "N16"),   # Paseo del Lago → Cucapah/Benítez
    ("N35", "N36"),   # Paseo del Lago → Benítez Otay

    # Conexiones Federico Benítez y Díaz Ordaz
    ("N36", "N16"),   # Benítez Otay → Cucapah/Benítez
    ("N36", "N22"),   # Benítez Otay → Díaz Ordaz
    ("N38", "N08"),   # Glorieta Centenario → Insurgentes/Benítez
    ("N38", "N09"),   # Glorieta Centenario → Insurgentes/Parque Morelos
    ("N38", "N22"),   # Glorieta Centenario → Díaz Ordaz
    ("N37", "N23"),   # Calle Galileo → Díaz Ordaz
    ("N37", "N24"),   # Calle Galileo → Díaz Ordaz/Universidad
]

ARISTAS_BASE.extend(ARISTAS_EXTRA)


# ── Acceso lateral UABC (soporte escenario 4, Bloque 5) ──────────────────────
NODOS["N40"] = {
    "nombre": "Acceso Lateral UABC - Calle Fuerza Aérea",
    "coords": [32.5310, -116.9600],
}
ARISTAS_BASE.append(("N25", "N40"))
ARISTAS_BASE.append(("N40", "N27"))
