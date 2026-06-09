"""
TRABAJO IA — Comparador de Algoritmos de Búsqueda
====================================================
Provincias de todo el Perú (Nacional).
Distancias aéreas (Haversine) — puro punto a punto, sin carreteras.
Adyacencia basada en ejes viales nacionales (Panamericana, Longitudinal) y fronteras.

Algoritmos implementados (7):
  Clásicos:         Dijkstra, BFS, DFS
  Informados:       A* (A-Star)
  Prog. Dinámica:   Bellman-Ford
  Metaheurísticas:  Algoritmo Genético, Recocido Simulado, Greedy, Fuerza Bruta
"""

from flask import Flask, render_template, request, jsonify
import heapq, math, random, time, json
from collections import deque

app = Flask(__name__)

# ══════════════════════════════════════════════════════
# DATOS GEOGRÁFICOS — PROVINCIAS DEL PERÚ
# ══════════════════════════════════════════════════════

COORDS = {
    # --- PUNO ---
    "Puno":                  (-15.8422, -70.0199),
    "Azángaro":              (-14.9097, -70.1942),
    "Carabaya":              (-14.0833, -69.9333),
    "Chucuito":              (-16.3833, -69.8167),
    "El Collao":             (-16.4028, -69.2261),
    "Huancané":              (-15.2058, -69.7547),
    "Lampa":                 (-15.3631, -70.3697),
    "Melgar":                (-14.8833, -70.5833),
    "Moho":                  (-15.3500, -69.4833),
    "San Antonio de Putina": (-14.9167, -69.8667),
    "San Román":             (-15.4994, -70.1336),
    "Sandia":                (-14.2833, -69.4167),
    "Yunguyo":               (-16.1972, -69.0861),
    # --- CAPITALES Y PROVINCIAS NACIONALES ---
    "Lima":                  (-12.0464, -77.0428),
    "Callao":                (-12.0566, -77.1231),
    "Arequipa":              (-16.4090, -71.5375),
    "Cusco":                 (-13.5320, -71.9675),
    "Trujillo":              (-8.1118, -79.0287),
    "Chiclayo":              (-6.7714, -79.8406),
    "Piura":                 (-5.1945, -80.6328),
    "Maynas":                (-3.7491, -73.2538),
    "Huancayo":              (-12.0651, -75.2045),
    "Tacna":                 (-18.0117, -70.2536),
    "Ica":                   (-14.0678, -75.7286),
    "Coronel Portillo":      (-8.3791, -74.5539),
    "Huamanga":              (-13.1588, -74.2239),
    "Cajamarca":             (-7.1638, -78.5131),
    "Huánuco":               (-9.9306, -76.2422),
    "Huaraz":                (-9.5270, -77.5271),
    "Abancay":               (-13.6339, -72.8814),
    "Tambopata":             (-12.5933, -69.1891),
    "Chachapoyas":           (-6.2297, -77.8696),
    "Moyobamba":             (-6.0342, -76.9717),
    "Tumbes":                (-3.5669, -80.4515),
    "Mariscal Nieto":        (-17.1983, -70.9357),
    "Huancavelica":          (-12.7826, -74.9727),
    "Pasco":                 (-10.6675, -76.2567),
    "Bagua":                 (-5.6389, -78.5306),
    "Santa":                 (-9.0853, -78.5783),
    "Andahuaylas":           (-13.6556, -73.3872),
    "Nasca":                 (-14.8308, -74.9381),
    "Oxapampa":              (-10.5775, -75.4017),
    "Sullana":               (-4.9039, -80.6853),
    "Cañete":                (-13.0775, -76.3875),
    "Barranca":              (-10.7500, -77.7667),
    "Huaura":                (-11.1094, -77.6050),
    "Chincha":               (-13.4167, -76.1333),
    "Pisco":                 (-13.7111, -76.2047),
    "Camaná":                (-16.6236, -72.7111),
    "Islay":                 (-17.0333, -72.0167),
    "Ilo":                   (-17.6469, -71.3411),
    "Paita":                 (-5.0892, -81.1144),
    "Talara":                (-4.5772, -81.2719),
    "Lambayeque":            (-6.7011, -79.9061),
    "Pacasmayo":             (-7.4006, -79.5714),
    "Ascope":                (-7.7139, -79.1075),
    "Virú":                  (-8.4147, -78.7519),
    "Casma":                 (-9.4706, -78.3103),
    "Huarmey":               (-10.0681, -78.1522),
    "Huaral":                (-11.4947, -77.2078),
    "Satipo":                (-11.2522, -74.6386),
    "Chanchamayo":           (-11.0500, -75.3333),
    "Tarma":                 (-11.4189, -75.6883),
    "Leoncio Prado":         (-9.2933, -75.9961),
    "San Martín":            (-6.4850, -76.3653),
    "Rioja":                 (-6.0625, -77.1656),
    "Alto Amazonas":         (-5.8972, -76.1222),
    "Requena":               (-5.0500, -73.8500),
    "Ucayali-Loreto":        (-7.1833, -75.1833),
    "Atalaya":               (-10.7333, -73.7500),
    "Padre Abad":            (-9.0333, -75.5000),
    "Manu":                  (-12.2500, -71.1667),
    "Quispicanchi":          (-13.6500, -71.6833),
    "Canchis":               (-14.3000, -71.2167),
    "Lucanas":               (-14.6167, -74.1333),
    "Parinacochas":          (-15.3000, -73.7500),
    "Jaén":                  (-5.7081, -78.8075),
    "Cutervo":               (-6.3778, -78.8181),
    "Chota":                 (-6.5611, -78.6528),
    "Urubamba":              (-13.3000, -72.1167),
    "La Convención":         (-12.8500, -72.7000),
}

