# Comparing BMM dictionaries with Apertium

**Recommendation.** Keep BMM as the source of the three generated dictionaries. Use Apertium as a second source of analyses and a review set. Start with noun case, number and gender. Keep verb lemma conventions and spelling variants visible until native speakers have checked them in context. No dictionary entries were changed for this comparison.

## What exists upstream

| Language | Our XML entries | Distinct local lemma strings | Upstream reference |
|---|---:|---:|---|
| Bhojpuri | 564,419 | 112,993 | [apertium-bho](https://github.com/apertium/apertium-bho/blob/91def615e4e05a51d1c96603f1cfbb81955065b2/apertium-bho.bho.dix) has 774 section entries, 81 paradigms and 78 symbols. Its SHA-256 matches our Git LFS pointer for `examples/apertium-bho.bho.dix`. |
| Magahi | 480,096 | 82,859 | [apertium-mag](https://github.com/apertium/apertium-mag/blob/b181381c10d4c41cd250704c3a4f59ba3e85e1cc/apertium-mag.mag.lexd) uses LexD, two-level rules and HFST. Its small post-generation DIX is not a monodix. |
| Maithili | 596,719 | 127,243 | No official counterpart located. No overlap estimate. |

Local revision [d221428](https://github.com/bhaashik/ApertiumDataCreator/tree/d22142808685e20b783387cd06c3f42ba062e667). Entry totals include repeated lemma bindings. They do not measure accuracy or vocabulary size. Our Bhojpuri XML has 6,165 specialized definitions and 71 symbols. Many definitions encode stem edits for different endings. They cannot be counted as independent linguistic classes.

For Maithili the [expected repository](https://github.com/apertium/apertium-mai) returned 404. GitHub searches for `mai` and `maithili` in the Apertium organization, `apertium-mai` in repository names and `apertium maithili` found no candidates. The complete recursive trees of [incubator](https://github.com/apertium/apertium-incubator/tree/d3f86a605ac956f99af54dd72ff2a18d4e8558fb), [nursery](https://github.com/apertium/apertium-nursery/tree/b7ae34da8b2380cea9c27dcefc14af520129ce57) and [staging](https://github.com/apertium/apertium-staging/tree/e6f4ffeacb4791fe58de49d44c7ed4c92c50d538) had no matching paths. This search cannot exclude differently named or unpublished work. The [Maithili audit](../../output/audit/maithili.json) remains the reference for its 28,964 unresolved rows and missing plural oblique slot of `ladZikI`. Neither neighboring language supplies that evidence.

## How much matches?

Each count below is a distinct string or a distinct surface–analysis pair within the indicated test. The two languages have different test sets. These are overlap measurements, not precision, recall or corpus coverage.

| Measure | Bhojpuri | Magahi |
|---|---:|---:|
| Upstream lemma labels with a local spelling candidate / tested labels | 350 / 705 | 336 / 906 |
| Distinct upstream surfaces tested | 1,331 | 18,281 |
| Set aside for script review | 58 | 15,040 |
| Local analyzer accepts comparable surfaces | 487 / 1,273 (38.3%) | 549 / 3,241 (16.9%) |
| Accepted surfaces with multiple local readings | 386 | 396 |
| Surfaces with at least one shared lemma candidate and broad POS | 223 | 322 |
| Local generator inputs verified on those matches | 533 | 639 |
| Reverse probe, local headwords recognized upstream | 6 / 2,000 | 73 / 2,000 |

**Review queues.** Each row in [Bhojpuri](bhojpuri.tsv) and [Magahi](magahi.tsv) retains the upstream analysis, WX query, matching lemmas and all local readings. Filter the last column. A surface can have several rows with different results.

| Mutually exclusive pair classification | Bhojpuri | Magahi |
|---|---:|---:|
| Script review required | 78 | 17,110 |
| Comparable spelling with no local analysis | 1,617 | 3,256 |
| Surface recognized, lemma or broad POS differs | 505 | 286 |
| Non-noun lemma and broad POS match | 278 | 138 |
| Noun with at least one compatible local reading | 238 | 171 |
| Same noun and spelling, no compatible feature bundle | 95 | 46 |
| **All pairs** | **2,811** | **21,007** |

For nouns, 238 of 333 shared Bhojpuri pairs and 171 of 217 shared Magahi pairs agree on the tested features. Magahi specifies fewer features in this test. Missing upstream features are unconstrained. A compatible candidate can coexist with contradictory ones.

## Cases to review first

| Example | Observation | Proposed treatment |
|---|---|---|
| Bhojpuri के | Upstream has के as a postposition and readings under other lemmas. Local `ke<psp>` occurs alongside three pronoun analyses. | Link the postposition reading only. Retain the others for sentence-level disambiguation. |
| Bhojpuri देखल | Upstream uses देखल as the lexical verb lemma. Local `xeKala` has seven readings under `xeKa`. | Review a verb-specific lemma correspondence. Never strip final ल globally. |
| Bhojpuri अधवा | Upstream noun is feminine with both numbers. Local noun readings are masculine singular. A feminine adjective also occurs. | Verify noun gender and number in examples. An adjective cannot resolve the noun mismatch. |
| Both languages भाषा | Exact `BARA` has no local reading. A separate lookup of भासा, `BAsA`, returns noun and verb candidates. | Check dialect and meaning before linking. Keep ष and स distinct in the base conversion. |
| Magahi घर | Upstream `ghar<n><nom>` matches local `Gara` direct singular and plural. Local oblique singular also exists. | Preserve number ambiguity where upstream leaves it open. |
| Magahi आँखन and आंखन | Upstream `āṃkh<n><nom><pl>` conflicts with local feminine plural oblique for both spellings. | Check plural usage in sentences before changing case rules. |
| Magahi करत | Upstream `kar<v><pp>` corresponds to two local `kara` readings with different TAM tags. | Keep both. A generic participle label cannot select one. |

## Reconciliation plan

1. **Separate script from vocabulary.** Store the original token, WX form, language and evidence for every spelling link. Review avagraha, candra vowels, unattached vowel signs, nukta and nasalization first. For example the Magahi generator yields शैली, शइली and शऽिली for one nominative input. Treating each as an independent missing lemma would exaggerate the gap.
2. **Use an explicit tag comparison layer.** The tables compare identical POS names and provisionally map `post → psp`, `prn → pn`, verb subclasses to `v`, conjunction subclasses and interjections to `avy`. For nouns compare explicit m/f, sg/pl and provisional nom → d, obl → o. Preserve transitivity, honorifics, emphatic tags, agreement and original case labels separately. Determiners, numerals and proper nouns need explicit policy. Coarse matches alone are insufficient for merging.
3. **Review the 141 conflicting noun pairs first.** Group by lemma and slot. Require supporting source rows or reviewed sentence examples before changing paradigms. Next examine unrecognized spellings, separating multiword expressions and root conventions from new vocabulary. The [44,807 unresolved BMM references](../../input/repairs/unresolved.tsv) count missing category/model bindings. A matching surface alone cannot recover one.
4. **Test approved additions as a separate layer.** Record upstream revision, language, direction and original tags. Union approved readings with existing candidates, deduplicate identical analyses and retain slash variants. Test the analyzer and generator independently, including analysis-only forms. Run the source audit and compare candidate sets before and after. Train the contextual model on reviewed sentences, without assigning a preferred reading from dictionary order.
5. **Check redistribution rights before importing data.** Both pinned upstream packages include [GPLv3](COPYING). The local README has a license placeholder. Keep upstream-derived comparison data and attribution separate and confirm compatibility before distributing a merged lexicon.

## Method and reproduction

* Bhojpuri compiled in LR and RL. `lt-expand` produced 2,861 literal rows after excluding 12 regular-expression rows. Deduplication left 2,811 pairs. Punctuation and number patterns are outside this comparison.
* Magahi has productive repetition and cannot be exhaustively enumerated. The script requested four noun slots (nom/obl with and without explicit pl), verb pp, adjective, adverb, postposition, conjunction, determiner and interjection inputs from named lexicons. Of 2,646 distinct requests, 2,595 generated output. All 21,007 distinct generated pairs round-tripped through the upstream analyzer. Pronoun templates, full finite verb paradigms, compounds and analysis-only alternatives are outside the forward probe. The upstream Latin-to-Devanagari FST gives more than one spelling for 667 of 906 labels. Any matching spelling counts as a candidate, so several links may be spurious.
* The script normalizes Devanagari to NFD, drops zero-width spaces and maps inherent vowels, virama, nukta and vowel signs to case-sensitive WX. Residual Devanagari triggers script review. It queries local LR in exact lexical-unit mode and verifies that every matching local analysis regenerates the probed form in RL. The reverse probes for [Bhojpuri](bhojpuri-reverse.tsv) and [Magahi](magahi-reverse.tsv) sort alphabetic WX headwords that survive a script round trip by SHA-256, then take the first 2,000 locally recognized surfaces from the first 4,000. Bhojpuri uses the normalized literal expansion and Magahi uses the built analyzer. This sample favors headwords over running text. It does not estimate how often a user will encounter an unknown word.
* Use the two pinned Git checkouts above. With LexD 1.3.5 and HFST 3.16.2, build `mag@Dev.autogen.hfst`, `mag.automorf.hfst` and `.deps/Lat-Dev.hfst` using [the upstream rules](https://github.com/apertium/apertium-mag/blob/b181381c10d4c41cd250704c3a4f59ba3e85e1cc/Makefile.am). This run used the morphology targets from lines 1–93 with the Automake include omitted and an empty .deps/.d stamp. No rule content was changed. From the repository root use the directory printed by `bash tools/verify_monodix.sh` as LOCAL. With lttoolbox and HFST on PATH run

```bash
python3 -B reports/apertium/compare.py "$LOCAL" "$BHO_CHECKOUT" "$MAG_CHECKOUT" "$MAG_BUILD"
```

Upstream-derived rows credit the Apertium Bhojpuri and Magahi contributors. See the pinned repositories for sources and authors. The script regenerates the four UTF-8 TSVs. The report is a snapshot of this run.
