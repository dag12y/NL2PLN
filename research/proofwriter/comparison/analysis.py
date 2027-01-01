"""Scoring of sealed outcomes only. X_minus_Y always uses Y as the reference."""

from collections import Counter
from itertools import product

from nl2pettachainer.benchmarks.evaluation.diagnostics import summarize
from nl2pettachainer.benchmarks.evaluation.metrics import ratio, score
from nl2pettachainer.benchmarks.evaluation.paired import compare

from .records import require

ARMS = ("lookup", "horn", "native", "bare")
PAIRS = (("horn", "native"), ("horn", "lookup"), ("native", "lookup"),
         ("lookup", "bare"), ("horn", "bare"), ("native", "bare"))
LABELS = ("True", "False", "Unknown")


def metrics(rows, arm):
    labels = [r[arm] for r in rows]
    result = score([r["gold"] for r in rows], labels)
    categories = sum(x in LABELS[:2] for x in labels)
    result.update(categorical=categories, categorical_coverage=ratio(categories, len(rows)),
                  failure_causes=dict(Counter(r[arm + "_status"] for r in rows if r[arm] is None)))
    return result


def paired(rows):
    results = {}
    for x, y in PAIRS:
        outcome = compare([r["theory"] for r in rows], [r[y] == r["gold"] for r in rows],
                          [r[x] == r["gold"] for r in rows], seed=42, repetitions=10000)
        outcome["gains"] = outcome.pop("augmented_only")
        outcome["losses"] = outcome.pop("baseline_only")
        require(outcome["gains"] - outcome["losses"] ==
                metrics(rows, x)["correct"] - metrics(rows, y)["correct"], "gain/loss mismatch")
        if (x, y) != PAIRS[0]:
            outcome.pop("test")
        results[f"{x}_minus_{y}"] = outcome
    return results


def transition_table(rows):
    for x, y in PAIRS:
        counts = Counter((r["gold"], r[y], r[x]) for r in rows)
        for (gold, old, new), n in counts.items():
            yield dict(contrast=f"{x}_minus_{y}", gold=gold, before=old or "null",
                       after=new or "null", n=n, gains=n * (old != gold == new),
                       losses=n * (old == gold != new))


def group(rows, name, value):
    grouped = dict(group=name, value=value, n=len(rows), theories=len({r["theory"] for r in rows}))
    for arm in ARMS:
        m = metrics(rows, arm)
        for key in ("correct", "accuracy", "coverage", "categorical_coverage", "macro_f1", "null"):
            grouped[f"{arm}_{key}"] = m[key]
    for x, y in PAIRS:
        grouped[f"{x}_over_{y}_gains"] = sum(r[x] == r["gold"] != r[y] for r in rows)
        grouped[f"{x}_over_{y}_losses"] = sum(r[x] != r["gold"] == r[y] for r in rows)
    return grouped


def groups(rows):
    levels = [*range(6), "unknown"]
    for name, values in {
        "depth": levels, "gold": LABELS, "polarity": ("positive", "negative"),
        "audit": ("clean", "flagged", "invalid"), "reuse": ("none", "some", "all", "unknown"),
        "stratum": ("missed_unknown", "correct_unknown", "deductive", "non_deductive",
                    "formalization_error"),
    }.items():
        for value in values:
            yield group([r for r in rows if r[name] == value], name, value)
    for depth, kind in product(["total", *range(6)], ["all", "any_disjoint"]):
        subset = [r for r in rows if r["reuse"] != "unknown"
                  and (r["reuse"] == "all") == (kind == "all")
                  and (depth == "total" or depth == r["depth"])]
        yield group(subset, kind, depth)


def recovery_class(row, arm):
    label = row[arm]
    if label is None:
        return row[arm + "_status"]
    if label == "Unknown":
        return "remaining_unknown"
    return "correct_" + label if label == row["gold"] else "wrong_" + label


def recoveries(rows):
    result = {"n": len(rows)}
    for arm in ("lookup", "horn"):
        counts = Counter(recovery_class(r, arm) for r in rows)
        correct = counts["correct_True"] + counts["correct_False"]
        wrong = counts["wrong_True"] + counts["wrong_False"]
        require(correct + wrong + counts["remaining_unknown"] + counts["conflict"] +
                counts["execution_error"] == len(rows), "unpartitioned recovery")
        result[arm] = dict(counts=dict(counts), correct=correct, wrong=wrong,
                           recovery=ratio(correct, len(rows)), categorical=ratio(correct+wrong, len(rows)),
                           conditional=ratio(correct, correct+wrong))
    result["cross"] = dict(Counter(recovery_class(r, "lookup") + "/" + recovery_class(r, "horn")
                                   for r in rows))
    result["new_horn_correct"] = sum(r["lookup"] != r["gold"] == r["horn"] for r in rows)
    result["lookup_lost_conflict"] = sum(r["lookup"] == r["gold"] and r["horn_status"] == "conflict"
                                         for r in rows)
    return result


def recovery_groups(rows):
    result = {"all_187": recoveries(rows),
              "clean_all_reuse": recoveries([r for r in rows if r["clean_reuse"]])}
    for key in ("gold", "depth", "reuse", "audit"):
        for value in sorted({r[key] for r in rows}):
            result[f"{key}_{value}"] = recoveries([r for r in rows if r[key] == value])
    return result


def timing_summary(records):
    result = {}
    for stage in ("index", "search", "decision", "witness_export", "solver", "serialization"):
        values = [r["seconds"].get(stage) for r in records]
        result[stage] = dict(summarize(values), maximum=max((v for v in values if v is not None),
                                                           default=None))
    return result
