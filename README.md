# AgentFlow-Transformer

## An Explainable Transformer Programmed Without Code

*Author: Denis Goncharov (Денис Гончаров). Individual assignment for D. V. Lande: "write a Transformer in no-code programming".*

> **Control experiments (December 2026):** see [EXPERIMENTS.md](EXPERIMENTS.md) — AFT vs baselines, causal effect of the attention trace, self-improvement on unseen examples, head and depth ablations.
>
> **Week of 11–17 Dec 2026:** see [EXPERIMENTS-2.md](EXPERIMENTS-2.md) (Ukrainian) — does AFT beat a plain multi-agent system on faithfulness of the trace, visibility of errors, or learnability by text edits? Short answer: no; a multi-agent system with one verifier agent matches AFT's robustness to corrupted intermediate steps at about a third of the cost. E4/E5 by Nikita.

**AgentFlow-Transformer (AFT)** expresses the Transformer neural architecture — tokens, embeddings, positional encoding, multi-head self-attention, feed-forward transformation, residual connections, normalization and stacked layers — as a **structured no-code multi-agent procedure** in the AgentFlow style. The procedure is executed by a Large Language Model acting as its interpreter.

AFT does not reproduce the numbers of a neural network. It reproduces its **information flow**, and makes every step readable:

- each token is an explicit *representation card* instead of an opaque vector;
- each attention head is an agent with its own role;
- each attention weight is stated and justified;
- information moves between tokens **only** through recorded attention, which an auditor agent verifies.

The project has two parts:

1. **Architecture** — the [Agentic Prompt](PROMPTS/AgenticPrompt): a 2-layer, 3-head Transformer encoder for reference resolution.
2. **Learning** — the [Self-Improving Prompt](PROMPTS/SelfImprovingPrompt): the program improves *itself* from its errors, external data and human feedback. The text of the program plays the role of weights; revising the program plays the role of training.

> **AFT does not program the answer. It programs the Transformer computation that produces the answer — and the procedure by which that computation improves.**

---

## Concept

```mermaid
flowchart LR
    T[Task] --> PP[Primary Prompt]
    PP --> AFT[AFT meta-prompt]
    AFT --> AP[Agentic Prompt<br/>Transformer program]
    AP --> LLM[LLM as interpreter]
    LLM --> R[Result + Attention Trace]
    R --> E[Evaluation]
    H((Human anchor)) -->|new data, verdicts| E
    E -->|textual critique| ED[Prompt editor]
    ED -->|revised program| AP
```

The upper path is the **forward pass**. The lower loop is **learning**: the program, not the result, is corrected.

### Inside the Agentic Prompt

```mermaid
flowchart TB
    S[Input sentence] --> TOK[tokenizer]
    TOK --> EMB[embedder<br/>representation cards + positions]
    EMB --> L{{Layer loop ×2}}
    subgraph LAYER[One layer]
        direction TB
        H1[syntax_head] & H2[coreference_head] & H3[semantic_head] --> AGG[head_aggregator]
        AGG --> FFN[ffn — per token]
        FFN --> NORM[normalizer — card budget]
        NORM --> AUD[trace_auditor — leakage check]
    end
    L --> LAYER
    AUD -->|leakage: recompute| LAYER
    AUD --> OUT[output_head]
    OUT --> RES[Referent + confidence + evidence chain]
```

| Transformer | AFT |
|---|---|
| Embedding vector | Representation card with named dimensions |
| Attention head | Agent with a role (syntax / coreference / semantics) |
| Q, K, V | What a token needs / offers / transmits |
| Softmax | Deterministic normalization of justified scores |
| Multi-head attention | `START_PARALLEL` over head agents |
| Residual connection | Updates are appended, never overwrite |
| Layer normalization | Card size budget |
| Layers | `LOOP` |
| Weights | Head policies and rules written in the prompt |
| Training | Self-improvement loop |

Full description: [FRAMEWORK](FRAMEWORK/README.md).

---

## Repository Structure

```text
FRAMEWORK/README.md          framework description
PROMPTS/PrimaryPrompt        the task in one sentence
PROMPTS/AgenticPrompt        the Transformer program
PROMPTS/SelfImprovingPrompt  the learning loop
EXAMPLES/                    test sentences with gold answers
RUNS/                        full execution traces (4 interpreters) + RESULTS.md
LOOP_untrained/, LOOP_gw/     self-improvement runs: program versions, critiques, learning curves
LOOP_e3_*/                   same self-improvement loop for AFT v0 and a stepwise prompt (EXPERIMENTS-2, G3)
RUNS/E, RUNS/E_claude        control experiments: answers, metrics.jsonl, SUMMARY.md
tools/                       runner and evaluation scripts (orchestration only)
```

The scripts in `tools/` only send the program to an LLM and count results. The Transformer itself contains no code.

---

## Experiments

### Test material

Winograd schemas — sentence pairs that differ in one word, where the referent of a pronoun flips. Resolving them requires attention to the right entity *and* to meaning:

> The trophy doesn't fit into the suitcase because **it** is too **big** → trophy
> The trophy doesn't fit into the suitcase because **it** is too **small** → suitcase

Three sets:

