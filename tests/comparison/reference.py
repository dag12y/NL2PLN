"""Independent small-model oracle. Enumerate every grounding before saturation."""

from itertools import product


def exhaustive(program):
    atoms = [program.query, *(f for _, f in program.facts)]
    for rule in program.rules:
        atoms.extend((*rule.body, rule.head))
    domain = sorted({arg for a in atoms for arg in a.args if arg.kind == "symbol"})
    instances = []
    for rule in program.rules:
        patterns = (*rule.body, rule.head)
        names = sorted({x for a in patterns for x in a.args if x.kind == "variable"})
        for values in product(domain, repeat=len(names)):
            mapping = dict(zip(names, values, strict=True))
            grounded = [(a.negative, a.predicate, tuple(mapping.get(x, x) for x in a.args))
                        for a in patterns]
            instances.append((set(grounded[:-1]), grounded[-1]))
    facts = {tuple(f) for _, f in program.facts}
    while True:
        before = len(facts)
        for premises, head in instances:
            if premises <= facts:
                facts.add(head)
        if len(facts) == before:
            return facts
