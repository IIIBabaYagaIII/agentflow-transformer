
## Iteration 0: v0 -> candidate v1

- train v0: 0.92, validation v0: 0.92, validation v1: 0.92
- decision: accept
- failures: h03
- critique:
  - Step 4 assumes 'although' introduces a reason for the failure of the main-clause subject, so the model rated the subject 10/10 and the object 3/10. That is a logic error: 'although' marks a concession, meaning the clause contradicts the expected outcome. If the pronoun refers to the loser, being sick would explain the failure, so 'although' would be odd. A sick opponent is expected to be easier to beat, so the concessive clause makes sense for the opponent being sick.
  - Step 5 treats subject preference as the deciding soft preference and lets it work together with a wrongly derived causal link. The program never tells the model to check the discourse connective (concessive vs causal) and to test each candidate by substituting it into the clause and checking whether the relation holds.
  - Nothing in the program makes the model verify that the proposed relation matches the connective. This led to a high-confidence wrong answer. A connective-consistency check should be added to Step 4, and word order or subject preference should be explicitly limited to a tie-breaker.
- revision note: Added a connective-consistency step (Step 4b) that tests each candidate against the relation the connective requires, especially concessive vs causal, and demoted subject preference to a tie-breaker. Addresses the error group where the model assumed 'although' gives a reason for failure and chose the subject with high confidence. Expected effect: correct handling of concessive clauses and fewer confident wrong answers.
- edits:
  - APPLIED [Step 5.]: 'Step 5. Separate hard constraints' -> "Step 4b. Connective check: identify the connective linking the clauses (cause 'b"
  - APPLIED [Step 5.]: 'Decide by hard constraints first.' -> 'Decide by hard constraints first. Subject preference and word order are only tie'
