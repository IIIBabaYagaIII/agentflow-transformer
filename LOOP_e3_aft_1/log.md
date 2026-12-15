
## Iteration 0: v0 -> candidate v2

- train v0: 0.83, validation v0: 0.75, validation v2: 0.75
- decision: accept
- failures: h01, h03
- critique:
  - Both errors are Winograd-style cases where the pronoun's referent must be decided by world knowledge and causal plausibility. The program resolves them by syntactic/subject-preference heuristics: heads score the first subject highest, 'semantic continuity' justifies the subject bias, and output_head_010 simply picks the highest-weight candidate.
  - Heads never test each candidate by substituting it into the clause and checking whether the resulting reading is plausible. Attention scores therefore reflect grammatical agreement and subject position instead of plausibility, and the model picks the subject with high or medium confidence.
  - Output_head_010 has no rule for plausibility-based override of the trace. It does not define when confidence should be low. In h01 the executor itself noticed the alternative reading and still reported high. Gender or number agreement that fits several candidates and a connective such as 'because' or 'although' signalling a causal or contrastive link should lower confidence unless the candidates are clearly distinguished by meaning.
  - Direction of change: scores must reflect semantic and causal plausibility rather than grammatical role. Subject preference is only a weak tie-breaker. The final decision must follow the reading that best fits the causal or concessive connective. If the trace has two candidates with close weights, or the answer conflicts with the plausible reading, report low confidence and both referents.
- revision note: Changed output_head_010 (choose highest-weight candidate -> test each candidate by substitution against the connective and predicate, plausibility over subject bias, low confidence with both candidates when plausible alternatives remain or weights are close) and head_3 scoring (grammar/role-based -> plausibility-based). Addresses h01 and h03, where the subject was chosen with high or medium confidence against the plausible referent. Expected effect: correct referent in clear causal cases and low confidence with both referents in truly ambiguous ones.
- edits:
  - APPLIED [AGENT output_head_010]: 'For every pronoun token p:\n    choose its referent from CARD(p);\n    report conf' -> 'For every pronoun token p:\n    list all candidate referents that agree in gender'
  - APPLIED [AGENT head_3]: 'For every pair (i, j):\n    assign s_ij in [0..10]; justify every s_ij > 0\n\nCompu' -> 'For every pair (i, j):\n    assign s_ij in [0..10]; justify every s_ij > 0\n    fo'

## Iteration 1: v2 -> candidate v3

