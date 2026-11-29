from itertools import combinations
from backend_api import REGISTERS, CFG, BasicBlock, Liveness
from ir import Move, defs

def build_interference(cfg, points, ranges):
    """Associe cada LR ao conjunto de LRs com que ele interfere."""
    graph = {lr: set() for lr in ranges.values()}
    # Os valores que já chegam vivos à função precisam de lugares distintos.
    if cfg.entry is not None:
        first = cfg.blocks[cfg.entry].start
        entry_ranges = {ranges[first, "before", vreg] for vreg in points.before[first]}
        for left, right in combinations(entry_ranges, 2):
            graph[left].add(right)
            graph[right].add(left)

    for index, instruction in enumerate(cfg.function.instructions):
        #Na cópia, a fonte e o destino podem compartilhar um registrador
        copy_source = None
        if isinstance(instruction, Move):
            copy_source = ranges[index, "before", instruction.src]

        for defined in defs(instruction):
            destination = ranges[index, "after", defined]
            for live in points.after[index]:
                neighbor = ranges[index, "after", live]
                if neighbor == destination or neighbor == copy_source:
                    continue
                graph[destination].add(neighbor)
                graph[neighbor].add(destination)
    return graph
