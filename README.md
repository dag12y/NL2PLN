# NL2PeTTaChainer

NL2PeTTaChainer is a headless natural-language compiler for the independently
deployed [PeTTaChainer](https://github.com/rTreutlein/PeTTaChainer) reasoning
server. It translates statements and questions into a conservative, validated
Horn-PLN subset and never executes generated model text.

## Offline ProofWriter comparison · M9

[Read the research handover](research/proofwriter/comparison/results/README.md) · [PDF](research/proofwriter/comparison/results/report.pdf) · [Reproduce the analysis](research/proofwriter/comparison/results/reproduction.md)

M9 revisited the 1,000 previously evaluated M7 questions. It kept both
original scores and ran two offline methods on the same saved translations.
All three symbolic conditions counted the 26 invalid translations as errors.

| Condition | Accuracy | Macro F1 | Answer coverage |
|---|---:|---:|---:|
| Bare Qwen3-8B | 56.8% | 52.96% | 100% |
| Direct fact lookup | 51.0% | 40.20% | 97.4% |
| Native PeTTaChainer PLN | 76.8% | 78.45% | 95.6% |
| Signed Horn forward chaining | **95.5%** | **96.91%** | 97.4% |

Applying rules added 445 correct answers over lookup. Compared with native
PLN, Horn gained **187** and lost none. It recovered **169 of 187 incorrect
bounded Unknowns** and answered all **18 native abstentions** correctly.
The 169 recoveries include **all 154 structurally clean misses where every
listed proof reused evidence**.

ProofWriter uses categorical labels. The study reused a previously examined
sample and a single translation run. Its results do not establish general
superiority over probabilistic PLN. The structural audit cannot guarantee
semantic correctness or identify why native search missed each proof.

## Independent ProofWriter evaluation

On 1,000 held-out questions from 614 theories, **Qwen3-8B with NL2PLN and
native PLN scored 76.8%, compared with 56.8% for bare Qwen3-8B**. The paired
gain was 20.0 percentage points (95% theory-cluster bootstrap interval
+16.39 to +23.56). Macro F1 rose from 52.96% to 78.45%.

Both conditions used the same ordered ProofWriter OWA depth-5 test sample,
FP16 checkpoint, disabled thinking and one model call per question. The
augmented system translated the premises and question into signed logic,
compiled them deterministically, and queried native PeTTaChainer for both
polarities. All 44 null answers counted as incorrect.

**Limitations.** The augmented system scored 366/397 when at least one
annotated proof avoided reusing a fact, but only 1/171 when every annotated
proof reused one. Its command took 49.7 times as long. The comparison
measures the whole pipeline, including a longer generation budget. It cannot
isolate the effect of PLN alone.

- Read the [PDF](research/results/report.pdf) or [Markdown report](research/results/report.md).
- Inspect the [aggregate results and failure analysis](research/results/README.md).
- To reproduce the experiment, follow the [frozen M7 instructions](research/results/reproduction.md).
  Use an authorized private copy of the [final notebook](research/proofwriter/final/proofwriter-final.ipynb).
  The service credentials described below are unnecessary for this benchmark.

## Reliability architecture

The production path is deliberately different from direct text generation:

```text
natural language
    -> typed semantic AST from the configured model
    -> deterministic namespace and proof-id assignment
    -> deterministic PeTTa source compiler
    -> local security/grammar validator
    -> optional one-shot repair using validator feedback
    -> API response
```

The model cannot choose executable operators or emit raw MeTTa. The compiler
supports ground facts, Horn rules written in PeTTaChainer's direct
`(Implication antecedent consequent)` form where a conjunctive side is an
explicit `And`, bounded `STV` values, typed terms, and one atom per query. Constructs outside
`pettachainer.horn.v1` are rejected instead of approximated silently.
When `context.predicates` is non-empty it is a strict ontology allowlist, not a
suggestion; an out-of-vocabulary model result is rejected and repaired once.

This design follows the AST-guided generation results reported by
[NL2LOGIC](https://arxiv.org/abs/2602.13237), the solver-feedback refinement
pattern in [Logic-LM](https://arxiv.org/abs/2305.12295), neurosymbolic separation
in [LINC](https://arxiv.org/abs/2310.15164), and constrained-output work such as
[Outlines](https://github.com/dottxt-ai/outlines) and
[llguidance](https://github.com/guidance-ai/llguidance). The gold-corpus roadmap
uses resources such as [FOLIO](https://github.com/Yale-LILY/FOLIO) while keeping
PeTTa semantics as the final executable contract.

## Deployment readiness

The typed AST, compiler, validation, repair, authentication, request limits, and
container hardening are suitable for the supported `pettachainer.horn.v1`
contract. Before deploying a release, run the tests and one authenticated
`/v1/translate` request against the configured Bedrock model. `/health` checks
the process and `/ready` checks configuration; neither endpoint invokes Bedrock.

The current package version is `0.2.0`. Publish and deploy an image tagged
`0.2.0` rather than reusing the older `0.1.0` release tag.

## Configuration

Copy `.env.example` to `.env`.

### Mandatory

| Variable | Recommended value | Purpose |
| --- | --- | --- |
| `NL2PC_BEDROCK_MODEL_ID` | `deepseek.v3.2` | Bedrock model used for typed translation. |
| `NL2PC_API_KEYS` | `pettachainer:GENERATED_SECRET` | Comma-separated `owner:secret` allowlist. Every secret must contain at least 32 characters. |
| `NL2PC_ALLOWED_HOSTS` | `localhost,127.0.0.1,nl2pln` | Accepted HTTP hostnames. Add the production service DNS name when it differs. |
| `AWS_REGION` | `us-east-1` | Region in which DeepSeek V3.2 is available. |

The runtime also needs AWS credentials with permission to invoke the selected
Bedrock model. Use an ECS task role, EC2 instance role, or another standard AWS
credential provider in production. Static access keys are only needed for local
Docker when no role or AWS profile is available.

Generate a secret, for example:

```bash
openssl rand -hex 32
```

Use that same secret on the two sides of the connection:

```dotenv
# NL2PLN environment
NL2PC_API_KEYS=pettachainer:SAME_GENERATED_SECRET

# PeTTaChainer environment
PETTACHAINER_NL2PLN_URL=http://nl2pln:8080
PETTACHAINER_NL2PLN_API_TOKEN=SAME_GENERATED_SECRET
```

PeTTaChainer sends only the secret:

```http
Authorization: Bearer SAME_GENERATED_SECRET
```

### Optional

| Variable | Default | Purpose |
| --- | ---: | --- |
| `NL2PC_ENVIRONMENT` | `production` | Use `test` only in automated tests. |
| `NL2PC_EXPOSE_DOCS` | `false` | Exposes OpenAPI and Swagger UI when enabled. |
| `NL2PC_TEMPERATURE` | `0` | Model sampling temperature. |
| `NL2PC_MAX_OUTPUT_TOKENS` | `4096` | Maximum generated tokens. |
| `NL2PC_PROVIDER_RETRIES` | `1` | Model-provider retries. |
| `NL2PC_REPAIR_ATTEMPTS` | `1` | Validator-feedback repair attempts. |
| `NL2PC_REQUEST_TIMEOUT_SECONDS` | `45` | Translation request deadline. The image supports the Mindplex override of `110`; keep custom values below the image's 120-second worker timeout and the caller and ingress timeouts. |
| `NL2PC_MAX_CONCURRENT_REQUESTS` | `2` | Concurrent translations per container. |
| `NL2PC_REQUESTS_PER_MINUTE` | `30` | Per-owner, per-container request limit. Enforce a shared limit at the gateway when running multiple replicas. |
| `NL2PC_MAX_REQUEST_BYTES` | `262144` | Maximum HTTP request body size. |
| `NL2PC_MAX_TOTAL_INPUT_CHARS` | `100000` | Combined input-character limit. |
| `NL2PC_CACHE_ENTRIES` | `512` | In-memory exact-request cache capacity; `0` disables it. |
| `NL2PC_CACHE_TTL_SECONDS` | `86400` | In-memory cache lifetime; `0` disables caching. |
| `AWS_ACCESS_KEY_ID` | unset | Local AWS credential only. |
| `AWS_SECRET_ACCESS_KEY` | unset | Local AWS credential only. |
| `AWS_SESSION_TOKEN` | unset | Required only for temporary local credentials. |

## Run with Docker

```bash
cp .env.example .env
docker compose up --build
```

The API listens on `http://127.0.0.1:8080`.

Verify process and configuration readiness:

```bash
curl -fsS http://127.0.0.1:8080/health
curl -fsS http://127.0.0.1:8080/ready
```

Then run the authenticated translation below. That final request is the check
that AWS credentials, model access, networking, and structured output all work.

## Translate

```bash
curl -sS http://127.0.0.1:8080/v1/translate \
  -H 'Authorization: Bearer YOUR_SECRET' \
  -H 'Content-Type: application/json' \
  -d '{
    "namespace": "example",
    "sentences": [
      "Fido is a dog.",
      "If something is a dog, it is an animal."
    ],
    "queries": ["What type of thing is Fido?"],
    "require_query_support": true,
    "context": {
      "predicate_schema": [
        {"name": "type", "arity": 2, "description": "entity, then category"}
      ]
    }
  }'
```

`predicate_schema` is a strict vocabulary and arity contract. Set
`require_query_support` when the translated sentences are intended to prove the
translated query; the service will repair or reject disconnected translations.

Each returned statement includes a deterministic proof ID and SHA-256
idempotency key suitable for PeTTaChainer's bulk ingestion endpoint. The service
does not write to a knowledge base; the caller controls that operation.

## Validate without invoking a model

```bash
curl -sS http://127.0.0.1:8080/v1/validate \
  -H 'Authorization: Bearer YOUR_SECRET' \
  -H 'Content-Type: application/json' \
  -d '{
    "kind": "statement",
    "source": "(: dog-fido (type Fido dog) (STV 1 1))"
  }'
```

## Benchmarking

Start with the [end-to-end workflow and offline evaluation guide](docs/evaluation.md).
Use the same verified manifest for both conditions and keep run outputs outside Git.

The [ProofWriter guide](docs/proofwriter.md) covers dataset verification,
the local OWA adapter and reproducible sample manifests. The
[bare baseline guide](docs/baseline.md) covers unscored chat inference,
strict answer parsing, resumption and private GPU setup.
The [native PLN benchmark guide](docs/augmented.md) covers signed translation,
paired native queries, proof interpretation and resumable execution.

## Development and training

Production code lives in `src/nl2pettachainer`. The older DSPy optimization
experiments remain in `src/nl2pln.py`, `src/simba.py`, and `src/gepa_opt.py` and
are intentionally excluded from the runtime package.

For native inference with the sibling PeTTaChainer checkout, follow the
[shared environment and native PLN test guide](docs/native-pln.md). It uses
a temporary pytest overlay. The commands below use a project-local environment.

```bash
uv sync --extra dev
uv run pytest -q
```

Training dependencies are isolated behind `uv sync --extra training`. A model
artifact is not promoted to production until it passes contract validation,
PeTTaChainer policy compatibility, proof/no-proof gold cases, adversarial input,
determinism, and cost/latency gates.