ADYACENCIAS = {
    # --- PUNO ---
    "Puno":                  ["San Román", "Chucuito", "Huancané", "El Collao", "Arequipa", "Cusco", "Mariscal Nieto"],
    "San Román":             ["Puno", "Lampa", "Azángaro", "Huancané"],
    "Lampa":                 ["San Román", "Azángaro", "Melgar"],
    "Azángaro":              ["San Román", "Lampa", "Melgar", "Huancané", "San Antonio de Putina", "Carabaya"],
    "Melgar":                ["Lampa", "Azángaro", "Carabaya"],
    "Carabaya":              ["Azángaro", "Melgar", "Sandia"],
    "Sandia":                ["Carabaya", "San Antonio de Putina"],
    "San Antonio de Putina": ["Azángaro", "Sandia", "Huancané", "Moho"],
    "Huancané":              ["Puno", "San Román", "Azángaro", "San Antonio de Putina", "Moho"],
    "Moho":                  ["Huancané", "San Antonio de Putina", "Yunguyo"],
    "Yunguyo":               ["Moho", "El Collao"],
    "El Collao":             ["Puno", "Yunguyo", "Chucuito"],
    "Chucuito":              ["Puno", "El Collao"],
    # --- EJE PANAMERICANA SUR ---
    "Tacna":                 ["Mariscal Nieto"],
    "Mariscal Nieto":        ["Tacna", "Ilo", "Arequipa", "Puno"],
    "Ilo":                   ["Mariscal Nieto", "Camaná"],
    "Arequipa":              ["Mariscal Nieto", "Camaná", "Puno", "Cusco"],
    "Camaná":                ["Arequipa", "Ilo", "Nasca"],
    "Nasca":                 ["Camaná", "Ica", "Lucanas"],
    "Ica":                   ["Nasca", "Pisco", "Chincha", "Huamanga"],
    "Pisco":                 ["Ica", "Chincha", "Huancavelica"],
    "Chincha":               ["Pisco", "Cañete"],
    "Cañete":                ["Chincha", "Lima"],
    # --- CENTRO Y LIMA ---
    "Lima":                  ["Callao", "Cañete", "Huaral", "Huaura", "Huancayo", "Pasco"],
    "Callao":                ["Lima"],
    "Huaral":                ["Lima", "Huaura"],
    "Huaura":                ["Huaral", "Barranca", "Pasco"],
    "Barranca":              ["Huaura", "Huarmey"],
    "Huancayo":              ["Lima", "Huancavelica", "Pasco", "Satipo", "Tarma"],
    "Huancavelica":          ["Huancayo", "Pisco", "Huamanga"],
    "Pasco":                 ["Lima", "Huaura", "Huánuco", "Oxapampa", "Huancayo"],
    "Huamanga":              ["Ica", "Huancavelica", "Andahuaylas", "Huanta"],
    "Andahuaylas":           ["Huamanga", "Abancay"],
    "Abancay":               ["Andahuaylas", "Cusco"],
    # --- SIERRA SUR Y SELVA SUR ---
    "Cusco":                 ["Abancay", "Arequipa", "Puno", "Quispicanchi", "La Convención", "Tambopata"],
    "Quispicanchi":          ["Cusco", "Canchis"],
    "Canchis":               ["Quispicanchi", "Puno"],
    "Tambopata":             ["Cusco", "Manu", "Sandia"],
    "Manu":                  ["Tambopata", "Cusco"],
    "La Convención":         ["Cusco", "Satipo"],
    # --- EJE NORTE ---
    "Huarmey":               ["Barranca", "Casma"],
    "Casma":                 ["Huarmey", "Santa", "Huaraz"],
    "Santa":                 ["Casma", "Virú", "Huaraz"],
    "Huaraz":                ["Casma", "Santa", "Huánuco"],
    "Virú":                  ["Santa", "Trujillo"],
    "Trujillo":              ["Virú", "Ascope", "Pacasmayo", "Cajamarca"],
    "Pacasmayo":             ["Trujillo", "Chiclayo", "Cajamarca"],
    "Chiclayo":              ["Pacasmayo", "Lambayeque", "Cajamarca"],
    "Lambayeque":            ["Chiclayo", "Piura"],
    "Piura":                 ["Lambayeque", "Sullana", "Paita", "Huancabamba"],
    "Sullana":               ["Piura", "Talara", "Tumbes"],
    "Paita":                 ["Piura", "Talara"],
    "Talara":                ["Paita", "Sullana", "Tumbes"],
    "Tumbes":                ["Sullana", "Talara"],
    # --- SIERRA Y SELVA NORTE ---
    "Cajamarca":             ["Chiclayo", "Trujillo", "Chota", "Jaén"],
    "Jaén":                  ["Cajamarca", "Bagua", "Chachapoyas"],
    "Chota":                 ["Cajamarca", "Cutervo"],
    "Cutervo":               ["Chota"],
    "Bagua":                 ["Jaén", "Chachapoyas"],
    "Chachapoyas":           ["Bagua", "Jaén", "Moyobamba"],
    "Moyobamba":             ["Chachapoyas", "Rioja", "San Martín"],
    "San Martín":            ["Moyobamba", "Leoncio Prado", "Maynas"],
    "Leoncio Prado":         ["San Martín", "Huánuco", "Padre Abad"],
    "Huánuco":               ["Leoncio Prado", "Pasco", "Huaraz"],
    "Coronel Portillo":      ["Padre Abad", "Atalaya", "Maynas"],
    "Padre Abad":            ["Leoncio Prado", "Coronel Portillo"],
    "Maynas":                ["San Martín", "Coronel Portillo", "Requena"],
}

