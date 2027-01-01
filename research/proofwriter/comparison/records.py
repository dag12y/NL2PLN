"""Trusted M7 preflight. Return only orchestration IDs and immutable programs."""

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import NamedTuple
from zipfile import ZipFile

from nl2pettachainer.benchmarks.augmented.formalization import compile_program
from nl2pettachainer.benchmarks.evaluation.inputs import align
from nl2pettachainer.models import SignedTranslationDraft

from .literals import Literal, Program, Rule, Term

INVENTORY = "87834f691d39c520fe49ff7956bf65ccd21d954c5a46d03ef09b9981496b9c9e"
PROTOCOL = "e135022b3ccfa2b68ce427400e696e22c5d8eb8eb2309eba4231ff629541c140"
MODULE = Path(__file__).resolve().parent


class Case(NamedTuple):
    example_id: str
    digest: str
    program: Program | None
    error: str | None


def require(ok, message):
    if not ok:
        raise ValueError(message)


def encode(data):
    return json.dumps(data, sort_keys=True, allow_nan=False, ensure_ascii=False, separators=(",", ":"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprint(data):
    return hashlib.sha256(encode(data).encode()).hexdigest()


def inventory(path, base, count):
    lines = path.read_text().splitlines()
    require(len(lines) == count, "wrong inventory size")
    for line in lines:
        expected, name = line.split("  ", 1)
        require(digest(base / name) == expected, f"checksum mismatch for {name}")


def verify_files(work):
    m7 = work / "M7"
    cp = m7 / "results/checkpoint"
    listing = work / "M9/inputs.sha256"
    require(digest(MODULE / "protocol.md") == PROTOCOL and digest(listing) == INVENTORY,
            "unexpected protocol or input inventory")
    inventory(listing, work, 17)
    inventory(m7 / "SHA256SUMS", m7, 2127)
    with ZipFile(m7 / "download/v1/pln-final-compact-v2.zip") as archive:
        require(len(archive.namelist()) == len(set(archive.namelist())) == 1029, "archive members")
        for name in archive.namelist():
            require(archive.read(name) == (cp / name).read_bytes(), "archive/checkpoint mismatch")
    local = m7 / "results/local-evaluation"
    require(len(list(local.iterdir())) == 12, "missing local evaluation")
    for path in local.iterdir():
        require(path.read_bytes() == (cp / "final-evaluation" / path.name).read_bytes(),
                "local/remote evaluation mismatch")
    require(len(list((cp / "augmented/calls").glob("*.json"))) == 1000, "journal count")


def project(draft: SignedTranslationDraft, compiled) -> Program:
    """Only symbol and variable terms compile verbatim in the frozen format."""
    arities = {}

    def atom(a):
        args = tuple(Term(t.kind, t.value) for t in a.arguments)
        require(all(t.kind in ("symbol", "variable") for t in args), "unsupported term")
        require(len(args) in (1, 2) and arities.setdefault(a.predicate, len(args)) == len(args),
                "unsupported arity")
        return Literal(a.negated, a.predicate, args)

    facts, rules = [], []
    for pos, st in enumerate(draft.statements):
        require(st.source_sentence_indexes == [pos], "source position mismatch")
        require(st.truth.strength == st.truth.confidence == 1, "non-unit input")
        if st.kind == "fact":
            fact = atom(st.atom)
            require(not fact.variables, "non-ground fact")
            facts.append((pos, fact))
        else:
            head, = st.conclusions
            rule = Rule(pos, tuple(map(atom, st.premises)), atom(head))
            require(rule.body and rule.head.variables <= set().union(*(b.variables for b in rule.body)),
                    "unsafe rule")
            rules.append(rule)
    query, = draft.queries
    q = atom(query.atom)
    require(query.source_query_index == 0 and not q.variables, "invalid query")
    require(compile_program(draft) == compiled, "compiled program mismatch")
    return Program(tuple(facts), tuple(rules), q)


def prepare(ids, rows):
    seen = set()
    for pos, (expected, row) in enumerate(zip(ids, rows, strict=True)):
        require(row.example_id == expected and expected not in seen, "ID mismatch")
        seen.add(expected)
        require(not row.synthetic and row.seed == 42 + pos and row.attempts == row.model_calls == 1
                and row.repairs == row.retries == 0, "unexpected call identity")
        t = row.translation
        if t.draft is None:
            require(row.status == "formalization_error" and t.error and t.program is None
                    and row.native is None and row.predicted_label is None, "invalid failure record")
            yield Case(expected, fingerprint(t.model_dump()), None, t.error.message)
        else:
            require(t.error is None and row.native and not row.native.error, "missing native execution")
            yield Case(expected, fingerprint(t.draft.model_dump()), project(t.draft, t.program), None)


def load(work: Path):
    verify_files(work)
    cp = work / "M7/results/checkpoint"
    data = work / "data/proofwriter"
    manifest = data / "prepared/test-1000/manifest.json"
    pair = align(data / "raw/proofwriter-dataset-V2020.12.3", manifest, cp / "baseline", cp / "augmented")
    require(len(pair.examples) == 1000 and len({e.theory_id for e in pair.examples}) == 614,
            "population mismatch")
    cases = list(prepare(json.loads(manifest.read_text())["ids"], pair.augmented.rows))
    programs = [case.program for case in cases if case.program is not None]
    require((len(programs), sum(len(p.facts) for p in programs), sum(len(p.rules) for p in programs))
            == (974, 10334, 7887), "draft inventory mismatch")
    errors = Counter(c.error.split(":")[0] for c in cases if c.error)
    require(errors == {"invalid compact atom": 17, "expected exactly the input slots with string values": 9},
            "formalization error counts")
    return cases
