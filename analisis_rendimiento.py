# -*- coding: utf-8 -*-
"""
Analisis de Rendimiento - Practica Agente para el Cruce del Rio
Parte 2 de la practica: mide y compara BFS (anchura) vs DFS (profundidad)

Este script NO modifica AgenteMapu.py ni Rio.py. Usa la misma logica de
busqueda que AgenteBuscador.programa(), pero instrumentada para poder
medir tiempo de ejecucion, memoria, tamaño maximo de la frontera y
profundidad de la solucion.

Genera:
  - resultados_rendimiento.csv   -> tabla con los datos crudos
  - grafico_rendimiento.png      -> graficos comparativos BFS vs DFS
  - tabla_latex.txt              -> tabla ya formateada para pegar en el informe
"""

import time
import tracemalloc
from copy import deepcopy
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from AgenteMapu import AgenteMapu


def busqueda_instrumentada(agente, tecnica, estado_inicial, estado_meta):
    """
    Reproduce EXACTAMENTE el mismo algoritmo que AgenteBuscador.programa(),
    pero registrando metricas adicionales: tamaño maximo de la frontera
    y cantidad de nodos expandidos.
    """
    frontera = [[estado_inicial]]
    visitados = []
    max_frontera = 0
    nodos_expandidos = 0
    solucion = None

    while frontera:
        max_frontera = max(max_frontera, len(frontera))

        if tecnica == "profundidad":
            camino = frontera.pop()
        else:
            camino = frontera.pop(0)

        nodo = camino[-1]
        visitados.append(nodo)
        nodos_expandidos += 1

        if nodo == estado_meta:
            solucion = camino
            break

        for hijo in agente.generar_hijos(nodo):
            if hijo not in visitados:
                aux = deepcopy(camino)
                aux.append(hijo)
                frontera.append(aux)

    return {
        "solucion": solucion,
        "max_frontera": max_frontera,
        "nodos_expandidos": nodos_expandidos,
    }


def medir_tecnica(tecnica, estado_inicial, estado_meta, repeticiones=200):
    """
    Corre la busqueda varias veces para tener un tiempo promedio estable
    (el problema es tan chico que una sola corrida dura microsegundos),
    y una sola vez para medir memoria pico (con tracemalloc).
    """
    agente = AgenteMapu()

    # --- memoria pico (una sola corrida, para no acumular mediciones) ---
    tracemalloc.start()
    resultado = busqueda_instrumentada(agente, tecnica, estado_inicial, estado_meta)
    _, memoria_pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    # --- tiempo promedio (muchas corridas, para reducir el ruido) ---
    tiempos = []
    for _ in range(repeticiones):
        agente = AgenteMapu()
        inicio = time.perf_counter()
        busqueda_instrumentada(agente, tecnica, estado_inicial, estado_meta)
        fin = time.perf_counter()
        tiempos.append(fin - inicio)

    camino = resultado["solucion"]

    return {
        "tecnica": "BFS (anchura)" if tecnica != "profundidad" else "DFS (profundidad)",
        "tiempo_promedio_ms": statistics.mean(tiempos) * 1000,
        "tiempo_std_ms": statistics.stdev(tiempos) * 1000,
        "memoria_pico_kb": memoria_pico / 1024,
        "max_frontera": resultado["max_frontera"],
        "nodos_expandidos": resultado["nodos_expandidos"],
        "pasos_solucion": len(camino) - 1 if camino else None,
        "solucion_encontrada": camino is not None,
    }


