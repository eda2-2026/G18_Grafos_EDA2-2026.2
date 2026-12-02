import pytest
from src.grafo import Grafo


def _grafos_iguais(g1: Grafo, g2: Grafo) -> bool:
    # Compara dois grafos pela interface pública (vértices e vizinhos de cada um)
    if g1.vertices() != g2.vertices():
        return False
    return all(g1.vizinhos(v) == g2.vizinhos(v) for v in g1.vertices())


def test_grafo_vazio():
    g = Grafo()
    assert g.vertices() == set()
    assert g.reverso().vertices() == set()


def test_vertice_isolado():
    g = Grafo()
    g.adicionar_vertice("FGA0158")

    assert g.vertices() == {"FGA0158"}
    assert g.vizinhos("FGA0158") == set()
    # O reverso precisa manter vértices isolados
    assert g.reverso().vertices() == {"FGA0158"}
    assert g.reverso().vizinhos("FGA0158") == set()


def test_aresta_duplicada():
    g = Grafo()
    g.adicionar_aresta("A", "B")
    g.adicionar_aresta("A", "B")

    assert g.vertices() == {"A", "B"}
    assert g.vizinhos("A") == {"B"}
    assert g.vizinhos("B") == set()


def test_laco():
    g = Grafo()
    g.adicionar_aresta("A", "A")

    assert g.vizinhos("A") == {"A"}
    assert g.reverso().vizinhos("A") == {"A"}


def test_codigo_desconhecido_levanta_erro():
    g = Grafo()
    g.adicionar_vertice("A")

    # Consultar um código que não existe deve falhar explicitamente
    with pytest.raises(KeyError):
        g.vizinhos("INEXISTENTE")


def test_reverso_inverte_arestas():
    g = Grafo()
    g.adicionar_aresta("A", "B")
    g.adicionar_aresta("A", "C")
    g.adicionar_vertice("D")  # isolado

    rev = g.reverso()
    assert rev.vertices() == {"A", "B", "C", "D"}
    assert rev.vizinhos("B") == {"A"}
    assert rev.vizinhos("C") == {"A"}
    assert rev.vizinhos("A") == set()
    assert rev.vizinhos("D") == set()


def test_reverso_do_reverso_igual_original():
    g = Grafo()
    g.adicionar_aresta("A", "B")
    g.adicionar_aresta("B", "C")
    g.adicionar_aresta("C", "A")  # ciclo
    g.adicionar_aresta("D", "D")  # laço
    g.adicionar_vertice("E")      # isolado

    rev_rev = g.reverso().reverso()
    assert _grafos_iguais(g, rev_rev)