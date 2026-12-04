from collections import deque
from src.grafo import Grafo


def bfs_distancias(grafo: Grafo, origem: str) -> dict[str, int]:
    """Retorna a menor distância (em arestas) da origem até cada vértice alcançável."""
    if origem not in grafo.vertices():
        raise KeyError(f"Vértice desconhecido: {origem}")

    distancias: dict[str, int] = {origem: 0}
    fila: deque[str] = deque([origem])

    while fila:
        atual = fila.popleft()
        # Percorre os vizinhos em ordem ordenada para manter comportamento determinístico
        for vizinho in sorted(grafo.vizinhos(atual)):
            if vizinho not in distancias:
                distancias[vizinho] = distancias[atual] + 1
                fila.append(vizinho)

    return distancias


def agrupar_por_distancia(
    distancias: dict[str, int], incluir_origem: bool = False
) -> dict[int, list[str]]:
    """Agrupa os vértices por distância, em ordem crescente de nível e alfabética."""
    grupos: dict[int, list[str]] = {}

    for vertice, dist in distancias.items():
        if dist == 0 and not incluir_origem:
            continue
        grupos.setdefault(dist, []).append(vertice)

    # Ordena os níveis e os códigos dentro de cada nível para facilitar testes e exibição na CLI
    return {dist: sorted(vertices) for dist, vertices in sorted(grupos.items())}