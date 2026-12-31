# Morphological review • Bhojpuri, Magahi and Maithili

Choose the workbook for the language you know best. Save your own copy.
Each workbook has 120 sentences, one marked target per sentence. Review
independently before discussing items. The workbooks give no corpus POS,
model rank or preselected answer. Only the yellow cells on Review need
editing. Read Guide first and consult Details for each numbered analysis.

| Workbook | Candidate readings | Targets without a standalone reading |
|---|---:|---:|
| [Bhojpuri](bhojpuri.xlsx) | 370 | 16 |
| [Magahi](magahi.xlsx) | 350 | 15 |
| [Maithili](maithili.xlsx) | 430 | 17 |

## One decision per highlighted occurrence

1. Read the whole sentence. The target is between 【 】 even if the word
   occurs elsewhere. Identify the relevant phrase, predicate, subject,
   agreement controller, postposition or particle. Preserve the spelling.
2. Check the lemma, grammatical category and every expressed feature of
   each option. Numbers identify readings only within that row. They are
   shuffled. A familiar lemma alone is insufficient.
3. Choose a decision using the table below. Give a short explanation in
   the language or script you prefer. Use an empty decision for work in
   progress. Save in XLSX format without deleting or renumbering rows.

| Decision | Choices | Evidence |
|---|---|---|
| accepted | One number such as `2`, or space-separated numbers such as `1 3` | Cite the contextual cue. A reason is required for multiple choices. |
| uncertain | Empty | Explain what information is missing, such as the intended referent or wider discourse. |
| missing | Empty | Explain why no candidate fits. Use the correction column for a proposed lemma, features or token boundary. |

Accept multiple readings when the context genuinely permits each. If you
cannot tell which is appropriate, choose uncertain. If a valid reading is
listed alongside a missing alternative, accept the valid reading and
describe the omission in the correction column. If no reading is listed,
choose missing when a recognizable analysis is absent, or uncertain for
uninterpretable text. Never select a nearby but incorrect option.

## Reading the notation

The string before the first angle bracket is the case-sensitive WX lemma.
Details includes a possible script rendering where reversible. Use the WX
key for identity. The display hint may differ from conventional spelling.

| Field | Interpretation and evidence to check |
|---|---|
| n, adj, adv | Noun, adjective, adverb. Check what the word heads or modifies. Nouns include possible proper-name uses. |
| prn, post, bmm_avy | Pronoun, postposition, indeclinable. Check reference, complements and clause linkage. Conjunction and interjection can share an analysis. Use notes for a narrower function. |
| m, f, sg, pl | Gender and number. Check overt agreement, quantifiers and plural markers. Avoid assigning gender from a person's presumed identity. |
| nom, obl | Direct and oblique case. Check the governing construction and any attached or separate postposition. A shared spelling alone cannot decide case. |
| p1, p2, p3, bmm_p3 | First, second, third person. The prefixed noun field bmm_p3 preserves a source value and does not identify a pronoun. |
| bmm_v, fut, inf | Broad verb, future and infinitive. Use the complete predicate and auxiliaries. Note main versus auxiliary use in the reason if relevant. |
| Source TAM, Hindi TAM | Tense, aspect and mood in the source and the Hindi correspondence. Distinct source categories can share a Hindi mapping. Do not choose by Hindi translation alone. |
| bmm_hon, bmm_neg, bmm_mood, bmm_mood1 | Honorific, negative and source mood distinctions. Identify the controller. Absence of a flag alone does not imply informal speech. |
| bmm_agr_gen_*, bmm_agr_num_*, bmm_agr_cas_* | Features of the agreement target. Distinguish these from the possessor's own features. |
| bmm_emph, bmm_emph1, bmm_rednt*, bmm_rdp, bmm_dexis | Separate source distinctions for emphasis, noun formations, reduplication and deixis. Retain the source labels if their local interpretation is uncertain. |
| bmm_kA, bmm_ko, bmm_meM, bmm_se, bmm_para | Source relation markers. Check spacing, word boundaries and attachment. Record a phrase-level reading in notes if needed. |

## Language-specific checks

* **Bhojpuri** — Distinguish pronoun and postposition uses of के, and
  main and auxiliary uses of रह forms. Keep इ and ई distinct in the
  record. Explain when a local variant licenses the same analysis.
* **Magahi** — For अब, अच्छा, कम and साथ, consider the whole clause.
  Check whether the token modifies a predicate, links clauses, forms a
  postpositional expression or stands independently. Distinguish separate
  negative particles and honorific forms. Do not silently normalize नञ्.
* **Maithili** — For जे and ओ check reference and clause linkage. For
  लेल check verbal and relational functions. Look for plural, honorific
  and agreement cues around छथि and छथिन्ह. Preserve nasalization and
  avagraha. Do not infer an absent plural oblique slot from a direct form.

Mention dialect or region only when supported. State whether your evidence
is the sentence, a known local construction or a source reference. Keep
suggested corrections separate from the attested text. Include no personal
details about speakers or reviewers.

## Return and reconciliation

Return the completed copy to the coordinator using a reviewer code.
Two reviewers should work independently per language. A third reviewer
should resolve disagreements and inspect uncertain, missing and proposed
corrections. Retain legitimate ambiguity. No decision automatically changes
the dictionaries or supplies a missing source paradigm.

The examples derive from [Project Varanasi v1.3](https://github.com/singhakr/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/tree/f8e59647f4c12c85461a33b6f5c59e7b46f81d2d),
NLPRL, IIT (BHU), Varanasi. Changes include token selection, target marking
and candidate annotations. Use for non-commercial research under
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
