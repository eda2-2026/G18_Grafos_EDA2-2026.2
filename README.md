# Planejador de Grade Curricular — Engenharia de Software (UnB Gama)

Aplicação web interativa desenvolvida em **Python + Streamlit** para a disciplina de **Estruturas de Dados 2 (EDA2)** na Universidade de Brasília (UnB Gama). O projeto modela a matriz curricular obrigatória de Engenharia de Software como um **Grafo Direcionado Acíclico (DAG)** para validar pré-requisitos, calcular ordens válidas de integralização, listar disciplinas liberadas, planejar os semestres restantes e visualizar graficamente a cadeia de dependências.

## Integrantes (Grupo 18)

| Nome | Matrícula | GitHub |
| :--- | :--- | :--- |
| Caio Vilas Boas Miranda | 232001380 | `@cvbmiranda` |
| Guilherme Gusmão Nepomuceno | 232021516 | `@gusmoles` |

## Vídeo de Apresentação

- **Link do vídeo:** [Assistir no YouTube](https://youtu.be/meVgAidr9ok)

## Funcionalidades da Interface Web (Streamlit)

A aplicação (`app.py`) consome diretamente o núcleo de grafos em `src/` e organiza a navegação em quatro abas, além de exibir continuamente na barra lateral o **Status do Currículo** (validando a ausência de ciclos e de códigos desconhecidos nos arquivos CSV):

### 1. Planejamento
A partir das disciplinas marcadas como já cursadas na barra lateral, exibe métricas rápidas (cursadas, liberadas agora, faltantes e semestres mínimos), lista todas as matérias liberadas para o próximo período e monta o plano no número mínimo de semestres.

![Tela de Planejamento](assets/planejamento.png)

### 2. Explorar Disciplina
Permite escolher qualquer componente da matriz para consultar, agrupados por distância (nível), todos os seus **pré-requisitos** (grafo reverso via BFS) e tudo o que ela **destrava** (grafo original via BFS).

![Tela de Explorar Disciplina](assets/explorar.png)

### 3. Grafo Visual
Renderiza o fluxograma de pré-requisitos em Graphviz (`digraph`, layout da esquerda para a direita), colorindo automaticamente cada disciplina por status (**cursada**, **liberada agora**, **bloqueada** e **em destaque**), tanto na visão da grade completa quanto no modo focado em uma disciplina específica.

![Tela de Grafo Visual](assets/grafo_visual.png)

### 4. Ordem Topológica & Componentes
Exibe uma ordem válida completa de integralização do curso (via DFS) e os blocos independentes de disciplinas (componentes fracamente conexos).

![Tela de Ordem Topológica e Componentes](assets/ordem_componentes.png)

## Fonte dos Dados Curriculares

Os arquivos `data/disciplinas.csv` (46 componentes obrigatórios) e `data/prerequisitos.csv` (36 relações de pré-requisito) foram extraídos diretamente da **Tabela 41 (Fluxograma do curso de Engenharia de Software)** do documento oficial:

- **Documento:** Projeto Pedagógico do Curso (PPC) de Bacharelado em Engenharia de Software — 3ª versão
- **Instituição:** Universidade de Brasília (UnB) — Faculdade UnB Gama (FGA)
- **Data do documento:** 12 de dezembro de 2025
- **Identificação:** Opção `6360` | Código E-MEC `112891` | Carga horária total: 3525 horas (10 semestres)
- **Data da consulta e transcrição:** 01/12/2026

> **Nota de modelagem:** Em pré-requisitos com cláusula alternativa (`OU`) envolvendo códigos externos ou equivalentes fora do núcleo obrigatório (como `FGA0159` ou `ENE0277`), o grafo mantém a aresta correspondente ao componente obrigatório da própria matriz.

## Arquitetura e Estruturas de Dados

O núcleo de algoritmos foi implementado em **Python 3.11+** sem dependências externas, representando o currículo com **Lista de Adjacência** (`dict[str, set[str]]`), escolha ideal para grafos esparsos onde $E \ll V^2$.

- `app.py`: interface web interativa em Streamlit com renderização gráfica do grafo em Graphviz.
- `src/grafo.py`: implementação do grafo direcionado e do método `reverso()` (inverte arestas em $O(V + E)$ para consultar pré-requisitos de trás para frente).
- `src/bfs.py`: busca em largura (BFS) iterativa com `collections.deque` para distâncias mínimas e agrupamento por nível.
- `src/dfs.py`: busca em profundidade (DFS) iterativa com pilha explícita (evita limite de recursão do Python) para detecção de ciclos (`encontrar_ciclo`) e ordenação topológica (`ordenacao_topologica`).
- `src/planejador.py`: calcula matérias liberadas a partir de um conjunto de cursadas (`disciplinas_liberadas`) e divide o restante no número mínimo de semestres (`planejar_semestres`).
- `src/componentes.py`: encontra blocos independentes de disciplinas (componentes fracamente conexos, ignorando a direção das arestas).
- `src/curriculo.py`: leitura dos CSVs com validação de códigos desconhecidos.
- `src/main.py`: interface auxiliar em linha de comando (CLI) mantida para testes automatizados e consultas rápidas.

## Como Executar

### 1. Preparar o ambiente e instalar dependências

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Iniciar a interface web (Streamlit)

```bash
streamlit run app.py
```

Após executar o comando, a aplicação abrirá automaticamente no navegador em `http://localhost:8501`.

## Testes Automatizados

A suíte possui **35 testes** cobrindo casos de borda (grafo vazio, laços, ciclos, códigos inválidos, DAGs aleatórios, cadeia de 1500 vértices na DFS iterativa e testes ponta a ponta).

```bash
python3 -m pytest -v
```

![Execução dos Testes Automatizados](assets/testes.png)

## Experimento de Apoio: Lista vs. Matriz de Adjacência

Para justificar empiricamente o uso de lista de adjacência em grafos esparsos (como currículos universitários), o script `benchmark/benchmark.py` compara a construção, BFS e DFS iterativas em DAGs esparsos sintéticos (grau médio $= 3$, seed $= 42$, mediana de 5 repetições, tempos em milissegundos):

```bash
python3 benchmark/benchmark.py
```

![Execução do Benchmark no Terminal](assets/benchmark.png)

| $n$ (vértices) | Const. Lista (ms) | Const. Matriz (ms) | BFS Lista (ms) | BFS Matriz (ms) | DFS Lista (ms) | DFS Matriz (ms) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 200 | 0.182 | 0.355 | 0.039 | 1.531 | 0.181 | 7.147 |
| 500 | 0.568 | 1.069 | 0.016 | 1.009 | 0.845 | 45.919 |
| 1000 | 1.592 | 2.861 | 0.106 | 16.602 | 2.133 | 141.872 |
| 2000 | 2.527 | 8.617 | 0.176 | 69.873 | 1.872 | 625.387 |

Os resultados confirmam o comportamento teórico esperado: na lista de adjacência, BFS e DFS escalam linearmente com $O(V + E)$, enquanto na matriz de adjacência o custo quadrático $O(V^2)$ domina rapidamente (em $n = 2000$, a DFS na lista é mais de 330x mais rápida que na matriz).