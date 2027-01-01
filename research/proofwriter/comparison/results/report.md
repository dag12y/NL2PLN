# How much did rule chaining add on ProofWriter?

M9 · Offline reasoning study · 1 January 2027 · iCog Labs · Research handover

**Signed Horn closure answered 955 of 1,000 questions correctly. Recorded native PLN answered 768 and direct fact lookup answered 510.** All three conditions used the same saved Qwen3-8B translations. No new model generation was needed.

| Condition | Correct | Wrong label | Null | Accuracy | Macro F1 | Coverage |
|---|---:|---:|---:|---:|---:|---:|
| Direct fact lookup | 510 | 464 | 26 | 51.0% | 40.20% | 97.4% |
| Signed Horn closure | 955 | 19 | 26 | 95.5% | 96.91% | 97.4% |
| Native PLN, recorded | 768 | 188 | 44 | 76.8% | 78.45% | 95.6% |
| Bare Qwen3, context | 568 | 432 | 0 | 56.8% | 52.96% | 100% |

## The cleanest deduction control

Applying Horn rules to the translated facts added **445 correct answers** over lookup, with no losses. All 445 changed an Unknown into the correct categorical answer, 221 True and 224 False. Both methods used the same signed representation and decision table. This isolates the value of allowing rule application under those conditions.

Native PLN gained 273 and lost 15 compared with lookup, a net 25.8 points. Its 15 losses were abstentions. The original 20.0-point M7 gain over bare Qwen can be written as −5.8 points from bare to lookup, +44.5 from lookup to Horn, and −18.7 from Horn to native. The arithmetic depends on the chosen controls. It cannot assign a causal share of M7's gain to probabilistic reasoning.

## Primary result

Horn exceeded the recorded native pipeline by **18.70 percentage points**. The paired 95% theory-cluster bootstrap interval was **+16.21 to +21.33 points**. The two-sided cluster sign-flip p-value was approximately 0.00010. Horn retained every correct native answer on this sample.

Two different counts happen to equal 187. Horn gained 187 correct answers overall, of which **169** came from the 187 incorrect bounded Unknowns. The other **18** gains came from native abstentions. Eighteen of the missed bounded Unknowns remained unresolved.

## Scope

This is a prespecified follow-up on previously inspected M7 outcomes, with 614 theories. The benchmark uses categorical unit evidence, finite rules and classical open-world labels. The findings apply to this cache and frozen native policy. They do not establish a general ranking of probabilistic and classical reasoning.

---

# Paired performance and classification

All comparisons are question-weighted. A gain means the first method alone was correct. A loss means the second alone was correct. The intervals use whole-theory resampling. Only the first contrast has a prespecified significance claim.

| First minus second | Gains | Losses | Both right | Both wrong | Δ points | 95% interval |
|---|---:|---:|---:|---:|---:|---:|
| Horn − native | 187 | 0 | 768 | 45 | +18.7 | +16.21 to +21.33 |
| Horn − lookup | 445 | 0 | 510 | 45 | +44.5 | +41.50 to +47.48 |
| Native − lookup | 273 | 15 | 495 | 217 | +25.8 | +22.92 to +28.63 |
| Lookup − bare | 85 | 143 | 425 | 347 | −5.8 | −8.81 to −2.85 |
| Horn − bare | 409 | 22 | 546 | 23 | +38.7 | +35.36 to +41.99 |
| Native − bare | 278 | 78 | 490 | 154 | +20.0 | +16.39 to +23.56 |

Horn reduced the recorded native error count from 232 to 45, an **80.60% relative reduction**. Against bare Qwen, Horn lost 22 previously correct answers. These comprised 15 invalid translations, six missed entailments and one incorrect categorical answer. Against lookup and native, Horn introduced zero new errors.

## Per-class scores

Each entry gives precision / recall / F1 in percent. Null predictions count against recall. Unknown is an answer and contributes to the three-class macro F1.

