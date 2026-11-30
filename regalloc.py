"""Alocação de registradores por coloração do grafo de interferência."""

from backend_api import REGISTERS


def allocate(graph, registers=REGISTERS, *, trace=None):
    """Associe cada LR a um registrador ou a None, indicando spill."""
    # Copia os conjuntos de vizinhos para poder remover vértices.
    remaining = {}
    for lr, neighbors in graph.items():
        remaining[lr] = neighbors.copy()

    register_count = len(registers)
    stack = []

    # Simplify: escolhe a ordem de remoção.
    while remaining:
        # Cada conjunto contém só os vizinhos que ainda restam.
        lr = min(remaining, key=lambda node: len(remaining[node]))
        candidate = len(remaining[lr]) >= register_count
        if candidate:
            lr = max(remaining, key=lambda node: len(remaining[node]))

        stack.append(lr)
        if trace is not None:
            trace.append((lr, candidate))

        # Apaga o vértice da cópia e dos conjuntos dos seus vizinhos.
        neighbors = remaining.pop(lr)
        for neighbor in neighbors:
            remaining[neighbor].remove(lr)

    # Select: desempilha e usa o grafo original para conferir os conflitos.
    allocation = {}
    while stack:
        lr = stack.pop()
        occupied = set()
        for neighbor in graph[lr]:
            neighbor_register = allocation.get(neighbor)
            if neighbor_register is not None:
                occupied.add(neighbor_register)

        # Todo vértice tenta receber um registrador. Se faltar, fica com None.
        allocation[lr] = None
        for register in registers:
            if register not in occupied:
                allocation[lr] = register
                break

    return allocation
