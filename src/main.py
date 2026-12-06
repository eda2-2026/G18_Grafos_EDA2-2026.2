import argparse
import sys
from src.bfs import agrupar_por_distancia, bfs_distancias
from src.componentes import componentes_conectados
from src.curriculo import carregar_curriculo
from src.dfs import encontrar_ciclo, ordenacao_topologica
from src.planejador import disciplinas_liberadas, planejar_semestres


def _formatar_disciplina(cod: str, nomes: dict[str, str]) -> str:
    nome = nomes.get(cod, "")
    return f"{cod} - {nome}" if nome else cod


def _parse_cursadas(texto: str | None) -> set[str]:
    if not texto:
        return set()
    return {c.strip() for c in texto.split(",") if c.strip()}


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Planeador de Grade Curricular baseado em Grafos."
    )
    parser.add_argument(
        "--disciplinas",
        default="data/disciplinas.csv",
        help="Caminho para o CSV de disciplinas (codigo,nome).",
    )
    parser.add_argument(
        "--prerequisitos",
        default="data/prerequisitos.csv",
        help="Caminho para o CSV de pré-requisitos (prerequisito,disciplina).",
    )

    sub = parser.add_subparsers(dest="comando", required=True)
    sub.add_parser("validar", help="Deteta ciclos e códigos desconhecidos.")
    sub.add_parser("ordem", help="Mostra uma ordem válida de cursar (ordenação topológica).")

    p_lib = sub.add_parser("liberadas", help="Lista disciplinas prontas a cursar.")
    p_lib.add_argument(
        "--cursadas",
        default="",
        help="Códigos já cursados separados por vírgula (ex: FGA0158,FGA0124).",
    )

    p_pre = sub.add_parser("pre-requisitos", help="Lista tudo o que é necessário antes.")
    p_pre.add_argument("codigo", help="Código da disciplina.")

    p_dest = sub.add_parser("destrava", help="Lista tudo o que depende da disciplina.")
    p_dest.add_argument("codigo", help="Código da disciplina.")

    sub.add_parser("componentes", help="Mostra blocos independentes de disciplinas.")

    p_plano = sub.add_parser("plano", help="Divide o que falta no número mínimo de semestres.")
    p_plano.add_argument(
        "--cursadas",
        default="",
        help="Códigos já cursados separados por vírgula.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = construir_parser()
    args = parser.parse_args(argv)

    try:
        grafo, nomes, erros_codigos = carregar_curriculo(
            args.disciplinas, args.prerequisitos
        )
    except FileNotFoundError as exc:
        print(f"Erro: ficheiro não encontrado: {exc.filename}", file=sys.stderr)
        return 1

    if args.comando == "validar":
        ciclo = encontrar_ciclo(grafo)
        if not erros_codigos and ciclo is None:
            print("Currículo válido: sem ciclos e sem códigos desconhecidos.")
            return 0
        for erro in erros_codigos:
            print(f"[ERRO] {erro}")
        if ciclo is not None:
            print(f"[ERRO] Ciclo detetado: {' -> '.join(ciclo)}")
        return 1

    if args.comando == "ordem":
        try:
            ordem = ordenacao_topologica(grafo)
        except ValueError as exc:
            print(f"Erro: {exc}", file=sys.stderr)
            return 1
        for i, cod in enumerate(ordem, start=1):
            print(f"{i:2d}. {_formatar_disciplina(cod, nomes)}")
        return 0

    if args.comando == "liberadas":
        try:
            liberadas = disciplinas_liberadas(grafo, _parse_cursadas(args.cursadas))
        except KeyError as exc:
            print(f"Erro: {exc}", file=sys.stderr)
            return 1
        if not liberadas:
            print("Nenhuma disciplina liberada.")
        for cod in liberadas:
            print(f"- {_formatar_disciplina(cod, nomes)}")
        return 0

    if args.comando == "pre-requisitos":
        try:
            dist = bfs_distancias(grafo.reverso(), args.codigo)
        except KeyError as exc:
            print(f"Erro: {exc}", file=sys.stderr)
            return 1
        grupos = agrupar_por_distancia(dist)
        if not grupos:
            print(f"{args.codigo} não possui pré-requisitos.")
        for nivel, codigos in grupos.items():
            print(f"Distância {nivel}:")
            for cod in codigos:
                print(f"  - {_formatar_disciplina(cod, nomes)}")
        return 0

    if args.comando == "destrava":
        try:
            dist = bfs_distancias(grafo, args.codigo)
        except KeyError as exc:
            print(f"Erro: {exc}", file=sys.stderr)
            return 1
        grupos = agrupar_por_distancia(dist)
        if not grupos:
            print(f"{args.codigo} não destrava nenhuma disciplina.")
        for nivel, codigos in grupos.items():
            print(f"Distância {nivel}:")
            for cod in codigos:
                print(f"  - {_formatar_disciplina(cod, nomes)}")
        return 0

    if args.comando == "componentes":
        blocos = componentes_conectados(grafo)
        for i, bloco in enumerate(blocos, start=1):
            print(f"Componente {i} ({len(bloco)} disciplinas):")
            for cod in bloco:
                print(f"  - {_formatar_disciplina(cod, nomes)}")
        return 0

    if args.comando == "plano":
        try:
            semestres = planejar_semestres(grafo, _parse_cursadas(args.cursadas))
        except (KeyError, ValueError) as exc:
            print(f"Erro: {exc}", file=sys.stderr)
            return 1
        if not semestres:
            print("Todas as disciplinas já foram cursadas.")
        for i, leva in enumerate(semestres, start=1):
            print(f"Semestre {i}:")
            for cod in leva:
                print(f"  - {_formatar_disciplina(cod, nomes)}")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())