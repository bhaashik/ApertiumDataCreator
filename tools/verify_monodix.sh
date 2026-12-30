#!/usr/bin/env bash
# Run after compiling the Java classes into bin. Leave tracked artifacts alone.
set -euo pipefail
cd "$(dirname "$0")/.."
d=$(mktemp -d "${TMPDIR:-/tmp}/monodix.XXXXXXXX")
extended=false
for arg in "$@"; do
    if [[ $arg == --extended ]]; then extended=true; fi
done
check_dictionary() {
    if git lfs pointer --check --file="$2"; then
        git lfs pointer --file="$1" | cmp - "$2"
    else
        cmp "$1" "$2"
    fi
}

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
    check_dictionary "$d/$lang.dix" "output/$lang-monodix.dix"
    if $extended; then
        mv "$d/$lang.dix" "$d/$lang.legacy.dix"
        python3 -B tools/bmm_notation.py "$d/$lang.legacy.dix" "$d/$lang.dix"
        check_dictionary "$d/$lang.dix" "output/hindi-extended/$lang-monodix.dix"
    fi
    lt-comp lr "$d/$lang.dix" "$d/$lang.lr.bin" &
    analyzer=$!
    lt-comp rl "$d/$lang.dix" "$d/$lang.rl.bin"
    wait "$analyzer"
    echo "$lang compiled in both directions"
done
python3 -B tools/audit_monodix.py "$d" "$@"
