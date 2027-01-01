# M9 implementation plan and approval gates

Only planning and read-only verification are complete. The [frozen protocol](protocol.md) governs the proposed work. M9.1 through M9.5 are pending approval.

## Proposed layout

Keep the experiment in the research branch, outside the production package. Only the two Markdown files in the first directory exist at the plan freeze. Names below are proposals.

```text
research/proofwriter/comparison/
    protocol.md             frozen estimands, semantics and controls
    plan.md                 milestones and acceptance criteria
    records.py              trusted archive validation and minimal input projection
    literals.py             immutable signed terms, evidence table and outcomes
    lookup.py               explicit signed fact membership
    horn.py                 finite closure and derivation witnesses
    run.py                  sequential offline prediction and write-once persistence
    evaluate.py             sealed-output join, scoring, paired statistics and diagnostics
tests/
    test_comparison_records.py
    test_comparison_logic.py
    test_comparison_evaluation.py

Private workspace outside Git
M9/
    inputs.sha256           verified private source inventory
    input-verification.json aggregate preflight evidence
    freeze.sha256           protocol, plan and preflight digests
    runs/<new-run-id>/
        provenance.json
        lookup.jsonl
        horn.jsonl
        predictions.sha256
        evaluation/
            metrics.json
            paired.json
            groups.csv
            transitions.csv
            recoveries.jsonl
            costs.json
            report.md
            SHA256SUMS
```

**Boundaries.** Reuse [manifest validation](../../../src/nl2pettachainer/benchmarks/sampling.py), [M7 alignment](../../../src/nl2pettachainer/benchmarks/evaluation/inputs.py) and [saved inference consistency checks](../../../src/nl2pettachainer/benchmarks/augmented/runner.py) in trusted verification only. Project the saved signed draft into immutable literals and rules. Projection must preserve every source position, sign, predicate, term kind, argument order and rule binding. Give each solver its own per-question state. Use the same pure decision table for lookup and Horn. No production changes.

Do not reuse the unsigned [query-support helper](../../../src/nl2pettachainer/reachability.py) as a solver. Its ground tuples omit the signed extension. Do not call the PeTTaChainer server's optional Horn fallback or import it into the research evaluator. For the third condition consume the original native records by verified digest. Retain their original errors, traces and timing. Do not disguise the new methods as model runs in M5.

**Records.** The orchestrator associates an opaque ordinal and draft digest with each case. Private output adds the manifest ID, method/version, status, nullable label, supports by sign, witness references, failure reason and stage timings. The evaluation-only join adds gold and annotations. Use one canonical UTF-8 encoding with stable field order, LF endings, finite numbers and versioned configuration. Hash inputs, executable revision, policy, environment and streams. Compare logical fields separately from timings. Refuse existing output paths. An incomplete stream is ineligible for scoring.

## M9.1 · Verify and isolate inputs

- Validate the private source inventory, M7 ZIP, extracted files, frozen manifest, per-call identities, saved drafts and decisions, and agreement between the archived and local evaluation. Fail closed on integrity mismatch before starting solvers.
- Test missing, duplicate, extra, reordered, truncated and synthetic records, changed checksums or generation identity, unexpected truth values, unsupported structures and draft/program mismatches. Check invalid rows retain their original reason and never reach solver functions.
- Test projection against a strict field allowlist. Inject synthetic sentinel labels, proof strings, prior decisions, IDs and strategy values into evaluator-only data. Prove solver inputs and outputs are unchanged. Block live generation, network and native worker invocation in tests.
- **Gate:** exact counts from the protocol, only 974 solver inputs and 26 placeholders, no dropped IDs. No real comparison until the remaining implementation gates pass.

## M9.2 · Direct lookup and decision table

- Test positive and negative queries, explicit negative evidence, missing evidence, complementary-only support, both signs, unrelated conflicts, duplicate facts, argument order, repeated question wording and isolation.
- Test that a supported rule conclusion absent from the facts is Unknown for lookup. Test conflict and failure remain null in primary and sensitivity profiles.
- **Gate:** hand-checked signed truth table passes for both query signs. Lookup never fires a rule. Invalid examples never receive Unknown.