def main():
    estado_inicial = [3, 3, 1]
    estado_meta = [0, 0, 0]

    print("Corriendo BFS (anchura)...")
    resultado_bfs = medir_tecnica("anchura", estado_inicial, estado_meta)

    print("Corriendo DFS (profundidad)...")
    resultado_dfs = medir_tecnica("profundidad", estado_inicial, estado_meta)

    resultados = [resultado_bfs, resultado_dfs]

    # ---------- tabla por consola ----------
    print()
    print(f"{'Metrica':<28}{'BFS (anchura)':<20}{'DFS (profundidad)':<20}")
    print("-" * 68)
    print(f"{'Tiempo promedio (ms)':<28}{resultado_bfs['tiempo_promedio_ms']:<20.4f}{resultado_dfs['tiempo_promedio_ms']:<20.4f}")
    print(f"{'Desv. estandar (ms)':<28}{resultado_bfs['tiempo_std_ms']:<20.4f}{resultado_dfs['tiempo_std_ms']:<20.4f}")
    print(f"{'Memoria pico (KB)':<28}{resultado_bfs['memoria_pico_kb']:<20.2f}{resultado_dfs['memoria_pico_kb']:<20.2f}")
    print(f"{'Max. nodos en frontera':<28}{resultado_bfs['max_frontera']:<20}{resultado_dfs['max_frontera']:<20}")
    print(f"{'Nodos expandidos':<28}{resultado_bfs['nodos_expandidos']:<20}{resultado_dfs['nodos_expandidos']:<20}")
    print(f"{'Pasos de la solucion':<28}{resultado_bfs['pasos_solucion']:<20}{resultado_dfs['pasos_solucion']:<20}")

    # ---------- CSV ----------
    with open("resultados_rendimiento.csv", "w", encoding="utf-8") as f:
        f.write("metrica,BFS (anchura),DFS (profundidad)\n")
        f.write(f"tiempo_promedio_ms,{resultado_bfs['tiempo_promedio_ms']:.4f},{resultado_dfs['tiempo_promedio_ms']:.4f}\n")
        f.write(f"tiempo_std_ms,{resultado_bfs['tiempo_std_ms']:.4f},{resultado_dfs['tiempo_std_ms']:.4f}\n")
        f.write(f"memoria_pico_kb,{resultado_bfs['memoria_pico_kb']:.2f},{resultado_dfs['memoria_pico_kb']:.2f}\n")
        f.write(f"max_frontera,{resultado_bfs['max_frontera']},{resultado_dfs['max_frontera']}\n")
        f.write(f"nodos_expandidos,{resultado_bfs['nodos_expandidos']},{resultado_dfs['nodos_expandidos']}\n")
        f.write(f"pasos_solucion,{resultado_bfs['pasos_solucion']},{resultado_dfs['pasos_solucion']}\n")

    # ---------- tabla en formato LaTeX (para pegar directo en el informe) ----------
    with open("tabla_latex.txt", "w", encoding="utf-8") as f:
        f.write(r"""\begin{table}[h]
\centering
\begin{tabular}{|l|c|c|}
\hline
\textbf{Metrica} & \textbf{BFS (anchura)} & \textbf{DFS (profundidad)} \\
\hline
Tiempo promedio (ms) & %.4f & %.4f \\
\hline
Memoria pico (KB) & %.2f & %.2f \\
\hline
Maximo de nodos en la frontera & %d & %d \\
\hline
Nodos expandidos & %d & %d \\
\hline
Pasos de la solucion & %d & %d \\
\hline
\end{tabular}
\caption{Comparativa de rendimiento entre BFS y DFS}
\label{tab:rendimiento}
\end{table}
""" % (
            resultado_bfs["tiempo_promedio_ms"], resultado_dfs["tiempo_promedio_ms"],
            resultado_bfs["memoria_pico_kb"], resultado_dfs["memoria_pico_kb"],
            resultado_bfs["max_frontera"], resultado_dfs["max_frontera"],
            resultado_bfs["nodos_expandidos"], resultado_dfs["nodos_expandidos"],
            resultado_bfs["pasos_solucion"], resultado_dfs["pasos_solucion"],
        ))

    # ---------- graficos ----------
    etiquetas = ["BFS (anchura)", "DFS (profundidad)"]
    colores = ["#4C72B0", "#DD8452"]

    fig, ejes = plt.subplots(2, 2, figsize=(10, 8))
    fig.suptitle("Analisis de Rendimiento: BFS vs DFS\nProblema del Cruce del Rio", fontsize=13)

    # tiempo
    ax = ejes[0, 0]
    valores = [resultado_bfs["tiempo_promedio_ms"], resultado_dfs["tiempo_promedio_ms"]]
    errores = [resultado_bfs["tiempo_std_ms"], resultado_dfs["tiempo_std_ms"]]
    ax.bar(etiquetas, valores, yerr=errores, color=colores, capsize=6)
    ax.set_title("Tiempo de ejecucion (promedio de 200 corridas)")
    ax.set_ylabel("Milisegundos")

    # memoria
    ax = ejes[0, 1]
    valores = [resultado_bfs["memoria_pico_kb"], resultado_dfs["memoria_pico_kb"]]
    ax.bar(etiquetas, valores, color=colores)
    ax.set_title("Memoria pico utilizada")
    ax.set_ylabel("Kilobytes (KB)")

    # frontera
    ax = ejes[1, 0]
    valores = [resultado_bfs["max_frontera"], resultado_dfs["max_frontera"]]
    ax.bar(etiquetas, valores, color=colores)
    ax.set_title("Maximo de nodos en la frontera")
    ax.set_ylabel("Cantidad de nodos")

    # pasos de la solucion
    ax = ejes[1, 1]
    valores = [resultado_bfs["pasos_solucion"], resultado_dfs["pasos_solucion"]]
    ax.bar(etiquetas, valores, color=colores)
    ax.set_title("Pasos de la solucion encontrada")
    ax.set_ylabel("Cantidad de movidas")
    ax.set_ylim(0, max(valores) + 3)

    plt.tight_layout()
    plt.savefig("grafico_rendimiento.png", dpi=150)
    print()
    print("Listo. Archivos generados:")
    print("  - resultados_rendimiento.csv")
    print("  - grafico_rendimiento.png")
    print("  - tabla_latex.txt")


if __name__ == "__main__":
    main()