# Coordinator instructions

Send the reviewer guide (README.md) and the relevant blank XLSX file.
Keep JSONL manifests and model diagnostics with the coordinator. Record
reviewer codes separately. Preserve the master copies. The manifests fix
candidate order, sentence number, source line, token ID, zero-based index,
sample stratum, legacy and extended keys, and any verb metadata. An
annotation identifies a language, normalized sentence group and position.
Repeated copies receive the same decision. Count independent groups once.

## Sampling

Each language contributes 120 distinct training groups from bmm-context-v1.
Development and test sentences are excluded by the shared token-sequence
hash. No predictions or original POS hints appear on the worksheets.

| Items per language | Selection |
|---:|---|
| 30 | Existing pilot, ten each for POS, lemma and feature contrasts |
| 15 | Multi-POS focus words nominated from development error patterns |
| 15 | Multi-POS forms with 1–4 eligible training observations |
| 15 | Two or more verb readings |
| 15 | Two or more nominal or adjectival readings |
| 10 | Ambiguous words with a function-word or adverb candidate |
| 10 | Spelling probes from the previous corpus review, possibly unknown |
| 10 | Additional unknown tokens |

The sampler uses sentence lengths 4–20 and at most 14 readings. It cycles
through distinct surfaces before repeating a spelling, excludes already
used groups and shuffles options and items with seed 713. The 90 original
pilot items keep their IDs. Do not count them twice. Reuse complete keys
when merging older responses because option numbers have changed.
The spelling probes used previous corpus-wide vocabulary research. This
purposeful sample is for training and error discovery only. Do not use it
to estimate population accuracy or as an independent benchmark.

## Validation and adjudication

Use Python 3.10 or later with openpyxl and XlsxWriter. From repository root,
set the language and use new output paths for every command. Reviewer and
coordinator filenames below are examples.

```bash
lang=magahi
manifest=reports/sentences/review/$lang.jsonl
python3 -B tools/morph_review.py check "$manifest" A.xlsx A.jsonl
python3 -B tools/morph_review.py check "$manifest" B.xlsx B.jsonl
python3 -B tools/morph_review.py check "$manifest" A.xlsx comparison.json --second B.xlsx
```

Check that both reviews reach 120 items. Blank rows remain incomplete.
The checker rejects missing prompts, edited candidate lists, duplicate
items, invalid choices and missing required reasons. Exact agreement
compares decisions and the complete unordered set of selected readings.
Calculate agreement as exact_agreement / paired only when paired is
positive. The comparison file flags every paired decision except matching
accepted sets. Inspect dialect notes and correction proposals in both
JSONLs separately, including cases where the accepted readings agree.
The comparison file contains no automatic adjudications.

The adjudicator fills one clean copy per language after consulting both
reviews. If the evidence remains insufficient, retain uncertain or missing.
Validate each final sheet and assemble a single file with unique IDs.

```bash
for lang in bhojpuri magahi maithili; do
  python3 -B tools/morph_review.py check "reports/sentences/review/$lang.jsonl" \
    "$lang-final.xlsx" "$lang-final.jsonl" || exit 1
done
cat bhojpuri-final.jsonl magahi-final.jsonl maithili-final.jsonl > decisions.jsonl
python3 -B tools/annotation_data.py "$SENTENCES" reviewed-v1 --annotations decisions.jsonl
```

Set SENTENCES to the baseline directory printed by
`bash tools/verify_sentences.sh`. Keep original review JSONLs as the
evidence archive. The sentence importer carries decisions and both
notations into the dataset while leaving the candidate list intact.
Only adjudicated accepted readings can supply morphological supervision.
The existing POS ranker uses weak corpus tags and does not train on
these decisions. Store returned workbooks outside version control.

To regenerate blank copies from the verified splits in a fresh directory,
run `python3 -B tools/morph_review.py build "$SENTENCES/context" /tmp/new-review`.
Compare JSONL manifests before reusing label files. The hand-written
reviewer guide and this protocol remain in the repository.
