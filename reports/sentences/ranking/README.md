# Contextual POS ranking for BMM

[Metrics](metrics.json) · [Development errors](development-errors.tsv) · [Ranker](../../../tools/context_ranker.py)

This experiment asks whether surrounding words help distinguish the parts
of speech offered by the analyzer. It uses existing corpus POS as weak
supervision. There are no human decisions on complete readings in this
experiment. Keep the ranker optional, especially for Magahi.

## Held-out results

| Language | Training positions | Eligible test / multi-POS | Word majority | Context | Corrected / lost |
|---|---:|---:|---:|---:|---:|
| Bhojpuri | 21,908 | 2,804 / 4,192 | 95.11% | 95.36% | 43 / 36 |
| Magahi | 11,109 | 1,449 / 2,200 | 96.55% | 95.65% | 17 / 30 |
| Maithili | 12,425 | 1,489 / 2,192 | 89.39% | 90.19% | 58 / 46 |

Percentages measure agreement with mapped POS on the eligible subset.
Of 8,584 distinct test positions with multiple candidate classes, 5,742
were eligible. Another 1,982 had no mapped tag, 86 had conflicting mapped
tags across duplicate sentences, and 774 had a mapped class missing from
the candidate set. Those exclusions make this an optimistic measure of
whole-pipeline performance. The baseline uses the most frequent eligible
class for a word in training, falling back to training class counts for
unseen words. Ties in metric calculations break alphabetically. No
top-score ties occurred on the eligible test positions.

| Development agreement | Word majority | Context |
|---|---:|---:|
| Bhojpuri | 95.40% | 96.41% |
| Magahi | 96.79% | 96.72% |
| Maithili | 88.50% | 89.20% |

Bhojpuri and Maithili gain seven and twelve correct test positions
respectively. Magahi loses thirteen. These small differences do not
justify switching production defaults. On development data, Magahi अब
has errors in both directions between adverb and indeclinable. Maithili
जे alone accounts for 54 disagreements between pronoun and indeclinable.
Prioritize those contrasts for human review using fresh training examples.
Keep the evaluation partitions out of subsequent annotation and fitting.

## Protocol

Use the [versioned context splits](../context/README.md). Within each
language each normalized sentence group and token index contributes once.
Duplicate annotations are pooled before checking eligibility. Only tokens
with at least two distinct first tags enter the experiment. NN and NNP
map to n, JJ to adj, RB to adv, PRP to prn, PSP to post, VM and VAUX to
bmm_v, CC and INJ to bmm_avy. Other tags supply no target. These broad
classes merge grammatical distinctions. Corpus tags, existing selections
and human labels are never prediction features.

Each language has its own averaged perceptron trained for six passes with
shuffle seed 42. It scores only classes present among the token's readings.
Features use the normalized surface, immediate left and right words, pairs
of those words, two-codepoint endings and sentence boundaries. The model
stores integer sums of post-update weights. Only their relative order
matters. No probabilities or confidence estimates are implied.

## Reproduce and use

Run `bash tools/verify_sentences.sh` with the [verified profiles](../README.md).
Set SENTENCES to the printed directory and MODELS to a new directory.

```bash
python3 -B tools/context_ranker.py train "$SENTENCES/context" "$MODELS"
cmp "$MODELS/metrics.json" reports/sentences/ranking/metrics.json
cmp "$MODELS/development-errors.tsv" reports/sentences/ranking/development-errors.tsv
for lang in bhojpuri magahi maithili; do
    python3 -B tools/context_ranker.py rank "$MODELS/$lang.json" \
        < "$SENTENCES/context/$lang-test.jsonl" > "$MODELS/$lang-ranked.jsonl"
done
```

For new input, pipe the Devanagari output of `tools/sentence_candidates.py`
to the matching language's rank command. Use the baseline export. The
ranker adds `ranker` to each sentence and `pos_ranks` to each token.
Look up the candidate's first tag in this map. Rank 1 is highest. Ties
share a rank, including all readings within a class. Empty candidate sets
get an empty map. The baseline candidate order and selected field stay
unchanged. Lemma, case, number, TAM and dialect choices within a class
still need contextual annotation. Do not use predicted ranks as gold.

The corpora come from [Project Varanasi](https://github.com/singhakr/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources),
NLPRL, IIT (BHU), Varanasi, under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