- **classic** — 8 well-known English schemas (risk: models may remember them);
- **new** — 12 original Ukrainian and Russian schemas written for this project, with both candidates of the same grammatical gender so that grammar alone cannot decide;
- **ambiguous** — 6 sentences where both referents are genuinely plausible; the correct behaviour is to report low confidence and both candidates.

### Interpreters

The same program, unchanged, executed by four different LLMs, each in a clean context that contains only the program and the sentence:

- **Gemini 4 Neon** and **Claude Sonnet 5.5** — via Antigravity CLI;
- **Gemini 3.8 Flash** — a fast cloud model, via a local OpenAI-compatible model gateway;
- **Gemma 4 26B-A4B** — a small open model running locally on a home PC (4B active parameters, 4-bit quantised).

### Results: forward pass

| Set | Gemini Neon | Claude Sonnet | Gemini Flash | Gemma local | Leakage |
|---|---|---|---|---|---|
| classic (8) | 8/8 | 8/8 | 8/8 | 4/8 strict (6/8 lenient) | 0 |
| new uk/ru (12) | 12/12 | 12/12 | 12/12 | 12/12 | 0 |
| hard (6) | 6/6 | — | 6/6 | 6/6 | 0 |

*Strict* counts only a single correct referent; *lenient* also accepts answers that list both candidates with low confidence. The weakest interpreter (Gemma) is the one that most often says "I am not sure" — it lowers its confidence instead of guessing.

### Layer-by-layer disambiguation

The traces show the characteristic behaviour of a Transformer. In *"The trophy doesn't fit into the suitcase because it is too small"*:

- **Layer 1** — the coreference head sees only grammatical features: `it → trophy 0.50, suitcase 0.50`. The semantic head links `it` to the property `small`.
- **Layer 2** — the cards now carry the transmitted meaning (*small*, *container*, *doesn't fit*), and coreference attention shifts to `suitcase`.

The answer is derived from the attention trace, and the trace explains it.

### Interpreter differences

The program is portable, but interpreters behave differently: Claude writes compact sparse attention lists and reports *medium* confidence with explicit alternatives; Gemini writes full attention matrices and reports *high* confidence almost everywhere, including cases decided by a single semantic signal. This difference in **calibration** became the learning signal for the self-improvement loop.

### Results: learning

The learning loop starts from an **untrained** program: three identical, anonymous attention heads and an output agent with no rule for ambiguity. Training examples come from the *new*, *hard* and *ambiguous* sets; a separate validation split decides whether an edit is kept. The classic English set is **not** used in training at all.

**Run 1 — Gemini Neon executes, Gemini Carbon edits the program**

| Iteration | Version | Train | Validation | Decision |
|---|---|---|---|---|
| 0 | v0 (untrained) | 0.92 | 0.75 | edit accepted (candidate val 1.00) |
| 1 | v1 | 0.92 | 1.00 | edit accepted |
| 2 | v2 | 1.00 | 1.00 | stop — no training errors |

The first accepted edit rewrote the output agent: separate *hard* constraints (morphology, syntax, causal fit) from *soft* preferences (recency, topic), and report both candidates with low confidence when hard constraints do not decide.

**Run 2 — free models: local Gemma executes, Gemini Flash edits**

| Iteration | Version | Train | Validation | Decision |
|---|---|---|---|---|
| 0 | v0 (untrained) | 0.75 | 0.92 | accepted v1 |
| 1 | v1 | 0.67 | 0.92 | accepted v2 |
| 2 | v2 | 0.83 | 0.92 | accepted v3 |
| 3 | v3 | 0.92 | 0.92 | **v4 rejected (validation 0.83) → rollback** |
| 4 | v3 | 0.92 | 0.92 | accepted v5 (validation 1.00) |

The rollback in iteration 3 is the safety mechanism at work: an edit that helped on training data but hurt validation was discarded automatically.

**Generalisation — the classic English set, never seen in training (Gemma)**

| Program | Correct (strict) |
|---|---|
| v0 — untrained | 5/8 |
| v5 — learned on Ukrainian/Russian examples | **7/8** |

Edits learned on one language and one set of sentences improved results on another — the program learned a procedure, not the answers. The remaining error (w03b) is made with *high* confidence, so calibration is the next learning target.

All program versions, critiques and edits are stored in `LOOP_untrained/` (run 1) and `LOOP_gw/` (run 2).

---

## Limitations

- AFT reproduces the information flow of a Transformer, not its numerical computation. A numeric mode (agents generate code for softmax) is described in the framework but not implemented.
- The interpreter is itself a Transformer with global knowledge. The information-flow discipline and leakage audit restrict and expose its use, but cannot fully exclude it.
- Small test sets; results demonstrate the method, not statistical performance.
- Controlled comparisons (EXPERIMENTS-2.md) found no advantage of AFT over a multi-agent system with a verifier on this task; AFT costs 3–6× more tokens.
- Cost grows quadratically with sentence length, as in a real Transformer.

---

## Relation to AgentFlow

AFT is built on the AgentFlow approach to no-code programming of agentic procedures (logical primitives `Condition`, `Loop`, `Function`, `Label`, `Goto`; agents defined by `ROLE`, `STATE`, `LOGIC`, `COMMUNICATION`) and follows the structure of AgentFlowLaw and related frameworks by D. Lande.

**AFT = AgentFlow + Token Representations + Attention Protocol + Layer Loop + Information-Flow Discipline + Self-Improvement**
