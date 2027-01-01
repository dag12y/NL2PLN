# Reproducing the M9 comparison

## Check the public aggregates

From the repository root, use Bash, GNU coreutils and Python 3.12. No dataset, model or service is needed for this check.

```bash
set -euo pipefail
cd research/proofwriter/comparison/results
sha256sum --check SHA256SUMS
python3 - <<'PY'
import csv
import json
from pathlib import Path

def read(name):
    return json.loads(Path(name).read_text())

scores = read("metrics.json")["primary"]
pairs = read("paired.json")["primary"]
recovery = read("recovery.json")
with open("transitions.csv") as data:
    changes = list(csv.DictReader(data))
for arm, score in scores.items():
    assert score["n"] == score["correct"] + score["wrong_label"] + score["null"] == 1000
    print(arm, score["correct"], score["accuracy"])
for name, pair in pairs.items():
    after, before = name.split("_minus_")
    rows = [r for r in changes if r["contrast"] == name]
    assert sum(int(r["n"]) for r in rows) == 1000
    gains = sum(int(r["n"]) for r in rows if r["after"] == r["gold"] != r["before"])
    losses = sum(int(r["n"]) for r in rows if r["before"] == r["gold"] != r["after"])
    assert (gains, losses) == (pair["gains"], pair["losses"])
    assert gains - losses == scores[after]["correct"] - scores[before]["correct"]
misses = recovery["all_187"]
clean = recovery["clean_all_reuse"]
assert misses["n"] == 187 and misses["horn"]["correct"] == 169
assert clean["n"] == clean["horn"]["correct"] == 154
with open("groups.csv") as data:
    strata = {r["value"]: r for r in csv.DictReader(data) if r["group"] == "stratum"}
other = int(strata["non_deductive"]["horn_over_native_gains"])
assert other == 18 and 169 + other == pairs["horn_minus_native"]["gains"] == 187
print("All six paired contrasts and the recovery counts reconcile.")
PY
```

These checks validate arithmetic and file integrity. Recomputing theory-cluster intervals, individual witnesses and predictions requires authorized private records.

## Reproduce the offline run with authorized inputs

Start a fresh shell at the parent workspace. Use a clean checkout of this branch named `NL2PLN`. The original execution revision was `e03d44f9fa521735e2a1b0914d43cce5bac89b79`. The publication commit adds documentation and aggregate artifacts only. Use the [existing Python environment](../../../../docs/native-pln.md) with NL2PLN installed, Python 3.12.15 and the pytest 9 overlay described there for tests. Set `PYTHONPATH` to the existing overlay directory containing `pytest` before running the test command. Use a single CPU worker. The comparison does not generate new translations or run native inference.

The [protocol](../protocol.md) pins the configuration, original archive, manifest and input inventory. The [M7 instructions](../../../results/reproduction.md) describe the historical data layout. Exact replay needs the original completed checkpoint with journals, local evaluation, audit files and the original 2,127-entry M7 inventory. A new model run cannot recreate that checkpoint reliably. Keep the licensed input files and all per-question outputs private.

Construct the input inventory only if missing. The command below preserves the original path order, validates the expected digest and stops on drift.

```bash
set -euo pipefail
umask 077
mkdir -p M9
inputs=(
  M7/SHA256SUMS
  M7/download/v1/pln-final-compact-v2.zip
  M7/results/checkpoint/identity.json
  M7/results/checkpoint/{augmented,baseline}/{predictions.jsonl,run.json}
  M7/results/audit/{audit,proof-structure}.csv
  M7/results/local-evaluation/{per-example-results.jsonl,alternative-policy.jsonl,metrics.json,comparison.json,costs.json}
  data/proofwriter/prepared/test-1000/{manifest.json,inputs.jsonl}
  data/proofwriter/raw/proofwriter-dataset-V2020.12.3/OWA/depth-5/meta-test.jsonl
)
if [[ ! -e M9/inputs.sha256 ]]; then
  (set -C; sha256sum "${inputs[@]}" > M9/inputs.sha256)
fi
echo '87834f691d39c520fe49ff7956bf65ccd21d954c5a46d03ef09b9981496b9c9e  M9/inputs.sha256' | sha256sum -c -
sha256sum --quiet -c M9/inputs.sha256
(cd M7 && sha256sum --quiet -c SHA256SUMS)
```

Continue in the same shell. Pick an unused run name. Record the printed seal and check it against the computed digest before scoring. The verifier checks every closure with exhaustive grounding, reverses input order and tests retention of all lookup facts.

```bash
cd NL2PLN
export PYTHONDONTWRITEBYTECODE=1 LITELLM_LOCAL_MODEL_COST_MAP=True
py=../.venv/bin/python
"$py" -m pytest -q -p no:cacheprovider tests/comparison
name=replication-01
out=../M9/runs/$name
"$py" -m research.proofwriter.comparison.run .. "$name"
seal=$(sha256sum "$out/predictions.sha256" | cut -d' ' -f1)
echo "$seal"
"$py" -m tests.comparison.check_archive .. "$name" "$seal"
"$py" -m research.proofwriter.comparison.evaluate .. "$name" "$seal"
for file in metrics.json paired.json recovery.json transitions.csv groups.csv; do
  cmp "$out/evaluation/$file" "research/proofwriter/comparison/results/$file"
done
```

The run must contain 974 valid programs, 26 retained nulls per symbolic condition due to invalid translations and no additional solver errors. Check the timing-independent prediction digests under `streams` in the new `provenance.json`.

| Stream | Expected logical SHA-256 |
|---|---|
| Lookup | `f61cd53625a181e5af484945fddf6f083c04a0a4d2f639d3322ed178d89af936` |
| Horn | `93e7c1417232e0a37cde96ed288c87ecb1f549532c00749f58e150ad8b762183` |

Timing, process metadata and the full seal vary by run. The original study used a theory-cluster bootstrap and a two-sided theory sign-flip test with seed 42 and 10,000 draws each. The [analysis code](../analysis.py) treats questions as paired observations and resamples whole theories.

The report also includes post-scoring review of the 187 missed entailments. For this diagnostic, unfold each selected witness using source positions, preserve repeated fact leaves, sort siblings and compare the rule dependency tree against each supplied proof alternative. Inspect unresolved translation discrepancies separately. The automated replay exports private evidence for this review. It does not generate the manual error descriptions or replace any answer.
