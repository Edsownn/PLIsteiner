import pulp
import networkx as nx
import matplotlib.pyplot as plt

# ---------------------------
# Leitura do arquivo .stp
# ---------------------------

def parse_stp_file(filename):
    """Lê um arquivo .stp e retorna os nós, arestas e terminais"""
    nodes = set()
    edges = {}
    terminals = []
    
    with open(filename, 'r') as f:
        section = None
        for line in f:
            line = line.strip()
            
            if line.startswith('SECTION'):
                section = line.split()[1]
                continue
            elif line == 'END':
                section = None
                continue
            elif line == 'EOF':
                break
            
            if section == 'Graph':
                if line.startswith('Nodes'):
                    num_nodes = int(line.split()[1])
                    nodes = set(range(1, num_nodes + 1))
                elif line.startswith('E'):
                    parts = line.split()
                    if len(parts) >= 4:
                        u, v, w = int(parts[1]), int(parts[2]), int(parts[3])
                        edges[(u, v)] = w
            
            elif section == 'Terminals':
                if line.startswith('Terminals'):
                    # Ignora a linha "Terminals N" que indica apenas a quantidade
                    continue
                elif line.startswith('T'):
                    terminal = int(line.split()[1])
                    terminals.append(terminal)
    
    return nodes, edges, terminals

# Ler arquivo .stp
V, edges, T = parse_stp_file('.\\B\\b02.stp')


print(f"Nós: {len(V)}")
print(f"Arestas: {len(edges)}")
print(f"Terminais: {T}")

# Tornar não-direcionado em direcionado
directed_edges = {}
for (u, v), w in edges.items():
    directed_edges[(u, v)] = w
    directed_edges[(v, u)] = w

# ---------------------------
# Modelo de otimização
# ---------------------------

model = pulp.LpProblem("SteinerTree", pulp.LpMinimize)

# Variáveis binárias de uso da aresta
x = pulp.LpVariable.dicts("x", directed_edges, 0, 1, pulp.LpBinary)

# Variáveis binárias de uso do nó
y = pulp.LpVariable.dicts("y", V, 0, 1, pulp.LpBinary)

# Fluxo para garantir conectividade
f = pulp.LpVariable.dicts("f", directed_edges, lowBound=0)

# ---------------------------
# Função objetivo
# ---------------------------
# Para grafos não-direcionados, contamos cada aresta apenas uma vez
model += pulp.lpSum(edges[e] * (x[e] + x[(e[1], e[0])]) for e in edges)

# ---------------------------
# Restrições
# ---------------------------

# Terminais devem estar na solução
for t in T:
    model += y[t] == 1

# Escolhemos o primeiro terminal como raiz
root = T[0]

# Restrições de fluxo
for v in V:
    inflow = pulp.lpSum(f[(u, v)] for u in V if (u, v) in f)
    outflow = pulp.lpSum(f[(v, u)] for u in V if (v, u) in f)

    if v == root:
        # Raiz envia fluxo para outros terminais
        model += (outflow - inflow == len(T) - 1)
    elif v in T:
        # Cada terminal recebe 1 unidade de fluxo
        model += (inflow - outflow == 1)
    else:
        # Vértices intermediários: fluxo conservado ou zero
        model += (inflow - outflow == 0)

# Fluxo só passa se a aresta é usada
for e in directed_edges:
    model += f[e] <= (len(T)) * x[e]

# Aresta só pode ser usada se ambos os nós estão na solução
for (u, v) in directed_edges:
    model += x[(u, v)] <= y[u]
    model += x[(u, v)] <= y[v]

# ---------------------------
# Resolver
# ---------------------------
model.solve(pulp.PULP_CBC_CMD(msg=False))

print("Status:", pulp.LpStatus[model.status])

# ---------------------------
# Arestas usadas na solução
# ---------------------------
solution_edges = []
for (u, v) in directed_edges:
    if pulp.value(x[(u, v)]) > 0.5:
        if (v, u) not in solution_edges: 
            solution_edges.append((u, v))

