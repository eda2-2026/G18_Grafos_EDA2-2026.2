import random
import statistics
import time
from collections import deque


def gerar_arestas_esparsas(
    n: int, grau_medio: int, seed: int
) -> list[tuple[int, int]]:
    """Gera um DAG esparso sintético com n vértices e ~n*grau_medio arestas."""
    rng = random.Random(seed)
    arestas: set[tuple[int, int]] = set()
    alvo = n * grau_medio

    # Garante arestas u -> v com u < v para manter o grafo acíclico (como um currículo)
    while len(arestas) < alvo:
        u = rng.randrange(0, n - 1)
        v = rng.randrange(u + 1, n)
        arestas.add((u, v))

    return list(arestas)


def construir_lista(n: int, arestas: list[tuple[int, int]]) -> list[list[int]]:
    adj: list[list[int]] = [[] for _ in range(n)]
    for u, v in arestas:
        adj[u].append(v)
    return adj


def construir_matriz(n: int, arestas: list[tuple[int, int]]) -> list[bytearray]:
    # bytearray usa 1 byte por célula (bem mais leve que lista de ints no Python)
    mat = [bytearray(n) for _ in range(n)]
    for u, v in arestas:
        mat[u][v] = 1
    return mat


def bfs_lista(adj: list[list[int]], origem: int = 0) -> int:
    visitados = [False] * len(adj)
    visitados[origem] = True
    fila = deque([origem])
    cont = 0

    while fila:
        u = fila.popleft()
        cont += 1
        for v in adj[u]:
            if not visitados[v]:
                visitados[v] = True
                fila.append(v)
    return cont


def bfs_matriz(mat: list[bytearray], origem: int = 0) -> int:
    n = len(mat)
    visitados = [False] * n
    visitados[origem] = True
    fila = deque([origem])
    cont = 0

    while fila:
        u = fila.popleft()
        cont += 1
        linha = mat[u]
        for v in range(n):
            if linha[v] and not visitados[v]:
                visitados[v] = True
                fila.append(v)
    return cont


def dfs_lista(adj: list[list[int]]) -> int:
    n = len(adj)
    visitados = [False] * n
    cont = 0

    for inicio in range(n):
        if visitados[inicio]:
            continue
        pilha = [inicio]
        visitados[inicio] = True
        while pilha:
            u = pilha.pop()
            cont += 1
            for v in adj[u]:
                if not visitados[v]:
                    visitados[v] = True
                    pilha.append(v)
    return cont


def dfs_matriz(mat: list[bytearray]) -> int:
    n = len(mat)
    visitados = [False] * n
    cont = 0

    for inicio in range(n):
        if visitados[inicio]:
            continue
        pilha = [inicio]
        visitados[inicio] = True
        while pilha:
            u = pilha.pop()
            cont += 1
            linha = mat[u]
            for v in range(n):
                if linha[v] and not visitados[v]:
                    visitados[v] = True
                    pilha.append(v)
    return cont


def medir_mediana_ms(func, *args, repeticoes: int = 5) -> float:
    tempos = []
    for _ in range(repeticoes):
        inicio = time.perf_counter()
        func(*args)
        fim = time.perf_counter()
        tempos.append((fim - inicio) * 1000.0)
    return statistics.median(tempos)


def executar() -> None:
    tamanhos = [200, 500, 1000, 2000]
    grau_medio = 3
    seed = 42
    repeticoes = 5

    print(
        f"Experimento: Lista vs Matriz (DAG esparso, grau médio={grau_medio}, "
        f"seed={seed}, mediana de {repeticoes} repetições, tempos em ms)\n"
    )
    cabecalho = (
        f"{'n':>6} | {'Const. Lista':>12} | {'Const. Matriz':>13} | "
        f"{'BFS Lista':>9} | {'BFS Matriz':>10} | {'DFS Lista':>9} | {'DFS Matriz':>10}"
    )
    print(cabecalho)
    print("-" * len(cabecalho))

    for n in tamanhos:
        arestas = gerar_arestas_esparsas(n, grau_medio, seed)
        adj = construir_lista(n, arestas)
        mat = construir_matriz(n, arestas)

        t_const_l = medir_mediana_ms(construir_lista, n, arestas, repeticoes=repeticoes)
        t_const_m = medir_mediana_ms(construir_matriz, n, arestas, repeticoes=repeticoes)
        t_bfs_l = medir_mediana_ms(bfs_lista, adj, 0, repeticoes=repeticoes)
        t_bfs_m = medir_mediana_ms(bfs_matriz, mat, 0, repeticoes=repeticoes)
        t_dfs_l = medir_mediana_ms(dfs_lista, adj, repeticoes=repeticoes)
        t_dfs_m = medir_mediana_ms(dfs_matriz, mat, repeticoes=repeticoes)

        print(
            f"{n:>6} | {t_const_l:>12.3f} | {t_const_m:>13.3f} | "
            f"{t_bfs_l:>9.3f} | {t_bfs_m:>10.3f} | {t_dfs_l:>9.3f} | {t_dfs_m:>10.3f}"
        )


if __name__ == "__main__":
    executar()