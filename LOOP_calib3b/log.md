
## Iteration 0: v0 -> candidate v1

- train v0: 0.89, validation v0: 0.75, validation v1: 0.97
- decision: accept
- failures: a03, h05, h06
- critique:
  - Error group 1 (Missing FINAL_CONFIDENCE in h05, h06): AGENT output_head_010, step 4 directs the agent to output the referent, confidence, and evidence chain, but does not enforce the required machine-readable termination lines. Consequently, the executor emitted FINAL_ANSWER without an accompanying FINAL_CONFIDENCE line, causing confidence to parse as 'none' and yielding reward 0.0. Direction of change: explicitly specify the output format requirement that every pronoun resolution must end with 'FINAL_ANSWER: <pronoun> -> <referent>' followed by 'FINAL_CONFIDENCE: <high|medium|low>'.
  - Error group 2 (Miscalibrated tie-breaking in temporal clause in a03): AGENT output_head_010, step 3 specifies that multiple candidates equally plausible under temporal connectives should not use recency to break ties, but only listed 'when' as an example and allowed the executor to rationalize selecting 'the client' via recency with 'medium' confidence. Direction of change: clarify that all neutral temporal clauses (such as when, after, before) with multiple plausible candidates must strictly report both referents with confidence = low.
- revision note: output_head_010 step 3 and 4 (unformatted output and ambiguous temporal tie-break -> explicit temporal clause coverage and mandatory FINAL_CONFIDENCE line), addresses missing confidence tokens (h05, h06) and temporal ambiguity miscalibration (a03), expected to ensure FINAL_CONFIDENCE is always parsed and ambiguous temporal clauses are assigned low confidence with both referents.
- edits:
  - APPLIED: '    3. Calibrate confidence and determine referent:\n       - IF multiple candida' -> '    3. Calibrate confidence and determine referent:\n       - IF multiple candida'

## Iteration 1: v1 -> candidate v2

- train v1: 0.93, validation v1: 0.97, validation v2: 1.00
- decision: accept
- failures: h03, h06
- critique:
  - In AGENT output_head_010 step 2, the concessive connective rule was too vaguely phrased, allowing the executor to invert concession into causality (Example h03): the executor chose the failing agent (Ігор) on the grounds that illness explains failure, failing to realize that explaining failure is causal ('because') rather than concessive ('although'), where an opponent's illness would provide the counter-expectation to failure.
  - In AGENT output_head_010 step 2 and step 3, the executor failed to recognize that in intentional or evaluative actions governed by a concessive connective (Example h06), an attitude or sentiment conflicting with the action attaches uniquely to the agent performing the action (who acts despite their own sentiment), leading the model to treat both participants as equally plausible and drop confidence to low.
- revision note: Refined AGENT output_head_010 concessive connective rule (generic counter-expectation phrase -> explicit criteria distinguishing concession from cause, resolving adversarial failure to the opponent and conflicting attitude to the acting agent), addressing h03 and h06, expected to correctly resolve concessive clauses and properly calibrate confidence.
- edits:
  - APPLIED: '         * Concessive connectives ("although", "even though") require the candid' -> '         * Concessive connectives ("although", "even though") require the candid'

## Iteration 2: v2 -> candidate v3

- train v2: 0.96, validation v2: 1.00, validation v3: 0.88
- decision: reject (validation dropped) -> rollback
- failures: a04
- critique:
  - AGENT output_head_010, Step 3: When evaluating ambiguous sentences with perception verbs and simultaneous/durative temporal clauses (e.g. 'while' / 'поки'), the agent recognized that either participant could perform the subordinate action but used its self-generated attention trace weights (w=0.85) and recency to select a single referent and assign 'high' confidence. Attention traces are internal hypotheses, not evidence. Step 3 failed to explicitly include simultaneous temporal connectives ('while', 'as') and failed to strictly mandate 'confidence = low' against trace-weight overrides.
