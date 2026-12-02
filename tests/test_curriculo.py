from pathlib import Path
from src.curriculo import carregar_curriculo


def _escrever_csv(caminho: Path, conteudo: str) -> Path:
    caminho.write_text(conteudo.strip() + "\n", encoding="utf-8")
    return caminho


def test_carregar_curriculo_valido(tmp_path: Path):
    disc_csv = _escrever_csv(
        tmp_path / "disciplinas.csv",
        """
        codigo,nome
        FGA0158,Orientação a Objetos
        FGA0124,Projeto de Algoritmos
        FGA0001,Disciplina Isolada
        """,
    )
    pre_csv = _escrever_csv(
        tmp_path / "prerequisitos.csv",
        """
        prerequisito,disciplina
        FGA0158,FGA0124
        """,
    )

    grafo, nomes, erros = carregar_curriculo(disc_csv, pre_csv)

    assert erros == []
    assert grafo.vertices() == {"FGA0158", "FGA0124", "FGA0001"}
    assert grafo.vizinhos("FGA0158") == {"FGA0124"}
    assert grafo.vizinhos("FGA0001") == set()
    assert nomes["FGA0158"] == "Orientação a Objetos"


def test_carregar_curriculo_detecta_codigos_desconhecidos(tmp_path: Path):
    disc_csv = _escrever_csv(
        tmp_path / "disciplinas.csv",
        """
        codigo,nome
        M1,Matéria 1
        M2,Matéria 2
        """,
    )
    pre_csv = _escrever_csv(
        tmp_path / "prerequisitos.csv",
        """
        prerequisito,disciplina
        M1,M2
        FANTASMA,M2
        M1,INEXISTENTE
        """,
    )

    grafo, _, erros = carregar_curriculo(disc_csv, pre_csv)

    # Deve reportar os dois erros sem adicionar os códigos inválidos no grafo
    assert len(erros) == 2
    assert any("FANTASMA" in e for e in erros)
    assert any("INEXISTENTE" in e for e in erros)
    assert grafo.vertices() == {"M1", "M2"}
    assert grafo.vizinhos("M1") == {"M2"}


def test_carregar_curriculo_vazio(tmp_path: Path):
    disc_csv = _escrever_csv(tmp_path / "disciplinas.csv", "codigo,nome")
    pre_csv = _escrever_csv(tmp_path / "prerequisitos.csv", "prerequisito,disciplina")

    grafo, nomes, erros = carregar_curriculo(disc_csv, pre_csv)

    assert grafo.vertices() == set()
    assert nomes == {}
    assert erros == []