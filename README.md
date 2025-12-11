# Steiner Tree Problem - Implementação com Programação Linear Inteira

Este projeto implementa uma solução exata para o **Problema da Árvore de Steiner em Grafos** (Steiner Tree Problem in Graphs) usando Programação Linear Inteira (ILP).

## 📋 Problema

Dado um grafo não-direcionado $G = (V, E)$ com pesos nas arestas $w: E \rightarrow \mathbb{R}^+$ e um conjunto de terminais $T \subseteq V$, o objetivo é encontrar uma árvore de custo mínimo que conecte todos os terminais. A árvore pode incluir vértices adicionais (chamados de **nós Steiner**) que não estão em $T$.

**Nota importante**: Esta implementação usa uma abordagem de **subgrafo**, onde apenas os vértices já existentes no grafo original podem ser usados. Não são criados novos vértices.

## 🔢 Modelagem Matemática

### Conjuntos e Parâmetros

- $V$: conjunto de vértices do grafo
- $E$: conjunto de arestas não-direcionadas
- $T \subseteq V$: conjunto de vértices terminais
- $w_e$: peso da aresta $e \in E$
- $r \in T$: vértice raiz (escolhido arbitrariamente entre os terminais)

### Variáveis de Decisão

- $y_v \in \{0, 1\}, \forall v \in V$: indica se o vértice $v$ está na solução
- $x_{uv} \in \{0, 1\}, \forall (u,v) \in E$ (direcionado): indica se a aresta direcionada de $u$ para $v$ está na solução
- $f_{uv} \geq 0, \forall (u,v) \in E$ (direcionado): fluxo na aresta direcionada de $u$ para $v$

### Função Objetivo

$$
\min \sum_{e=(u,v) \in E} w_e \cdot (x_{uv} + x_{vu})
$$

Minimiza o custo total das arestas selecionadas (contando cada aresta não-direcionada uma vez).

### Restrições

#### 1. Terminais obrigatórios
$$
y_t = 1, \quad \forall t \in T
$$

Todos os terminais devem estar na solução.

#### 2. Conservação de fluxo

Para cada vértice $v \in V$:

- **Raiz** ($v = r$):
$$
\sum_{u \in V} f_{vu} - \sum_{u \in V} f_{uv} = |T| - 1
$$
A raiz envia uma unidade de fluxo para cada um dos outros terminais.

- **Terminal não-raiz** ($v \in T \setminus \{r\}$):
$$
\sum_{u \in V} f_{uv} - \sum_{u \in V} f_{vu} = 1
$$
Cada terminal (exceto a raiz) recebe exatamente uma unidade de fluxo.

- **Vértice não-terminal** ($v \in V \setminus T$):
$$
\sum_{u \in V} f_{uv} - \sum_{u \in V} f_{vu} = 0
$$
Vértices intermediários conservam o fluxo (o que entra é igual ao que sai).

#### 3. Capacidade de fluxo
$$
f_{uv} \leq |T| \cdot x_{uv}, \quad \forall (u,v) \in E \text{ (direcionado)}
$$

O fluxo só pode passar por uma aresta se ela for selecionada.

#### 4. Uso de arestas
$$
x_{uv} \leq y_u, \quad \forall (u,v) \in E \text{ (direcionado)}
$$
$$
x_{uv} \leq y_v, \quad \forall (u,v) \in E \text{ (direcionado)}
$$

Uma aresta só pode ser usada se ambos os vértices estiverem na solução.

## 💻 Implementação

### Estrutura do Código

```python
# 1. Parse do arquivo .stp
V, edges, T = parse_stp_file('arquivo.stp')

# 2. Conversão para grafo direcionado
# Para cada aresta não-direcionada (u,v), criamos (u,v) e (v,u)
directed_edges = {}
for (u, v), w in edges.items():
    directed_edges[(u, v)] = w
    directed_edges[(v, u)] = w

# 3. Criação das variáveis
x = pulp.LpVariable.dicts("x", directed_edges, 0, 1, pulp.LpBinary)
y = pulp.LpVariable.dicts("y", V, 0, 1, pulp.LpBinary)
f = pulp.LpVariable.dicts("f", directed_edges, lowBound=0)

# 4. Função objetivo
model += pulp.lpSum(edges[e] * (x[e] + x[(e[1], e[0])]) for e in edges)

# 5. Restrições
# Terminais obrigatórios
for t in T:
    model += y[t] == 1

# Conservação de fluxo (raiz, terminais, intermediários)
root = T[0]
for v in V:
    inflow = pulp.lpSum(f[(u, v)] for u in V if (u, v) in f)
    outflow = pulp.lpSum(f[(v, u)] for u in V if (v, u) in f)
    
    if v == root:
        model += (outflow - inflow == len(T) - 1)
    elif v in T:
        model += (inflow - outflow == 1)
    else:
        model += (inflow - outflow == 0)

# Capacidade de fluxo
for e in directed_edges:
    model += f[e] <= len(T) * x[e]

# Uso de arestas
for (u, v) in directed_edges:
    model += x[(u, v)] <= y[u]
    model += x[(u, v)] <= y[v]
```

### Técnica de Fluxo para Conectividade

A técnica de fluxo garante que a solução seja uma árvore conectada:

1. **A raiz envia fluxo**: A raiz $r$ envia $|T| - 1$ unidades de fluxo (uma para cada outro terminal)
2. **Terminais consomem fluxo**: Cada terminal não-raiz consome exatamente 1 unidade de fluxo
3. **Conservação**: Vértices intermediários não criam nem consomem fluxo, apenas encaminham

Isso garante que:
- Existe um caminho da raiz para cada terminal
- Não há ciclos (pois o fluxo não volta para a raiz)
- A solução é conexa

## 🎨 Visualização

O código gera uma visualização com dois painéis:

1. **Grafo Original**: Mostra o grafo completo com a Steiner Tree destacada
2. **Steiner Tree**: Mostra apenas a árvore solução com os pesos das arestas

**Legenda de cores**:
- 🟡 **Dourado**: Terminais (vértices obrigatórios)
- 🔴 **Vermelho claro**: Nós Steiner (vértices intermediários usados)
- 🔵 **Azul claro**: Vértices não utilizados
- 🔴 **Vermelho escuro**: Arestas da Steiner Tree

## 🚀 Como Usar

```bash
# Instalar dependências
pip install pulp networkx matplotlib

# Executar
python main.py
```

O algoritmo irá:
1. Ler o arquivo `.stp` especificado
2. Resolver o problema de otimização
3. Exibir estatísticas da solução
4. Gerar e salvar a visualização como `steiner_tree.png`

## 📊 Formato do Arquivo .stp

```
SECTION Graph
Nodes N
Edges M
E u v w
...
END

SECTION Terminals
Terminals K
T t1
T t2
...
END

EOF
```

## 🔍 Complexidade

O Problema da Árvore de Steiner é **NP-difícil**. Esta implementação usa um solver de ILP (CBC) que, embora seja exato, pode ter tempo de execução exponencial no pior caso. Para grafos grandes, pode ser necessário usar heurísticas ou algoritmos de aproximação.

## 📚 Referências

- Robins, G., & Zelikovsky, A. (2005). *Tighter Bounds for Graph Steiner Tree Approximation*. SIAM Journal on Discrete Mathematics.
- Koch, T., & Martin, A. (1998). *Solving Steiner Tree Problems in Graphs to Optimality*. Networks.