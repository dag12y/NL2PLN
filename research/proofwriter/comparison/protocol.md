# M9 protocol v1 · Reasoning over frozen ProofWriter translations

Frozen on 2027-01-01 for review, before implementing or running the new conditions. This is a follow-up on a sample whose M7 outcomes and diagnostics are already known. It is exploratory with a prespecified analysis, not an independent replication. Approval is required before implementation. Record any later amendment under a new version, with rationale, timing and whether outputs had been inspected.

## Question and estimands

What changes when the same generated theory and proposition go to fact lookup, a signed Horn evaluator or the original native PLN pipeline?

- **Primary contrast** is Horn minus native accuracy, in percentage points, on all 1,000 manifest positions. The two-sided null is zero difference. We expect Horn to recover some deductions requiring repeated fact support, but losses on other questions can offset those recoveries.
- **Deduction control** is Horn minus lookup. Both use the same signed literals and decision table. This is the incremental effect of allowing rule closure in this implementation. Native minus lookup measures the additional effect of the recorded native reasoning and decision procedure together. Both are secondary.
- Retain original bare Qwen3 as context only. With accuracies expressed as proportions, the M7 difference decomposes exactly as
  $A_N-A_B=(A_L-A_B)+(A_H-A_L)+(A_N-A_H)$
  for native, bare, lookup and Horn respectively. Report signed terms in points, including negative terms. This identity depends on the chosen sequence of controls. Lookup already includes translation, structured F/R/Q inputs, a different token budget and a default for absent evidence. No term identifies a pure causal share of the 20-point gain attributable to PLN. Do not use an oracle that switches solvers per example.

## Frozen records and admission checks

Use the original ordered ProofWriter V2020.12.3 OWA depth-5 test sample, 1,000 unique questions from 614 theories. The unit of analysis is a question. Keep separate drafts even for questions about the same theory. Run each program in isolation. No resampling, regenerated calls, native reruns or selection of preferred drafts.

| Pin | Value |
|---|---|
| M8 planning base | `4474c52f6282276c2415401e3f9d4b0837aacb43` |
| M7 NL2PLN | `5e7540e4cdfa71870c12b153231c6eb2a36c24af` |
| PeTTaChainer | `d8c2d7789969d5b1d220a0b98459a511c96ed6c6` |
| PeTTa | `e038e4dbb587e48fdb9d14990966108d38fde0b3` |
| Qwen/Qwen3-8B | `b968826d9c46dd6066d109eabc6255188de91218`, thinking disabled, compact-signed-v2 |
| M7 ZIP SHA-256 | `f273d3f1e55dcd9216db5b5bb00e844bc10d29b1cfe5b6b4604fe110ab434c13` |
| Manifest SHA-256 | `5a8e8eb796b82292fe767068c1d9c7243510fec324aa775d42e1edddfe26b530` |
| Augmented predictions SHA-256 | `5f187df93818792e167fbe7799e177adca398ab321a7959845b9f7373f36ba45` |
| Private 17-file input inventory SHA-256 | `87834f691d39c520fe49ff7956bf65ccd21d954c5a46d03ef09b9981496b9c9e` |

1. Read the completed archive/checkpoint and verify checksums, manifest, unique IDs, exact order, settings, real execution, one call and journal identity per position. Use the existing read-only M7 validation path to confirm saved draft, deterministic program, native trace and decision consistency. The ZIP contains completed journals. The original streamed journal snapshots alone are insufficient.
2. Expect 974 valid signed drafts and 26 recorded formalization failures (17 invalid atoms, 9 slot-contract failures). All 18,221 source statements in valid drafts have strength and confidence 1. Treat missing files, altered drafts, unexpected truth values, unsupported terms, schema drift, duplicates and order mismatches as **integrity failures**. Stop the study and report them. Never turn corruption into a new translation failure.
3. The trusted verification step may access the evaluation data. Pass the new solvers only the exact typed facts, rules, original source positions and signed query from each saved draft. Use opaque row ordinals for orchestration. Keep IDs, text, raw responses, reference answers, reference logic, proofs, depths, strategy, audit flags and prior predictions outside solver inputs. No cross-question memory, alias normalization, corrections or feedback.
4. For each recorded invalid translation, emit a null `formalization_error` in every symbolic arm, without attempting a solver. For valid rows, write lookup and Horn predictions with witnesses before exposing any scoring annotations. Hash and seal both ordered streams before the evaluation-only join. Keep the historical native stream read-only. No native answer can choose a Horn derivation or the reverse.
5. Keep data, logs, per-row predictions and proofs private outside Git. Write to new run directories. No Qwen, network service, GPU, production fallback or engine change is part of this design.

## Three conditions

### L · Direct signed fact lookup

Let $F$ be the set of explicit ground facts in the draft. Preserve sign, predicate name, arity, ordered constants and exact symbol spelling. Use membership in $F$ only. Ignore rules entirely. Preserve source references for matched facts.

### H · Classical Horn closure over signed atoms

