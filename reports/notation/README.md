# Hindi-extended v1 notation for Bhojpuri, Magahi and Maithili

This opt-in profile uses the [Hindi reference](../../examples/apertium-hin.hin.dix.xml) for shared grammatical tags and preserves BMM-specific distinctions. The [converted dictionaries](../../output/hindi-extended/) sit beside the legacy output at revision `d221428`. Both profiles keep WX spelling, lemma choice, tags on the lexical side, slash variants as separate rules, repeated entries, stems, ZWNJ markers, paradigm identifiers and XML layout. There is no upstream vocabulary import.

## How to read the crosswalk

* [Symbols](symbols.tsv) maps each of the 71 legacy declarations. The extended profile declares 74 symbols, including the contextual additions `fut`, `inf` and `bmm_p3`. Of the 74 symbols, 16 are Hindi names and 58 use the BMM prefix. Some legacy declarations are unused.
* [Ordered sequences](bundles.tsv) gives the authoritative conversion in both directions for all 486 observed bundles. Each column is unique. Whitespace separates tags. Always map the **entire sequence**. Replacing symbols individually would miss changes in position, person and TAM.
* [Source slots](sources.tsv) links each bundle to the languages and paradigm categories where it occurs. Slots are one-based positions from the feature tables, including reserved positions. When multiple slots encode the same sequence, all possible positions are listed. No new dialect or slot identity is inferred from the tags.

## Differences from legacy BMM and upstream

| Context | Original BMM | Hindi-extended v1 | Rationale |
|---|---|---|---|
| Noun | `Gara<n><m><sg><3><d>` | `Gara<n><m><sg><nom><bmm_p3>` | Keep the Hindi POS, gender, number, case prefix. Preserve explicit noun person after case. |
| Pronoun | `pn sg 1 d` | `prn p1 sg nom` | Place person before number. No personal subclass or gender is inferred. |
| Postposition | `psp` | `post` | Same broad POS as the Hindi and upstream Bhojpuri examples. Preserve attached markers such as both occurrences of `kA` when present. |
| Adjective | `adj pl o emph1` | `adj pl obl bmm_emph1` | Retain the emphasis distinction. |
| Future | `v m sg 1 gA gA` | `bmm_v fut p1 m sg bmm_gA bmm_gA` | Follow the Hindi future order while keeping both original TAM fields, even when identical. |
| Nonfinite | `v yeke nA emph1` and `v ba nA emph1` | `bmm_v inf bmm_yeke bmm_nA bmm_emph1` and `bmm_v bmm_ba bmm_nA bmm_emph1` | The source distinguishes infinitive and gerund. Their shared Hindi translation cannot identify either one alone. |

**Interpretation limits.** In v1, `nom` encodes source direct case and `obl` encodes oblique. Direct is a provisional alignment with Hindi nominative, not proof of syntactic equivalence. Within BMM v1 the reverse mapping always recovers `d`. Neither native Hindi readings nor external analyses should be decoded using this inverse. Unspecialized `v` and `avy` become `bmm_v` and `bmm_avy`. Hindi distinguishes lexical, auxiliary and copular verbs and several conjunction types. The legacy lexical strings alone do not license those splits. The profile keeps `hon`, `dexis`, agreement targets, emphasis, mood, reduplication and remaining source or translation markers under their exact case-sensitive names with a `bmm_` prefix. No missing feature is filled in.

The [Apertium comparison](../apertium/README.md) and TSVs use the legacy profile. Upstream Bhojpuri already uses noun `nom/obl` and `vblex`. Upstream Magahi uses Latin lemmas, LexD and tags such as `v pp` and `n nom`. For example, the Magahi source for आँखन in the comparison uses `nom` on the plural, whereas our reading retains `obl`. Conversion leaves that disagreement visible. There is no verified upstream Maithili mapping. Keep a profile identifier with candidate datasets. For legacy tools, reverse the whole lexical form via `bmm_notation.lexical(value, reverse=True)` before comparison. Candidate ordering carries no ranking information.

## Run and verify

From the repository root after compiling Java and activating lttoolbox, run

```bash
bash tools/verify_monodix.sh --extended --all
```

The script regenerates each legacy dictionary, checks the original XML or LFS pointer, converts in a temporary directory, verifies the reverse transformation before writing, checks the extended artifact, compiles LR and RL and audits all candidate sets. Omit `--extended` for legacy behavior. Omit `--all` for the smaller probe set. Add `--strict` to fail on the known 44,807 unresolved source references and the incomplete Maithili block. Neither profile supplies those missing data.

For an individual materialized dictionary, with new output filenames, run

```bash
python3 -B tools/bmm_notation.py original.dix extended.dix
python3 -B tools/bmm_notation.py --reverse extended.dix restored.dix
cmp original.dix restored.dix
```

The converter targets the current generated UTF-8 layout. Use real XML rather than Git LFS pointer text. It rejects unknown sequences, ambiguous mappings and existing output paths. The inverse requires the v1 tables and the unmodified generated layout. It needs no copy of the input XML. A round trip restores the information present in that XML. It cannot recover distinctions already absent from the legacy file.

Use the directories printed by legacy and extended verification runs for the optional FST fixtures. To query a converted dictionary, pass the extended binary directly to the existing lookup tool.

```bash
LEGACY="$legacy" EXTENDED="$extended" python3 -B tools/test_bmm_notation.py
echo Gara | python3 tools/morph_candidates.py "$extended/magahi.lr.bin"
echo 'Gara<n><m><sg><nom><bmm_p3>' | python3 tools/morph_candidates.py --generate "$extended/magahi.rl.bin"
```

Maintainers can rebuild all three tables from a verified legacy directory with `python3 -B tools/build_notation_registry.py "$legacy"`. Review every change and version any incompatible sequence updates. The audit checks the frozen crosswalk against the original source slots, then compares the expanded XML and both compiled FSTs. The paired tests also check the actual legacy and extended binaries directly on selected forms.

## Verified snapshot

[Round-trip hashes and exhaustive counts](verification.json) cover all three files. Each restored file matched its original byte for byte. The extended source and FST audits generated byte-identical JSON to the [legacy audits](../../output/audit/) after checking 9,264,542 analyzer inputs and 4,475,329 generator inputs across the three languages. All six transducers compiled with no candidate discrepancies against their respective XML. The XML round trip and the bijective bundle table connect those checks across profiles.

See the [function-word review](function-words.md) and [verb audit and feature lookup](verbs.md) for the next two phases.
