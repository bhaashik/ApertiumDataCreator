#!/usr/bin/env bash
# Run from the repository root after building the Java classes.
set -euo pipefail
cd "$(dirname "$0")/.."
root=$(mktemp -d "${TMPDIR:-/tmp}/profiles.XXXXXXXX")
echo "Profile builds in $root"
build_profile() {
    bash tools/verify_monodix.sh "$@" | tee "$root/$1.log" >&2 || return 1
    sed -n '1s/^Outputs and source audit reports in //p' "$root/$1.log"
}
export TMPDIR="$root"
export LEGACY EXTENDED
LEGACY=$(build_profile --all)
EXTENDED=$(build_profile --extended --all)
for lang in bhojpuri magahi maithili; do
    cmp "$LEGACY/$lang.json" "$EXTENDED/$lang.json"
    cmp "$LEGACY/$lang.json" "output/audit/$lang.json"
    python3 -B tools/audit_verbs.py "$lang" "$LEGACY" "$EXTENDED" --complete --report-dir "$root"
    cmp "$root/$lang-profiles.json" "reports/notation/$lang-profiles.json"
done
bash tools/verify_sentences.sh
