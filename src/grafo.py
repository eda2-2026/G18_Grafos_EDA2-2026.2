class Grafo:
    def __init__(self) -> None:
        # Mapeia cada vértice para o conjunto de seus vizinhos de saída (u -> v)
        self._adj: dict[str, set[str]] = {}

    def adicionar_vertice(self, v: str) -> None:
        # Só cria a entrada se o vértice ainda não existir, preservando arestas já salvas
        if v not in self._adj:
            self._adj[v] = set()

    def adicionar_aresta(self, u: str, v: str) -> None:
        # Garante que ambos os vértices existam no grafo antes de ligar u -> v
        self.adicionar_vertice(u)
        self.adicionar_vertice(v)
        self._adj[u].add(v)

    def vertices(self) -> set[str]:
        # Retorna uma cópia das chaves para evitar alteração externa acidental
        return set(self._adj.keys())

    def vizinhos(self, v: str) -> set[str]:
        # Retorna cópia dos vizinhos de v; levanta KeyError se v não existir no grafo
        if v not in self._adj:
            raise KeyError(f"Vértice desconhecido: {v}")
        return set(self._adj[v])

    def reverso(self) -> "Grafo":
        # Cria um novo grafo com os mesmos vértices e todas as arestas invertidas (v -> u)
        rev = Grafo()
        for u in self._adj:
            rev.adicionar_vertice(u)
            for v in self._adj[u]:
                rev.adicionar_aresta(v, u)
        return rev