## M9.3 · Signed Horn evaluator

- Test ground and universal rules, unary and binary predicates, two variables, repeated variables, same-constant substitutions, distinct scopes, mixed constants, multiple conditions, chains, explicit negative bodies and heads, unsafe heads and reversed relations.
- Include the exact Ada shared and independent conjunction controls from [M8](../../../tests/test_augmented_native.py). Horn must derive Happy in both. Test single-source reuse, rule-order independence of closure, self-recursion and mutual cycles with and without seeds, duplicate derivations, contradictory support derived late and no explosion. Reject inversion, contraposition and denial of the antecedent.
- Cross-check tiny synthetic closures with hand-derived sets. Verify extensiveness, monotonicity, idempotence, a stable fixed point within the finite bound, and reproducible witness choice. Check repeated leaf detection when intermediate subproofs are shared. Resource interruption must never count as completed closure.
- **Gate:** golden synthetic cases and invariant tests pass. Review the implementation against the frozen protocol before inspecting real outputs.

## M9.4 · Evaluation and reproducibility

- Build secondary analysis on M5 scoring and paired statistics. Test by hand a synthetic cohort covering a gain, loss, shared error, shared success, invalid row, wrong categorical recovery, Unknown, abstention and conflict. Verify null penalties, absent classes, empty groups, negative queries, the secondary denominator and no double counting of overlapping groups.
- Verify exact and seeded sign-flip paths, theory-level pairing, bootstrap reproducibility and paired net change. Test missing timings separately from zero. Validate refusal to score unsealed, mismatched or incomplete streams and refusal to overwrite any output.
- Check repeated synthetic runs for equality of labels, statuses and witness digests apart from clock/environment fields. Test the data boundary with annotations withheld until output sealing. Check historical native and bare score parity independently of the new methods.
- **Gate:** all research and existing tests pass in the unchanged environment. No runtime dependency, source-code or native guard changes. Record the code revision and protocol digest before execution.

## M9.5 · Authorized offline run and report

- After approval and gates M9.1–M9.4, compute both new streams on every eligible program. Seal outputs, load the archived native condition, then join evaluation annotations. Never choose the solver or alter a translation based on the label or M7 outcome.
- **Gate:** 1,000 aligned rows per symbolic method, the same 26 invalid nulls, native status totals and 768 correct intact, 614 theories, and matching diagnostic membership digest. Verify all 187 cases are partitioned per method, full-population gains and losses reconcile, and group counts agree. Verify costs and every output checksum. Recheck the original M7 inventory. Stop and document any breach.
- Produce an independent report with distributions, paired uncertainty, recovery witnesses, unresolved cases, costs and limits. Keep per-example material private. No retrospective replacement of M7 scores, no threshold changes and no assertion that a particular direction or minimum gain constitutes success.

## Resources, risks and estimates

The original valid programs have at most 25 statements, two premises per rule, two distinct variables in a rule and seven constants in a program including the query. The largest per-program signed vocabulary bound computed from these shapes is 518 possible ground literals. This is a storage bound on unique literals, not a bound on distinct proofs. Store one canonical witness per literal and use set membership to terminate cycles.

Plan for Python 3.12 in the existing local environment, a single CPU worker, roughly 1–2 GiB of available RAM and 1 GiB of free private storage. Reserve 5–30 minutes for the first end-to-end verification, two new methods, statistics and reporting pass. These are planning allowances, not measured comparison runtimes or per-row cutoffs. No GPU, paid API, fresh weights or engine installation is needed for the comparison. Existing native regression tests still need the installed M1 environment.

Allow roughly 3–5 hours for M9.1, 2–3 for M9.2, 5–8 for M9.3, 4–6 for M9.4 and 4–8 for M9.5 including analysis. Manual review of ambiguous witnesses could take longer. Missing private artifacts or checksum drift block execution. Report incomplete closure or resource failures explicitly. The known M7 selection, uncertain translation fidelity, possible unlisted proofs, unequal search semantics and hardware differences limit attribution. These limits persist even if the engineering checks pass.
