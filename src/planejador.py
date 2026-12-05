from src.grafo import Grafo


def _validar_cursadas(grafo: Grafo, cursadas: set[str]) -> None:
    """Garante que todos os códigos informados como cursados existem na grade."""
    desconhecidas = sorted(cursadas - grafo.vertices())
    if desconhecidas:
        raise KeyError(f"Disciplinas desconhecidas: {', '.join(desconhecidas)}")


def disciplinas_liberadas(grafo: Grafo, cursadas: set[str]) -> list[str]:
    """
    Retorna, em ordem alfabética, as disciplinas ainda não cursadas cujos
    pré-requisitos diretos já foram todos cumpridos.
    """
    _validar_cursadas(grafo, cursadas)
    reverso = grafo.reverso()

    liberadas: list[str] = []
    for disciplina in sorted(grafo.vertices()):
        if disciplina in cursadas:
            continue
        # No grafo reverso, os vizinhos de uma disciplina são seus pré-requisitos diretos
        prereqs = reverso.vizinhos(disciplina)
        if prereqs <= cursadas:
            liberadas.append(disciplina)

    return liberadas


def planejar_semestres(grafo: Grafo, cursadas: set[str]) -> list[list[str]]:
    """
    Divide as disciplinas restantes no número mínimo de semestres possível,
    respeitando os pré-requisitos (sem limite de créditos).
    Levanta ValueError se houver ciclo impedindo a conclusão.
    """
    _validar_cursadas(grafo, cursadas)
    concluidas = set(cursadas)
    total_vertices = grafo.vertices()
    semestres: list[list[str]] = []

    while concluidas < total_vertices:
        leva = disciplinas_liberadas(grafo, concluidas)
        if not leva:
            raise ValueError(
                "Não foi possível planejar: há um ciclo nos pré-requisitos."
            )
        semestres.append(leva)
        concluidas.update(leva)

    return semestres