print("\nArestas da Steiner Tree:")
total_cost = 0
for e in solution_edges:
    cost = edges.get(e, edges.get((e[1], e[0]), 0))
    print(f"{e} - custo: {cost}")
    total_cost += cost

print(f"\nCusto total: {total_cost}")
print(f"Número de arestas na solução: {len(solution_edges)}")

# Nós usados na solução
solution_nodes = set()
for (u, v) in solution_edges:
    solution_nodes.add(u)
    solution_nodes.add(v)
print(f"Número de nós na solução: {len(solution_nodes)}")

# ---------------------------
# Visualização do grafo
# ---------------------------

# Criar grafo completo
G = nx.Graph()
for (u, v), w in edges.items():
    G.add_edge(u, v, weight=w)

# Criar subgrafo da Steiner Tree
ST = nx.Graph()
for (u, v) in solution_edges:
    w = edges.get((u, v), edges.get((v, u), 0))
    ST.add_edge(u, v, weight=w)

# Layout do grafo
pos = nx.spring_layout(G, seed=42, k=0.5, iterations=50)

# Criar figura com dois subplots
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))

# ===== GRAFO COMPLETO (esquerda) =====
ax1.set_title('Grafo Original', fontsize=14, fontweight='bold')

# Desenhar todas as arestas em cinza claro
nx.draw_networkx_edges(G, pos, edge_color='lightgray', width=1, alpha=0.5, ax=ax1)

# Destacar arestas da Steiner Tree
nx.draw_networkx_edges(ST, pos, edge_color='red', width=2.5, alpha=0.8, ax=ax1)

# Desenhar nós
node_colors = []
for node in G.nodes():
    if node in T:
        node_colors.append('gold')  # Terminais em dourado
    elif node in solution_nodes:
        node_colors.append('lightcoral')  # Nós Steiner em vermelho claro
    else:
        node_colors.append('lightblue')  # Outros nós em azul claro

nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=300, 
                       edgecolors='black', linewidths=1.5, ax=ax1)

# Labels dos nós
nx.draw_networkx_labels(G, pos, font_size=8, font_weight='bold', ax=ax1)

ax1.axis('off')

# ===== STEINER TREE ISOLADA (direita) =====
ax2.set_title(f'Steiner Tree (Custo: {total_cost})', fontsize=14, fontweight='bold')

# Desenhar apenas a Steiner Tree
nx.draw_networkx_edges(ST, pos, edge_color='darkred', width=3, alpha=0.8, ax=ax2)

# Colorir nós: terminais vs Steiner nodes
st_node_colors = []
for node in ST.nodes():
    if node in T:
        st_node_colors.append('gold')
    else:
        st_node_colors.append('lightcoral')

nx.draw_networkx_nodes(ST, pos, node_color=st_node_colors, node_size=400,
                        edgecolors='black', linewidths=2, ax=ax2)

# Labels dos nós
nx.draw_networkx_labels(ST, pos, font_size=9, font_weight='bold', ax=ax2)

# Labels dos pesos das arestas
edge_labels = nx.get_edge_attributes(ST, 'weight')
nx.draw_networkx_edge_labels(ST, pos, edge_labels, font_size=7, ax=ax2)

ax2.axis('off')

# Legenda
legend_elements = [
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='gold', 
               markersize=10, label='Terminais', markeredgecolor='black', markeredgewidth=1.5),
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='lightcoral', 
               markersize=10, label='Nós Steiner', markeredgecolor='black', markeredgewidth=1.5),
    plt.Line2D([0], [0], color='red', linewidth=2.5, label='Arestas na Steiner Tree')
]
fig.legend(handles=legend_elements, loc='upper center', ncol=3, fontsize=10)

plt.tight_layout()
plt.subplots_adjust(top=0.93)
plt.savefig('steiner_tree.png', dpi=300, bbox_inches='tight')
print("\nGráfico salvo como 'steiner_tree.png'")
plt.show()
