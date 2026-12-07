# AgentFlow-Transformer (AFT)

## A No-Code Framework for Programming the Transformer Architecture as an Agentic Procedure

**Version 0.1 (draft)**

------------------------------------------------------------------------

## 1. Purpose and Scope

AgentFlow-Transformer (AFT) is an extension of the AgentFlow framework that expresses the **Transformer neural architecture** — tokenization, embeddings, positional encoding, multi-head self-attention, feed-forward transformation, residual connections, normalization, stacked layers and an output head — as a **structured no-code multi-agent procedure** executed by a Large Language Model.

AFT does not train or run a numerical neural network. Instead, it reproduces the **information flow** of a Transformer in an explicit, inspectable form:

- every token is represented by an explicit *representation card* instead of an opaque vector;
- every attention head is a specialized agent with its own role;
- every attention weight is stated, justified and traceable;
- every layer is an iteration that enriches token representations only through attention and feed-forward steps.

The result is an **explainable Transformer**: the same computational pattern, but every intermediate state can be read, checked and challenged by a human.

AFT has two parts:

1. **Architecture (forward pass)** — the Agentic Prompt that executes a Transformer over an input sequence.
2. **Learning (self-improvement loop)** — a meta-procedure that improves the Agentic Prompt itself from results, external data and human feedback, playing the role that gradient descent plays for neural weights.

------------------------------------------------------------------------

## 2. General Concept

AFT is not a programming language in the traditional sense. The program is a structured natural-language description of the Transformer computation, and the LLM is both the execution environment and the interpreter.

The transformation can be written as:

**P_T = F_AFT(X, A, H, R, O)**

where:

- **X** — input sequence (Input);
- **A** — architecture hyperparameters: mode, number of layers, set of heads (Architecture);
- **H** — head policies: what each head looks for and offers (Heads);
- **R** — rules of information flow and verification (Rules);
- **O** — required output: next token, label, resolved references, attention maps (Output);
- **F_AFT** — the AgentFlow-Transformer framework;
- **P_T** — the generated no-code Transformer procedure.

The full processing chain:

``` text
Task → Primary Prompt → AFT (meta-prompt) → Agentic Prompt (Transformer program) → LLM → Result + Attention Trace
```

------------------------------------------------------------------------

## 3. Relationship to AgentFlow

AFT inherits the AgentFlow logical primitives:

``` text
Condition
Loop
Function
Label
Goto
```

and the AgentFlow agent model:

``` text
ROLE
STATE
LOGIC
COMMUNICATION
```

AFT adds Transformer-specific components:

``` text
TOKEN
REPRESENTATION_CARD
POSITION
QUERY / KEY / VALUE
ATTENTION_SCORE
ATTENTION_WEIGHT
MASK
RESIDUAL
NORMALIZATION
LAYER
OUTPUT_HEAD
ATTENTION_TRACE
```

Conceptually:

**AFT = AgentFlow + Token Representations + Attention Protocol + Layer Loop + Information-Flow Discipline + Attention Trace**

------------------------------------------------------------------------

## 4. Component Mapping

| Transformer component | AFT realization |
|---|---|
| Tokenization | `tokenizer` agent splits input into tokens with positions |
| Embedding | `embedder` agent creates a *representation card* for each token |
| Positional encoding | `POSITION` field and neighbourhood information in the card |
| Self-attention head | specialized `head` agent with a ROLE (e.g. syntax, coreference, semantics) |
| Query / Key / Value | per token: what it needs (Q), what it offers (K), what it transmits (V) — formulated by the head according to its role |
| Attention scores | head assigns score `s_ij ∈ [0, 10]` with a one-line justification |
| Softmax | deterministic normalization rule (Section 6.3) |
| Masking | `ENCODER` (bidirectional) or `DECODER` (causal: token i sees only j ≤ i) |
| Multi-head attention | `START_PARALLEL` over head agents |
| Concatenation + projection | `head_aggregator` merges head outputs into one update per token |
| Feed-forward network | `ffn` agent enriches each token **independently** with inferences from its own card |
| Residual connection | update is *added* to the card; original content is never erased |
| Layer normalization | `normalizer` compresses each card back to a fixed size budget |
| Stacked layers | `LOOP layer = 1..N_LAYERS` |
| Output head | `output_head` produces the task result from final cards |
| Interpretability | `trace_auditor` assembles attention maps and checks information flow |

------------------------------------------------------------------------

## 5. Token Representation Card

A neural Transformer represents each token as a dense vector. AFT replaces it with a **representation card** — a vector with *named* dimensions:

``` text
CARD(token_i):
  TOKEN:      surface form
  POSITION:   i
  LEXICAL:    base meaning of the token
  FEATURES:   part of speech, morphology (gender, number, case, tense)
  SEMANTIC:   semantic class (person, object, action, property, ...)
  CONTEXT:    information received from other tokens through attention
              (each item tagged with source token and layer)
  INFERRED:   conclusions added by the feed-forward step
```

Cards have a **size budget** (e.g. at most 8 items in `CONTEXT` and 4 in `INFERRED`). This budget is the analogue of the fixed vector dimension and forces normalization to keep only the most relevant information.

------------------------------------------------------------------------

## 6. Attention Protocol

