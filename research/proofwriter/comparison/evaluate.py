"""Join verified prediction streams to private annotations only after sealing."""

import argparse
import csv
import hashlib
import json
import os
from collections import Counter
from pathlib import Path
from time import perf_counter

from ..final.summarize import audit_draft, records, reuse
from .analysis import (ARMS, groups, metrics, paired, recovery_class, recovery_groups,
                       timing_summary, transition_table)
from .evidence import reference_counts, verify_graph, witness
from .records import INVENTORY, MODULE, PROTOCOL, digest, encode, load, require
from .run import METHODS, STREAMS, destination

MISSED = "aaa2e892d499eb6aeb3daad89d1c370ba64825efef6693976bc53284449ff32b"


def read_seal(out, expected):
    seal = out / "predictions.sha256"
    require(digest(seal) == expected, "different seal")
    require(seal.read_text() == "".join(f"{digest(out / n)}  {n}\n" for n in STREAMS), "broken seal")
    meta = json.loads((out / "provenance.json").read_text())
    require(meta["inputs"] == INVENTORY and meta["protocol"] == PROTOCOL, "different inputs")
    require(meta["source"] == {p.name: digest(p) for p in MODULE.glob("*.py")}, "code drift")
    return meta


def read_stream(path, cases, method, expected_digest):
    stream = []
    h = hashlib.sha256()
    with path.open() as f:
        for i, (case, line) in enumerate(zip(cases, f, strict=True)):
            require(line.endswith("\n"), "truncated row")
            row = json.loads(line)
            pred = row["prediction"]
            h.update((encode(pred) + "\n").encode())
            require((pred["ordinal"], pred["example_id"], pred["draft_sha256"], pred["method"],
                     pred["version"]) == (i, case.example_id, case.digest, method, 1), "row mismatch")
            if case.program is None:
                require(pred["label"] is None and pred["status"] == "formalization_error"
                        and pred["error"] == case.error and pred["proof"] is None, "invalid null")
            elif pred["status"] == "execution_error":
                require(pred["label"] is None and pred["error"] and pred["proof"] is None, "error")
            else:
                verify_graph(case.program, pred, method)
            stream.append(row)
    require(h.hexdigest() == expected_digest, "prediction digest")
    return stream


def sensitivity(row):
    alt = row.copy()
    for arm in METHODS:
        if row[arm + "_status"] == "absent":
            alt[arm], alt[arm + "_status"] = None, "no_evidence"
    alt["native"], alt["native_status"] = row["alt_label"], row["alt_status"]
    return alt


def join(work, streams):
    base = work / "M7/results"
    evaluation = base / "local-evaluation"
    scores = list(records(evaluation / "per-example-results.jsonl"))
    ids = {s["theory_id"] for s in scores}
    source = work / "data/proofwriter/raw/proofwriter-dataset-V2020.12.3/OWA/depth-5/meta-test.jsonl"
    theories = {t["id"]: t for t in records(source) if t["id"] in ids}
    rows, reviews = [], []
    with (base / "audit/audit.csv").open() as audit:
        for s, a, alt, saved, l, h in zip(
            scores, csv.DictReader(audit), records(evaluation / "alternative-policy.jsonl"),
            records(base / "checkpoint/augmented/predictions.jsonl"), streams["lookup"], streams["horn"],
            strict=True,
        ):
            lookup, horn = l["prediction"], h["prediction"]
            key = s["example_id"]
            require(key == a["id"] == saved["example_id"] == alt["example_id"] ==
                    lookup["example_id"] == horn["example_id"], "unaligned scores")
            theory = theories[s["theory_id"]]
            question = theory["questions"][key.split("/")[-1]]
            tag = reuse(question, s["proof_depth"])
            require(tag == a["reuse"] and str(question["answer"]) == s["gold"] == a["gold"],
                    "annotation mismatch")
            draft = saved["translation"]["draft"]
            audit_flag = "invalid"
            if draft:
                screen = audit_draft(theory, question, draft)
                require(screen.mismatch_slots == tuple(a["mismatch_slots"].split())
                        and screen.inconsistent_naming == bool(a["inconsistency"]), "audit drift")
                audit_flag = "clean" if screen.clean else "flagged"
            native = s["augmented"]
            stratum = native["status"]
            if stratum == "bounded_unknown":
                stratum = "correct_unknown" if native["correct"] else "missed_unknown"
            row = dict(example_id=key, gold=s["gold"], theory=s["theory_id"], reuse=tag,
                       audit=audit_flag, clean_reuse=tag == "all" and audit_flag == "clean",
                       depth=s["proof_depth"] if s["proof_depth"] is not None else "unknown",
                       polarity=s["polarity"], stratum=stratum,
                       native=native["predicted_label"], native_status=native["status"],
                       bare=s["baseline"]["predicted_label"], bare_status=s["baseline"]["status"],
                       alt_label=alt["predicted_label"], alt_status=alt["status"],
                       lookup=lookup["label"], lookup_status=lookup["status"],
                       horn=horn["label"], horn_status=horn["status"])
            rows.append(row)
            if stratum != "missed_unknown":
                continue
            slot_map = {name: f"F{i}" for i, name in enumerate(theory["triples"], 1)}
            slot_map.update({name: f"R{i}" for i, name in enumerate(theory["rules"], 1)})
            refs = reference_counts(question, slot_map)
            mismatches = set(a["mismatch_slots"].split())
            proof = {side: witness(horn["proof"], side, list(slot_map.values()), refs, mismatches)
                     for side in ("query", "complement")}
            reviews.append(dict(**row, horn_evidence=proof, lookup_class=recovery_class(row, "lookup"),
                                horn_class=recovery_class(row, "horn"), reference_counts=refs,
                                mismatch_slots=sorted(mismatches), mixed=bool(a["inconsistency"])))
    require(hashlib.sha256("".join(r["example_id"] + "\n" for r in reviews).encode()).hexdigest()
            == MISSED, "recovery membership drift")
    require(len(reviews) == 187 and sum(r["clean_reuse"] for r in reviews) == 154, "recovery cohort")
    require(Counter(r["stratum"] for r in rows) == dict(correct_unknown=401, missed_unknown=187,
            deductive=368, non_deductive=18, formalization_error=26), "M7 strata")
    require(Counter(r["reuse"] for r in rows) == dict(all=171, some=42, none=355, unknown=432),
            "reuse population")
    return rows, reviews


