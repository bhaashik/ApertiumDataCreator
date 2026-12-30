# Noun and adjective pilot

The [worksheet](nominals.tsv) covers 685 upstream surface–analysis pairs that had a shared lemma candidate and broad POS in the [initial comparison](../apertium/README.md). Counts refer to readings, not unique words. All local readings matched the reversible conversion in the extended analyzer and regenerated their inputs. This checks the conversion. Deciding which readings are linguistically valid requires context.

| Language | POS | Compatible | Explicit conflict | Local details missing | POS only upstream |
|---|---|---:|---:|---:|---:|
| Bhojpuri | Noun | 238 | 95 | 0 | 0 |
| Magahi | Noun | 171 | 46 | 0 | 0 |
| Bhojpuri | Adjective | 0 | 8 | 98 | 0 |
| Magahi | Adjective | 0 | 0 | 0 | 29 |

## First review priorities

1. **Magahi plural case.** All 46 conflicts across 44 upstream lemma labels have the same pattern. Apertium gives nominative plural and BMM gives oblique plural. For आँखन the Magahi lexicon assigns `AzKa` to `Noun_f/rAwa`. The four source forms are `rAwa, rAwa, rAwa, rAwana`. Only the plural oblique slot supplies the suffix in `AzKana`. Check examples with and without postpositions across dialects before adding a direct plural reading. Keep the current distinction during review.
2. **Bhojpuri noun gender and number.** The 95 conflicts cover 47 upstream lemma labels. Across all candidates for each pair, 49 disagree consistently on gender alone, 15 on number alone, and 12 on both. In 19 pairs, different candidates disagree on different dimensions. For अधवा the lexicon assigns the noun to masculine `ladZikavA` in `Noun_m_rednt` and separately lists a feminine adjective. Review the noun independently from the adjective.
3. **Bhojpuri adjective agreement.** Eight conflicting readings involve just `puranakA` and `badZA`. Review gender first. For the other 98 readings, absent local detail leaves at least one possible alignment. Avoid projecting upstream inflection onto an invariant entry without source evidence.
4. **Maithili source controls.** No upstream comparison is available. The pilot checks `bAkpatuye` as an emphatic adjective and all three readings of `ladZikio` in both directions. The missing plural oblique slot stays absent.

## Reproduce

Run `python3 -B tools/review_nominals.py "$extended"` from the repository root with the directory produced by `tools/verify_monodix.sh --extended`. The script uses the frozen comparison tables and the three extended LR/RL binaries. It compares only explicit m/f, sg/pl and nom/obl, with direct provisionally mapped to nom. Candidate columns use matching pipe-separated positions. A dash means no mismatch or missing feature in that column. A pair conflicts only when every candidate has an explicit contradiction. Do not use these results as disambiguation labels.

## Follow-up investigation of all 149 explicit conflicts

**Keep the source paradigms unchanged.** The initial comparison measured individual generated readings. A disagreement on one reading can coexist with agreement on another. The [evidence table](nominal-evidence.tsv) links every conflicting local candidate to a lexicon record, paradigm file and line, model, physical slot and original variant. It includes additional direction checks for Magahi and corpus evidence for both languages.

### Magahi

All 46 surfaces have **both** nominative and oblique plural analyses under the same upstream lemma. Every local oblique reading therefore has upstream support. Local coverage differs on the additional nominative reading. In the opposite direction, the upstream generator returns the tested spelling under the oblique key for only गोड़न and पहाड़न. For the other 44 the upstream analyzer accepts an oblique spelling the generator does not return. The [LexD case and number rules](https://github.com/apertium/apertium-mag/blob/b181381c10d4c41cd250704c3a4f59ba3e85e1cc/apertium-mag.mag.lexd#L702-L710) include a zero oblique marker restricted to analysis and a separate plural suffix. That distinction explains why a generator-only comparison missed the shared readings.

All 46 local readings trace to slot 4. The masculine model [Gara](../../input/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/magahi/paradigms/Noun_m.p#L12-L16) accounts for 39 and the feminine model [rAwa](../../input/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/magahi/paradigms/Noun_f.p#L12-L16) accounts for seven. Both have an unchanged direct plural in slot 2. Other models such as laikA already share a plural spelling across both cases, ruling out a uniform slot swap.

A change to both models would reach 6,917 masculine and 729 feminine lemma bindings across 7,643 distinct lemmas. Querying both plural keys for each binding found 7,643 bindings with at least one oblique spelling absent from the direct set. These counts describe potential impact, not validated additions.

Only nine of the 46 spellings occurred in the bundled raw text, with 25 occurrences. चीजन के and चोरन के illustrate postpositional environments. Other matches include possible homographs such as मंचन. The two spellings found in the POS file were फलन and हजारन, tagged DEM and QC respectively. There is insufficient evidence here for a general direct plural rule. Prioritize clear noun uses without a postposition for speaker review. If confirmed as recognition variants only, test a separate analysis-only layer while preserving the generator.

### Bhojpuri

All 95 noun and eight adjective conflicts reproduce from the original data. Of 50 distinct conflicting surfaces, 43 occur in the raw text and 41 in the POS file. POS evidence supports adjective use of पुरनका and बड़ा (14 and 42 JJ occurrences). Both bind to the masculine kariyakkA model in Adj_m_vAlA. POS labels alone cannot establish feminine agreement. Check the gender and number of the modified noun in context before changing those bindings. For noun disagreements, review the 47 lemma labels individually. The source trace found no conversion error warranting a new form.

### Evidence and reproducibility

Run `python3 -B tools/trace_nominals.py "$extended" "$MAG_BUILD"` after generating the pilot table. Use the upstream HFST build pinned in the [comparison report](../apertium/README.md) with hfst-lookup on PATH. Each proof starts with the one-based CSV record in Bhojpuri's `lexicon/dict.final.txt` or Magahi's `lexicon.txt`. The source matcher independently transfers each literal variant by longest common prefix and requires a matching surface and complete feature sequence. Its scope is the observed conflicts.

Corpus counts use exact Unicode NFD spellings in each language's raw-text/*-all.txt and POS-tagged v1.3 files. Raw windows show up to two examples with three surrounding tokens on each side, possibly across punctuation. The POS adjacency counter only considers the next token in the same sentence. Raw and tagged collections may overlap. Neither corpus assigns morphological case here. Do not sum repeated surface counts across worksheet rows.

See the [dialect evidence and optional analyzer experiment](dialect-review.md) for follow-up decisions.
