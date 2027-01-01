"""Independent verification only, after M9 sealing. No scores enter either solver."""

import sys
from pathlib import Path

from research.proofwriter.comparison.evaluate import read_seal, read_stream
from research.proofwriter.comparison.horn import closure
from research.proofwriter.comparison.lookup import index_facts
from research.proofwriter.comparison.records import encode, load, require
from research.proofwriter.comparison.run import METHODS, destination, graph
from .reference import exhaustive


def verify(work, name, seal):
    out = destination(work, name)
    meta = read_seal(out, seal)
    cases = load(work)
    streams = [read_stream(out / f"{m}.jsonl", cases, m, meta["streams"][m]["logical_sha256"])
               for m in METHODS]
    valid = invalid = 0
    for case, lookup, horn in zip(cases, *streams, strict=True):
        p = case.program
        if p is None:
            invalid += 1
            continue
        facts = lookup["prediction"]["proof"]
        result = horn["prediction"]["proof"]
        require(facts is not None and result is not None, "solver execution failure")
        atoms = {encode(n["atom"]) for n in result["nodes"]}
        require({encode(n["atom"]) for n in facts["nodes"]} <= atoms, "lookup containment")
        require({encode(a) for a in exhaustive(p)} == atoms, "grounding disagreement")
        reverse = p._replace(facts=p.facts[::-1], rules=p.rules[::-1])
        reversed_closure = closure(index_facts(reverse), reverse.rules)
        require(encode(graph(reversed_closure, p.query)) == encode(result), "order dependence")
        valid += 1
    require((valid, invalid) == (974, 26), "row counts")
    print(valid, "closures verified against exhaustive grounding, reversed witnesses and lookup facts")
    print(invalid, "invalid drafts preserved as null in both methods")


if __name__ == "__main__":
    verify(Path(sys.argv[1]), *sys.argv[2:])
