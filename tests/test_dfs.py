import random
import pytest
from src.grafo import Grafo
from src.dfs import encontrar_ciclo, ordenacao_topologica


def _eh_ordem_topologica_valida(grafo: Grafo, ordem: list[str]) -> bool:
    """Verifica se todos os vértices estão presentes e se u vem antes de v em toda aresta u -> v."""
    if set(ordem) != grafo.vertices() or len(ordem) != len(grafo.vertices()):
        return False
    posicao = {v: i for i, v in enumerate(ordem)}
    for u in grafo.vertices():
        for v in grafo.vizinhos(u):
            if posicao[u] >= posicao[v]:
                return False
    return True


def test_dfs_grafo_vazio_e_vertice_isolado():
    g_vazio = Grafo()
    assert encontrar_ciclo(g_vazio) is None
    assert ordenacao_topologica(g_vazio) == []

    g_iso = Grafo()
    g_iso.adicionar_vertice("FGA0158")
    assert encontrar_ciclo(g_iso) is None
    assert ordenacao_topologica(g_iso) == ["FGA0158"]


def test_dfs_detecta_laco():
    g = Grafo()
    g.adicionar_aresta("A", "A")

    ciclo = encontrar_ciclo(g)
    assert ciclo == ["A", "A"]
    with pytest.raises(ValueError):
        ordenacao_topologica(g)


def test_dfs_detecta_ciclo_e_valida_arestas_do_ciclo():
    g = Grafo()
    g.adicionar_aresta("A", "B")
    g.adicionar_aresta("B", "C")
    g.adicionar_aresta("C", "D")
    g.adicionar_aresta("D", "B")  # fecha ciclo B -> C -> D -> B

    ciclo = encontrar_ciclo(g)
    assert ciclo is not None
    assert ciclo[0] == ciclo[-1]
    # Confirma que cada passo do ciclo retornado é uma aresta real do grafo
    for u, v in zip(ciclo, ciclo[1:]):
        assert v in g.vizinhos(u)

    with pytest.raises(ValueError):
        ordenacao_topologica(g)


def test_ordenacao_topologica_dags_aleatorios():
    rng = random.Random(42)
    for _ in range(20):
        g = Grafo()
        n = 30
        # Garante que é um DAG criando arestas sempre de índice menor para maior
        nodes = [f"M{i:02d}" for i in range(n)]
        rng.shuffle(nodes)
        for v in nodes:
            g.adicionar_vertice(v)
        for i in range(n):
            for j in range(i + 1, n):
                if rng.random() < 0.2:
                    g.adicionar_aresta(nodes[i], nodes[j])

        assert encontrar_ciclo(g) is None
        ordem = ordenacao_topologica(g)
        assert _eh_ordem_topologica_valida(g, ordem)


def test_dfs_iterativo_nao_estoura_recursao():
    g = Grafo()
    # Cadeia linear de 1500 vértices (acima do limite padrão de ~1000 da recursão do Python)
    for i in range(1499):
        g.adicionar_aresta(f"V{i}", f"V{i + 1}")

    ordem = ordenacao_topologica(g)
    assert len(ordem) == 1500
    assert _eh_ordem_topologica_valida(g, ordem)