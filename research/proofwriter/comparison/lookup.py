"""Explicit evidence only. Keep all source offsets for duplicate facts."""

from collections import defaultdict

from .literals import Evidence, Program, Witness


def index_facts(program: Program) -> Evidence:
    sources = defaultdict(list)
    for pos, fact in program.facts:
        sources[fact].append(pos)
    result = {}
    for fact, offsets in sources.items():
        first, *rest = sorted(offsets)
        result[fact] = Witness(0, first, duplicates=tuple(rest))
    return result
