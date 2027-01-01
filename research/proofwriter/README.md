# ProofWriter research

[Offline comparison (M9)](comparison/results/README.md) · [Report (PDF)](comparison/results/report.pdf) · [Methods and reproduction](comparison/results/reproduction.md) · [Original evaluation (M7)](../results/README.md)

| Same 1,000 questions | Bare Qwen3-8B | Fact lookup | Native PLN | Signed Horn |
|---|---:|---:|---:|---:|
| Correct | 568 | 510 | 768 | 955 |
| Accuracy | 56.8% | 51.0% | 76.8% | 95.5% |

M9 reused the M7 translations. Horn added 445 correct answers over lookup.
Its **187 gains over native PLN** came from **169 of 187 missed bounded
Unknowns** and **18 abstentions**, with zero losses. The 169 include **all
154 structurally clean shared-evidence misses**. Eighteen missed entailments
remained Unknown.

This follow-up examines a previously analyzed sample with categorical labels.
Structural checks cannot prove semantic fidelity. The results leave open how
PLN performs with uncertain evidence. M9 requires no new GPU or model run.

## Private ProofWriter development run

Run these commands from the workspace containing NL2PLN, data and the shared .venv. Use Kaggle CLI with the authorized account. Keep checkpoints and logs outside Git. The tracked notebook defaults to no authorization and five questions. Staging prepares a separate executable copy. The CLI accelerator request and in-notebook CUDA checks both require two T4s. The original runs use engineering revision 4516ec5cbd7916bcf722c8b804908d97d4e5f710.

## Compact v2 smoke and development pilot

Stage the private notebook with `python NL2PLN/research/proofwriter/stage.py --compact-v2 --authorized-private-processing --out M6.2/notebook` in the workspace. For a manual run, save with `kaggle kernels push -p M6.2/notebook --accelerator NvidiaTeslaT4 --no-run`. The notebook pins research runtime `5e7540e4cdfa71870c12b153231c6eb2a36c24af`, the original model and native revisions, balanced FP16 on two T4s, thinking disabled, one call per arm per example and no model retries. Generation seeds start at 42 per manifest. Budgets remain 16 and 4096 tokens, 200 and 400 native steps and 60 seconds per native worker.

1. Keep both digest fields empty. **Run All** verifies a separate five-question development manifest and stops after its evaluation. The unstratified sample uses seed 46 and five theories disjoint from the original development pilot and compact v1 validation. Download the final `pln-smoke-compact-v2.zip`. Inspect the translations and the native proofs before proceeding.
2. After approval, keep that ZIP in working storage or attach it privately. Enter its **final** digest in `REVIEWED_SMOKE_SHA256` in the first code cell and use **Run All**. Leave the legacy `PILOT` flag alone. The digest selects the pilot and the notebook checks the approved smoke identity and evaluation. It starts independent prediction directories for the original 100-question dev manifest. It never imports the fresh smoke rows into the pilot. Download `pln-pilot-compact-v2.zip` after evaluation.
3. For same-session recovery, keep the same stage and rerun the inference and evaluation cells. In a new session, privately attach the latest intact interrupted checkpoint, enter its digest in `RESTORE_SHA256` and use **Run All**. For pilot recovery also provide the reviewed smoke ZIP and digest. A stale archive may omit completed calls. Stop if work since the last export is uncertain. Per-row files and journals live in temporary storage, with ZIP exports at arm boundaries and caught failures. A hard session loss can lose unexported state.
4. For local review use `review.py` as below with a fresh output directory. For the new smoke add `--manifest M6.2/fresh-dev/manifest.json`. Rebuild that sample with the CLI shown below using seed 46, size 5 and no stratification. The pilot uses the default frozen dev-100 manifest.

### Versioned changes

- The v2 prompt demonstrates argument order under negation and distinguishes a repeated quantified participant from a named subject inside a rule. Prompt guidance cannot guarantee those semantics. Compare every generated slot to its sentence during smoke review.
- `compact-signed-v2` converts runs of ASCII spaces in constant arguments to underscores. The same name table spans every literal of one response. Distinct spellings mapping to one symbol cause a validation error, including mixed spaced and underscored spellings. Variables and predicates receive no rewriting. No name repair can disambiguate two names the model has already collapsed. The signed draft, mapping, arity, groundness, binding and production compiler checks remain in place.
- `bounded-owa-v2` and its sensitivity counterpart `abstain-v2` inspect each native revision branch independently. One unambiguous, issue-free deductive branch can support the same literal despite a sibling using inversion or lacking an affirmative antecedent. Neither unsupported branch suffices alone. Every conjunct still requires affirmative support. Opposing signs, malformed provenance, non-unit sources, unrelated issues and inconsistent STVs still block credit. The reported strength must agree with the supported sign and confidence must be positive. Neither number alone establishes deduction. The bounded policy returns operational Unknown for empty paired searches at both budgets. The abstention policy leaves that result null. No policy certifies exhaustiveness.
- The original prompts and policies remain selectable for historical replay. Preserve old run directories, and keep post hoc policy replays separate from new model generations.