# ── Grafo ponderado con distancias Haversine ──────────
def haversine(c1, c2):
    R = 6371
    lat1, lon1 = c1; lat2, lon2 = c2
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1-a))

grafo = {}
for ciudad, vecinos in ADYACENCIAS.items():
    grafo[ciudad] = {}
    for v in vecinos:
        if v in COORDS:
            grafo[ciudad][v] = haversine(COORDS[ciudad], COORDS[v])


# ══════════════════════════════════════════════════════
# ALGORITMOS
# ══════════════════════════════════════════════════════

def dijkstra(inicio, fin):
    """Costo acumulado mínimo — cola de prioridad. Garantiza óptimo."""
    cola = [(0, inicio, [inicio])]
    visitados = set()
    nodos = 0
    while cola:
        costo, nodo, camino = heapq.heappop(cola)
        if nodo in visitados:
            continue
        visitados.add(nodo)
        nodos += 1
        if nodo == fin:
            return camino, costo, nodos
        for v, p in grafo.get(nodo, {}).items():
            if v not in visitados:
                heapq.heappush(cola, (costo + p, v, camino + [v]))
    return [], float('inf'), nodos


def a_star(inicio, fin):
    """Búsqueda A*: f(n)=g(n)+h(n). Heurística=distancia aérea al destino."""
    h = lambda n: haversine(COORDS[n], COORDS[fin])
    cola = [(h(inicio), 0, inicio, [inicio])]
    visitados = set()
    nodos = 0
    while cola:
        _, g, nodo, camino = heapq.heappop(cola)
        if nodo in visitados:
            continue
        visitados.add(nodo)
        nodos += 1
        if nodo == fin:
            return camino, g, nodos
        for v, p in grafo.get(nodo, {}).items():
            if v not in visitados:
                ng = g + p
                heapq.heappush(cola, (ng + h(v), ng, v, camino + [v]))
    return [], float('inf'), nodos


