# Verb, TAM, auxiliary and honorific review

**Decision.** Retain Hindi-extended v1 and expose BMM category and agreement information alongside candidates. The Maithili profiles include the [restored source paradigm](../../input/repairs/README.md). The new [feature table](verb-features.tsv) gives each observed verb bundle a unique source category within its language. The [lookup helper](../../tools/verb_candidates.py) preserves the original candidate array and attaches metadata to each verb reading. This supports contextual disambiguation without ranking candidates.

## Exhaustive checks

| Language | Analyzer inputs | Generator inputs | Distinct verb pairs | Surfaces with multiple verb readings | Also have nonverb readings |
|---|---:|---:|---:|---:|---:|
| [Bhojpuri](bhojpuri-verbs.json) | 817,281 | 554,680 | 1,691,680 | 398,790 | 4,129 |
| [Magahi](magahi-verbs.json) | 896,358 | 682,026 | 2,624,338 | 470,338 | 5,225 |
| [Maithili](maithili-verbs.json) | 893,415 | 520,151 | 2,440,447 | 415,119 | 7,208 |

Every distinct verb pair in the converted XML occurred in both compiled directions. For every surface the converted legacy analysis set, including homographs, matched the extended analyzer. The corresponding lexical keys produced identical generation sets. The checks cover 6,756,465 pairs. Multiple XML paths can yield the same pair. The audit preserves XML path counts separately.

## Which distinctions matter?

* **Tense, aspect and mood (TAM).** The [translation table](../../TAM-Mapping.md) has five observed many-to-one groups. Hindi nA covers ba and yeke, yA covers ila and yale, yA1 covers ila1 and yale1, wA_huA covers wa1 and wai1, and hE covers A and hE. Keep both fields even when identical. Retain mood versus mood1 and negation. The root category has no TAM.
* **Auxiliaries.** Bhojpuri and Maithili each have 44 source categories. Magahi lacks a realized hE_neg category. A category name such as PstPerf_Plus_Aux_yale describes a construction. It cannot establish that the token itself is an auxiliary. Keep the broad verb tag. Use source category as evidence alongside the sentence.
* **Agreement.** Preserve gender, number and person only where the source specifies them. The separate agr_* attributes in other categories must not be copied onto verbs. Missing values are null in the helper. Registered slots reflect the original feature table, including Hindi-oriented distinctions. They need not describe overt agreement in every dialect.
* **Honorifics.** Each language has 12 marked bundles, six Future, three subj and three hE_spl_h. All mark second person. False means the flag is absent. [Magahi LexD](https://github.com/apertium/apertium-mag/blob/b181381c10d4c41cd250704c3a4f59ba3e85e1cc/apertium-mag.mag.lexd#L943-L965) distinguishes subject person from object person and honorific level. Do not reinterpret object honorifics as BMM second-person agreement or force a Hindi politeness grade.
* **Ambiguity.** Maithili `mAraba` has 13 verb readings, including a gerund and six honorific future readings. Its honorific slots 3, 7, 11, 15, 19 and 23 include gender-unspecified alternatives. The pilot keeps all of them. The exact slots are regression-tested.

## Reference checks and unresolved forms

The [surface worksheet](verb-surfaces.tsv) compares distinct spellings tagged VERB or AUX in [UD Bhojpuri BHTB](https://github.com/UniversalDependencies/UD_Bhojpuri-BHTB/tree/437892516af811c92df320b4c66801e5c7efea06) and [UD Magahi MGTB development data](https://github.com/UniversalDependencies/UD_Magahi-MGTB/tree/1cf15e349c236f6e6100796d92d74baa9cae26d3). Both treebanks are CC BY-SA 4.0. The table groups annotations by spelling with sentence/token references. See [upstream packages](../apertium/README.md) for Apertium provenance and GPL terms. Keep these reference data separate from training labels.

| Language | Both analyzers have a verb | BMM alone | Apertium alone | Neither | Script review |
|---|---:|---:|---:|---:|---:|
| Bhojpuri | 10 | 152 | 6 | 206 | 2 |
| Magahi | 120 | 95 | 145 | 206 | 64 |

This is broad verb coverage. It cannot establish lemma, TAM, syntactic role or correctness. Script review excludes forms without an exact Devanagari–WX round trip. Repeated sentences and mixed analyses occur. Inspect individual tokens before changing a paradigm. No comparable Maithili treebank or Apertium package was used.

Of the convertible spellings tagged future at least once, 2 of 7 Bhojpuri and 4 of 67 Magahi had a local future reading. Five Magahi spellings have independent UD and upstream future support but lack the local future reading.

| Spellings | Evidence | Disposition |
|---|---|---|
| कहब, चलब, रहब | MGTB s2058/10, s1736/5 and s1713/8 among others. The lexicon points to [uTa](../../input/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/magahi/paradigms/Future.p#L152-L156). Its first slot supplies uTabE and uTabo. The kara block separately supplies karaba. | Check the bare -b alternative in context. The kara example alone does not authorize extending uTa. |
| देब, देबो | MGTB s1944/30 and s2089/6. The lexicon refers to a missing xe future model. देबो already has a local emphatic aspect reading. | Recover the missing model or review a separate recognition rule. Preserve the existing reading. |

UD gives no person for these cited future analyses. Upstream can offer more than one person or an infinitive. Adding fully specified BMM bundles now would require guessing. No generation rule or experimental reading was introduced.

### Regional and historical controls

[Grierson, Linguistic Survey of India, comparative vocabulary, CLDF v1.1](https://doi.org/10.5281/zenodo.23216028), items 126, 128 and 151–156, distinguishes Northern and Southern Bhojpuri copulas. Compare the nasalized first-person forms in item 126 with BMM's unnasalized `bAtI` and `bAnI`. Keep nasalization visible. For items 151 and 153, Bhojpuri `mAraba` and `mArI` and Maithili `mAraba` and `mArawa` admit the expected person. Magahi item 151 uses a different root. The probe `pItaba` lacks the target future reading, while the first-person masculine singular generator gives `pItabE` and `pItabo`. A historical prompt cannot assign a modern regional label.

[Grambank](https://github.com/grambank/grambank/blob/37f73da55cf8b426c82383f46a972bc59ce6cf76/cldf/values.csv) GB415 records second-person politeness distinctions in all three languages. The Magahi note specifically discusses oblique pronouns. GB170 for Maithili notes restricted literary agreement. These are secondary summaries of Shukla, Verma and Yadav, not verb-by-verb evidence. See [source limits](dialect-review.md).

## Reproduce

Use activated lttoolbox and the legacy and extended build directories. For the reference worksheet, also provide HFST, the two pinned CoNLL-U files and the upstream LR analyzers.

```bash
for lang in bhojpuri magahi maithili; do
    python3 -B tools/audit_verbs.py "$lang" "$LEGACY" "$EXTENDED"
done
python3 -B tools/review_verbs.py "$EXTENDED" "$BHTB" "$MGTB" "$BHO_LR" "$MAG_HFST"
echo mAraba | python3 -B tools/verb_candidates.py "$EXTENDED" maithili
export LEGACY EXTENDED
python3 -B -m unittest discover -s tools -p 'test_*.py'
```