Treat a signed literal as a positive atom in a doubled predicate vocabulary. Each predicate has distinct positive and explicitly negative versions. Complement toggles the sign without changing any argument. This is ordinary definite Horn entailment over that vocabulary with a conservative conflict policy. It does not implement unrestricted classical negation or explosion.

Let $C$ contain the program and query constants. Use syntactic equality with distinct symbols, no function symbols or new constants. Variables are scoped to a single universally quantified rule. Ground facts and query, unary or binary predicates, nonempty conjunctive bodies and one signed head are required. Every head variable must occur in the body. For one application, one substitution maps all rule variables to constants in $C$. Repeated variables must agree, distinct variables may coincide, constants remain fixed, and each body literal must match including sign. A negative premise requires explicit or derived negative support. Missing evidence never satisfies it.

For $S_0=F$, define synchronous rounds

$$
S_{t+1}=S_t\cup\{h\theta\mid r=(b_1\land\cdots\land b_k\to h)\in R,
\theta:\mathrm{Vars}(r)\to C,\ \forall i\; b_i\theta\in S_t\}.
$$

Here $r$ denotes the rule being instantiated. Stop at the first unchanged set, even if a query was established earlier. Later rounds can establish its complement. The operator is monotone and inflationary. With $p_1,p_2$ unsigned predicate counts by arity, at most $2(p_1|C|+p_2|C|^2)$ distinct signed ground atoms exist. Each changing round adds at least one. The resulting least fixed point contains exactly the consequences of these signed Horn rules. Deduplicate by signed ground atom, never by proof. Recursion and repeated facts are legal. No contraposition, inversion, probabilistic revision, negation as failure, or restriction on reusing evidence.

Record one deterministic witness per derived literal. Prefer a fact at round zero, then the earliest derivation round, lowest source position and lexicographically ordered binding by variable name and value. Retain ordered premise links and original fact/rule positions. Resolve duplicate facts to the earliest source position while retaining duplicate-source metadata. Track repeated fact leaves by occurrence along proof paths, including shared subgraphs. A witness with repeated leaves does not establish that all possible proofs need reuse.

### N · Recorded native PeTTaChainer PLN

Copy the M7 label, status and evidence references exactly. Preserve PLN with its overlap guard, query and complement, 200 steps then 400 only if the initial pair was empty, 60-second deadline and `bounded-owa-v2`. No native replay, fallback or reclassification for the primary analysis. Preserve the 368 deductive decisions, 588 bounded Unknowns, 18 non-deductive abstentions and 26 translation failures. Original accuracy is 768/1,000. Only the archived `abstain-v2` replay may serve as native sensitivity.

### Lookup and Horn decision table

Let $q$ be the translated question as written, including its sign, and $\bar q$ its complement. Use $F$ for lookup and the complete closure for Horn.

| Support for $q$ | Support for $\bar q$ | Prediction | Status |
|---|---|---|---|
| Yes | No | True | supported |
| No | Yes | False | refuted |
| No | No | Unknown | absent in facts or absent in closure |
| Yes | Yes | null | conflict |

An unrelated contradictory pair does not entail every proposition. Each sign can satisfy an explicitly matching rule premise. Flag contradictions separately. Both signs of the queried atom always yield null. A timeout, exception or interrupted closure is an explicit null failure. Never treat an unfinished computation as Unknown. No silent retries. Preserve failures and flag unexpected solver errors for review before publication.

Lookup Unknown means no explicit match. Horn Unknown means neither sign is in the finite closure. Native bounded Unknown means no evidence returned at the specified budgets. Search exhaustion is unobservable. For sensitivity only, abstain on absence in lookup and Horn and compare with archived native `abstain-v2`. All other outcomes and the denominator stay fixed.

## Outcomes and inference

Use the existing [question-weighted scoring](../../../src/nl2pettachainer/benchmarks/evaluation/metrics.py) and [paired analysis](../../../src/nl2pettachainer/benchmarks/evaluation/paired.py). Freeze the M8 implementation for these calculations. Start with all 1,000 questions, including all 26 invalid rows, in every arm. The 974-valid subset is secondary. Its results cannot replace the primary comparison. No label or decision changes after the scoring join.