def bfs_anchura(inicio, fin):
    """BFS: mínimo de saltos (hops). No garantiza distancia mínima en grafos ponderados."""
    cola = deque([(inicio, [inicio], 0)])
    visitados = {inicio}
    nodos = 0
    while cola:
        nodo, camino, dist = cola.popleft()
        nodos += 1
        if nodo == fin:
            return camino, dist, nodos
        for v, p in grafo.get(nodo, {}).items():
            if v not in visitados:
                visitados.add(v)
                cola.append((v, camino + [v], dist + p))
    return [], float('inf'), nodos


def dfs_profundidad(inicio, fin):
    """DFS: explora primero en profundidad. Encuentra un camino, no el óptimo."""
    pila = [(inicio, [inicio], 0)]
    visitados = set()
    nodos = 0
    while pila:
        nodo, camino, dist = pila.pop()
        if nodo in visitados:
            continue
        visitados.add(nodo)
        nodos += 1
        if nodo == fin:
            return camino, dist, nodos
        for v, p in grafo.get(nodo, {}).items():
            if v not in visitados:
                pila.append((v, camino + [v], dist + p))
    return [], float('inf'), nodos


def bellman_ford(inicio, fin):
    """Programación dinámica: relaja todas las aristas V-1 veces. Óptimo."""
    dist = {c: float('inf') for c in COORDS}
    prev = {c: None for c in COORDS}
    dist[inicio] = 0
    nodos = 0

    for _ in range(len(COORDS) - 1):
        actualizado = False
        for u in COORDS:
            if dist[u] == float('inf'):
                continue
            for v, p in grafo.get(u, {}).items():
                nodos += 1
                if dist[u] + p < dist[v]:
                    dist[v] = dist[u] + p
                    prev[v] = u
                    actualizado = True
        if not actualizado:
            break

    if dist[fin] == float('inf'):
        return [], float('inf'), nodos

    camino = []
    nodo = fin
    while nodo:
        camino.append(nodo)
        nodo = prev[nodo]
    camino.reverse()
    return camino, dist[fin], nodos


