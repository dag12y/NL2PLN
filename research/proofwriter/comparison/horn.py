"""Synchronous signed Horn closure, with no call to a model or native engine."""

from collections import defaultdict

from .literals import Evidence, Literal, Rule, Witness


def _key(atom):
    return atom.negative, atom.predicate, len(atom.args)


def _matches(rule, index):
    """Join each premise on its sign, predicate and consistent variable bindings."""
    partial = [({}, ())]
    for pattern in rule.body:
        joined = []
        for binding, premises in partial:
            for ground in index.get(_key(pattern), ()):
                candidate = binding.copy()
                for term, value in zip(pattern.args, ground.args, strict=True):
                    if term.kind == "variable":
                        term = candidate.setdefault(term, value)
                    if term != value:
                        break
                else:
                    joined.append((candidate, (*premises, ground)))
        partial = joined
        if not partial:
            break
    return partial


def closure(facts: Evidence, rules: tuple[Rule, ...]) -> Evidence:
    known = facts.copy()
    index = defaultdict(list)
    for atom in known:
        index[_key(atom)].append(atom)
    level = 1
    while True:
        # Delay insertion until the whole round has finished. All candidates
        # for one atom compete on source position and then sorted substitution.
        pending = {}
        for rule in rules:
            for binding, parents in _matches(rule, index):
                args = tuple(binding[t] if t.kind == "variable" else t for t in rule.head.args)
                head = Literal(rule.head.negative, rule.head.predicate, args)
                if head in known:
                    continue
                node = Witness(level, rule.source, tuple(sorted(binding.items())), parents)
                if head not in pending or node < pending[head]:
                    pending[head] = node
        if not pending:
            return known
        known.update(pending)
        for atom in pending:
            index[_key(atom)].append(atom)
        level += 1