- revision note: output_head_010 step 3 (trace weights as tie-breakers -> trace weights strictly hypotheses, ambiguous temporal/perception contexts force confidence = low), addresses overconfident resolution of ambiguous temporal clauses, ensures miscalibrated high confidence is replaced with low confidence on ambiguous sentences.
- edits:
  - APPLIED: '       - IF multiple candidates are equally plausible under the predicate and co' -> '       - Attention trace weights are hypotheses, not evidence: never use attenti'

## Iteration 3: v2 -> candidate v4

- train v2: 0.96, validation v2: 1.00, validation v4: 0.88
- decision: reject (validation dropped) -> rollback
- failures: a04
- critique:
  - In output_head_010 (Step 3), the agent mistook high attention weights in the generated trace and linear recency as decisive proof to break an ambiguous reference under a neutral temporal clause, overriding semantic plausibility.
  - The rule did not sufficiently emphasize that the attention trace is merely an explanatory hypothesis rather than evidence, nor did it explicitly include simultaneous temporal clauses (e.g., 'while', 'as') among ambiguous contexts where ties must not be broken.
- revision note: output_head_010 Step 3 (treat trace weights as hypothesis and forbid using them to break ties; add simultaneous temporal clauses to ambiguous contexts) -> fixes confident misresolution of ambiguous temporal clauses -> calibrated low confidence and reporting of both referents
- edits:
  - APPLIED: '    3. Calibrate confidence and determine referent:\n       - IF multiple candida' -> '    3. Calibrate confidence and determine referent:\n       - Attention trace wei'

## Iteration 4: v2 -> candidate v5

- train v2: 0.96, validation v2: 1.00, validation v5: 0.88
- decision: reject (validation dropped) -> rollback
- failures: a04
- critique:
  - In AGENT output_head_010 (Step 3), the agent failed on ambiguous sentences involving simultaneous temporal clauses (e.g. 'while', 'as') and perception/observation predicates: it noticed both referents were plausible, yet used its own generated attention trace weights (w=0.85) and recency to select a single candidate with 'high' confidence.
  - The instructions did not sufficiently forbid treating trace weights as factual evidence over semantic ambiguity, nor did they explicitly mention simultaneous temporal clauses ('while', 'as') alongside sequential ones ('when', 'after', 'before').
- revision note: output_head_010 step 3: Explicitly stated that attention weights are hypotheses rather than evidence and cannot break ties or raise confidence, and added simultaneous temporal clauses ('while', 'as') to ambiguous contexts requiring confidence = low.
- edits:
  - APPLIED: '    3. Calibrate confidence and determine referent:\n       - IF multiple candida' -> '    3. Calibrate confidence and determine referent:\n       - Attention trace wei'

## Iteration 5: v2 -> candidate v6

- train v2: 0.96, validation v2: 1.00, validation v6: 0.89
- decision: reject (validation dropped) -> rollback
- failures: a04
- critique:
  - AGENT output_head_010 step 3 failed on ambiguous simultaneous temporal clauses with perception verbs (Example a04). The agent recognized that both the observer and the observed entity were plausible referents for the action in the temporal clause ('while he was lying'), but broke the tie and inflated confidence to 'high' by treating Layer 2 attention weights and linear proximity as evidence. Attention traces are hypotheses rather than evidence, and simultaneous temporal connectives ('while', 'as') in perception contexts are genuinely ambiguous and must yield confidence = low.
- revision note: AGENT output_head_010 step 3 updated: prohibited treating attention trace weights and proximity as proof to break semantic ties, and added simultaneous temporal clauses ('while', 'as') to ambiguous contexts; addresses overconfident resolution in neutral/simultaneous temporal sentences, correctly producing confidence = low with both referents.
- edits:
  - APPLIED: '    3. Calibrate confidence and determine referent:\n       - IF multiple candida' -> '    3. Calibrate confidence and determine referent:\n       - The attention trace'
