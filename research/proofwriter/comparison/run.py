"""Private one-pass M9 execution. No scoring here."""

import argparse
import hashlib
import os
import platform
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from time import get_clock_info, perf_counter

from .horn import closure
from .literals import Program, decide
from .lookup import index_facts
from .records import INVENTORY, MODULE, PROTOCOL, digest, encode, load, require

METHODS = ("lookup", "horn")
STREAMS = ("provenance.json", "lookup.jsonl", "horn.jsonl")


def graph(known, query):
    # Topological node order allows shared subproofs without expanding trees.
    atoms = sorted(known, key=lambda a: (known[a].level, a))
    pos = {a: i for i, a in enumerate(atoms)}
    nodes = []
    for a in atoms:
        w = known[a]
        nodes.append(dict(atom=a, source=w.source, duplicates=w.duplicates, level=w.level,
                          binding=w.binding, parents=[pos[b] for b in w.premises]))
    return dict(nodes=nodes, query=pos.get(query), complement=pos.get(query.complement()),
                contradictory_pairs=sum(a.negative and a.complement() in known for a in atoms))


def solve(program: Program, method: str):
    start = perf_counter()
    facts = index_facts(program)
    indexed = perf_counter()
    known = closure(facts, program.rules) if method == "horn" else facts
    q = program.query
    support = q in known, q.complement() in known
    searched = perf_counter()
    status, label = decide(*support)
    decided = perf_counter()
    proof = graph(known, q)
    end = perf_counter()
    require(facts.items() <= known.items(), "lost an explicit fact or its source")
    timing = dict(index=indexed-start, search=searched-indexed, decision=decided-searched,
                  witness_export=end-decided, solver=end-start)
    return dict(status=status, label=label, proof=proof, error=None), timing


def predict(case, method):
    if case.program is None:
        return dict(status="formalization_error", label=None, proof=None, error=case.error), {}
    start = perf_counter()
    try:
        return solve(case.program, method)
    except Exception as exc:
        return (dict(status="execution_error", label=None, proof=None,
                     error=f"{type(exc).__name__}: {exc}"), {"solver": perf_counter() - start})


def write_stream(out, cases, method):
    require(method in METHODS, "unknown method")
    start = perf_counter()
    logical = hashlib.sha256()
    io = 0.0
    with (out / f"{method}.jsonl").open("xb") as f:
        for i, case in enumerate(cases):
            prediction, timing = predict(case, method)
            record = dict(ordinal=i, example_id=case.example_id, draft_sha256=case.digest,
                          method=method, version=1, **prediction)
            t = perf_counter()
            payload = encode(record).encode()
            timing["serialization"] = perf_counter() - t
            logical.update(payload + b"\n")
            line = b'{"prediction":' + payload + b',"seconds":' + encode(timing).encode() + b'}\n'
            t = perf_counter()
            f.write(line)
            io += perf_counter() - t
        t = perf_counter()
        f.flush()
        os.fsync(f.fileno())
        io += perf_counter() - t
    return dict(wall_seconds=perf_counter()-start, write_seconds=io, logical_sha256=logical.hexdigest())


def seal(out):
    with (out / "predictions.sha256").open("x") as f:
        for name in STREAMS:
            print(digest(out / name), name, sep="  ", file=f)


def revision():
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=MODULE, text=True).strip()
    require(not git("status", "--porcelain"), "commit and verify the comparison code first")
    return git("rev-parse", "HEAD")


def destination(work, name):
    require(re.fullmatch("[a-zA-Z0-9][a-zA-Z0-9_.-]*", name), "invalid run ID")
    return work / "M9/runs" / name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("name")
    args = parser.parse_args()
    os.umask(0o077)
    work = args.workspace.resolve()
    out = destination(work, args.name)
    out.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    meta = dict(start_utc=datetime.now(timezone.utc).isoformat(), revision=revision(),
                protocol=PROTOCOL, inputs=INVENTORY, python=sys.version, platform=platform.platform(),
                architecture=platform.machine(), cpu_count=os.cpu_count(), pid=os.getpid(),
                workers=1, clock=vars(get_clock_info("perf_counter")), order=METHODS,
                source={p.name: digest(p) for p in MODULE.glob("*.py")})
    t = perf_counter()
    meta["setup_seconds"] = t - start
    cases = load(work)
    meta["verification_including_projection_seconds"] = perf_counter() - t
    meta["streams"] = {method: write_stream(out, cases, method) for method in METHODS}
    meta["wall_before_seal_seconds"] = perf_counter() - start
    with (out / "provenance.json").open("x") as f:
        print(encode(meta), file=f)
    seal(out)
    print("Sealed", len(cases), "positions per method", digest(out / "predictions.sha256"))


if __name__ == "__main__":
    main()
