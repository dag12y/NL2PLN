import json
from collections import Counter

import pytest

from research.proofwriter.comparison import run
from research.proofwriter.comparison.analysis import (
    group, metrics, paired, recoveries, timing_summary, transition_table,
)
from research.proofwriter.comparison.evaluate import read_seal, read_stream, sensitivity
from research.proofwriter.comparison.evidence import verify_graph, witness
from research.proofwriter.comparison.records import Case, digest
from .test_logic import a, program


def row(theory, gold, horn, ref):
    return dict(theory=theory, gold=gold, horn=horn, lookup=ref, native=ref, bare=ref,
                horn_status="formalization_error" if horn is None else "ok",
                native_status="ok", lookup_status="ok", bare_status="ok")


def test_metrics_and_paired_counts():
    data = [row("a", "True", "True", "Unknown"), row("a", "True", None, "False"),
            row("b", "Unknown", "True", "Unknown"), row("c", "False", "False", "False")]
    m = metrics(data, "horn")
    assert (m["accuracy"], m["null"], m["coverage"], m["conditional_accuracy"]) == (.5, 1, .75, 2/3)
    assert m["macro_f1"] == .5
    assert m["confusion"]["True"]["null"] == 1
    p = paired(data)["horn_minus_native"]
    assert [p[k] for k in ("gains", "losses", "both_correct", "both_incorrect")] == [1]*4
    assert p["theory_clusters"] == 3 and p["improvement_pp"] == 0
    assert p["test"]["method"] == "exact_cluster_sign_flip" and p["test"]["p_two_sided"] == 1
    assert p == paired(data)["horn_minus_native"]
    assert sum(t["gains"] for t in transition_table(data) if t["contrast"] == "horn_minus_native") == 1
    assert group([], "none", 5)["horn_accuracy"] is None
    assert metrics(data[:1], "horn")["classes"]["False"]["precision"] is None


def test_cluster_sampling():
    data = [row(str(i), "False", "False", "True") for i in range(17)]
    p = paired(data)["horn_minus_native"]
    assert p["ci95_pp"] == [100, 100] and p["test"]["method"] == "monte_carlo_cluster_sign_flip"
    assert p == paired(data)["horn_minus_native"]


def test_recovery_and_sensitivity():
    data = [row("a", "True", "True", "Unknown"), row("b", "True", "False", "Unknown"),
            row("c", "False", "Unknown", "Unknown"), row("d", "False", None, "False")]
    data[-1]["horn_status"] = "conflict"
    result = recoveries(data)
    assert result["horn"]["correct"] == result["horn"]["wrong"] == 1
    assert result["horn"]["recovery"] == .25 and result["horn"]["conditional"] == .5
    assert result["lookup_lost_conflict"] == 1
    changed = dict(data[2], horn_status="absent", alt_label=None, alt_status="no_evidence")
    assert sensitivity(changed)["horn"] is None and changed["horn"] == "Unknown"
    assert timing_summary([{"seconds": {}}, {"seconds": {"search": 0}}])["search"]["missing"] == 1


def test_shared_intermediate_and_witness_validation():
    p = program([a("A")], [
        ((a("A"),), a("B")), ((a("B"),), a("C")), ((a("B"), a("C")), a("D"))], a("D"))
    result, _ = run.solve(p, "horn")
    verify_graph(p, result, "horn")
    ref = Counter(["F1", "R1", "F1", "R1", "R2", "R3"])
    w = witness(result["proof"], "query", ["F1", "R1", "R2", "R3"], [ref], {"R2"})
    assert w["reference_multiset_match"] and w["rules"] == 4
    assert w["facts"] == {"F1": 2} and w["affected_slots"] == ["R2"]
    result["proof"]["nodes"][-1]["parents"].reverse()
    with pytest.raises(ValueError):
        verify_graph(p, result, "horn")


def test_stream_integrity_and_failure_preservation(tmp_path, monkeypatch):
    case = Case("one", "a", program([a("A")], [], a("A")), None)
    failure = Case("two", "b", None, "invalid")
    cases = [case, failure]
    other = tmp_path / "new"
    other.mkdir()
    for method in run.METHODS:
        sha = run.write_stream(tmp_path, cases, method)["logical_sha256"]
        assert run.write_stream(other, cases, method)["logical_sha256"] == sha
        with pytest.raises(FileExistsError):
            run.write_stream(tmp_path, cases, method)
        records = read_stream(tmp_path / f"{method}.jsonl", cases, method, sha)
        assert records[1]["prediction"]["label"] is None and "solver" not in records[1]["seconds"]
        assert records[0]["prediction"]["label"] == "True"
    with pytest.raises(FileNotFoundError):
        read_seal(tmp_path, "absent")
    (tmp_path / "provenance.json").write_text(json.dumps(dict(
        protocol=run.PROTOCOL, inputs=run.INVENTORY,
        source={p.name: digest(p) for p in run.MODULE.glob("*.py")})))
    run.seal(tmp_path)
    seal = digest(tmp_path / "predictions.sha256")
    read_seal(tmp_path, seal)
    path = tmp_path / "horn.jsonl"
    path.write_bytes(path.read_bytes()[:-1])
    with pytest.raises(ValueError, match="truncated"):
        read_stream(path, cases, "horn", sha)
    with pytest.raises(ValueError, match="broken seal"):
        read_seal(tmp_path, seal)
    monkeypatch.setattr(run, "closure", lambda *_: 1/0)
    error = run.predict(case, "horn")[0]
    assert error["status"] == "execution_error" and error["label"] is None
    assert run.predict(failure, "horn")[0]["status"] == "formalization_error"
