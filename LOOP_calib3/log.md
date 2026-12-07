
## Iteration 0: v0 -> candidate v1

- train v0: 0.88, validation v0: 0.75, validation v1: 0.88
- decision: accept
- failures: a06, h05, h06
- critique:
  - In output_head_010 (Step 3), tie-breaking prohibitions only mention recency/linear order and 'when', failing to prevent the model from treating early attention weights as evidence or using proximity in other neutral temporal clauses (e.g., 'while'), causing false high-confidence resolutions on ambiguous inputs (Example a06).
  - In output_head_010 (Step 4), there is no explicit mandate to emit the single standard FINAL_CONFIDENCE line, causing confident/correct resolutions to score zero due to missing confidence ratings (Examples h05, h06).
- revision note: output_head_010 Steps 3-4 (vague tie-breaking & unformatted output -> explicit prohibition on attention-based tie-breaking in neutral temporal clauses plus mandatory FINAL_CONFIDENCE line), addressing miscalibrated ambiguity (a06) and missing confidence evaluations (h05, h06), ensuring correctly calibrated low-confidence outputs on ambiguities and reliable parsing of final confidence.
- edits:
  - APPLIED: '    3. Calibrate confidence and determine referent:\n       - IF multiple candida' -> '    3. Calibrate confidence and determine referent:\n       - The attention trace'
