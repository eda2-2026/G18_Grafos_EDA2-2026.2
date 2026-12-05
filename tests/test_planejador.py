import pytest
from src.grafo import Grafo
from src.planejador import disciplinas_liberadas, planejar_semestres


def _montar_grade_exemplo() -> Grafo:
    # A e B sem pré-requisitos; C depende de A; D depende de A e B; E depende de C e D
    g = Grafo()
    g.adicionar_aresta("A", "C")
    g.adicionar_aresta("A", "D")
    g.adicionar_aresta("B", "D")
    g.adicionar_aresta("C", "E")
    g.adicionar_aresta("D", "E")
    return g


def test_liberadas_sem_nenhuma_cursada():
    g = _montar_grade_exemplo()
    assert disciplinas_liberadas(g, set()) == ["A", "B"]


def test_liberadas_exige_todos_os_prerequisitos():
    g = _montar_grade_exemplo()
    # Com apenas A cursada, C libera, mas D continua travada porque falta B
    assert disciplinas_liberadas(g, {"A"}) == ["B", "C"]
    # Com A e B cursadas, C e D ficam liberadas; E ainda depende delas
    assert disciplinas_liberadas(g, {"A", "B"}) == ["C", "D"]


def test_liberadas_tudo_cursado():
    g = _montar_grade_exemplo()
    assert disciplinas_liberadas(g, {"A", "B", "C", "D", "E"}) == []


def test_liberadas_codigo_desconhecido():
    g = _montar_grade_exemplo()
    with pytest.raises(KeyError):
        disciplinas_liberadas(g, {"A", "INEXISTENTE"})


def test_planejar_semestres_do_zero():
    g = _montar_grade_exemplo()
    # Semestre 1: A, B | Semestre 2: C, D | Semestre 3: E
    assert planejar_semestres(g, set()) == [["A", "B"], ["C", "D"], ["E"]]


def test_planejar_semestres_em_andamento():
    g = _montar_grade_exemplo()
    assert planejar_semestres(g, {"A", "B", "C"}) == [["D"], ["E"]]


def test_planejar_semestres_com_ciclo_falha():
    g = Grafo()
    g.adicionar_aresta("A", "B")
    g.adicionar_aresta("B", "A")

    with pytest.raises(ValueError):
        planejar_semestres(g, set())