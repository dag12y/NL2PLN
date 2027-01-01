"""Validate recorded witnesses and inspect only the selected derivation after sealing."""

import re
from collections import Counter

from .literals import decide
from .records import encode, require


def verify_graph(p, result, method):
    """Check every link against its typed input and source position."""
    proof = result["proof"]
    facts = {}
    for pos, atom in p.facts:
        facts.setdefault(encode(atom), []).append(pos)
    rules = {r.source: r for r in p.rules}
    seen = {}
    nodes = proof["nodes"]
    for i, node in enumerate(nodes):
        atom = encode(node["atom"])
        require(atom not in seen, "duplicate literal")
        seen[atom] = i
        if node["level"] == 0:
            require(facts.get(atom) == [node["source"], *node["duplicates"]]
                    and not node["parents"] and not node["binding"], "invalid fact")
            continue
        require(method == "horn", "derived lookup answer")
        rule = rules[node["source"]]
        mapping = {tuple(v): c for v, c in node["binding"]}
        require(set(mapping) == set().union(*(a.variables for a in rule.body))
                and all(t[0] == "symbol" for t in mapping.values()), "invalid substitution")
        parents = node["parents"]
        require(all(0 <= j < i for j in parents) and
                node["level"] == 1 + max(nodes[j]["level"] for j in parents), "invalid depth")
        for template, j in zip((*rule.body, rule.head), (*parents, i), strict=True):
            ground = [template.negative, template.predicate, [mapping.get(t, t) for t in template.args]]
            require(encode(ground) == encode(nodes[j]["atom"]), "invalid witness")
    require(facts.keys() <= seen.keys(), "lost explicit facts")
    query, opposite = (seen.get(encode(a)) for a in (p.query, p.query.complement()))
    require((query, opposite) == (proof["query"], proof["complement"]), "wrong query references")
    require(decide(query is not None, opposite is not None) == (result["status"], result["label"]),
            "decision disagrees with evidence")
    return set(seen)


def witness(proof, side, slots, references, mismatches):
    """Trace occurrences down each path, even when a child has several parents."""
    if proof is None or proof[side] is None:
        return None
    nodes = proof["nodes"]
    stack = [proof[side]]
    visited, occurrences, leaves = set(), [], []
    while stack:
        i = stack.pop()
        node = nodes[i]
        visited.add(i)
        name = slots[node["source"]]
        occurrences.append(name)
        if not node["parents"]:
            leaves.append(name)
        stack.extend(reversed(node["parents"]))
    counts = Counter(leaves)
    return dict(root=proof[side], round=nodes[proof[side]]["level"], facts=dict(counts),
                repeated_fact=any(n > 1 for n in counts.values()), rules=len(occurrences)-len(leaves),
                reference_multiset_match=any(Counter(occurrences) == reference for reference in references),
                affected_slots=sorted({"Q", *occurrences} & mismatches),
                nodes={str(i): nodes[i] for i in sorted(visited)})


def reference_counts(question, slot_map):
    return [Counter(slot_map[s] for s in re.findall(r"(?:triple|rule)[0-9]+", alternative))
            for alternative in question["proofs"].split("OR")]
