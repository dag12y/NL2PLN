from types import SimpleNamespace as NS

import pytest

from nl2pettachainer.models import LocalTerm, SignedTranslationDraft
from research.proofwriter.comparison.records import compile_program, inventory, prepare, project


def example():
    a = {"kind": "symbol", "value": "Blue_Jay"}
    x = {"kind": "variable", "value": "$X"}
    literal = {"predicate": "Near_A", "arguments": [a, a], "negated": True}
    pattern = dict(literal, arguments=[x, a])
    draft = SignedTranslationDraft.model_validate({
        "statements": [
            dict(kind="fact", atom=literal, source_sentence_indexes=[0]),
            dict(kind="rule", premises=[pattern], conclusions=[dict(pattern, arguments=[a, x])],
                 source_sentence_indexes=[1]),
        ],
        "queries": [dict(atom=literal, source_query_index=0)],
    })
    return NS(example_id="a", seed=42, attempts=1, model_calls=1, repairs=0, retries=0, synthetic=False,
              translation=NS(draft=draft, program=compile_program(draft), error=None), native=NS(error=None))


def test_verbatim_terms_and_projection():
    row = example()
    original, = prepare(["a"], [row])
    p = original.program
    assert p.query == (True, "Near_A", (("symbol", "Blue_Jay"),) * 2)
    assert p.facts == ((0, p.query),)
    rule, = p.rules
    assert rule.source == 1 and rule.head.args[1] == ("variable", "$X")
    assert rule.head.negative and rule.body[0].args == rule.head.args[::-1]
    for key in ("proof", "strategy", "label", "predicted_label", "example_id", "raw"):
        setattr(row, key, "GOLD_SENTINEL")
    row.translation.draft.warnings.append("GOLD_SENTINEL")
    changed, = prepare([row.example_id], [row])
    assert changed.program == p and "GOLD_SENTINEL" not in repr(changed.program)


@pytest.mark.parametrize("ids,n", [(["a","b"], 1), (["a"], 2), (["a","a"], 2), (["b","a"], 2)])
def test_strict_join(ids, n):
    with pytest.raises(ValueError):
        list(prepare(ids, [example() for _ in range(n)]))


@pytest.mark.parametrize("what", ["synthetic", "seed", "compiled", "truth", "term", "unsafe", "source"])
def test_tamper(what):
    r = example()
    fact, rule = r.translation.draft.statements
    if what == "synthetic":
        r.synthetic = True
    elif what == "seed":
        r.seed = 43
    elif what == "compiled":
        r.translation.program = None
    elif what == "truth":
        fact.truth.confidence = 0.3
    elif what == "term":
        fact.atom.arguments[0] = LocalTerm(kind="local", value="Ada")
    elif what == "unsafe":
        rule.conclusions[0].arguments[1].value = "$Y"
    else:
        fact.source_sentence_indexes = [1]
    with pytest.raises(ValueError):
        list(prepare(["a"], [r]))


def test_inventory_refuses_changed_data(tmp_path):
    (tmp_path / "file").write_text("changed")
    checks = tmp_path / "checks"
    checks.write_text("0" * 64 + "  file\n")
    with pytest.raises(ValueError, match="checksum"):
        inventory(checks, tmp_path, 1)
