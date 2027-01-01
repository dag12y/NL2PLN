from itertools import product

import pytest

from research.proofwriter.comparison.horn import closure
from research.proofwriter.comparison.literals import Literal, Program, Rule, Term, decide
from research.proofwriter.comparison.lookup import index_facts
from research.proofwriter.comparison.run import solve
from .reference import exhaustive


def a(name, *args):
    return Literal(name.startswith("!"), name.lstrip("!"),
                   tuple(Term("variable" if t.startswith("$") else "symbol", t)
                         for t in (args or ("Ada",))))


def program(facts, rules, query):
    return Program(tuple(enumerate(facts)), tuple(Rule(i, body, head)
                   for i, (body, head) in enumerate(rules, len(facts))), query)


def checked(p):
    facts = index_facts(p)
    result = closure(facts, p.rules)
    assert facts.items() <= result.items()
    assert set(result) == exhaustive(p)
    reverse = Program(p.facts[::-1], p.rules[::-1], p.query)
    assert result == closure(index_facts(reverse), reverse.rules)
    assert closure(result, p.rules) == result
    assert all(w.level <= len(result) for w in result.values())
    return result


@pytest.mark.parametrize("negative", [True, False])
@pytest.mark.parametrize("yes,no,label", [(False, False, "Unknown"), (True, False, "True"),
                                          (False, True, "False"), (True, True, None)])
def test_polarities(negative, yes, no, label):
    q = a("!P" if negative else "P")
    facts = ([q] if yes else []) + ([q.complement()] if no else []) + [a("R"), a("!R")]
    p = program(facts, [], q)
    assert decide(yes, no)[1] == label
    for method in ("lookup", "horn"):
        assert solve(p, method)[0]["label"] == label


@pytest.mark.parametrize("source", ["Red", "Young"])
def test_ada(source):
    def v(name):
        return a(name, "$x")
    p = program([a("Red"), a("Young")], [
        ((v("Red"),), v("Warm")), ((v(source),), v("Kind")),
        ((v("Warm"), v("Kind")), v("Happy"))], a("Happy"))
    assert set(checked(p)) == {a(s) for s in ["Red", "Young", "Warm", "Kind", "Happy"]}
    assert solve(p, "lookup")[0]["label"] == "Unknown"
    assert solve(p, "horn")[0]["label"] == "True"


def test_joins_constants_signs_and_scope():
    x, y = "$x", "$y"
    facts = [a("T","Bo","Ada"), a("T","Jo","Jo"), a("!Cold"), a("!Cold","Jo")]
    p = program(facts, [
        ((a("T",x,y), a("!Cold",y)), a("!Sees",y,x)),
        ((a("!Sees","Ada",x),), a("Known",x)),
        ((a("T",x,x),), a("Same",x)),
        ((a("Known","Bo"),), a("Cold","Bo")),
    ], a("!Sees","Bo","Ada"))
    assert set(checked(p)) == set(facts) | {a("!Sees","Ada","Bo"), a("!Sees","Jo","Jo"),
                                          a("Known","Bo"), a("Same","Jo"), a("Cold","Bo")}
    assert solve(p, "horn")[0]["label"] == "Unknown"
    assert solve(p._replace(query=a("Sees","Ada","Bo")), "horn")[0]["label"] == "False"


def test_late_conflict_and_cycles():
    p = program([a("A"), a("A")], [
        ((a("A"),), a("A")), ((a("A"),), a("B")), ((a("B"),), a("A")),
        ((a("B"),), a("!A"))], a("A"))
    known = checked(p)
    assert known[a("A")].duplicates == (1,)
    assert known[a("!A")].level == 2
    assert solve(p, "horn")[0]["status"] == "conflict"
    assert not checked(p._replace(facts=()))


def test_source_and_binding_ties():
    p = program([a("P","Z"), a("P","A")], [
        ((a("P","$x"),), a("Q")), ((a("P","A"),), a("Q"))], a("Q"))
    w = checked(p)[p.query]
    assert w.source == 2 and w.premises == (a("P","A"),)


def test_no_inversion_denial_or_contraposition():
    for fact in (a("B"), a("!A"), a("!B")):
        assert set(checked(program([fact], [((a("A"),), a("B"))], a("A")))) == {fact}


def test_exhaustive_subsets_and_monotonicity():
    atoms = [a("E","Ada","Bo"), a("E","Bo","Ada"), a("E","Bo","Bo"),
             a("!P"), a("!P","Bo"), a("P")]
    rules = [((a("E","$x","$y"), a("!P","$y")), a("P","$x")),
             ((a("P","$x"),), a("!P","$x")), ((a("E","$x","$x"),), a("Loop","$x"))]
    models = {}
    for bits in product([False, True], repeat=len(atoms)):
        facts = [v for v, b in zip(atoms, bits) if b]
        model = set(checked(program(facts, rules, a("P"))))
        for fact in facts:
            assert models[frozenset(facts) - {fact}] <= model
        models[frozenset(facts)] = model
