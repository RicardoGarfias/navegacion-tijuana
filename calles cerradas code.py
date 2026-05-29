import networkx as nx
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import networkx as nx
import random
from IPython.display import HTML, display

G = nx.Graph()
pos = {"Casa": (0, 5), "UABC": (42, 5)}
# Duplicamos a 20 columnas de nodos intermedios
for i in range(1, 21):
    pos[f"N{i}"] = (i * 2, 8)
    pos[f"C{i}"] = (i * 2, 5)
    pos[f"S{i}"] = (i * 2, 2)

G.add_nodes_from(pos.keys())

edges = [("Casa", "N1"), ("Casa", "C1"), ("Casa", "S1")]

# Generamos conexiones para 20 nodos siguiendo el patrón de discontinuidades
for i in range(1, 20):
    # Patrón Norte: bloqueos en múltiplos de 3 o específicos
    if i not in [1, 3, 6, 9, 12, 15, 18]:
        edges.append((f"N{i}", f"N{i+1}"))
    # Patrón Centro: bloqueos en otros intervalos
    if i not in [2, 5, 8, 11, 14, 17, 19]:
        edges.append((f"C{i}", f"C{i+1}"))
    # Patrón Sur: bloqueos desplazados
    if i not in [1, 4, 7, 10, 13, 16, 19]:
        edges.append((f"S{i}", f"S{i+1}"))

# Conexiones especiales y transversales
edges.append(("C19", "N20"))
edges.append(("C19", "S20"))
edges.append(("N1", "C2"))

for i in range(1, 21):
    edges.append((f"N{i}", f"C{i}"))
    edges.append((f"C{i}", f"S{i}"))

edges.extend([("N20", "UABC"), ("C20", "UABC"), ("S20", "UABC")])
G.add_edges_from(edges)

for u, v in G.edges():
    G[u][v]["weight"] = 1
    G[u][v]["blocked"] = False

blocked_edges_history = []
next_blocks = []


def update_traffic_lights(graph, step):
    global blocked_edges_history, next_blocks
    # Pre-cálculo en el segundo turno
    if (step + 1) % 3 == 0 or not next_blocks:
        all_edges = list(graph.edges())
        valid_block = False
        attempts = 0
        while not valid_block and attempts < 100:
            attempts += 1
            # Aumentado a 10 bloqueos como solicitaste
            sample = random.sample(all_edges, 10)
            temp_g = graph.copy()
            for u, v in sample:
                temp_g[u][v]["weight"] = float("inf")
            if nx.has_path(temp_g, "Casa", "UABC"):
                next_blocks = sample
                valid_block = True

    # Aplicación cada 3 pasos
    if step % 3 == 0 or not blocked_edges_history:
        for u, v in graph.edges():
            graph[u][v]["blocked"] = False
        blocked_edges_history = next_blocks if next_blocks else []
        for u, v in blocked_edges_history:
            graph[u][v]["blocked"] = True
        for u, v in graph.edges():
            graph[u][v]["weight"] = float("inf") if graph[u][v]["blocked"] else 1


def routing_simulation_generator():
    current_node, target_node, step = "Casa", "UABC", 0
    yield current_node, step
    while current_node != target_node:
        step += 1
        update_traffic_lights(G, step)
        try:
            # Recálculo dinámico en cada paso
            path = nx.shortest_path(G, current_node, target_node, weight="weight")
            if len(path) > 1:
                next_node = path[1]
                if not G[current_node][next_node]["blocked"]:
                    current_node = next_node
        except nx.NetworkXNoPath:
            pass  # Esperar si no hay camino
        yield current_node, step
        if step > 200:
            break


fig, ax = plt.subplots(figsize=(20, 10))


def update_frame(data):
    ax.clear()
    current_node, step = data
    edge_colors = ["#E74C3C" if G[u][v]["blocked"] else "#BDC3C7" for u, v in G.edges()]
    nx.draw(
        G,
        pos,
        ax=ax,
        with_labels=True,
        node_color="#3498DB",
        node_size=400,
        font_size=7,
        edge_color=edge_colors,
        width=1.5,
    )
    nx.draw_networkx_nodes(
        G, pos, nodelist=[current_node], node_color="#F1C40F", node_size=600, ax=ax
    )
    ax.set_title(
        f"Navegación Dinámica 20 Nodos | 10 Bloqueos Simultáneos | T: {step} | Pos: {current_node}"
    )
    return [ax]


ani = animation.FuncAnimation(
    fig,
    update_frame,
    frames=routing_simulation_generator,
    interval=400,
    blit=False,
    repeat=False,
    cache_frame_data=False,
)
html = ani.to_jshtml()
import os
script_dir = os.path.dirname(os.path.abspath(__file__))
output_html = os.path.join(script_dir, "pruebacerradas_animation.html")
with open(output_html, "w", encoding="utf-8") as f:
    f.write(html)
print(f"Animation saved to {output_html}")
try:
    import webbrowser
    webbrowser.open(f"file://{os.path.abspath(output_html)}")
except Exception as e:
    print("Could not open browser:", e)
plt.close()