
## Iteration 0: v0 -> candidate v1

- train v0: 0.83, validation v0: 0.92, validation v1: 0.83
- decision: reject (validation dropped) -> rollback
- failures: a03, h03
- critique:
  - Example a03 (ambiguous, got medium): Step 4 and Step 5 treat subject-preference and word-order as enough to decide. The model breaks the tie with a soft preference instead of reporting both referents. Step 6 only triggers when candidates are 'comparably plausible', but the model rates the subject higher by default, so it never fires. Direction: soft preferences (subject bias, word order) must not break a tie when the meaning clause fits both candidates; the sentence stays ambiguous.
  - Example h03 (unambiguous, gold is the object): Step 4 let the model assume the pronoun refers to the subject and justify it with a subject-bias heuristic. The model ignored that a concessive clause ('although') signals contrast with the expected outcome, and so supports the candidate whose property makes the result surprising. Direction: require the model to check the logical relation of the connective (cause, concession, contrast, sequence) and to test each candidate against it. The relation should be decisive, and subject preference should be ignored.
  - Both errors share a cause: the prompt allows a soft preference such as the subject to settle the answer, and it lacks a test for the connective's logical relation. A rule is also needed to separate truly ambiguous cases (both readings fully coherent) from cases where the connective selects one referent.
- revision note: Changed Steps 4-6: before, subject/word-order bias could break ties and the connective's logic was not checked; after, the model substitutes each candidate and tests the connective's relation (cause/concession), soft preferences cannot decide, and ties go to low confidence with both referents. Addresses a03 (overconfident on an ambiguous sentence) and h03 (subject bias overriding concessive logic). Expected effect: ambiguous sentences get low confidence, and concessive or causal sentences resolve by meaning.
- edits:
  - APPLIED [Step 4.]: 'Step 4. Meaning check: which word in the sentence gives the decisive\n        mea' -> 'Step 4. Meaning check: which word in the sentence gives the decisive\n        mea'
  - APPLIED [Step 5.]: 'Decide by hard constraints first.' -> 'Decide by hard constraints first. Soft preferences (subject bias,\n        word o'
  - APPLIED [Step 6.]: 'Step 6. If two candidates remain comparably plausible, report both\n        and s' -> 'Step 6. If, after replacing the pronoun with each candidate, both\n        readin'

## Iteration 1: v0 -> candidate v2

- train v0: 0.83, validation v0: 0.92, validation v2: 0.67
- decision: reject (validation dropped) -> rollback
- failures: a03, h03
- critique:
  - Example a03: the executor saw that both referents are possible but resolved by a 'soft preference' (subject bias) and still answered with medium confidence. Step 5 tells it to decide by hard constraints first, and Step 6 only triggers low confidence when plausibility is 'comparable'. The Step 4 ratings (9 vs 6) were inflated by a subject bias, so Step 6 was never triggered. Direction: soft preferences such as word order or subject position must not break ties or raise confidence, and the ratings must be based only on what the meaning words say.
  - Example h03: the executor read the concessive 'although' as supporting the subject, which is the wrong direction. A concessive clause usually describes a property that makes the main outcome surprising, and such a property fits the object (the opponent) as well as the subject. The executor rated the object 2/10 using a stylistic argument and ignored the connective's logic. Direction: Step 4 must check what the connective type (cause, concession, contrast) implies for each candidate. The executor should test each candidate by substituting it into the clause and checking whether the connective stays coherent.
  - Both errors come from a missing calibration rule: high confidence is allowed on the basis of a soft preference. Direction: high confidence requires a hard or clearly decisive meaning cue that excludes the other candidate. If the exclusion rests only on typicality, word order or the subject default, confidence must be low and both referents reported.
- revision note: Changed Steps 4-6: before, soft preferences (subject bias, typicality) could break ties and support medium or high confidence, and connective logic was not checked. After, ratings use meaning only, the connective type is analysed with a substitution test, soft preferences cannot exclude a candidate or justify high confidence, and low confidence with both referents is required when no cue excludes the alternative. Addresses a03 (false medium on an ambiguous sentence) and h03 (concessive logic misread, overconfident subject choice). Expected effect: better calibration on ambiguous sentences and fewer subject-default errors.
- edits:
  - APPLIED [Step 4.]: 'Step 4. Meaning check: which word in the sentence gives the decisive\n        mea' -> 'Step 4. Meaning check: which word in the sentence gives the decisive\n        mea'
  - APPLIED [Step 5.]: 'Step 5. Separate hard constraints (grammar, physical or causal\n        impossibi' -> 'Step 5. Separate hard constraints (grammar, physical or causal\n        impossibi'
  - APPLIED [Step 6.]: 'Step 6. If two candidates remain comparably plausible, report both\n        and s' -> 'Step 6. Ask: is there a cue in the sentence that makes one candidate\n        imp'

## Iteration 2: v0 -> candidate v3