- Accuracy is correct / N. Every null is incorrect. Report N, correct, wrong non-null, null by cause and total incorrect. Answer coverage is non-null / N including Unknown. Categorical coverage is (True + False predictions) / N. Conditional accuracy is correct / non-null. Also report Unknown precision, recall and count.
- Use a 3 by 4 confusion matrix, gold labels by True, False, Unknown and null. For each class report support, precision TP / predicted, recall TP / support, and F1 = 2TP / (support + predicted). Undefined ratios are unavailable. Macro F1 averages all three F1s, assigning an undefined class F1 zero as in M5. Empty groups have count zero and unavailable metrics.
- For each ordered contrast X minus Y, report both correct, both incorrect, X-only correct (gains G) and Y-only correct (losses L). The point difference is 100(G − L) / N. Relative error reduction is (G − L) / errors of Y, unavailable at zero errors. Reconcile gains and losses with overall scores. Include label transitions and losses from previously correct Unknowns. Each reference to a gain or loss must name its comparator.
- For the primary Horn minus native contrast use the question-weighted paired percentile bootstrap, seed 42, 10,000 draws of 614 theory IDs with replacement. Include all questions per sampled theory with multiplicity. Divide the sum of correctness differences by the number of questions in each draw. Report the 2.5th and 97.5th percentiles in points. Use a two-sided theory sign-flip test of the sum of paired correctness differences at 0.05. Flip all differences in a theory together. Follow M5's exact enumeration at up to 16 nonzero clusters and otherwise 10,000 seeded draws with plus-one correction. Report the method and p-value.
- Interpretation requires independent theory clusters and, for the sign-flip test, exchangeability of paired conditions within clusters under the null. These are assumptions. The inference is conditional on this sample design, model run and cache. It cannot quantify between-seed variation or guarantee generalization across datasets. Keep secondary comparisons descriptive with paired estimates and intervals, without further significance claims. No outcome-driven choice of tests.
- Report counts, theory counts, accuracy, coverage and paired gains/losses by successful reference proof depth 0 through 5, gold Unknown separately, gold class, question polarity, structural audit flag and reference proof reuse. Never use a failed proof search depth as a successful proof length. Reproduce M7's [reuse definition](../final/summarize.py) by detecting repeated fact IDs within each supplied proof, checking both annotation formats. Preserve mutually exclusive groups none (355), some (42), all (171), and no successful proof (432). Show all versus at least one reuse-free proof (397) within each applicable depth. Count the 397 only as a combined view. Report flagged and clean drafts separately without adjudicating or fixing them. These are descriptive diagnostics.

## Recovery analysis fixed before execution

After prediction files are sealed, select exactly those M7 rows with status `bounded_unknown`, label Unknown and gold True or False. In manifest order, SHA-256 of each UTF-8 ID followed by LF, including the last one, must be `aaa2e892d499eb6aeb3daad89d1c370ba64825efef6693976bc53284449ff32b` for the concatenated list. Stop on any discrepancy.

| Archived M7 diagnostic | Expected counts |
|---|---|
| Gold | 105 True, 82 False |
| Depth | 17 at 2, 37 at 3, 61 at 4, 72 at 5 |
| Reference reuse | 166 all, 9 some, 12 none |
| Audit | 162 clean, 25 flagged, including 154 clean in all-reuse |

For **each** new condition partition the 187 into correct True, correct False, wrong categorical, remaining Unknown, conflict null and execution failure null. Report both wrong directions. Require the partition to sum to 187. Correct recovery is (correct True + correct False) / 187. Categorical production includes wrong categorical calls in the numerator. Report correctness among categorical calls separately. Show per-gold recovery using 105 and 82 as denominators.

Cross-tabulate lookup and Horn outcomes. Separate correct answers already retrieved from new correct answers requiring Horn, and report any lookup successes lost to conflict. Break down recoveries by depth, reuse and audit flag. For each Horn recovery, retain the selected query or complement witness, rule count, derivation round, explicit signs and shared leaf occurrences. Review witness fidelity against the reference only after prediction. Keep manual interpretations separate from automated flags. Report cases consistent with a reasoning limitation, cases with apparent translation changes and uncertain cases without changing scores. A clean screen can miss semantic errors. Reference proofs may omit alternatives. A Horn success does not identify the particular native branch pruned by the engine.

The 187 were selected on native failure and permit no fair overall superiority test. Decompose the full Horn versus native gains and losses over all 1,000 using disjoint original strata of 187 missed Unknowns, 401 correct Unknowns, 368 deductive decisions, 18 abstentions and 26 invalid drafts. In particular, show any losses among the 401 correct Unknowns and 367 correct deductions. Do not substitute Horn answers into the native condition.

## Cost accounting

Time local solvers sequentially using a monotonic clock, from the same validated draft boundary through condition-specific indexing, inference or retrieval, witness construction and decision. Separate setup, index construction, search or closure, decision, serialization and total wall time. Use identical interpreter and machine, no cross-example cache, and one measured pass in manifest order per condition. Record machine, Python, process, clock, order and cold-start cost. No tuning by timing. Report count observed, missing, total, median, mean, p95 and maximum per stage. For invalid inputs solver times are unavailable, not zeros.

- Common historical cost across the three symbolic arms is the same saved formalization, including generation and validation (20,324.24 s, 496,850 input and 235,919 output tokens). Show model initialization separately. Do not add the nested 20,305.41 model seconds again.
- Original native compilation (1.09 s), worker initialization (3,443.52 s), insertion (84.20 s) and reasoning (177.75 s) are distinct. The latter three are already inside 3,949.05 worker seconds with process overhead. Retain the actual original end-to-end measurement. Local methods using the typed draft incur no MeTTa compilation for inference.
- Show shared verification, disk I/O, scoring and bootstrap wall time separately. M9 incurs zero new model calls. If combining historical formalization with local solver time, label it a mixed-hardware estimate and include common costs once. No direct hardware speedup claims from Kaggle versus local timings.

See the [implementation and approval gates](plan.md). No run is authorized by this document.