| Gold class | n | Lookup | Horn | Native PLN | Bare Qwen |
|---|---:|---|---|---|---|
| True | 286 | 97.96 / 16.78 / 28.66 | 99.63 / 94.06 / 96.76 | 99.43 / 60.49 / 75.22 | 50.37 / 47.90 / 49.10 |
| False | 282 | 100 / 16.67 / 28.57 | 100 / 96.10 / 98.01 | 100 / 68.79 / 81.51 | 89.36 / 29.79 / 44.68 |
| Unknown | 432 | 47.27 / 96.06 / 63.36 | 95.84 / 96.06 / 95.95 | 68.20 / 92.82 / 78.63 | 54.73 / 80.32 / 65.10 |

## Coverage and sensitivity

| Condition | Categorical answers | Accuracy if answered | Correct / 974 valid | Accuracy if absent → null |
|---|---:|---:|---:|---:|
| Lookup | 96 (9.6%) | 52.36% | 510 (52.36%) | 9.5% |
| Horn | 541 (54.1%) | 98.05% | 955 (98.05%) | 54.0% |
| Native PLN | 368 (36.8%) | 80.33% | 768 (78.85%) | 36.7% |

With absence treated as abstention in all symbolic methods, the Horn advantage over native was 17.3 points (173 gains, zero losses, 95% interval +14.86 to +19.84). This uses archived abstain-v2 for native. All 1,000 questions remain in the sensitivity denominator. Under the primary policy, 415 of 433 Horn Unknowns were correct, compared with 401 of 588 bounded native Unknowns.

---

# What happened to the 187 missed entailments?

The diagnostic subset was fixed by the original native status, original gold labels and an ordered ID digest. It spans 165 theories. Its membership was verified after sealing. Every row has a private review record.

| Archived subset | n | Correct True | Correct False | Wrong categorical | Still Unknown |
|---|---:|---:|---:|---:|---:|
| All misses | 187 | 94 | 75 | 0 | 18 |
| Every proof reuses a fact | 166 | 89 | 71 | 0 | 6 |
| Some proofs reuse a fact | 9 | 5 | 4 | 0 | 0 |
| No listed proof reuses a fact | 12 | 0 | 0 | 0 | 12 |
| Clean structural screen | 162 | 90 | 72 | 0 | 0 |
| Flagged by screen | 25 | 4 | 3 | 0 | 18 |
| Clean and all-reuse | 154 | 85 | 69 | 0 | 0 |

Rows overlap across diagnostic dimensions. Horn recovered **169/187 (90.37%)**, including 94/105 gold True and 75/82 gold False. All 169 categorical answers were correct. No queries conflicted or failed. Lookup left all 187 Unknown, so its conditional categorical accuracy is undefined. Every Horn recovery required rule application.

## Evidence from selected derivations

For the **154 clean all-reuse cases** from 136 theories, Horn recovered all 154. Every selected witness repeated a fact leaf and matched the source-ID tree of a supplied reference alternative, allowing sibling reordering. The cases comprised 15, 26, 51 and 62 questions at depths two through five respectively.

Across all 169 recoveries, 168 selected witnesses repeated a fact. In 167, the multiplicities and tree structure of the source facts and rules matched a listed alternative. These checks compare source references. They cannot establish that every translated literal is faithful. Of the seven recovered flagged drafts, four had a flag outside the selected witness and three used changed slots. One of these three still matched a reference source tree.

The pattern is consistent with the shared-evidence limitation seen in the M8 native control. A selected witness does not establish necessity of reuse across all possible proofs. Bounded empty traces cannot identify which native branch failed.

## The 18 unresolved cases

All 18 failed the structural screen. Post-scoring inspection found seven head variable/constant substitutions, two changed conclusion predicates, two reversed rules, one changed condition, four other rule rewrites and two predicate naming splits on a reference path. One substitution case also had a naming flag. These are descriptive observations, not verified counterfactual causes. No translation was repaired or rescored.