### 6.1 Head roles

Each head agent has a role that defines *what it attends to*. A default set of three heads:

- `syntax_head` — grammatical dependencies (subject–verb, adjective–noun, preposition–object);
- `coreference_head` — what pronouns and repeated mentions refer to;
- `semantic_head` — meaning relations (cause–effect, part–whole, property–object, plausibility).

### 6.2 Query, Key, Value

For every token i, a head formulates according to its role:

- **QUERY_i** — what information token i needs;
- **KEY_j** — what token j can offer;
- **VALUE_j** — the concrete information token j transmits if attended.

### 6.3 Scores and weights

For every allowed pair (i, j) the head assigns an integer score `s_ij ∈ [0, 10]` (match between QUERY_i and KEY_j) with a one-line justification.

Weights are obtained by a deterministic normalization (softmax analogue):

``` text
w_ij = s_ij / Σ_k s_ik      (if Σ_k s_ik = 0, token i attends to itself: w_ii = 1)
```

rounded to two decimals. Only pairs with `w_ij ≥ 0.15` transmit their VALUE (top-k sparsification).

In **numeric mode** (Section 9) scores and weights are computed by generated code with a true softmax.

### 6.4 Head output

The head output for token i is the list of transmitted VALUEs with their weights and sources:

``` text
HEAD_OUT(head, i) = [(VALUE_j, w_ij, source=j), ...]
```

------------------------------------------------------------------------

## 7. Information-Flow Discipline

This is the central requirement that makes the procedure a Transformer rather than free-form LLM reasoning.

The executing LLM reads the whole input at once and "knows" everything. A Transformer token does not: it knows only what it received through attention. AFT therefore enforces:

1. **Locality.** Information about token j may enter the card of token i **only** through an attention transmission recorded in the trace.
2. **Masking.** In `DECODER` mode no information from j > i may be used for token i.
3. **Independence of FFN.** The feed-forward step works on one card at a time and may not read other cards.
4. **Residual preservation.** Updates are appended; earlier card content is not deleted except by normalization.
5. **Traceability.** Every item in `CONTEXT` carries `source token` and `layer`.

The `trace_auditor` verifies these rules after each layer. A violation (information without a recorded source) is reported as **LEAKAGE** and the layer is recomputed.

------------------------------------------------------------------------

## 8. Learning: the Self-Improvement Loop

A neural Transformer learns by changing weights. In AFT the "weights" are the **head policies, FFN rules and normalization rules written inside the Agentic Prompt**. Learning therefore means **rewriting the prompt itself, not the result**:

``` text
Neural Transformer:  forward pass → output → loss → backpropagation → weight update → repeat
AFT:                 execute prompt → result → evaluation + new data → prompt revision → repeat
```

| Neural training | AFT self-improvement |
|---|---|
| Weights | Head policies, FFN rules, normalization rules (text) |
| Forward pass | Execution of the Agentic Prompt |
| Loss | Errors on a control set with known answers |
| Gradient | Textual critique: which rule caused which error and how to change it |
| Optimizer step | Revision of the prompt by a `prompt_editor` agent |
| Validation set | Held-out examples never used for revision |
| Early stopping / rollback | Revision is rejected if validation quality drops |
| Data augmentation | New examples and data supplied by the human expert |

The human expert is the **anchor** of the loop: only the human changes the evaluation criteria and global rules; the loop may change head policies and rules of computation.

The loop is defined in `PROMPTS/SelfImprovingPrompt`.

------------------------------------------------------------------------

## 9. Symbolic and Numeric Modes

- **Symbolic mode (default).** Scores are justified integer judgements; normalization is the simple rule of Section 6.3. Maximal explainability; arithmetic is trivial enough for an LLM.
- **Numeric mode (optional).** Following the AgentFlow cycle `GENERATE → TEST → EXECUTE → VERIFY → INTEGRATE`, agents generate code that computes softmax and weighted sums over numeric scores. No code is written by the human, so the procedure stays no-code.

------------------------------------------------------------------------

## 10. Verification

A procedure claiming to be a Transformer should be checked on tasks with known answers where attention is essential. AFT uses **Winograd schemas** as the default control set: sentence pairs differing in one word where the referent of a pronoun changes, e.g.

> The trophy doesn't fit into the suitcase because **it** is too **big**. → it = trophy
> The trophy doesn't fit into the suitcase because **it** is too **small**. → it = suitcase

Correct resolution requires the coreference head to attend to the right noun and the semantic head to bring in the property relation. The attention trace shows *why* the answer was produced.

Metrics:

- task accuracy on the control set;
- number of LEAKAGE violations;
- agreement of head attention with expected dependencies;
- improvement of accuracy across self-improvement iterations.

------------------------------------------------------------------------

## 11. Limitations

- AFT reproduces the information flow of a Transformer, not its numerical behaviour or learned knowledge.
- The executing LLM is itself a Transformer; information-flow discipline restricts but cannot fully eliminate its global knowledge. LEAKAGE checks make such cases visible.
- Cost grows quadratically with sequence length, as in a real Transformer; AFT is intended for short sequences (up to ~12 tokens).
- Self-improvement is bounded by the quality of evaluation: without held-out validation and a human anchor the loop can overfit to the control set.
