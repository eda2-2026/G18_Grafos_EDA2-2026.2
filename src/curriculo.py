import csv
from pathlib import Path
from src.grafo import Grafo


def carregar_curriculo(
    caminho_disciplinas: str | Path,
    caminho_prerequisitos: str | Path,
) -> tuple[Grafo, dict[str, str], list[str]]:
    """
    Lê os CSVs de disciplinas e pré-requisitos e monta o grafo do currículo.

    Retorna (grafo, nomes, erros_codigos):
      - grafo: Grafo com as disciplinas válidas e suas arestas de pré-requisito
      - nomes: dicionário {codigo: nome}
      - erros_codigos: lista de mensagens para códigos desconhecidos em prerequisitos.csv
    """
    grafo = Grafo()
    nomes: dict[str, str] = {}
    erros_codigos: list[str] = []

    with open(caminho_disciplinas, mode="r", encoding="utf-8", newline="") as f:
        leitor = csv.DictReader(f)
        for linha in leitor:
            codigo = linha["codigo"].strip()
            nome = linha["nome"].strip()
            if not codigo:
                continue
            nomes[codigo] = nome
            grafo.adicionar_vertice(codigo)

    with open(caminho_prerequisitos, mode="r", encoding="utf-8", newline="") as f:
        leitor = csv.DictReader(f)
        for num_linha, linha in enumerate(leitor, start=2):
            prereq = linha["prerequisito"].strip()
            disc = linha["disciplina"].strip()
            if not prereq and not disc:
                continue

            if prereq not in nomes:
                erros_codigos.append(
                    f"Linha {num_linha}: pré-requisito desconhecido '{prereq}'"
                )
            if disc not in nomes:
                erros_codigos.append(
                    f"Linha {num_linha}: disciplina desconhecida '{disc}'"
                )

            if prereq in nomes and disc in nomes:
                grafo.adicionar_aresta(prereq, disc)

    return grafo, nomes, erros_codigos