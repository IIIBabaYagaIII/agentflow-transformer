
## Iteration 0: v0 -> candidate v1

- train v0: 0.83, validation v0: 0.83, validation v1: 0.92
- decision: accept
- failures: u02a, a03
- critique:
  - Example u02a (unambiguous, wrong): the output_head picks a referent without any step that uses world knowledge or causal/semantic reasoning about the clause. The heads only score gender/number agreement and syntactic proximity, so both candidates tie. The final choice was then made by an ad-hoc guess in the notes (the recipient is assumed to be the one with the excess) instead of by the trace, and was given medium confidence. Direction: require a plausibility check of each candidate against the predicate of the pronoun's clause, including the causal link to the main clause, and make the final choice follow the trace.
  - Example a03 (ambiguous, overconfident): both candidates received equal weights (0.45/0.45, 0.50/0.50), yet output_head reported 'medium' and picked one as primary. Nothing in the procedure ties confidence to the trace weights. Direction: if the top two candidates are within a small margin after both layers and no head gives decisive semantic evidence, confidence must be low and both referents reported; do not break ties by a default guess like subject or object preference.
  - Root cause common to both: output_head_010 has no decision rule. It needs an explicit rule that maps the candidate weight gap and the presence of decisive semantic evidence to confidence, and forbids a medium or high answer when the evidence is a tie.
- revision note: Added explicit decision rule to output_head_010 (plausibility test per candidate; confidence high/medium/low tied to evidence gap; ties -> low with both referents) and made head_2 score antecedents by semantic plausibility instead of agreement only. Addresses wrong picks on unambiguous causal sentences and overconfident picks on ambiguous ones. Expected: correct referent on reason-clause cases and low confidence with both referents on true ties.
- edits:
  - APPLIED [AGENT output_head_010]: 'For every pronoun token p:\n    choose its referent from CARD(p);\n    report conf' -> 'For every pronoun token p:\n    list candidate referents (agreeing in gender/numb'
  - REJECTED (found 0 times): 'head_2 (Coreference/Anaphora)'
  - APPLIED [AGENT head_2]: 'AGENT head_2:\n\nROLE:\nAttention head.' -> 'AGENT head_2:\n\nROLE:\nAttention head. Specialize in coreference: for every pronou'

## Iteration 1: v1 -> candidate v2

- train v1: 0.50, validation v1: 0.92, validation v2: 0.92
- decision: accept
- failures: u02b, r01b, a02, a03, h01, h03
- critique:
  - u02b and r01b (unambiguous, answered low): the output head treats 'both are grammatically possible' as equal plausibility. It never asks which candidate better explains the clause given the connective and real-world knowledge, so it hedges. The plausibility test needs to be a comparative judgement, and low confidence must be reserved for cases where it really cannot separate the candidates.
  - a02 and a03 (ambiguous, answered medium): the model picked a candidate using a weak or invented preference (proximity, 'most recent noun', 'the call is triggered by their return'). It then raised confidence because head_2 weights differed. These weights come from the model's own scoring and are not evidence. A rule is needed: if the predicate and connective do not favor either candidate (the clause is coherent with either), the result is low with both referents, whatever the weights.
  - h01 and h03 (wrong, answered medium/high): the model defaulted to the subject or the animate candidate. In h01 it discarded a non-person candidate. In h03 it ignored that a concessive connective reverses the expected causal direction. The procedure must list every agreeing candidate, including inanimate nouns. It must also interpret the connective (causal 'because' gives the reason for the outcome; concessive 'although' gives an obstacle that the outcome overcame or failed to overcome) before substituting.
  - Direction of change: edit output_head_010 only. Add connective-aware, comparative plausibility testing, include all agreeing candidates, forbid weights and proximity as tie-breakers, and make the low/medium/high boundaries depend on whether the clause is coherent under each candidate.
- revision note: Changed output_head_010 selection and confidence rules. Before, it used weak plausibility, role and weight preferences and hedged on unambiguous cases. After, it reads the connective (cause vs concession), includes all agreeing candidates (inanimate too), compares candidates, and sets low only when the clause is equally coherent for both. Addresses the over-hedged unambiguous cases (u02b, r01b), the over-confident ambiguous temporal cases (a02, a03) and the wrong picks (h01, h03).
- edits:
  - APPLIED [AGENT output_head_010]: 'choose the referent supported by this plausibility evidence;' -> 'first state what the connective between the clauses requires (cause/reason: the '
  - APPLIED [AGENT output_head_010]: '- medium: one candidate is favored but the other is possible;' -> '- medium: one candidate is favored by the predicate/connective/real-world knowle'

## Iteration 2: v2 -> candidate v3

- train v2: 0.75, validation v2: 0.92, validation v3: 0.83
- decision: reject (validation dropped) -> rollback
- failures: h01, h02, h03
- critique:
  - h03 (wrong referent, high confidence): the concession instruction only says to 'check which candidate makes the contrast sensible'. The executor read 'although' as a cause or explanation, so it picked the candidate whose state explains the failure. A concession needs a circumstance that would normally produce the OPPOSITE outcome. The instruction must require testing each candidate against that expectation and rule out candidates whose state merely explains the outcome.
  - h01 (low instead of medium/high): the executor treated a strained or rare sense of the predicate as equally plausible to its typical sense, so it called the sentence ambiguous. The prompt needs a word-sense typicality check. If the predicate has a typical sense for one candidate and only a stretched sense for the other, the typical sense wins and the answer is medium or high.
  - h02 (low instead of medium/high): the executor gave equal plausibility to a candidate that is only a modifier inside a noun phrase (possessor or relative clause) and to the head of the main subject. Because the rules ban any syntactic tie-breaker, it defaulted to low. A narrow rule is needed: a pronoun in a following clause that continues the same sequence of events normally refers to the head of the noun phrase, not to a modifier embedded in it. This should give a medium-confidence preference, not a tie.