def ag_genetico(inicio, fin, pop_size=40, generaciones=60):
    """Algoritmo Genético: población de caminos, selección, mutación.
    Codificación: caminos válidos como secuencias de nodos."""
    h = lambda n: haversine(COORDS[n], COORDS[fin])

    def caminata_aleatoria(desde, hasta, excluir=None):
        actual = desde
        visitados = set(excluir or []) | {desde}
        camino = [desde]
        for _ in range(len(grafo) * 4):
            if actual == hasta:
                return camino
            libres = [v for v in grafo.get(actual, {}) if v not in visitados]
            if not libres:
                return None
            # Sesgo hacia el destino
            pesos = [1.0 / (h(v) + 1.0) for v in libres]
            actual = random.choices(libres, weights=pesos)[0]
            camino.append(actual)
            visitados.add(actual)
        return camino if (camino and camino[-1] == hasta) else None

    def fitness(c):
        if not c or c[-1] != fin:
            return float('inf')
        return sum(grafo[c[i]].get(c[i+1], float('inf')) for i in range(len(c)-1))

    # Población inicial
    poblacion = []
    for _ in range(pop_size * 5):
        c = caminata_aleatoria(inicio, fin)
        if c and c[-1] == fin:
            poblacion.append(c)
        if len(poblacion) >= pop_size:
            break

    if not poblacion:
        return dijkstra(inicio, fin)

    nodos_exp = sum(len(c) for c in poblacion)

    for _ in range(generaciones):
        poblacion.sort(key=fitness)
        elite = poblacion[:max(2, len(poblacion) // 3)]
        nuevos = elite[:]
        while len(nuevos) < pop_size:
            padre = random.choice(elite)
            if len(padre) > 2:
                prefijo = padre[:random.randint(1, len(padre) - 1)]
                hijo = caminata_aleatoria(prefijo[-1], fin, set(prefijo[:-1]))
                if hijo and hijo[-1] == fin:
                    nuevos.append(prefijo[:-1] + hijo)
                    nodos_exp += len(hijo)
        poblacion = nuevos[:pop_size]

    mejor = min(poblacion, key=fitness)
    return mejor, fitness(mejor), nodos_exp


def recocido_simulado(inicio, fin, T=1000.0, T_min=0.1, alpha=0.92):
    """Recocido Simulado: acepta soluciones peores con probabilidad exp(-dE/T).
    Parte del camino A* como solución inicial."""
    camino, dist, nodos = a_star(inicio, fin)
    if not camino:
        camino, dist, nodos = dijkstra(inicio, fin)
    if not camino:
        return [], float('inf'), 0

    mejor_camino = camino[:]
    mejor_dist = dist

    while T > T_min:
        if len(camino) < 3:
            break
        idx = random.randint(1, len(camino) - 2)
        antes = camino[idx - 1]
        despues = camino[idx + 1]
        alternativos = [
            v for v in grafo.get(antes, {})
            if v != camino[idx] and v not in camino
            and despues in grafo.get(v, {})
        ]
        if alternativos:
            alt = random.choice(alternativos)
            nuevo = camino[:]
            nuevo[idx] = alt
            nueva_dist = sum(
                grafo[nuevo[i]].get(nuevo[i+1], float('inf'))
                for i in range(len(nuevo) - 1)
            )
            nodos += 1
            dE = nueva_dist - dist
            if dE < 0 or random.random() < math.exp(-dE / T):
                camino = nuevo
                dist = nueva_dist
                if dist < mejor_dist:
                    mejor_camino = camino[:]
                    mejor_dist = dist
        T *= alpha

    return mejor_camino, mejor_dist, nodos


def greedy_search(inicio, fin):
    """Búsqueda Voraz (Greedy): f(n) = h(n). Solo considera la estimación al destino."""
    h = lambda n: haversine(COORDS[n], COORDS[fin])
    cola = [(h(inicio), inicio, [inicio], 0)]
    visitados = set()
    nodos = 0
    while cola:
        _, nodo, camino, dist = heapq.heappop(cola)
        if nodo in visitados: continue
        visitados.add(nodo)
        nodos += 1
        if nodo == fin: return camino, dist, nodos
        for v, p in grafo.get(nodo, {}).items():
            if v not in visitados:
                heapq.heappush(cola, (h(v), v, camino + [v], dist + p))
    return [], float('inf'), nodos

def fuerza_bruta(inicio, fin):
    """Fuerza Bruta: Explora caminos exhaustivamente. No recomendado para rutas largas."""
    mejor_camino = []
    mejor_dist = float('inf')
    nodos_cont = [0]
    def dfs(actual, camino, dist, visitados):
        nodos_cont[0] += 1
        if actual == fin:
            nonlocal mejor_dist, mejor_camino
            if dist < mejor_dist:
                mejor_dist = dist
                mejor_camino = list(camino)
            return
        if dist >= mejor_dist: return # Poda básica para viabilidad
        for v, p in grafo.get(actual, {}).items():
            if v not in visitados:
                visitados.add(v)
                camino.append(v)
                dfs(v, camino, dist + p, visitados)
                camino.pop()
                visitados.remove(v)
    dfs(inicio, [inicio], 0, {inicio})
    return mejor_camino, mejor_dist, nodos_cont[0]

# ══════════════════════════════════════════════════════
# REGISTRO DE ALGORITMOS
# ══════════════════════════════════════════════════════

ALGORITMOS = {
    "dijkstra":     {"fn": dijkstra,          "nombre": "Dijkstra",           "optimo": True,  "tipo": "Clásico",        "color": "#60a5fa"},
    "a_star":       {"fn": a_star,            "nombre": "A* (A-Star)",        "optimo": True,  "tipo": "Informado",      "color": "#a78bfa"},
    "bfs":          {"fn": bfs_anchura,       "nombre": "BFS (Anchura)",      "optimo": False, "tipo": "Clásico",        "color": "#34d399"},
    "dfs":          {"fn": dfs_profundidad,   "nombre": "DFS (Profundidad)",  "optimo": False, "tipo": "Clásico",        "color": "#fbbf24"},
    "bellman_ford": {"fn": bellman_ford,      "nombre": "Bellman-Ford (DP)",  "optimo": True,  "tipo": "Prog. Dinámica", "color": "#22d3ee"},
    "ag_genetico":  {"fn": ag_genetico,       "nombre": "Alg. Genético",      "optimo": False, "tipo": "Metaheurística", "color": "#fb923c"},
    "recocido":     {"fn": recocido_simulado, "nombre": "Recocido Simulado",  "optimo": False, "tipo": "Metaheurística", "color": "#e879f9"},
    "greedy":       {"fn": greedy_search,     "nombre": "Greedy (Voraz)",     "optimo": False, "tipo": "Informado",      "color": "#fb7185"},
    "fuerza_bruta": {"fn": fuerza_bruta,      "nombre": "Fuerza Bruta",       "optimo": True,  "tipo": "Clásico",        "color": "#f87171"},
}

# ══════════════════════════════════════════════════════
# RUTAS FLASK
# ══════════════════════════════════════════════════════

@app.route("/")
def index():
    meta_algos = {
        k: {"nombre": v["nombre"], "tipo": v["tipo"], "optimo": v["optimo"], "color": v["color"]}
        for k, v in ALGORITMOS.items()
    }
    return render_template(
        "index.html",
        ciudades=sorted(COORDS.keys()),
        algoritmos_json=json.dumps(meta_algos),
        coords_json=json.dumps({c: {"lat": v[0], "lng": v[1]} for c, v in COORDS.items()}),
        adj_json=json.dumps(ADYACENCIAS),
    )


@app.route("/comparar", methods=["POST"])
def comparar():
    data = request.json
    inicio = data.get("inicio", "")
    fin = data.get("fin", "")
    seleccionados = data.get("algoritmos", list(ALGORITMOS.keys()))

    if inicio not in COORDS or fin not in COORDS:
        return jsonify({"error": "Ciudad no válida"}), 400
    if inicio == fin:
        return jsonify({"error": "El origen y destino son la misma ciudad"}), 400

    resultados = []
    for clave in seleccionados:
        if clave not in ALGORITMOS:
            continue
        alg = ALGORITMOS[clave]
        t0 = time.perf_counter()
        try:
            camino, dist, nodos = alg["fn"](inicio, fin)
        except Exception:
            camino, dist, nodos = [], float('inf'), 0
        t1 = time.perf_counter()

        tiempo_ms = round((t1 - t0) * 1000, 4)
        encontrado = bool(camino) and dist != float('inf')

        ruta_coords = [
            {"lat": COORDS[c][0], "lng": COORDS[c][1], "nombre": c}
            for c in camino
        ] if encontrado else []

        resultados.append({
            "clave":      clave,
            "nombre":     alg["nombre"],
            "tipo":       alg["tipo"],
            "optimo":     alg["optimo"],
            "color":      alg["color"],
            "camino":     camino,
            "distancia":  round(dist, 1) if encontrado else None,
            "tiempo_ms":  tiempo_ms,
            "nodos":      nodos,
            "encontrado": encontrado,
            "ruta":       ruta_coords,
        })

    resultados.sort(key=lambda x: x["tiempo_ms"])
    return jsonify({"resultados": resultados})


if __name__ == "__main__":
    app.run(debug=True)
