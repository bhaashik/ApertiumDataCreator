# Pronouns, postpositions and indeclinables

The [review script](../../tools/review_function_words.py) compared the two local profiles on every XML path headed by `prn`, `post`, `adv` or `bmm_avy`. It checked complete analyzer outputs including homographs, inverse-mapped generator inputs and their full surface sets, and agreement with the XML relation. There were no discrepancies.

| Language | Distinct surfaces | Generator keys | Distinct pairs | Surfaces with multiple readings |
|---|---:|---:|---:|---:|
| Bhojpuri | 34,695 | 12,819 | 36,762 | 1,963 |
| Magahi | 81,184 | 17,404 | 83,025 | 2,882 |
| Maithili | 28,935 | 10,599 | 30,815 | 2,323 |

## Which distinctions should be preserved?

* **Conjunctions and interjections.** The [source category table](indeclinables.tsv) recovers 606 language, surface and analysis combinations from the XML paradigm references. Of these, 602 have one category. The lexicons explicitly assign both categories to `aba` in each language and `hI` in Maithili. Both paths already share one lexical string in legacy output. Join the table on all three keys when preparing contextual features. Keep both alternatives when present. A conjunction label alone cannot distinguish coordination and subordination.
* **हम and हमनी.** Local Bhojpuri and Magahi preserve singular and plural readings of `hama`. The upstream Bhojpuri analyzer supplies plural pronoun readings and Magahi supplies singular among other analyses. Magahi upstream treats हमनी as a noun in the tested spelling. Keep its BMM first-person plural pronoun reading. It occurs in [Pro_d_u.p](../../input/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/magahi/paradigms/Pro_d_u.p) and as a plural pronoun in [MGTB](https://github.com/UniversalDependencies/UD_Magahi-MGTB/blob/1cf15e349c236f6e6100796d92d74baa9cae26d3/mag_mgtb-ud-test.conllu) s1979 and s2045. BHTB f3-58 and f3-59 also mark first-person plural. The annotations vary elsewhere, so avoid a categorical number rule for every context.
* **Dialect evidence.** [Grierson's comparative vocabulary](https://doi.org/10.5281/zenodo.23216028), items 14–19, records *ham* for “I”, Magahi *hamanī* and *ham sab* for “we”, Northern Bhojpuri *hamanī* and Southern *hamanī-kā*. Item 18 records Northern *tē̃* and Southern *tū*. Preserve the observed forms and the distinction between a single token and a phrase. These prompts do not establish exclusive regional labels.
* **के.** Both upstream analyzers and both local counterparts allow postposition and pronoun readings. Their interrogative lemma conventions differ. The Maithili dictionary also has interjection and noun readings. Preserve all candidates.
* **Maithili अहाँ.** The first slot of [Pro_self.p](../../input/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/maithili/paradigms/Pro_self.p) gives `apane/ahAz` under `woz`. The shared feature table (Pro_self, line 3749) specifies second person, oblique and honorific. The Maithili lexicon also lists `ahAz` under Advrb at record 23371. Grierson item 18 supports the second-person use but cannot establish case or invalidate the adverb. Keep both and flag direct-case usage for sentence review.

## External comparison

[Recognized surfaces](function-words.tsv) include all local and upstream analyses. A shared class is a broad POS overlap only. The comparison groups upstream conjunction and interjection tags under `bmm_avy`. It does not require identical lemmas or feature bundles.

| Language | Shared class | Other analysis only | Unrecognized upstream | Script review |
|---|---:|---:|---:|---:|
| Bhojpuri | 55 | 23 | 23,553 | 11,064 |
| Magahi | 74 | 514 | 67,686 | 12,910 |

This probes local forms in the reverse direction from the [earlier comparison](../apertium/README.md). Only alphabetic WX strings that survive script round-trip without Latin residue or literal ZWNJ were queried. The many unrecognized forms include inflected and attached variants. These counts measure spelling and inventory overlap, not linguistic accuracy. No external Maithili analyzer was available.

## Reproduce

Use the [pinned upstream builds](../apertium/README.md), with Bhojpuri compiled by `lt-comp lr` and Magahi's `mag.automorf.hfst`. With HFST and lttoolbox on PATH run

```bash
python3 -B tools/review_function_words.py "$LEGACY" "$EXTENDED" "$BHO_LR" "$MAG_HFST"
```

The first two directories must contain the XML and binaries from their respective verification runs. See [reference notes](dialect-review.md) for treebank snapshots and licensing. Production files and the optional nominal pilot remain unchanged.
