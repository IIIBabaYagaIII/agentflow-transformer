
## Iteration 0: v0 -> candidate v1

- train v0: 0.92, validation v0: 0.75, validation v1: 1.00
- decision: accept
- failures: a02
- critique:
  - Ambiguous pronoun resolution & confidence extraction error group: In AGENT output_head_010 (LOGIC step), the rule 'choose its referent from CARD(p); report confidence: high | medium | low;' forces selecting a single winning referent even when multiple candidates remain equally plausible, provides no calibration rule preventing soft structural/discourse cues (syntactic-role parallelism, topic salience, linear recency) from breaking ties when hard constraints (morphology, syntactic binding, semantic/causal event fit) are equal, and leaves output formatting unconstrained so Markdown bolding around labels/values breaks confidence parsing (confidence=None) while single-choice selection drops the second candidate. Direction of change: update output_head_010 LOGIC to separate hard disambiguators from soft preferences, report both plausible candidates with low confidence (never collapsing to a single primary answer) whenever hard constraints do not distinguish them, and emit plain unformatted referent and confidence key-value lines.
- revision note: output_head_010 LOGIC (unconditional single-referent choice and free-form confidence reporting -> hard-vs-soft cue calibration, dual-referent reporting under genuine ambiguity, and plain key-value output lines); addresses ambiguous pronoun miscalibration, single-referent collapse, and confidence=None parsing failure; expected to preserve single-referent high/medium predictions on unambiguous inputs while outputting confidence: low and both candidates on genuinely ambiguous inputs.
- edits:
  - APPLIED: 'For every pronoun token p:\n    choose its referent from CARD(p);\n    report conf' -> 'For every pronoun token p, evaluate candidates using CARD(p) and ATTENTION_TRACE'

## Iteration 1: v1 -> candidate v2

- train v1: 0.92, validation v1: 1.00, validation v2: 1.00
- decision: accept
- failures: h02
- critique:
  - Multi-pronoun sentence with subordinate relative clause (Example h02): AGENT output_head_010 -> LOGIC opening quantifier ('For every pronoun token p, evaluate candidates using CARD(p) and ATTENTION_TRACE:') treats every pronoun-class token indiscriminately as a resolution target. When a sentence contains a syntactically bound relative pronoun introducing an ambiguous embedded relative clause alongside an unambiguous free third-person personal anaphoric pronoun, output_head_010 emits a resolution block for the earlier relative pronoun (with confidence 'low') before the target anaphoric pronoun (with confidence 'high') and concatenates both into the final answer summary, causing evaluation to read 'low' confidence and a multi-pronoun answer string. Direction of change: narrow target selection in output_head_010 LOGIC to free third-person entity-anaphoric pronouns (ignoring non-anaphoric pronouns and skipping syntactically bound relative or reflexive pronouns whenever a free third-person entity-anaphoric pronoun is present in CARDS_final), and report only the selected target pronoun(s) in RESULT and any final answer summary.
- revision note: AGENT output_head_010 LOGIC target quantifier ('For every pronoun token p...' -> prioritize free third-person entity-anaphoric pronouns, ignore non-anaphoric pronouns, and skip bound relative/reflexive pronouns when a free third-person entity-anaphoric pronoun is present, reporting only selected target pronoun(s)); addresses multi-pronoun relative-clause interference error group (h02); prevents non-target bound relative pronouns from polluting referent output and confidence calibration while preserving resolution when a bound pronoun is the sole anaphoric target.
- edits:
  - APPLIED: 'For every pronoun token p, evaluate candidates using CARD(p) and ATTENTION_TRACE' -> 'From CARDS_final, select the target pronoun token(s) p to resolve: choose free\nt'

## Iteration 1: v1 -> candidate v2

- train v1: 0.92, validation v1: 1.00, validation v2: 1.00
- decision: accept
- failures: h02
- critique:
  - Multi-pronoun / embedded-relativizer output pollution (Example h02): In AGENT output_head_010 -> LOGIC ('For every pronoun token p, evaluate candidates using CARD(p) and ATTENTION_TRACE:'), the procedure resolves every pronominal token indiscriminately rather than selecting the single target discourse anaphoric pronoun. When a sentence contains both an embedded clause-linking relative pronoun (which is attachment-ambiguous and receives low confidence) and a main-clause 3rd-person personal pronoun (which is already correctly resolved with high confidence), output_head_010 emits blocks for both pronouns in RESULT and concatenates both in the final answer summary. This causes the evaluator to read the first block's low confidence and the concatenated multi-pronoun string instead of the target personal pronoun's resolution. Direction of change: update AGENT output_head_010 LOGIC to select and report only the single target anaphoric pronoun—excluding non-target deictic/quantificational/indefinite/propositional-demonstrative forms and prioritizing free 3rd-person personal/possessive pronouns over subordinate relative or locally bound reflexive pronouns (falling back to relative/reflexive/substantival-demonstrative pronouns only when no free 3rd-person pronoun exists)—and never emit multiple pronoun blocks or semicolon-joined final answers.
- revision note: AGENT output_head_010 LOGIC ('For every pronoun token p...' -> single target anaphoric pronoun selection prioritizing free 3rd-person pronouns over subordinate relative/reflexive pronouns and forbidding multi-pronoun output), addressing multi-pronoun/relativizer pollution (h02), so sentences with embedded relative clauses report only the target discourse pronoun's referent and confidence.
- edits:
  - APPLIED: 'For every pronoun token p, evaluate candidates using CARD(p) and ATTENTION_TRACE' -> 'Select the single target anaphoric pronoun p to resolve and report: ignore non-t'
