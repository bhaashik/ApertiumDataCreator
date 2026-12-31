#!/usr/bin/env bash
# Exercise both compiled profiles, then export and audit every POS corpus.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${LEGACY:?Set LEGACY to the directory with the original FSTs}"
: "${EXTENDED:?Set EXTENDED to the directory with Hindi-extended v1 FSTs}"
target=$(mktemp -d "${TMPDIR:-/tmp}/sentences.XXXXXXXX")
echo "Candidate records and reports in $target"
python3 -B -m unittest discover -s tools -p 'test_*.py'
for lang in bhojpuri magahi maithili; do
    python3 -B tools/sentence_candidates.py "$EXTENDED" "$lang" --corpus \
        > "$target/$lang.jsonl" 2> "$target/$lang.stats" || { cat "$target/$lang.stats" >&2; exit 1; }
done
python3 -B tools/audit_sentences.py "$target" "$LEGACY" > "$target/coverage.json"
cmp "$target/coverage.json" reports/sentences/coverage.json
echo "All three corpora matched the legacy analyzers and saved coverage."
python3 -B tools/unknowns.py "$target" "$EXTENDED" "$LEGACY" "$target/recovery"
# The separate provenance investigation also writes TSVs here and needs external UD files.
for report in reports/sentences/recovery/{bhojpuri,magahi,maithili}-{unknown,spans}.tsv \
              reports/sentences/recovery/{bhojpuri-lex2.tsv,summary.json}; do
    cmp "$report" "$target/recovery/${report##*/}"
done
echo "Supplemental FST, span readings and unknown counts verified."
python3 -B tools/annotation_data.py "$target" "$target/context"
for file in manifest.json pilot.jsonl; do
    cmp "reports/sentences/context/$file" "$target/context/$file"
done
echo "Versioned sentence partitions and annotation pilot verified."