def write_csv(path, rows):
    rows = list(rows)
    with path.open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_lines(path, rows):
    with path.open("x") as f:
        for row in rows:
            print(encode(row), file=f)


def evaluate(work, out, expected):
    start = perf_counter()
    meta = read_seal(out, expected)
    cases = load(work)
    streams = {m: read_stream(out / f"{m}.jsonl", cases, m, meta["streams"][m]["logical_sha256"])
               for m in METHODS}
    verified = perf_counter()
    rows, reviews = join(work, streams)
    cohorts = dict(primary=rows, valid=[r for r in rows if r["audit"] != "invalid"],
                   abstain=[sensitivity(r) for r in rows])
    scores = {k: {arm: metrics(data, arm) for arm in ARMS} for k, data in cohorts.items()}
    local = work / "M7/results/local-evaluation"
    original = json.loads((local / "metrics.json").read_text())
    for old, new in [("baseline", "bare"), ("augmented", "native")]:
        require(all(scores["primary"][new][k] == v for k, v in original[old].items()), "M7 parity")
    require(scores["abstain"]["native"]["correct"] == 367, "sensitivity drift")
    scored = perf_counter()
    contrasts = {k: paired(data) for k, data in cohorts.items()}
    bootstrapped = perf_counter()
    target = out / "evaluation"
    target.mkdir()
    write_lines(target / "outcomes.jsonl", rows)
    write_lines(target / "recoveries.jsonl", reviews)
    write_csv(target / "transitions.csv", transition_table(rows))
    write_csv(target / "groups.csv", groups(rows))
    for name, obj in [("metrics", scores), ("paired", contrasts), ("recovery", recovery_groups(reviews))]:
        write_lines(target / (name + ".json"), [obj])
    costs = dict(stages={m: timing_summary(streams[m]) for m in METHODS}, execution=meta,
                 historical=json.loads((local / "costs.json").read_text()),
                 historical_commands=list(records(work / "M7/results/checkpoint/sessions.jsonl")),
                 verification_seconds=verified-start, join_and_score_seconds=scored-verified,
                 paired_seconds=bootstrapped-scored, export_seconds=perf_counter()-bootstrapped)
    write_lines(target / "costs.json", [costs])
    print("Evaluated", len(rows), "positions and", len(reviews), "missed Unknowns")
    print("Execution failures", {m: sum(r[m+"_status"] == "execution_error" for r in rows)
                                 for m in METHODS})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("name")
    parser.add_argument("seal_sha256")
    args = parser.parse_args()
    os.umask(0o077)
    workspace = args.workspace.resolve()
    evaluate(workspace, destination(workspace, args.name), args.seal_sha256)
