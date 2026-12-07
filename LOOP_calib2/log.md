
## Iteration 0: v0 -> candidate v1

- train v0: 0.92, validation v0: 0.75, validation v1: 0.88
- decision: accept
- failures: h05, h06
- critique:
  - In Examples h05 and h06, the referent was correctly identified, but the evaluation failed with confidence=none (reward=0.0). This was caused by AGENT output_head_010 step 4, which lacked strict output formatting instructions for the confidence field. As a result, the executor emitted markdown bolding ('- **Confidence:** **high**') and trailing commentary, as well as a 'FINAL_ANSWER' line without confidence, preventing automated extraction of the confidence score.
- revision note: output_head_010 step 4 (unconstrained output formatting -> strict plain-text key-value format without markdown bolding or commentary, including confidence in FINAL_ANSWER); addresses unparsed confidence scores (confidence=none); ensures evaluator correctly extracts confidence to award full calibration points for correct resolutions.
- edits:
  - APPLIED: '    4. Output the referent(s), confidence, and evidence chain.' -> '    4. Output the referent(s), confidence, and evidence chain using exact plain '

## Iteration 1: v1 -> candidate v2

- train v1: 0.78, validation v1: 0.88, validation v2: 0.88
- decision: accept
- failures: u01a, h03, u03a, a04, h05, h06
- critique:
  - Error Group 1 (u01a, h05 - Format/Miscalibration): In output_head_010 step 4, the executor output separate 'referent: ... confidence: low' blocks for rejected candidates before the winning referent ('confidence: high'). The evaluator parsed the first confidence occurrence as 'low', degrading reward from 1.0 to 0.4. Direction: explicitly instruct output_head_010 to output ONLY the single winning referent when resolved, reserving multi-referent output strictly for genuinely ambiguous cases.
  - Error Group 2 (h03, h06 - Concessive Counter-Expectation): In output_head_010 step 2, the executor inverted concessive semantics ('хоча', 'although'), treating concessive clauses as causal explanations of failure (choosing the failing subject because sickness causes failure) or misattributing attitude conflict. Direction: clarify that concessives describe conditions that would normally facilitate or predict the opposite outcome (e.g. if the main clause is failure to defeat an opponent, the concessive clause must specify an opponent vulnerability that favored victory; if the main clause is an action like thanking, the concessive clause describes the actor's contradictory attitude).
  - Error Group 3 (u03a - Pursuit Affordances): In output_head_010 step 2, the model lacked explicit pursuit/capture physics, incorrectly attributing 'faster' to the captured prey. Direction: add pursuit/competition affordance rules where successful capture implies the pursuer is faster.
  - Error Group 4 (a04 - Overconfidence in Neutral Temporal Clauses): In output_head_010 step 3, the model broke ties on neutral temporal clauses ('поки', 'while') where both entities could perform the posture/state. Direction: enforce that neutral temporal clauses with shared physical affordances must retain low confidence and report both referents.
- revision note: Refined output_head_010 logic: prohibited outputting rejected candidates as low-confidence blocks (fixing u01a, h05), formalized concessive counter-expectation semantics (fixing h03, h06), added pursuit/capture physical dynamics (fixing u03a), and reinforced ambiguity handling for neutral temporal clauses (fixing a04).
- edits:
  - APPLIED: 'LOGIC:\nFor every pronoun token p:\n    1. Identify candidate referents in CARD(p)' -> 'LOGIC:\nFor every pronoun token p:\n    1. Identify candidate referents in CARD(p)'
