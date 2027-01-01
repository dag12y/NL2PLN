"""Signed Horn vocabulary. All source positions are zero-based draft offsets."""

from typing import NamedTuple


class Term(NamedTuple):
    kind: str
    value: str


class Literal(NamedTuple):
    negative: bool
    predicate: str
    args: tuple[Term, ...]

    def complement(self):
        return self._replace(negative=not self.negative)

    @property
    def variables(self):
        return {t for t in self.args if t.kind == "variable"}


class Rule(NamedTuple):
    source: int
    body: tuple[Literal, ...]
    head: Literal


class Program(NamedTuple):
    facts: tuple[tuple[int, Literal], ...]
    rules: tuple[Rule, ...]
    query: Literal


class Witness(NamedTuple):
    level: int
    source: int
    binding: tuple[tuple[Term, Term], ...] = ()
    premises: tuple[Literal, ...] = ()
    duplicates: tuple[int, ...] = ()


Evidence = dict[Literal, Witness]


def decide(support: bool, opposite: bool):
    if support and opposite:
        return "conflict", None
    if support:
        return "supported", "True"
    if opposite:
        return "refuted", "False"
    return "absent", "Unknown"