---

# Depth, evidence reuse and failures

Entries are correct counts. Unknown questions have no successful proof depth. Native misses in the last column refer only to the frozen incorrect bounded Unknown subset.

| Depth | n | Bare | Lookup | Horn | Native | Horn recoveries / native misses |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 95 | 91 | 95 | 95 | 94 | — |
| 1 | 94 | 31 | 0 | 93 | 93 | — |
| 2 | 95 | 28 | 0 | 92 | 74 | 16 / 17 |
| 3 | 94 | 33 | 0 | 86 | 55 | 31 / 37 |
| 4 | 95 | 17 | 0 | 88 | 33 | 55 / 61 |
| 5 | 95 | 21 | 0 | 86 | 18 | 67 / 72 |
| Unknown | 432 | 347 | 415 | 415 | 401 | — |

## Reference structure and polarity

| Subgroup | n | Bare | Lookup | Horn | Native |
|---|---:|---:|---:|---:|---:|
| No proof reuses a fact | 355 | 158 | 92 | 336 | 333 |
| Some proofs reuse a fact | 42 | 18 | 3 | 42 | 33 |
| Every proof reuses a fact | 171 | 45 | 0 | 162 | 1 |
| Positive question | 478 | 303 | 236 | 454 | 352 |
| Negative question | 522 | 265 | 274 | 501 | 416 |
| Structurally clean | 861 | 488 | 452 | 861 | 683 |
| Structurally flagged | 113 | 65 | 58 | 94 | 85 |
| Invalid translation | 26 | 15 | 0 | 0 | 0 |

At depth five, Horn scored 66/70 where every proof reused facts and 20/25 elsewhere. Native scored 0/70 and 18/25 respectively. Among questions with at least one reuse-free alternative, Horn scored 378/397 and native 366/397. The difference is concentrated in the all-reuse group. Depth and proof structure covary. Subgroups are descriptive.

## All-question reconciliation

Horn preserved all 401 correct native Unknowns and all 367 correct native deductions. It shared the one erroneous native deduction, a True prediction on a gold Unknown following a changed query subject. It answered all 18 previously abstained questions correctly, including 14 Unknown, two True and two False. Lookup already got 15 of those 18 right. Fourteen gains over native came from answering Unknown where native abstained.

The remaining 45 Horn errors consist of 26 inherited nulls, 18 unresolved entailments and one wrong categorical answer. One closure contained an unrelated contradictory pair. No query received both signs. Invalid translations were 17 atom syntax failures and nine slot failures.

---

# Methods, costs and interpretation

## Frozen comparison

The same 1,000 ordered ProofWriter OWA depth-5 test questions were used in every arm. The trusted verifier aligned the original manifest, completed call journals and archived typed drafts. It reproduced deterministic compilation and checked the recorded native decisions. The solvers saw only signed terms, rules, source positions and the query. Input text, gold logic, proofs, labels, previous answers and group annotations were withheld. Lookup and Horn streams were sealed before the scoring join.

Lookup inspected supplied ground facts. Horn computed synchronous least fixed points with rule-local substitutions and reusable support. It deduplicated signed atoms and retained deterministic witnesses. Both methods checked the proposition and explicit complement. Exclusive support yielded True or False, absence yielded Unknown, and conflicting query support would have yielded null. All 10,334 facts and 7,887 rules had unit truth values. The original PLN arm used bounded-owa-v2 with 200 and 400 steps and a 60-second worker deadline. Its bounded Unknown cannot certify exhaustive search.

Accuracy is correct divided by all 1,000. Null outcomes are incorrect. Theory-cluster percentile bootstrap intervals use 10,000 draws with replacement of 614 whole theories and question-weighted accuracy. The two-sided clustered sign-flip test uses 10,000 draws, plus-one correction, seed 42 and a 0.05 threshold. Its p-value reached the minimum reportable resolution. Independence across theory clusters and within-cluster exchangeability under the null are assumptions. Uncertainty excludes variation across model seeds and datasets.

