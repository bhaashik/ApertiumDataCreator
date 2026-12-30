#!/usr/bin/env bash
# Isolate the Project Varanasi file from the frozen release and all tracked inputs.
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
test "$(git hash-object "${1:?Pass the original PstPerf_Plus_Aux_e1_yale.p}")" = 287a413ccba09d933bac8bcfeb84fadd8cccb12d
cp "$1" "$d/$base/paradigms/PstPerf_Plus_Aux_e1_yale.p"
java -cp bin bhaashik.morph.ApertiumCreatorMain "$d/$base/paradigms" "$d/$base/lexicon.txt" . "$d/maithili.dix" Maithili >"$d/build.log" 2>&1
for dir in lr rl; do
    lt-comp "$dir" "$d/maithili.dix" "$d/maithili.$dir.bin"
done
PYTHONPATH=tools python3 -B - "$d" <<'PY'
import csv, sys
import audit_monodix as audit
from pathlib import Path
from recover_candidates import REPORTS
from review_function_words import query
d = Path(sys.argv[1])
audit.INPUT = d/'input'
if audit.audit(d,'maithili',False,True):
    raise SystemExit(1)
with (REPORTS/'maithili-unknown.tsv').open() as f:
    unknown = {r['WX']:int(r['count'])-int(r['span_positions']) for r in csv.DictReader(f,delimiter='\t')}
for w,r in query(d/'maithili.lr.bin',unknown):
    if r:
        print(w,unknown[w],r)
PY