## Compact signed development checks

The two optional private smoke jobs pin research commit `f99dcc45d0b89c1d5e4d5630e595a3055551a19a`.
Both keep the original generation settings, baseline, token limits, compiler, native search
and classification. Only the augmented arm opts into `--formalization compact-signed-v1`.
This replaces DSPy prompt formatting with a single flat JSON translation. Each F key maps
to one fact, each R key to one rule and Q to the query. For example, a rule may be
`"R1":"sees($x,bo) & !cold(bo) -> !lonely($x)"`. Input keys determine provenance.
The signed draft validator and compiler still check the expanded translation.
Syntax checks cannot establish semantic fidelity. Review the raw translations, bindings,
entity identity and polarity alongside the input before interpreting any answers.

Stage only in an authorized workspace. Each directory must be new.

```bash
umask 077
project=NL2PLN/research/proofwriter
for group in debug validation; do
  python "$project/stage.py" --authorized-private-processing --compact-smoke "$group" --out "M6.1/$group"
done
```

Debug uses the original five development questions in order. Validation uses five development
questions from distinct theories outside the frozen 100. Selection uses the first seed
above 42 satisfying that condition with no stratification. Generation seeds remain 42–46.
Reconstruct the validation manifest locally if needed in a fresh directory.

```bash
.venv/bin/python -m nl2pettachainer.benchmarks --root data/proofwriter/raw/proofwriter-dataset-V2020.12.3 \
  sample --split dev --subset depth-5 --size 5 --stratify none --seed 45 --out M6.1/heldout
```

Each job has its own notebook ID, scratch directory and ZIP. After separate approval,
submit each with `kaggle kernels push -p "M6.1/$group" --accelerator NvidiaTeslaT4`.
For validation, pass `--manifest M6.1/heldout/manifest.json` to the review command below.
Use fresh review directories. COMPLETE for this manifest means five development questions.
Both jobs are diagnostic only and cannot supply pilot checkpoints.

## Original smoke only

Confirm private processing and retention rights before staging. Push only once. Do not resubmit an existing queued or running job.

```bash
umask 077
project=NL2PLN/research/proofwriter
owner=dagmyibabe
smoke="$owner/pln-proofwriter-smoke"
python "$project/stage.py" --authorized-private-processing --out M6/smoke-submit
kaggle kernels push -p M6/smoke-submit --accelerator NvidiaTeslaT4
kaggle kernels status "$smoke"
kaggle kernels logs "$smoke" > M6/smoke.log
```

After completion, use a version-qualified reference for retrieval. Check the actual version printed by push. Review the saved result status, raw replies, validated drafts, native traces, timing and GPU samples. The local command runs M5 in partial mode and checks that any remote report is identical.

```bash
kaggle kernels output "$smoke/1" -p M6/download
.venv/bin/python "$project/review.py" M6/download/pln-smoke.zip \
  --data data/proofwriter --out M6/review
```

## Only after reviewing and approving the five paired rows

Keep the original smoke notebook private and its output unchanged. The pilot stages a separate private notebook with the smoke output attached as a kernel source. It checks the exact reviewed ZIP digest, the engineering and model pins, the frozen data and both runners' resume identities. The approved prefix is retained. Changing the model, code, GPU runtime or settings can prevent resume. Never remove failed rows.

```bash
python "$project/stage.py" --authorized-private-processing \
  --reviewed-smoke M6/download/pln-smoke.zip --out M6/pilot-submit
kaggle kernels push -p M6/pilot-submit --accelerator NvidiaTeslaT4
kaggle kernels status "$owner/pln-proofwriter-pilot"
kaggle kernels output "$owner/pln-proofwriter-pilot" -p M6/pilot-download
.venv/bin/python "$project/review.py" M6/pilot-download/pln-pilot.zip \
  --data data/proofwriter --out M6/pilot-review
```

## Recovery

For a same-session interruption rerun the inference cell with the same private state. For a new session use only a verified private output artifact. For example, if an approved pilot stopped and Kaggle retained its checkpoint, stage a separate recovery job.

```bash
python "$project/stage.py" --authorized-private-processing \
  --restore M6/pilot-download/pln-pilot.zip --source "$owner/pln-proofwriter-pilot" \
  --out M6/pilot-recovery
kaggle kernels push -p M6/pilot-recovery --accelerator NvidiaTeslaT4
```

For an interrupted smoke substitute its ZIP and source slug. Checkpoint ZIPs are refreshed at arm boundaries and on caught failures. A killed or failed session may lose unpublished files. If an artifact is missing, an in-flight call is ambiguous or a run failed during generation, stop for review before submitting again. The baseline cannot recover an unpersisted call. An incomplete augmented journal blocks resampling. A completed smoke proves output retrieval only once downloaded and validated. Pilot attachment is checked again at runtime. The GPU CSV records five-second device-wide samples, which can miss instantaneous peaks.
