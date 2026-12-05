from collections import deque
from src.grafo import Grafo


def componentes_conectados(grafo: Grafo) -> list[list[str]]:
    """
    Retorna os blocos independentes de disciplinas (componentes fracamente conexos,
    ignorando a direção das arestas), ordenados alfabeticamente.
    """
    reverso = grafo.reverso()
    visitados: set[str] = set()
    componentes: list[list[str]] = []

    for inicio in sorted(grafo.vertices()):
        if inicio in visitados:
            continue

        bloco: list[str] = []
        fila: deque[str] = deque([inicio])
        visitados.add(inicio)

        while fila:
            atual = fila.popleft()
            bloco.append(atual)
            # Junta arestas de saída e de entrada para tratar o grafo como não direcionado
            vizinhos_nao_dir = grafo.vizinhos(atual) | reverso.vizinhos(atual)
            for viz in sorted(vizinhos_nao_dir):
                if viz not in visitados:
                    visitados.add(viz)
                    fila.append(viz)

        componentes.append(sorted(bloco))

    return componentes