- train v2: 0.75, validation v2: 0.75, validation v3: 0.92
- decision: accept
- failures: u02a, a03, h02
- critique:
  - u02a (wrong, high): the output reasoned that the lender having a surplus is the natural cause, then overrode this with the head_3 weights ('the model's internal logic decided'). output_head_010 lets trace weights override its own substitution judgment, and head_3 weights were poorly calibrated. Direction: the substitution judgment must win over the weights, and the weights must not be treated as evidence against it.
  - a03 (ambiguous but high): with a purely temporal connective, both candidates are coherent. head_3 invented a causal story for one candidate and the output copied the inflated weights. Direction: if the clause stays coherent with either candidate and the connective gives no discriminating cue, force low confidence and list both. Heads must not invent causal links that the sentence does not state.
  - h02 (right referent, low): a candidate embedded as a possessor or modifier inside another noun phrase, or in a relative clause, was treated as an equal rival to the head noun of the subject phrase. Direction: such embedded candidates are weak, so when no semantic cue favors them the head-noun subject is clearly preferred and confidence may be high.
- revision note: Changed output_head_010 and head_3 rules: the substitution judgment now overrides trace weights, equally plausible candidates must be reported as low confidence with both listed, and embedded modifier/relative-clause candidates are demoted relative to the head noun of the subject phrase. Addresses the wrong-high answer in u02a, the overconfident answer in a03 and the under-confident correct answer in h02. Expected effect: better calibration on ambiguous and unambiguous items.
- edits:
  - APPLIED [AGENT output_head_010]: 'choose the most plausible referent from CARD(p);' -> 'choose the most plausible referent from CARD(p); if this substitution judgment d'
  - APPLIED [AGENT head_3]: 'Do not give a candidate a high score merely because it is the\n    subject of an ' -> 'Do not give a candidate a high score merely because it is the\n    subject of an '

## Iteration 2: v3 -> candidate v4

- train v3: 0.67, validation v3: 0.92, validation v4: 1.00
- decision: accept
- failures: u02a, h01, h02, h03
- critique:
  - u02a (wrong, high): head_3 and the final judgment reversed the direction of the causal link. The cause clause was scored as a state of the participant who received something, rather than asking which participant's state would explain the main-clause event. Fix: require identifying the main-clause event first, then asking which participant's state or motive in the cause clause would explain why that event happened.
  - h03 (ambiguous instead of resolved): the concessive 'although' was treated as interchangeable with a causal link. A concessive clause must run against the expectation created by the main clause. A candidate whose state would be an ordinary explanation for the main-clause outcome fits a causal link, not a concession. Fix: add an explicit concession test to the substitution judgment.
  - h01 (right referent, low confidence): output_head's rule 'weights differ by < 0.3 or trace weights must agree' forced low confidence even when the substitution judgment clearly favoured one candidate. The upstream heads' weights were split because head_1 favoured the subject. Fix: the substitution judgment decides confidence, and the weight-gap rule applies only when substitution does not separate the candidates.
  - h02 (low instead of high): the rule that a possessor/modifier candidate is weak was overridden by the weight-gap rule, and head_3 gave equal scores to the head noun and the possessor. Fix: the weak-candidate rule takes precedence, and head_3 should score a possessor lower than the head noun when there is no semantic cue.
- revision note: Made confidence follow the substitution judgment instead of the weight-gap rule, added a main-event-first causal/concessive test, and made head_3 score possessor/modifier candidates lower when no cue favors them. Targets the wrong-high result (u02a), the ambiguity on a concessive (h03), and the over-hedging cases (h01, h02). Expected to fix more unambiguous cases without making genuinely ambiguous ones overconfident.
- edits:
  - APPLIED [AGENT output_head_010]: 'or the top two weights differ by less than 0.3,' -> 'or (only when substitution does not clearly separate the candidates) the top two'
  - APPLIED [AGENT output_head_010]: 'plausible and the trace weights agree; if more than one candidate' -> 'plausible by the substitution judgment (split trace weights alone must not lower'
  - APPLIED [AGENT output_head_010]: 'if this substitution judgment disagrees with the trace weights, the substitution' -> 'if this substitution judgment disagrees with the trace weights, the substitution'
  - APPLIED [AGENT head_3]: 'do not invent a reason to favor one.' -> 'do not invent a reason to favor one. But if one candidate is only a possessor/mo'

## Iteration 3: v4 -> candidate v5

- train v4: 0.83, validation v4: 1.00, validation v5: 1.00
- decision: accept
- failures: a03, h03
- critique:
  - a03 (temporal 'after', gold ambiguous): head_3 and output_head_010 invented a causal link ('plausible reason for the call') for a purely temporal connective. This made one candidate look clearly better and produced high confidence. The existing temporal rule was overridden by this invented story. The direction of change is to forbid causal readings for temporal connectives and to force low confidence when the clause is coherent with either candidate.
  - h03 (concessive, gold = the object of the main verb): the executor treated the subject's weakness as an explanation for the failure. That is a causal reading, and it is exactly what the concessive rule forbids. It then chose the subject with high confidence. The concessive test was stated abstractly and was not applied as an explicit check, so the executor reversed the link. The direction of change is to add a mandatory two-step check: state the expected outcome given each candidate's state, then reject any candidate whose state would explain the actual outcome. A candidate that is the object of the main verb must be considered a full candidate.
- revision note: Added an explicit concessive two-step check (expected outcome vs. actual outcome; reject the candidate whose state would explain the outcome) and a ban on inventing causal stories for temporal connectives (forces low confidence with both candidates). Addresses h03 (reversed concessive link) and a03 (false high confidence on a temporal ambiguity). Expected effect: h03 resolves to the object candidate; a03 yields low confidence with both referents.
- edits:
  - APPLIED [AGENT output_head_010]: 'do not reverse the direction of the link;' -> 'do not reverse the direction of the link; for a concessive connective, apply thi'
  - APPLIED [AGENT output_head_010]: 'treat both as plausible and report low confidence with both candidates;' -> 'treat both as plausible and report low confidence with both candidates; a purely'

## Iteration 4: v5 -> candidate v6

- train v5: 0.83, validation v5: 1.00, validation v6: 1.00
- decision: accept
- failures: u02a, h02
- critique:
  - u02a (causal 'because', wrong answer with high confidence): head_3 and output_head_010 reversed the direction of the causal link. The model argued that the candidate with the surplus state is the one who receives, so the state became a 'reason' for the event via the wrong participant. The output_head causal check says to ask whose state explains the main event, but it never says to test the state against the participant's ROLE in that event (the one who performs or initiates versus the one who is affected). Direction of change: add an explicit role-based motive test for causal connectives.
  - h02 (additive 'and', answered 'low' with both candidates, gold is the head noun): output_head_010 contains two conflicting rules. One says a possessor/modifier candidate is weak, so the head noun of the subject phrase is the single clear candidate with possibly high confidence. The other says that with 'and' and no cue, report low with both candidates. The model applied the low-confidence rule and treated the genitive modifier as a full candidate. Direction of change: make the weak-candidate rule take precedence over the low-confidence rule, and make high confidence the required outcome in that case.
- revision note: Added a role-based motive test for causal connectives (fixes the reversed causal direction in u02a; the lender/initiator role versus the receiver role is tested generically). Made the weak-candidate (possessor/modifier) rule override the low-confidence 'no cue' rule and require high confidence (fixes h02). Expected effect: the causal case picks the participant whose state motivates the event, and head-noun-versus-modifier cases resolve to the head with high confidence, while truly symmetric cases still report low.
- edits:
  - APPLIED [AGENT output_head_010]: 'do not reverse the direction of the link;' -> 'do not reverse the direction of the link; for a causal connective, test each can'
  - APPLIED [AGENT output_head_010]: 'the head noun of the main-clause subject phrase is the single clearly plausible ' -> 'the head noun of the main-clause subject phrase is the single clearly plausible '
