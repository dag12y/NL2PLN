# ProofWriter M9 · What did rule chaining add?

[Research report (PDF)](report.pdf) · [Read on GitHub](report.md) · [Frozen protocol](../protocol.md) · [Reproduction instructions](reproduction.md)

On the same 1,000 questions from 614 theories, applying signed Horn rules added **445 correct answers over direct lookup**. Both methods used the same translated facts, signed queries and decision table. Horn lost none of lookup's correct answers. That comparison isolates the contribution of rule application within this implementation.

| Condition | Correct / 1,000 | Accuracy | Macro F1 | Coverage |
|---|---:|---:|---:|---:|
| Bare Qwen3-8B, recorded | 568 | 56.8% | 52.96% | 100% |
| Direct signed fact lookup | 510 | 51.0% | 40.20% | 97.4% |
| Native PeTTaChainer PLN, recorded | 768 | 76.8% | 78.45% | 95.6% |
| Signed Horn forward chaining | 955 | 95.5% | 96.91% | 97.4% |

[M7](../../../results/README.md) supplied the two recorded conditions. M9 ran the other two offline. All three symbolic conditions used identical saved translations, including 26 failed formalizations counted as incorrect. Coverage includes Unknown and excludes nulls.

## Where the 187 gains came from

The primary paired contrast was Horn minus native PLN. Horn gained **187** correct answers and lost **zero**, a difference of **+18.70 percentage points** (95% theory-cluster bootstrap interval +16.21 to +21.33). The two-sided theory sign-flip test reached its minimum Monte Carlo p-value of 1/10,001.

| Original native outcome | Questions | Horn gains | Horn losses |
|---|---:|---:|---:|
| Incorrect bounded Unknown | 187 | **169** | 0 |
| Abstention on non-deductive evidence | 18 | **18** | 0 |
| Correct bounded Unknown | 401 | 0 | 0 |
| Deductive decision | 368 | 0 | 0 |
| Invalid formalization | 26 | 0 | 0 |
| Total | 1,000 | **187** | **0** |

Of the 187 missed entailments, Horn recovered 94 True and 75 False. It left 18 Unknown and made no incorrect categorical recoveries. The separate 18 gains on abstentions comprised 14 Unknown, two True and two False.

**Horn recovered all 154 structurally clean shared-evidence misses** across 136 theories. In this subset every listed proof reused at least one fact. Each selected Horn derivation reused a fact and matched a listed reference tree by source positions. The structural screen checked slot differences and inconsistent naming. Neither that screen nor matching source positions establishes semantic fidelity.

## How to interpret the evidence

- M9 prespecified its analyses after the M7 outcomes had been examined. The uncertainty estimates condition on this sample and translation run. The 187 misses were selected on native failure. Only the full 1,000-question comparison supports the primary paired analysis.
- ProofWriter supplies categorical labels and the accepted programs use unit strength and confidence. These results cannot rank reasoning systems in probabilistic settings with uncertain evidence.
- Native bounded Unknown records empty searches at the frozen budgets. Horn Unknown means neither sign entered the finite closure. The pattern is consistent with a limitation around evidence reuse. The traces cannot identify a unique cause for each miss or rule out unlisted proof alternatives.
- Bare Qwen received a natural-language context and a 16-token output limit. Translation received fact/rule slots and a 4,096-token limit. Bare Qwen provides context for the whole pipeline. The lookup-to-Horn comparison controls the translated input.

## Aggregate evidence

| File | Contents |
|---|---|
| [Metrics](metrics.json) | Primary, valid-only and abstention scores, confusion matrices and per-class metrics |
| [Paired statistics](paired.json) | Gains, losses, relative error reduction and cluster intervals |
| [Recovery analysis](recovery.json) | The 187 missed entailments by reference reuse, depth, gold label and audit flag |
| [Subgroups](groups.csv) | Counts, rates, theory counts and paired changes, including empty groups |
| [Transitions](transitions.csv) | Counts by gold label and prediction before and after each change of method |
| [Checksums](SHA256SUMS) | SHA-256 digests of this directory's reports, data tables and documentation |

The [report](report.md) covers solver costs, sensitivity analysis and the unresolved errors. The public package excludes the dataset, per-question records, model responses and proof traces.
