import streamlit as st
from src.bfs import agrupar_por_distancia, bfs_distancias
from src.componentes import componentes_conectados
from src.curriculo import carregar_curriculo
from src.dfs import encontrar_ciclo, ordenacao_topologica
from src.planejador import disciplinas_liberadas, planejar_semestres

# Configuração básica da página no navegador
st.set_page_config(
    page_title="Planejador Curricular — Eng. de Software (UnB)",
    layout="wide",
)


@st.cache_data
def carregar_dados():
    """Lê os CSVs oficiais e mantém em cache para não reler a cada clique."""
    return carregar_curriculo("data/disciplinas.csv", "data/prerequisitos.csv")


def formatar(cod: str, nomes: dict[str, str]) -> str:
    nome = nomes.get(cod, "")
    return f"{cod} — {nome}" if nome else cod


def gerar_dot(
    grafo,
    nomes: dict[str, str],
    cursadas: set[str],
    liberadas: set[str],
    subconjunto: set[str] | None = None,
    destaque: str | None = None,
) -> str:
    """Monta a descrição do grafo no formato DOT (Graphviz) com cores por status."""
    vertices = sorted(subconjunto) if subconjunto is not None else sorted(grafo.vertices())
    vertices_set = set(vertices)

    linhas = [
        "digraph Curriculo {",
        '  rankdir=LR;',
        '  bgcolor="transparent";',
        '  node [shape=box, style="rounded,filled", fontname="Arial", fontsize=10];',
        '  edge [color="#888888", arrowsize=0.7];',
    ]

    for cod in vertices:
        nome = nomes.get(cod, "").replace('"', "'")
        nome_curto = nome if len(nome) <= 24 else nome[:21] + "..."
        label = f"{cod}\\n{nome_curto}"

        if cod == destaque:
            cor_fundo, cor_texto, cor_borda = "#7C3AED", "#FFFFFF", "#C4B5FD"
        elif cod in cursadas:
            cor_fundo, cor_texto, cor_borda = "#16A34A", "#FFFFFF", "#86EFAC"
        elif cod in liberadas:
            cor_fundo, cor_texto, cor_borda = "#2563EB", "#FFFFFF", "#93C5FD"
        else:
            cor_fundo, cor_texto, cor_borda = "#374151", "#E5E7EB", "#6B7280"

        linhas.append(
            f'  "{cod}" [label="{label}", fillcolor="{cor_fundo}", '
            f'fontcolor="{cor_texto}", color="{cor_borda}"];'
        )

    for u in vertices:
        for v in sorted(grafo.vizinhos(u)):
            if v in vertices_set:
                linhas.append(f'  "{u}" -> "{v}";')

    linhas.append("}")
    return "\n".join(linhas)


grafo, nomes, erros_codigos = carregar_dados()
ciclo = encontrar_ciclo(grafo)
todos_codigos = sorted(grafo.vertices())

st.title("Planejador de Grade Curricular — Engenharia de Software (UnB Gama)")
st.caption("Baseado na Tabela 41 do PPC 2025 (46 componentes obrigatórios, 36 pré-requisitos).")

# --- Barra lateral: validação e seleção de matérias cursadas ---
with st.sidebar:
    st.header("Status do Currículo")
    if not erros_codigos and ciclo is None:
        st.success("Grade válida: sem ciclos e sem códigos desconhecidos.")
    else:
        for erro in erros_codigos:
            st.error(erro)
        if ciclo is not None:
            st.error(f"Ciclo detectado: {' -> '.join(ciclo)}")

    st.divider()
    st.header("Disciplinas já cursadas")
    cursadas_lista = st.multiselect(
        "Selecione o que você já concluiu:",
        options=todos_codigos,
        format_func=lambda c: formatar(c, nomes),
        placeholder="Busque por código ou nome...",
    )
    cursadas = set(cursadas_lista)

# --- Abas principais ---
aba_plano, aba_explorar, aba_grafo, aba_estrutura = st.tabs(
    ["Planejamento", "Explorar Disciplina", "Grafo Visual", "Ordem Topológica & Componentes"]
)

