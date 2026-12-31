# Plan for Hindi-based BMM monodix notation

Use the [bundled Hindi monodix](../../examples/apertium-hin.hin.dix.xml) at revision `d221428` as the reference for shared grammatical meanings, tag order and XML conventions. Keep Bhojpuri, Magahi and Maithili source data authoritative for which readings exist. Use the [upstream comparison](README.md) as an independent check. The first release changes notation only. Vocabulary repairs, spelling changes and importing upstream analyses require separate review.

## Starting differences

The Hindi file declares 79 distinct symbols. Each generated BMM file declares 71. Only seven names overlap with Hindi in each file — `n adj adv m f sg pl`. These are declarations, not a count of equivalent features. Inspect expanded analyses because paradigms can supply tags in stages.

| Feature | Current BMM | Hindi reference and proposed handling |
|---|---|---|
| Common nouns | `Gara<n><m><sg><3><d>` in Magahi | Hindi uses sequences such as `<n><m><sg><nom>`. Pilot `Gara<n><m><sg><nom><bmm_p3>` if direct case corresponds to nominative and person is source-specified. Test whether a reversible implicit default can avoid the extra tag. |
| Case | `d o` and markers such as `ko se` | Test direct → `nom` and oblique → `obl` by paradigm. Keep markers distinct from grammatical case. Preserve direct as an extension where nominative is too narrow. |
| Person and POS | `1 2 3 pn psp avy` | Use `p1 p2 p3` in Hindi person slots, `prn` for pronouns and `post` for postpositions. Split `avy` only with evidence for a specific class. |
| Verbs | `v`, source TAM and Hindi equivalents | Hindi has `vblex vbser vaux`. One observed order is `<vblex><tv><fut><p1><m><sg>`. Do not infer transitivity or auxiliary status. Preserve unspecified verb type explicitly if needed. |
| TAM | Both `ba` and `yeke` map to `nA` in the [translation table](../../TAM-Mapping.md) | Treat the Hindi translation as evidence, never as a unique key. Retain distinct source values even when both map to the same grammatical category. |
| Other features | `emph emph1 rednt rednt_e rednt_e1 hon dexis agr_* mood*` | Define each from source feature structures. Preserve agreement targets separately. Check honorifics against Hindi `frm fam pol` before claiming equivalence. |
| Script and XML | Case-sensitive WX, literal ZWNJ markers and specialized paradigm names | Hindi uses Devanagari and names such as `शुभकामना__n`. Keep WX during tag migration. Document script conversion separately. Use stable model and POS identifiers with unique edit suffixes where required. Keep one rule per slash variant. |

Examples are proposals pending review. The proposed `bmm_*` prefix distinguishes extensions from Hindi symbols. Use an existing Hindi tag whenever meaning and position match. Define extension order per POS after the shared sequence. Keep original strings and source locations in a separate mapping file. Differences that affect candidate identity must survive in the lexical output itself.

## Work sequence and acceptance criteria

1. **Freeze the baseline and write the crosswalk.** Pin the three LFS hashes and [audit results](../../output/audit). Extract declared and actually emitted symbols, ordered bundles, paradigm names, lemma conventions and direction restrictions. Publish a versioned TSV with language, source category and slot, old sequence, Hindi example, proposed sequence, inverse, evidence, status and rationale. Distinguish exact, conditional, extension and unresolved mappings. Cover every observed bundle. Include upstream Bhojpuri DIX and Magahi LexD equivalents in separate columns. Mark upstream Maithili unavailable.
2. **Pilot nouns and adjectives in all three languages.** Implement an opt-in notation profile in the writer with a separate output directory. Read structured fields before flattening tags. Validate the crosswalk against the 95 Bhojpuri and 46 Magahi noun disagreements. Use Maithili source slots and independent fixtures. Classify notation, lexical and linguistic disagreements separately. Preserve the three recorded slots of Maithili `ladZikI` without supplying a fourth.
3. **Extend POS by POS.** Process pronouns, postpositions and indeclinables, then verbs, TAM, agreement and emphasis. Write a grammar for each allowed sequence and reject undeclared tags. Add paired legacy and new analyzer and generator examples per language. Test repeated models, slash variants, homographs and TAM collisions. Preserve unclassified distinctions with documented extensions.
4. **Verify losslessness.** Compile all six FSTs. Run the source audit and exhaustive lookup on both profiles. For each surface compare the full new analysis set against the mapped old set. Map back and require exact recovery. For every old lexical input require identical generated surface sets under the new key. Check for additional keys, accidental many-to-one mappings and duplicate rules separately. Compare against independent hand-checked fixtures so a shared mapping error cannot pass unnoticed. Require zero unexplained differences. Keep the 38,222 unresolved references and one incomplete block visible as known source gaps.
5. **Publish and switch consumers.** Deliver a notation guide, machine-readable crosswalk, extension registry, per-language before/after examples and migration report. Update the upstream comparison, candidate lookup, training labels, setup and CI together. Version the analysis format in datasets. Retain the legacy profile and inverse converter until downstream users migrate. Switch defaults only after the full comparison passes and linguistic reviewers approve conditional mappings.

**First deliverable:** the inventory and proposed crosswalk, with a small three-language fixture set. Review direct case, noun person and verb classification before changing the production writer. No merge or regeneration is part of this planning step.

## Consumer migration status

The [versioned annotation pilot](../sentences/context/README.md) implements the dataset portion of step 5. Legacy output remains the default pending review of conditional mappings.
