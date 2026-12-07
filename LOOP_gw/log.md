
## Iteration 0: v0 -> candidate v1

- train v0: 0.75, validation v0: 0.92, validation v1: 0.92
- decision: accept
- failures: u02a, a01, h01
- critique:
  - In u02a, output_head_010 lacks resolution criteria for discourse and causal coherence (e.g. clause connectives and thematic roles), causing it to resolve the pronoun to the nearest grammatical match rather than the causally coherent antecedent.
  - In a01, output_head_010 lacks explicit calibration logic for genuinely ambiguous sentences; when two candidates are equally plausible without distinguishing semantic or discourse constraints, it arbitrarily picks one with medium confidence instead of reporting both with low confidence.
  - In h01, output_head_010 lacks guidance on grammatical gender versus animacy and fails to prioritize predicate selectional restrictions (properties applicable only to specific semantic types), resulting in false ambiguity and an underconfident split decision.
- revision note: Updated AGENT output_head_010 LOGIC from generic selection to a 4-step decision procedure (candidate filtering by grammatical agreement, evaluation via selectional restrictions and discourse/causal coherence, and strict calibration rule for genuine ambiguity). Addresses error groups u02a, a01, and h01 by ensuring ambiguous contexts produce low confidence with both referents, while selectional restrictions and causal relations properly disambiguate referents with high confidence.
- edits:
  - APPLIED: 'LOGIC:\nFor every pronoun token p:\n    choose its referent from CARD(p);\n    repo' -> 'LOGIC:\nFor every pronoun token p:\n    1. Identify candidate referents in CARD(p)'

## Iteration 1: v1 -> candidate v2

- train v1: 0.67, validation v1: 0.92, validation v2: 0.92
- decision: accept
- failures: u01a, u02a, a01, h03
- critique:
  - Group 1 (Physical and Pragmatic Affordances - u01a, u02a): In output_head_010 (step 2), selectional restrictions and causal coherence lacked explicit criteria for physical relations (containment constraints: container vs contained item) and thematic roles in transactions (lender/donor possesses surplus, recipient possesses need). This led the executor to invert causal attribution.
  - Group 2 (Connective Semantics - h03): In output_head_010 (step 2), discourse coherence did not distinguish causal connectives (explaining an outcome) from concessive connectives (expressing counter-expectation). Under concessive 'хоча' (although), an illness is counter-expectational only if attributed to the winner, not the loser.
  - Group 3 (Calibration on Ambiguous Sentences - a01): In output_head_010 (step 3), confidence calibration lacked explicit instructions to prevent using linear position, recency, or perceptual focus to break ties in neutral temporal clauses ('when', 'while'), resulting in spurious resolution of genuinely ambiguous sentences.
- revision note: output_head_010 steps 2-3 (generic selectional/causal coherence -> explicit physical affordances, transactional roles, causal vs concessive connective logic, and strict ambiguity handling for neutral temporal clauses), addressing u01a, u02a, h03, and a01, ensuring correct causal/concessive resolution and proper low-confidence reporting for ambiguous contexts.
- edits:
  - APPLIED: "    2. Evaluate candidates against the pronoun's governing predicate and context" -> "    2. Evaluate candidates against the pronoun's governing predicate and context"

## Iteration 2: v2 -> candidate v3

- train v2: 0.83, validation v2: 0.92, validation v3: 0.92
- decision: accept
- failures: u01a, h03
- critique:
  - In AGENT output_head_010 (Step 2, affordances & connectives), the logic for containment affordances is under-specified regarding which entity prevents containment when 'too big' vs 'too small' (an object not fitting because it is too big applies to the contained object, not the container).
  - In AGENT output_head_010 (Step 2, concessive connectives), the rule does not explicitly contrast concessive relations against causal explanations of failure, leading the agent to invert concessive expectations (e.g. confusing an opposing factor with a causal explanation of negative outcomes).
- revision note: Clarified containment affordances (contained object too large vs container too small) and concessive counter-expectation semantics in AGENT output_head_010 Step 2; addresses inverted containment assignments (u01a) and concessive role inversions (h03); expected effect is correct assignment of properties to contained items and proper counter-expectation tracking in concessive clauses.
- edits:
  - APPLIED: '       - Apply selectional restrictions and physical/thematic affordances: verif' -> '       - Apply selectional restrictions and physical/thematic affordances: verif'

## Iteration 3: v3 -> candidate v4

- train v3: 0.92, validation v3: 0.92, validation v4: 0.83
- decision: reject (validation dropped) -> rollback
- failures: u02a
- critique:
  - In Example u02a, AGENT output_head_010 (LOGIC step 2) correctly recognized the transactional affordance that the entity with surplus is the source who lends, but failed to ground candidates in their grammatical case and syntactic roles (nominative subject vs dative indirect object). Consequently, it erroneously assigned the source/lender role to the recipient object instead of the subject. The participant role requirement rule needs to explicitly mandate mapping grammatical case and syntactic roles (subject vs object/dative) to thematic roles (source vs recipient).
- revision note: changed output_head_010 step 2 participant role requirement (abstract surplus/need pairing -> explicit syntactic and case mapping to thematic roles), addressed transactional referent misassignment (Example u02a), expected effect: prevents confusing subject and dative/object referents when resolving causal clauses involving transfer verbs.
- edits:
  - APPLIED: '       - Apply selectional restrictions and physical/thematic affordances: verif' -> '       - Apply selectional restrictions and physical/thematic affordances: verif'

## Iteration 4: v3 -> candidate v5

- train v3: 0.92, validation v3: 0.92, validation v5: 1.00
- decision: accept
- failures: u02a
- critique:
  - In AGENT output_head_010 (Step 2, selectional restrictions and thematic affordances), the rule for transactional actions states 'source/initiator possesses surplus, recipient possesses need' but fails to specify how syntactic roles and case markings map onto these participant roles. In transfer/transaction verbs (such as lending vs. borrowing), the model misattributed the role of source to the dative indirect object instead of the grammatical subject/agent of lending, leading to selecting the wrong referent.
- revision note: changed transactional participant role policy in output_head_010 (generic source/recipient role description -> explicit mapping from syntactic roles/case markings to lender/borrower roles), addressing transactional verb reference errors, expected to correctly resolve pronoun referents in lending/borrowing sentences based on subject vs. dative argument alignment
- edits:
  - APPLIED: 'and participant role requirements (e.g. transactional actions: source/initiator ' -> 'and participant role requirements (e.g. transactional actions: map participant r'
