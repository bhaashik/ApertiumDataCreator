#!/usr/bin/env bash
# Recheck the Project Varanasi restoration against the original trial audit.
set -euo pipefail
cd "$(dirname "$0")/.."
d=$(mktemp -d "${TMPDIR:-/tmp}/maithili-trial.XXXXXXXX")
echo "$d"
base=input/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/maithili
mkdir -p "$d/$base"
cp -r "$base/paradigms" "$d/$base/"
ln -s "$PWD/input/repairs" "$d/input/repairs"
ln -s "$PWD/$base/lexicon.txt" "$d/$base/lexicon.txt"
test "$(git hash-object "$base/lexicon.txt")" = c0e946f56b1136d14c0d258dba085facd56e5367
source_file=${1:-"$base/paradigms/PstPerf_Plus_Aux_e1_yale.p"}
test "$(git hash-object "$source_file")" = 287a413ccba09d933bac8bcfeb84fadd8cccb12d
cp "$source_file" "$d/$base/paradigms/PstPerf_Plus_Aux_e1_yale.p"
java -cp bin bhaashik.morph.ApertiumCreatorMain "$d/$base/paradigms" "$d/$base/lexicon.txt" . "$d/maithili.dix" Maithili >"$d/build.log" 2>&1
for dir in lr rl; do
    lt-comp "$dir" "$d/maithili.dix" "$d/maithili.$dir.bin"
done
PYTHONPATH=tools python3 -B - "$d" <<'PY'
import sys
import audit_monodix as audit
from pathlib import Path
from recover_candidates import REPORTS
from review_function_words import query
d = Path(sys.argv[1])
audit.INPUT = d/'input'
if audit.audit(d,'maithili',False,True):
    raise SystemExit(1)
if (d/'maithili.json').read_bytes() != (REPORTS/'maithili-trial.json').read_bytes():
    raise ValueError('Restored audit differs from the frozen trial')
expected = {'pahuzcalahUz':'pahuzca', 'bEsalo':'bEsa', 'xabocalO':'xaboca',
            'xeKalahUz':'xeKa', 'BetalO':'Beta', 'uTalO':'uTa', 'liKalo':'liKa'}
for word, readings in query(d/'maithili.lr.bin', expected):
    if expected[word]+'<v><yale><yA><emph1>' not in readings:
        raise ValueError((word,readings))
print('The restored paradigm matches the trial and all seven corpus probes.')
PY
