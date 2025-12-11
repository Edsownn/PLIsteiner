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
                if line.startswith('T '):  # T seguido de espaço
                    terminal = int(line.split()[1])
                    terminals.append(terminal)
    
    return nodes, edges, terminals

V, edges, T = parse_stp_file('b01.stp')

print(f"Nós: {len(V)}")
print(f"Arestas: {len(edges)}")
print(f"Número de terminais: {len(T)}")
print(f"Terminais: {T}")