# Aba 1: Liberadas + Plano mínimo de semestres
with aba_plano:
    liberadas = disciplinas_liberadas(grafo, cursadas)
    restantes = len(todos_codigos) - len(cursadas)

    try:
        semestres = planejar_semestres(grafo, cursadas)
    except ValueError as exc:
        semestres = []
        st.error(str(exc))

    # Métricas rápidas no topo
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Cursadas", len(cursadas))
    c2.metric("Liberadas agora", len(liberadas))
    c3.metric("Faltantes", restantes)
    c4.metric("Semestres mínimos", len(semestres))

    st.subheader("Disciplinas liberadas para o próximo semestre")
    if not liberadas:
        st.info("Nenhuma disciplina liberada (ou todas já foram cursadas).")
    else:
        for cod in liberadas:
            st.markdown(f"- **{cod}** — {nomes.get(cod, '')}")

    st.divider()
    st.subheader("Plano no número mínimo de semestres")
    if not semestres:
        st.success("Todas as disciplinas obrigatórias já foram concluídas!")
    else:
        for i, leva in enumerate(semestres, start=1):
            with st.expander(f"Semestre {i} ({len(leva)} disciplinas)", expanded=(i <= 2)):
                for cod in leva:
                    st.markdown(f"- **{cod}** — {nomes.get(cod, '')}")

# Aba 2: Pré-requisitos (grafo reverso) e Destrava (grafo original) via BFS
with aba_explorar:
    escolhida = st.selectbox(
        "Escolha uma disciplina para inspecionar:",
        options=todos_codigos,
        format_func=lambda c: formatar(c, nomes),
    )

    col_pre, col_dest = st.columns(2)

    with col_pre:
        st.subheader("Pré-requisitos (o que vem antes)")
        dist_pre = bfs_distancias(grafo.reverso(), escolhida)
        grupos_pre = agrupar_por_distancia(dist_pre)
        if not grupos_pre:
            st.info("Esta disciplina não possui pré-requisitos.")
        else:
            for nivel, cods in grupos_pre.items():
                st.markdown(f"**Distância {nivel}**")
                for cod in cods:
                    st.markdown(f"- {formatar(cod, nomes)}")

    with col_dest:
        st.subheader("Destrava (o que depende dela)")
        dist_dest = bfs_distancias(grafo, escolhida)
        grupos_dest = agrupar_por_distancia(dist_dest)
        if not grupos_dest:
            st.info("Esta disciplina não destrava nenhuma outra.")
        else:
            for nivel, cods in grupos_dest.items():
                st.markdown(f"**Distância {nivel}**")
                for cod in cods:
                    st.markdown(f"- {formatar(cod, nomes)}")

# Aba 4: Ordenação Topológica (DFS) e Componentes Conexos
with aba_estrutura:
    col_ordem, col_comp = st.columns(2)

    with col_ordem:
        st.subheader("Ordem Topológica Válida")
        try:
            ordem = ordenacao_topologica(grafo)
            for i, cod in enumerate(ordem, start=1):
                st.markdown(f"{i}. **{cod}** — {nomes.get(cod, '')}")
        except ValueError as exc:
            st.error(str(exc))

    with col_comp:
        st.subheader("Componentes Conexos (blocos independentes)")
        blocos = componentes_conectados(grafo)
        st.caption(f"Total de blocos encontrados: {len(blocos)}")
        for i, bloco in enumerate(blocos, start=1):
            with st.expander(f"Componente {i} ({len(bloco)} disciplinas)"):
                for cod in bloco:
                    st.markdown(f"- {formatar(cod, nomes)}")

# Aba 3: Visualização gráfica do grafo (completo ou focado em uma disciplina)
with aba_grafo:
    st.subheader("Visualização do Grafo de Pré-requisitos")
    st.markdown(
        "**Legenda:** 🟩 Cursada &nbsp;|&nbsp; 🟦 Liberada agora &nbsp;|&nbsp; "
        "⬛ Bloqueada &nbsp;|&nbsp; 🟪 Disciplina em destaque"
    )

    modo = st.radio(
        "O que exibir:",
        options=["Grade completa (46 disciplinas)", "Focar em uma disciplina"],
        horizontal=True,
    )

    liberadas_set = set(disciplinas_liberadas(grafo, cursadas))

    if modo == "Focar em uma disciplina":
        foco = st.selectbox(
            "Escolha a disciplina para ver a cadeia completa (pré-requisitos + o que ela destrava):",
            options=todos_codigos,
            format_func=lambda c: formatar(c, nomes),
            key="foco_grafo",
        )
        pre_cods = set(bfs_distancias(grafo.reverso(), foco).keys())
        dest_cods = set(bfs_distancias(grafo, foco).keys())
        recorte = pre_cods | dest_cods | {foco}

        dot = gerar_dot(
            grafo, nomes, cursadas, liberadas_set, subconjunto=recorte, destaque=foco
        )
    else:
        dot = gerar_dot(grafo, nomes, cursadas, liberadas_set)

    st.graphviz_chart(dot, use_container_width=True)