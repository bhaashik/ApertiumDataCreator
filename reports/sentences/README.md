# Sentence candidates for Bhojpuri, Magahi and Maithili

[Coverage](coverage.json) measures the bundled v1.3 POS corpora. Of 632,418
token positions across 43,334 sentence records, 254,141 have multiple
readings and 83,737 have one. Another 185,203 converted to WX but had no
reading in either analyzer. The 109,163 positions marked `script_review`
include punctuation and input that could not be converted safely. The
remaining 174 positions were empty. Agreement between analyzers measures
conversion fidelity. It cannot establish linguistic correctness or coverage
of every dialect.

## Reproduce

From the repository root with Java classes built in `bin` and Apertium
on PATH (in Cloud, `source /workspace/.apertium/activate`), run
`bash tools/verify_profiles.sh`. This rebuilds both profiles, compares
source audits, checks byte restoration and compares every analyzer and
generator result set against the XML relation and across profiles.
The [profile reports](../notation/) count distinct pairs separately from
duplicate paths. The final stage exports the corpora to a temporary
directory, compares their readings with the legacy analyzer and checks
the saved coverage.

To reuse existing builds, set `LEGACY` and `EXTENDED` to the output
directories printed by `bash tools/verify_monodix.sh --all` and
`bash tools/verify_monodix.sh --extended --all` respectively. Then run

```bash
export LEGACY EXTENDED
bash tools/verify_sentences.sh
printf 'के अब के ।\n' | python3 -B tools/sentence_candidates.py "$EXTENDED" magahi
python3 -B tools/sentence_candidates.py "$EXTENDED" maithili --corpus > /tmp/maithili.jsonl
```

Use one whitespace-tokenized sentence per line. Add `--wx` for WX input.
The exporter writes JSON Lines to stdout and parser counts to stderr.
The corpus reader retains decimal IDs and source lines. It recovered 26
joined Magahi rows and 14 shifted Maithili rows. It split 381 untagged
Maithili lines on whitespace. Check these records before annotation.

## Using the records

Each token carries all distinct readings in both notations. Source POS
is separate metadata and never filters candidates. Leave the selection
unset until contextual annotation. A POS tag alone cannot choose between
lemmas or inflections. Keep identical sentence groups together when
splitting data for training and evaluation. The group key uses normalized
token text and ignores POS and line numbers. No classifier is trained here.

See the [unknown-word audit and optional recovery layer](recovery/README.md) for source evidence, coverage and the `--recover` option.

The [contextual annotation pilot](context/README.md) covers duplicate-safe splits, review decisions and versioned training labels.

The [contextual ranking experiment](ranking/README.md) compares a word-majority baseline and a contextual POS model on the versioned splits.

See the [three-language review workbooks](review/README.md), [coordinator instructions](review/coordinator.md) and [Magahi regression diagnosis](ranking/magahi/README.md).