- train v0: 0.83, validation v0: 0.92, validation v3: 0.75
- decision: reject (validation dropped) -> rollback
- failures: a03, h03
- critique:
  - Example a03 (ambiguous, got medium): Step 4 and Step 5 let soft preferences (subject bias, 'most natural' temporal reading) break the tie. The executor rated 9 vs 6 although nothing in the sentence rules out the object. Step 6 only triggers for 'comparably plausible', which the executor never judged to be satisfied. Direction: the meaning check must be about what the sentence actually entails, soft preferences must not justify a gap in ratings, and when no word in the sentence makes one candidate impossible or clearly less plausible, report both with low confidence.
  - Example h03 (unambiguous, gold = object, got subject with high): the executor assumed the pronoun refers to the subject and reasoned that 'although' signals a reason for the subject's failure. It misread the concessive connective. A concessive clause ('although X') states a fact that would make the main outcome less expected. Illness of the loser would not be a concession; illness of the winner/opponent would be unexpected for the result. The prompt does not tell the executor to test the connective's logic (cause vs. concession), nor to test each candidate by substituting it into the clause and checking whether the connective still makes sense. Direction: add an explicit substitution test and a connective-logic check, and discourage subject bias as a decider.
  - Common cause: the executor treats subject preference as evidence. Direction: demote subject/word-order preference to a tie-breaker that cannot raise confidence above medium or override a connective-logic result.
- revision note: Step 4 now requires analysing connective logic (cause vs concession) and substitution testing, with ratings based on entailment rather than typicality; Step 5 demotes subject/word-order preference to a weak tie-breaker; Step 6 changed from 'comparably plausible' to an explicit ambiguity criterion (both substitutions coherent -> low, both referents). Addresses a03 (ambiguous answered with medium) and h03 (concessive connective misread, subject bias). Expected effect: better low-confidence calls on truly ambiguous sentences and correct handling of concessive clauses.
- edits:
  - APPLIED [Step 4.]: 'Step 4. Meaning check: which word in the sentence gives the decisive\n        mea' -> 'Step 4. Meaning check: which word in the sentence gives the decisive\n        mea'
  - APPLIED [Step 5.]: 'Decide by hard constraints first.' -> 'Decide by hard constraints first. Subject position or word order is\n        only'
  - APPLIED [Step 6.]: 'Step 6. If two candidates remain comparably plausible, report both\n        and s' -> 'Step 6. If no word in the sentence makes one candidate impossible or\n        cle'

## Iteration 3: v0 -> candidate v4

- train v0: 0.83, validation v0: 0.92, validation v4: 0.83
- decision: reject (validation dropped) -> rollback
- failures: a03, h03
- critique:
  - Example a03 (ambiguous, got medium): Step 4 and Step 5 let soft preferences (subject bias, 'usual' structure) break ties, and Step 6 only triggers low confidence when plausibility is 'comparable'. The model gave 9 vs 6 using a stylistic prior, though nothing in the sentence's meaning actually favors either referent. Direction: soft preferences such as subject bias or word order must not be used to separate candidates; if the decisive meaning word fits both equally well, confidence must be low and both referents reported.
  - Example h03 (unambiguous, answer wrong): The model assumed that an explanatory clause about a cause must apply to the subject, and ignored that the concessive connective ('although') signals a contrast between the clause and the main outcome. Under a concessive, the property in the subordinate clause would be expected to lead to the opposite outcome. A property that would make the main event less likely, if it applied to the subject, is unexpected. A property that makes the event more likely, if it applied to the other party, is a contrast. Direction: Step 4 must explicitly analyze the connective type (cause, concession, contrast, temporal) and test, for each candidate, whether the clause is coherent with that connective, before rating.
  - Both errors stem from Step 5 and Step 6 not forcing a systematic check of how the connective relates the clauses, and from using soft preferences as tie-breakers. The model also invents justification such as 'standard linguistic interpretation' for the subject preference.
- revision note: Step 4 now requires identifying the connective and testing coherence of each substitution; Step 5 forbids soft preferences (subject bias, typical scenario) as tie-breakers; Step 6 sets low confidence whenever meaning does not exclude a candidate, and reserves medium/high for clear exclusion. Addresses a03 (overconfident on ambiguous sentence) and h03 (concession logic ignored). Expected: ambiguous sentences get low confidence with both referents, and concessive clauses are resolved by contrast logic.
- edits:
  - APPLIED [Step 4.]: 'Step 4. Meaning check: which word in the sentence gives the decisive\n        mea' -> 'Step 4. Meaning check: first name the connective between the clauses\n        (ca'
  - APPLIED [Step 5.]: 'Step 5. Separate hard constraints (grammar, physical or causal\n        impossibi' -> 'Step 5. Separate hard constraints (grammar, physical or causal\n        impossibi'
  - APPLIED [Step 6.]: 'Step 6. If two candidates remain comparably plausible, report both\n        and s' -> 'Step 6. If, after Steps 4-5, no hard constraint or meaning clue excludes\n       '

## Iteration 4: v0 -> candidate v5