- revision note: output_head_010: (1) concession test changed from vague 'contrast sensible' to an explicit opposite-outcome expectation test (fixes h03 wrong-high); (2) added word-sense typicality check (fixes h01 false-low); (3) added noun-phrase head vs embedded modifier preference giving medium confidence (fixes h02 false-low). Expected: concession sentences resolve correctly, and sentences with a clear typical reading are no longer reported as low.
- edits:
  - APPLIED [AGENT output_head_010]: 'so check which candidate makes that contrast sensible;' -> "so test each candidate by asking: would this candidate's state NORMALLY lead to "
  - APPLIED [AGENT output_head_010]: 'choose the referent that the plausibility evidence favors; ignore subject/object' -> 'choose the referent that the plausibility evidence favors; ignore subject/object'

## Iteration 3: v2 -> candidate v4

- train v2: 0.75, validation v2: 0.92, validation v4: 0.92
- decision: accept
- failures: h01, h02, h03
- critique:
  - h03 (wrong, high): the concession rule was applied backwards. The executor treated 'sick' as explaining the failure, which is a causal reading, and chose the sick subject. A concession clause states a circumstance that would lead one to expect the opposite of the stated outcome. The wording 'prevent or change the outcome' is ambiguous and invites the causal misreading. The fix is to make the executor first write the expected-but-unrealised outcome and then test which candidate's condition produces that expectation.
  - h01 (low, gold = the object): the executor counted a strained or figurative sense of the predicate for one candidate (a person being 'out of sorts') as equally plausible as the literal, typical sense for the other candidate (an instrument being out of tune). The plausibility test gives no guidance on predicate senses, so it ends in a false tie. The fix is to require checking which sense is literal and typical for each candidate and to treat strained senses as weaker evidence, which supports a medium or high answer.
  - h02 (low, gold = the head noun): the blanket instruction to ignore subject/object role and proximity also removes legitimate discourse-continuity evidence. When the pronoun's predicate continues the action of the previous clause's actor (arrived, then brought something), that is plausibility evidence, not a default preference. The head noun of a noun phrase is also more likely to be the actor than its possessor or modifier. The fix is to allow continuity of action and head-versus-modifier status as evidence, while keeping the ban on using role or proximity as bare tie-breakers.
- revision note: Changed three output_head_010 rules. (1) The concession rule now requires stating the expected opposite outcome first, which addresses h03's inverted reasoning and should turn the high-confidence error into the right referent. (2) The plausibility test now checks which predicate sense is literal and typical for each candidate, which addresses h01's false tie and should give a medium or high answer. (3) The role/proximity ban is narrowed so that event continuity and head-versus-modifier status count as evidence, which addresses h02 and should give a medium answer. Genuinely ambiguous cases keep the low rule.
- edits:
  - APPLIED [AGENT output_head_010]: "concession: the pronoun's clause states a circumstance that would be expected to" -> "concession: the pronoun's clause states a circumstance that would lead one to ex"
  - APPLIED [AGENT output_head_010]: 'Ask also whether the other candidate would make the sentence odd or less natural' -> 'Ask also whether the other candidate would make the sentence odd or less natural'
  - APPLIED [AGENT output_head_010]: 'ignore subject/object role, proximity and head weights as tie-breakers;' -> 'do not use subject/object role, proximity or head weights as bare tie-breakers, '

## Iteration 4: v4 -> candidate v5

- train v4: 0.92, validation v4: 0.92, validation v5: 1.00
- decision: accept
- failures: a03
- critique:
  - The output_head_010 rules let the model invent a 'typical scenario' justification (e.g. a professional context makes one party more likely) for a plain temporal connective where either party could perform the predicate. The result was a high-confidence pick for what is a genuinely open sentence.
  - head_2 is told to prefer plausibility, which pushes it toward unequal scores (0.20/0.80) built on speculative world-knowledge stories. There is no requirement that the preference be supported by something in the sentence rather than an assumed scenario.
  - The confidence rules do not say that a preference resting on an assumed backstory, rather than on the predicate or connective, must not be treated as evidence. Nor do they require checking whether the same story could be told for the other candidate.
- revision note: Added a symmetry test to the confidence rules in output_head_010 and a no-invented-backstory constraint to head_2. Before: plausible-sounding scenarios could justify high confidence on a temporal link where either party fits the predicate. After: if an equally natural scenario exists for the other candidate, the answer is low with both referents. Expected effect: genuinely ambiguous temporal-clause sentences get low confidence, while sentences with a real predicate- or connective-based preference stay medium/high.
- edits:
  - REJECTED (found 0 times): 'Give\n    equal scores only when the candidates are truly equally plausible.'
  - APPLIED [AGENT output_head_010]: '      - never answer medium or high because of head weights, proximity or a vagu' -> '      - before choosing medium or high, run a symmetry test: swap the candidates'
