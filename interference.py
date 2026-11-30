from itertools import combinations
from backend_api import REGISTERS, CFG, BasicBlock, Liveness
from ir import Move, defs

def build_interference(cfg, points, ranges):
    """Associe cada LR ao conjunto de LRs com que ele interfere."""
    # Cada LR começa com um conjunto vazio de vizinhos.
    graph = {}
    for lr in ranges.values():
        graph[lr] = set()

    # Os valores que já chegam vivos à função precisam de lugares distintos.
    if cfg.entry is not None:
        first = cfg.blocks[cfg.entry].start
        entry_ranges = set()
        for vreg in points.before[first]:
            entry_ranges.add(ranges[first, "before", vreg])

        for left, right in combinations(entry_ranges, 2):
            graph[left].add(right)
            graph[right].add(left)

    for index, instruction in enumerate(cfg.function.instructions):
        # Move lê a fonte antes de escrever o destino.
        copy_source = None
        if isinstance(instruction, Move):
            copy_source = ranges[index, "before", instruction.src]

        # Liga o que foi escrito aos outros valores que continuam vivos.
        for written_register in defs(instruction):
            destination = ranges[index, "after", written_register]
            for live_register in points.after[index]:
                neighbor = ranges[index, "after", live_register]
                # Pula o próprio destino e a fonte de um Move.
                if neighbor == destination or neighbor == copy_source:
                    continue

                graph[destination].add(neighbor)
                graph[neighbor].add(destination)

    return graph
