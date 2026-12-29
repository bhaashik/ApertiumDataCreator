#!/usr/bin/env bash
# Run after compiling the Java classes into bin. Leave tracked artifacts alone.
set -euo pipefail
cd "$(dirname "$0")/.."
d=$(mktemp -d "${TMPDIR:-/tmp}/monodix.XXXXXXXX")
echo "Outputs and source audit reports in $d"
for lang in bhojpuri magahi maithili; do
    base="input/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/$lang"
    lex="$base/lexicon.txt"
    if [[ $lang == bhojpuri ]]; then
        base=input/bhojpuri/morphological-paradigms-and-lexicon
        lex="$base/lexicon/dict.final.txt"
    else
        cmp "$lex" "input/$lang/morphological-paradigms-and-lexicon/lexicon/dict.final"
    fi
    java -cp bin bhaashik.morph.ApertiumCreatorMain "$base/paradigms" "$lex" . \
        "$d/$lang.dix" "${lang^}" >"$d/$lang.log" 2>&1 || { tail "$d/$lang.log"; exit 1; }
    saved="output/$lang-monodix.dix"
    if git lfs pointer --check --file="$saved"; then
        git lfs pointer --file="$d/$lang.dix" | cmp - "$saved"
    else
        cmp "$d/$lang.dix" "$saved"
    fi
    lt-comp lr "$d/$lang.dix" "$d/$lang.lr.bin" &
    analyzer=$!
    lt-comp rl "$d/$lang.dix" "$d/$lang.rl.bin"
    wait "$analyzer"
    echo "$lang compiled in both directions"
done
python3 -B tools/audit_monodix.py "$d" "$@"
