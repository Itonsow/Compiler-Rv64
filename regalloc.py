"""Alocação de registradores por coloração do grafo de interferência."""
from backend_api import REGISTERS
def allocate(graph, registers=REGISTERS, *, trace=None):

    remaining_degrees = {lr: len(neighbors) for lr, neighbors in graph.items()}
    register_count = len(registers)
    stack = []

    # Simplify: retire primeiro um vértice de grau menor que o número de cores.
    while remaining_degrees:
        lr = min(remaining_degrees, key=remaining_degrees.__getitem__)
        is_candidate = remaining_degrees[lr] >= register_count
        if is_candidate:
            # Se nem o menor grau serve, escolha o de maior grau como candidato.
            lr = max(remaining_degrees, key=remaining_degrees.__getitem__)

        stack.append(lr)
        if trace is not None:
            trace.append((lr, is_candidate))

        del remaining_degrees[lr]
        for neighbor in graph[lr]:
            if neighbor in remaining_degrees:
                remaining_degrees[neighbor] -= 1

    # Select: devolva os vértices ao grafo em ordem inversa à remoção.
    allocation = {}
    while stack:
        lr = stack.pop()
        occupied = {allocation.get(neighbor) for neighbor in graph[lr]}

        # Todo LR tenta receber uma cor. None fica como resultado se nenhuma servir.
        allocation[lr] = None
        for register in registers:
            if register not in occupied:
                allocation[lr] = register
                break
    return allocation
