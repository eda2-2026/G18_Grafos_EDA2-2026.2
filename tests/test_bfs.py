import pytest
from src.grafo import Grafo
from src.bfs import bfs_distancias, agrupar_por_distancia


def _distancias_forca_bruta(grafo: Grafo, origem: str) -> dict[str, int]:
    """Gabarito independente: relaxa todas as arestas |V|-1 vezes (sem usar fila)."""
    dist = {origem: 0}
    vertices = grafo.vertices()
    for _ in range(len(vertices)):
        for u in list(dist.keys()):
            for v in grafo.vizinhos(u):
                nova_dist = dist[u] + 1
                if v not in dist or nova_dist < dist[v]:
                    dist[v] = nova_dist
    return dist


def test_bfs_contra_forca_bruta_com_atalho_e_ciclo():
    g = Grafo()
    # Caminho longo A->B->C->D e atalho A->C, além de ciclo D->B
    g.adicionar_aresta("A", "B")
    g.adicionar_aresta("B", "C")
    g.adicionar_aresta("C", "D")
    g.adicionar_aresta("A", "C")
    g.adicionar_aresta("D", "B")
    g.adicionar_vertice("E")  # inalcançável

    for v in g.vertices():
        assert bfs_distancias(g, v) == _distancias_forca_bruta(g, v)


def test_bfs_vertice_isolado_e_laco():
    g = Grafo()
    g.adicionar_vertice("ISO")
    g.adicionar_aresta("LACO", "LACO")

    assert bfs_distancias(g, "ISO") == {"ISO": 0}
    assert bfs_distancias(g, "LACO") == {"LACO": 0}


def test_bfs_codigo_desconhecido():
    g = Grafo()
    g.adicionar_vertice("A")

    with pytest.raises(KeyError):
        bfs_distancias(g, "INEXISTENTE")


def test_agrupar_por_distancia():
    distancias = {"A": 0, "C": 1, "B": 1, "D": 2}

    assert agrupar_por_distancia(distancias) == {1: ["B", "C"], 2: ["D"]}
    assert agrupar_por_distancia(distancias, incluir_origem=True) == {
        0: ["A"],
        1: ["B", "C"],
        2: ["D"],
    }