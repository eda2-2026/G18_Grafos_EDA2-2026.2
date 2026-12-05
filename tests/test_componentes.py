from src.grafo import Grafo
from src.componentes import componentes_conectados


def test_componentes_grafo_vazio():
    g = Grafo()
    assert componentes_conectados(g) == []


def test_componentes_vertices_isolados():
    g = Grafo()
    g.adicionar_vertice("C")
    g.adicionar_vertice("A")
    g.adicionar_vertice("B")

    assert componentes_conectados(g) == [["A"], ["B"], ["C"]]


def test_componentes_ignora_direcao_das_arestas():
    g = Grafo()
    # A -> B <- C: sem caminho direcionado entre A e C, mas conectados ignorando a direção
    g.adicionar_aresta("A", "B")
    g.adicionar_aresta("C", "B")

    assert componentes_conectados(g) == [["A", "B", "C"]]


def test_componentes_multiplos_blocos_e_ciclo():
    g = Grafo()
    # Bloco 1: cadeia
    g.adicionar_aresta("M1", "M2")
    g.adicionar_aresta("M2", "M3")
    # Bloco 2: ciclo
    g.adicionar_aresta("X1", "X2")
    g.adicionar_aresta("X2", "X1")
    # Bloco 3: isolado
    g.adicionar_vertice("Z1")

    assert componentes_conectados(g) == [["M1", "M2", "M3"], ["X1", "X2"], ["Z1"]]