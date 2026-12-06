from pathlib import Path
from src.main import main


def _criar_csvs_validos(tmp_path: Path) -> tuple[str, str]:
    # Monta uma grade pequena: M1 -> M2 -> M3 e uma isolada M4
    disc = tmp_path / "disciplinas.csv"
    disc.write_text(
        "codigo,nome\n"
        "M1,Introdução\n"
        "M2,Intermediária\n"
        "M3,Avançada\n"
        "M4,Optativa Livre\n",
        encoding="utf-8",
    )
    pre = tmp_path / "prerequisitos.csv"
    pre.write_text(
        "prerequisito,disciplina\n"
        "M1,M2\n"
        "M2,M3\n",
        encoding="utf-8",
    )
    return str(disc), str(pre)


def test_cli_validar_ok(tmp_path: Path, capsys):
    disc, pre = _criar_csvs_validos(tmp_path)
    codigo = main(["--disciplinas", disc, "--prerequisitos", pre, "validar"])
    saida = capsys.readouterr().out

    assert codigo == 0
    assert "válido" in saida.lower()


def test_cli_validar_detecta_erro_e_ciclo(tmp_path: Path, capsys):
    disc = tmp_path / "disciplinas.csv"
    disc.write_text("codigo,nome\nA,Mat A\nB,Mat B\n", encoding="utf-8")
    pre = tmp_path / "prerequisitos.csv"
    pre.write_text(
        "prerequisito,disciplina\nA,B\nB,A\nFANTASMA,A\n", encoding="utf-8"
    )

    codigo = main(["--disciplinas", str(disc), "--prerequisitos", str(pre), "validar"])
    saida = capsys.readouterr().out

    assert codigo == 1
    assert "FANTASMA" in saida
    assert "Ciclo" in saida


def test_cli_ordem_e_liberadas(tmp_path: Path, capsys):
    disc, pre = _criar_csvs_validos(tmp_path)

    # Testa comando ordem
    assert main(["--disciplinas", disc, "--prerequisitos", pre, "ordem"]) == 0
    saida_ordem = capsys.readouterr().out
    assert saida_ordem.index("M1") < saida_ordem.index("M2") < saida_ordem.index("M3")

    # Testa comando liberadas após cursar M1
    codigo = main(
        ["--disciplinas", disc, "--prerequisitos", pre, "liberadas", "--cursadas", "M1"]
    )
    saida_lib = capsys.readouterr().out
    assert codigo == 0
    assert "M2" in saida_lib
    assert "M4" in saida_lib
    assert "M3" not in saida_lib


def test_cli_prerequisitos_e_destrava(tmp_path: Path, capsys):
    disc, pre = _criar_csvs_validos(tmp_path)

    # Pré-requisitos de M3: distância 1 (M2) e distância 2 (M1)
    assert main(["--disciplinas", disc, "--prerequisitos", pre, "pre-requisitos", "M3"]) == 0
    saida_pre = capsys.readouterr().out
    assert "Distância 1:" in saida_pre and "M2" in saida_pre
    assert "Distância 2:" in saida_pre and "M1" in saida_pre

    # O que M1 destrava: distância 1 (M2) e distância 2 (M3)
    assert main(["--disciplinas", disc, "--prerequisitos", pre, "destrava", "M1"]) == 0
    saida_dest = capsys.readouterr().out
    assert "Distância 1:" in saida_dest and "M2" in saida_dest
    assert "Distância 2:" in saida_dest and "M3" in saida_dest


def test_cli_componentes_e_plano(tmp_path: Path, capsys):
    disc, pre = _criar_csvs_validos(tmp_path)

    # Dois blocos: {M1, M2, M3} e {M4}
    assert main(["--disciplinas", disc, "--prerequisitos", pre, "componentes"]) == 0
    saida_comp = capsys.readouterr().out
    assert "Componente 1" in saida_comp
    assert "Componente 2" in saida_comp

    # Plano após cursar M1 e M4: Semestre 1 (M2), Semestre 2 (M3)
    codigo = main(
        ["--disciplinas", disc, "--prerequisitos", pre, "plano", "--cursadas", "M1,M4"]
    )
    saida_plano = capsys.readouterr().out
    assert codigo == 0
    assert "Semestre 1:" in saida_plano and "M2" in saida_plano
    assert "Semestre 2:" in saida_plano and "M3" in saida_plano