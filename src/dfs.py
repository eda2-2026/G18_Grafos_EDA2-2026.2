from collections.abc import Iterator
from src.grafo import Grafo


def _dfs_iterativo(grafo: Grafo) -> tuple[list[str], list[str] | None]:
    """
    Executa DFS iterativa com 3 estados:
      0 = não visitado
      1 = em processamento (na pilha atual)
      2 = finalizado

    Retorna (ordem_topologica, ciclo).
    Se houver ciclo, retorna ([], lista_de_vertices_do_ciclo).
    """
    estado: dict[str, int] = {v: 0 for v in grafo.vertices()}
    pos_ordem: list[str] = []

    for inicio in sorted(grafo.vertices()):
        if estado[inicio] != 0:
            continue

        estado[inicio] = 1
        # Cada item da pilha guarda o vértice e o iterador dos seus vizinhos
        pilha: list[tuple[str, Iterator[str]]] = [
            (inicio, iter(sorted(grafo.vizinhos(inicio))))
        ]

        while pilha:
            atual, vizinhos_iter = pilha[-1]
            try:
                prox = next(vizinhos_iter)
                if estado[prox] == 1:
                    # Aresta de retorno: reconstruímos o ciclo a partir da pilha atual
                    caminho = [v for v, _ in pilha]
                    idx = caminho.index(prox)
                    return [], caminho[idx:] + [prox]
                if estado[prox] == 0:
                    estado[prox] = 1
                    pilha.append((prox, iter(sorted(grafo.vizinhos(prox)))))
            except StopIteration:
                # Todos os vizinhos de 'atual' já foram processados
                pilha.pop()
                estado[atual] = 2
                pos_ordem.append(atual)

    # A ordenação topológica é o inverso da ordem de término (pós-ordem)
    pos_ordem.reverse()
    return pos_ordem, None


def encontrar_ciclo(grafo: Grafo) -> list[str] | None:
    """Retorna a lista de vértices de um ciclo encontrado, ou None se for um DAG."""
    _, ciclo = _dfs_iterativo(grafo)
    return ciclo


def ordenacao_topologica(grafo: Grafo) -> list[str]:
    """Retorna uma ordem válida de cursar. Levanta ValueError se houver ciclo."""
    ordem, ciclo = _dfs_iterativo(grafo)
    if ciclo is not None:
        raise ValueError(f"Grafo possui ciclo: {' -> '.join(ciclo)}")
    return ordem