- train v0: 0.83, validation v0: 0.92, validation v5: 0.83
- decision: reject (validation dropped) -> rollback
- failures: a03, h03
- critique:
  - Example a03: the executor saw that both candidates were grammatically fine and that no word in the sentence decides the matter, but it still chose the subject and gave medium confidence. Step 4 asks for 0-10 ratings, and the model inflated the subject's score with a pragmatic guess (a typical-scenario assumption). Step 5 treats subject bias as a soft preference that can break the tie. Step 6 only triggers on 'comparably plausible', which the model avoided by rating the subject higher on weak grounds. Direction: when the decisive clause is compatible with both candidates and no causal/semantic link favors one, soft preferences must not break the tie; the result should be low confidence with both candidates reported.
  - Example h03: the executor misread the concessive connective. A concessive clause ('although X') presents a property that works against the main outcome. A property (such as being weak or sick) of the subject that explains a failure would be introduced by a causal connective, not a concessive one. Here the concessive reading makes the property apply to the opponent, since it would make the outcome more surprising. The model applied causal logic to a concessive connective and then used subject preference to confirm it, ending with high confidence. Direction: Step 4 must require identifying the connective type (cause vs. concession vs. time) and checking which candidate makes the connective's logical relation coherent, with the relation tested explicitly for each candidate.
  - Common cause: Step 5 lets word-order/subject preference decide, and Step 6 lacks a strict criterion. Confidence is inflated when the choice rests on soft preferences only. Direction: soft preferences may never raise confidence above medium, and a choice resting only on them without a semantic decider should be low with both referents.
- revision note: Step 4 now requires classifying the connective (cause/concession/time) and testing the logical relation for each candidate, with no imagined scenarios; Step 5 forbids soft preferences from being the sole decider; Step 6 sets low when only soft preferences decide and reserves high for clear exclusion. Addresses a03 (overconfident subject choice for a truly ambiguous sentence) and h03 (concessive connective misread as causal). Expected effect: ambiguous sentences get low confidence with both referents, and concessive constructions resolve to the candidate that makes the contrast coherent.
- edits:
  - APPLIED [Step 4.]: 'Step 4. Meaning check: which word in the sentence gives the decisive\n        mea' -> 'Step 4. Meaning check: which word in the sentence gives the decisive\n        mea'
  - APPLIED [Step 5.]: 'Decide by hard constraints first.' -> 'Decide by hard constraints first. Soft preferences (subject bias,\n        word o'
  - APPLIED [Step 6.]: 'Step 6. If two candidates remain comparably plausible, report both\n        and s' -> 'Step 6. If two candidates remain comparably plausible, or if the\n        choice '

## Iteration 5: v0 -> candidate v6

- train v0: 0.83, validation v0: 0.92, validation v6: 0.92
- decision: accept
- failures: a03, h03
- critique:
  - Example a03 (ambiguous, got medium): Step 4 lets the model treat a subject-bias/word-order preference as a tie-breaker, and Step 5 explicitly lists word order as a soft preference. In Step 6 it admits no semantic marker rules out the other candidate, yet still answers medium. The prompt never says that a missing decisive cue (the action or property fits both candidates equally) means low confidence. Direction: require that when the meaning word fits both candidates, soft preferences cannot raise confidence above low.
  - Example h03 (unambiguous, got Igor/high, gold Viktor): The model assumed that a concessive connective is compatible with the subject's illness, and invented a 'subject-of-main-clause' preference. It never tested the logical function of the connective. A concessive clause ('although') states a fact that would make the main outcome less expected. Illness of the subject explains failure and fits a causal connective, not a concessive one. Direction: add a step that substitutes each candidate into the clause and checks whether the connective (cause, concession, contrast, time) is logically coherent. Also, soft preferences must never override such a check.
  - Step 5 currently invites subject bias as a decider. The prompt should say that subject preference is the weakest cue and may only break ties when the meaning check clearly favors one candidate, never to produce confidence above low when the meaning check is symmetric.
- revision note: Changed Step 4 (add connective-logic test applied equally to both candidates), Step 5 (soft cues demoted to tie-break only), Step 6 (symmetry check: if only subject bias separates candidates -> low with both referents; high only when one clearly fails). Addresses a03 (ambiguous answered medium) and h03 (concessive connective misread, subject bias overriding meaning). Expected: fewer overconfident answers on symmetric sentences and better resolution of concessive/contrast cases.
- edits:
  - APPLIED [Step 4.]: 'Step 4. Meaning check: which word in the sentence gives the decisive\n        mea' -> 'Step 4. Meaning check: which word in the sentence gives the decisive\n        mea'
  - APPLIED [Step 5.]: 'Decide by hard constraints first.' -> 'Decide by hard constraints first, then by the connective/meaning\n        test of'
  - APPLIED [Step 6.]: 'Step 6. If two candidates remain comparably plausible, report both\n        and s' -> 'Step 6. Check symmetry: if the meaning test would be satisfied equally\n        w'
