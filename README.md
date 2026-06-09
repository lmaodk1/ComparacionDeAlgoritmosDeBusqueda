# TRABAJO Perú — Comparador de Algoritmos de Búsqueda

Este proyecto es una aplicación web interactiva desarrollada en **Python (Flask)** que permite visualizar y comparar el rendimiento de 7 algoritmos de búsqueda aplicados a la red vial y provincias del Perú.

## 🚀 Algoritmos Implementados
El sistema evalúa rutas entre provincias utilizando distancias Haversine (coordenadas GPS reales) mediante los siguientes enfoques:

1.  **BFS (Anchura):** Encuentra el camino con menos saltos.
2.  **DFS (Profundidad):** Explora rutas profundas (no garantiza optimicidad).
3.  **Dijkstra:** El estándar de oro para encontrar la distancia mínima real.
4.  **A* (A-Star):** Búsqueda informada que optimiza Dijkstra mediante una heurística.
5.  **Bellman-Ford:** Programación dinámica versátil.
6.  **Recocido Simulado:** Metaheurística probabilística inspirada en la metalurgia.
7.  **Algoritmo Genético:** Optimización basada en la evolución biológica.

## 🛠️ Tecnologías utilizadas
*   **Backend:** Python 3 + Flask.
*   **Presentación:** `python-pptx` para la generación automática de diapositivas explicativas.
*   **Datos:** Coordenadas GPS de provincias peruanas.

## 📦 Instalación y Configuración

1.  **Clona el repositorio:**
    ```bash
    git clone https://github.com/TU_USUARIO/TU_REPOSITORIO.git
    cd "algoritmo genetico fin"
    ```

2.  **Crea un entorno virtual (opcional pero recomendado):**
    ```bash
    python -m venv venv
    # En Windows:
    venv\Scripts\activate
    ```

3.  **Instala las dependencias:**
    ```bash
    pip install -r requirements.txt
    ```

## 💻 Uso

*   **Iniciar la aplicación web:**
    ```bash
    python main.py
    ```
    Luego abre `http://127.0.0.1:5000` en tu navegador.