## Computation

| Local stage | Sum | Mean | Median | p95 | Max |
|---|---:|---:|---:|---:|---:|
| Lookup solver | 19.93 ms | 20.46 µs | 19.26 µs | 31.81 µs | 261.03 µs |
| Horn solver | 320.76 ms | 329.32 µs | 309.17 µs | 539.67 µs | 1,717.92 µs |

Solver timing covers indexing, search, decision and witness export on 974 valid drafts. Each method has 26 unavailable solver timings. Total local method passes including serialization and file handling took 0.091 s and 0.468 s respectively. Of 10.38 s for execution, verification and projection took 8.93 s. Lookup and Horn file writes took 0.040 s and 0.048 s within their passes. Independent verification took 14.08 s. Evaluation took 30.75 s, including 11.36 s of verification, 0.84 s for joining and scoring and 17.74 s of paired calculations. Stage distributions are in costs.json. No new model calls or GPU work were performed.

The shared historical formalization cost was 20,324.24 s, including generation of 235,919 tokens from 496,850 input tokens. Model initialization was 22.49 s. Native compilation took 1.09 s. Native worker time of 3,949.05 s included initialization of 3,443.52 s, insertion of 84.20 s, reasoning of 177.75 s and overhead. M7 augmented wall time was 6 h 45 min 10 s. Local CPU and Kaggle measurements are not a hardware-matched speed comparison.

---

# Reproduction and research limits

## Integrity record

All 2,127 original M7 inventory entries verified. The 1,029 ZIP members matched the extracted checkpoint, all 1,000 journals matched saved rows and all 12 archived evaluation files matched the local originals. M9 preserved all failures and obtained exact metric parity with M7's native and bare conditions.

A separate exhaustive grounding oracle matched all 974 valid Horn closures. Every lookup fact remained in closure. Reversing fact and rule order preserved the complete selected witness graphs, including substitutions. The 26 invalid records bypassed both solvers. The complete automated suite passed 332 tests with two third-party deprecation warnings. No fallback was enabled.

| Reproduction item | Setting |
|---|---|
| Local research revision | e03d44f9fa521735e2a1b0914d43cce5bac89b79 |
| Original execution | NL2PLN 5e7540e4 · PeTTaChainer d8c2d778 · PeTTa e038e4db |
| Original translator | Qwen3-8B b968826d · compact-signed-v2 · thinking disabled |
| Local execution | Linux x86-64 · Python 3.12.15 · Intel Core i5-1235U · one worker |
| Evidence | predictions.sha256 · provenance.json · evaluation/SHA256SUMS |

The original 1,000 test questions and archived outputs remain private. Reproduction requires authorized access to the exact inputs. The M9 evidence directory includes per-method witnesses, grouped results, a 187-row recovery ledger and a separate post-scoring review of source trees. No held-out label was used to correct a program.

## What can be concluded

The controlled lookup-to-Horn difference shows that executing signed rules added substantial value beyond retrieval on these translations. Native PLN also gained over lookup. On this task, the additional correct Horn answers were concentrated where classical proofs reused evidence or where native classification abstained. The recorded native arm combines evidence management, search and classification, so this comparison cannot assign an individual miss to the overlap guard.

The 861 structurally clean drafts all received correct Horn labels. The screen checks source-slot discrepancies and inconsistent aliases. It can miss semantic errors and correct answers can be accidental. The original inputs provided explicit fact/rule partitions to the translator, while bare Qwen received natural-language context. The generation limits were 16 tokens for bare and 4,096 for translation. The bare comparison does not control those factors.

**Recommendation.** Report this study alongside M7 as a task-specific diagnostic. Preserve the original native benchmark. Treat shared categorical support as a target for separate engine research. Assess uncertain evidence and calibration on a suitable probabilistic benchmark before drawing conclusions about PLN in general.
