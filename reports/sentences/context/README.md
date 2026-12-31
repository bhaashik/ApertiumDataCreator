# Contextual annotation pilot

[90 training examples](pilot.jsonl) · [Split counts](manifest.json) · [Export tool](../../../tools/annotation_data.py)

The pilot uses the baseline analyzers and the Project Varanasi v1.3 POS
corpora. The first ten eligible examples per language and contrast are
included, with at most one per sentence group. Reviewers see the whole
sentence and every candidate without the source POS hint. The pilot covers
different parts of speech, different lemmas within a part of speech, and
different feature bundles for the same lemma. A token meeting multiple
criteria takes the first applicable category in that order. Sentences have
4–20 positions and the marked token has 2–8 readings. This is a convenience
sample for checking the annotation procedure.

## Partitions

| Corpus | Train | Development | Test |
|---|---:|---:|---:|
| Bhojpuri | 11,730 | 1,395 | 2,134 |
| Magahi | 12,273 | 1,419 | 1,322 |
| Maithili | 10,455 | 1,287 | 1,319 |
| Total sentences | 34,458 | 4,101 | 4,775 |

The full export preserves 632,418 positions and 1,103,769 readings.
The 28,367 distinct token sequences across languages occur in exactly one
partition each. Compute the existing SHA-256 group ID over the NFD token
array, stripping leading byte order marks. The integer digest modulo ten
assigns buckets 0–7 to train, 8 to development and 9 to test. Language,
POS, file order and labels do not influence partitioning. The 80/10/10
target applies to groups, so repeated sentences change the row proportions.
Near duplicates, tokenization changes and shared source documents can
still cross partitions. Keep source POS out of model inputs. Evaluate
duplicates separately or weight each group once. The corpus-derived
supplement is excluded because its vocabulary was selected on all splits.

## Review procedure

1. Copy [pilot.jsonl](pilot.jsonl) into a separate working file. Each
   record has a zero-based token index, full context and candidate keys.
   Read the indicated occurrence in context. Preserve dialect spellings.
2. Keep the ID unchanged. For `accepted`, put one or more complete
   Hindi-extended candidate strings into `readings`. Use multiple strings
   only when all are acceptable. Use `uncertain` when evidence is
   insufficient or `missing` if no candidate fits. Both require an empty
   array. Leave unfinished rows out of the submitted file.
3. Submit one JSON object per line containing `id`, `decision` and
   `readings`. The importer ignores other fields. It checks the supplied
   keys against the actual candidates and derives their legacy equivalents.
   Reconcile independent reviews before importing. Duplicate IDs are rejected.
4. The ID combines dataset version, profile, language, sentence group and
   token index. An annotation applies to repeated identical contexts in
   that language. If external discourse changes the interpretation, use
   `uncertain`. Only accepted readings are eligible as training targets.
   Original candidates and the baseline `selected` field stay unchanged.

## Reproduce

Follow the [sentence setup](../README.md). Run `bash tools/verify_sentences.sh`
with both FST directories set. It prints the baseline directory and compares
the new context manifest and pilot with the saved files. For a separate run
set SENTENCES to the printed directory. Each destination must be new.

```bash
python3 -B tools/annotation_data.py "$SENTENCES" /tmp/context-v1
python3 -B tools/annotation_data.py "$SENTENCES" /tmp/reviewed-v1 --annotations decisions.jsonl
```

Each language has train, dev and test JSONL files. The sentence schema
remains 1. Added fields are `dataset=bmm-context-v1` and `split`. Reviewed
tokens also have `annotation` with decision, readings and legacy keys.
No automatic gold labels or trained model are included.

## Migration examples

Each row shows one verified candidate. Keep the whole array in downstream
tools. The upstream examples come from the [reference comparison](../../apertium/README.md)
and use independent lemma conventions.

| WX input | Legacy | Hindi-extended v1 | Example upstream reading |
|---|---|---|---|
| Bhojpuri ke | `ke<psp>` | `ke<post>` | `का<post><gen><m><pl>` |
| Magahi cora | `cora<n><m><sg><3><d>` | `cora<n><m><sg><nom><bmm_p3>` | `cor<n><nom>` |
| Maithili pahuzcalahUz | `pahuzca<v><yale><yA><emph1>` | `pahuzca<bmm_v><bmm_yale><bmm_yA><bmm_emph1>` | Unavailable |

Bhojpuri ke also has three pronoun readings. Magahi cora also has plural
direct and singular oblique readings. The Maithili example retains both
TAM fields. Use the [whole-bundle inverse](../../../tools/bmm_notation.py)
to compare with legacy tools. The default dictionary profile stays unchanged
pending linguistic review.

The [CI workflow](../../../.github/workflows/morphology.yml) runs tests
without FSTs on relevant pull requests. A manual run retrieves all six
published dictionaries, compiles both directions and checks the sentence
pipeline. For exhaustive source regeneration and all-key comparisons use
`bash tools/verify_profiles.sh` after building the Java classes.

The pilot is derived from [Project Varanasi](https://github.com/singhakr/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources),
NLPRL, IIT (BHU), Varanasi, under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
