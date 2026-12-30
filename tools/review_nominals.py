"""Compare shared nominal readings without ranking or changing candidates."""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

from bmm_notation import ROOT, lexical
from morph_candidates import lookup

REPORTS = ROOT / 'reports'
DIMENSIONS = {'gender': {'m', 'f'}, 'number': {'sg', 'pl'}, 'case': {'nom', 'obl'}}


def differences(upstream, local):
    source, target = [set(re.findall(r'<([^>]+)>', s)) for s in (upstream, local)]
    conflicts, absent = [], []
    for name, options in DIMENSIONS.items():
        required = source & options
        if required and not target & options:
            absent.append(name)
        elif required and not required & target:
            conflicts.append(name)
    return '+'.join(conflicts), '+'.join(absent)


def review(lang, directory):
    with (REPORTS / 'apertium' / (lang + '.tsv')).open(encoding='utf8') as stream:
        rows = [r for r in csv.DictReader(stream, delimiter='\t')
                if r['same_lemma_and_coarse_POS'] and re.match(r'^[^<]*<(n|adj)>', r['upstream_analysis'])]
    forms = sorted({r['surface_WX'] for r in rows})
    analyses = dict(zip(forms, lookup(directory / (lang + '.lr.bin'), forms), strict=True))
    keys = sorted({a for candidates in analyses.values() for a in candidates})
    generated = dict(zip(keys, lookup(directory / (lang + '.rl.bin'), keys, True), strict=True))
    for row in rows:
        form = row['surface_WX']
        expected = sorted(lexical(x) for x in row['all_local_analyses'].split(' | '))
        if analyses[form] != expected or any(form not in generated[x] for x in expected):
            raise ValueError((lang, form, 'candidate discrepancy'))
        source = row['upstream_analysis']
        pos = source.split('<')[1].split('>')[0]
        candidates = [lexical(x) for x in row['same_lemma_and_coarse_POS'].split(' | ')]
        diffs = [differences(source, x) for x in candidates]
        if not any(t in source for t in ('<m>', '<f>', '<sg>', '<pl>', '<nom>', '<obl>')):
            status = 'POS only'
        elif ('', '') in diffs:
            status = 'compatible'
        elif any(not conflict for conflict, missing in diffs):
            status = 'underspecified'
        else:
            status = 'conflict'
        yield [lang, pos, row['surface'], form, source, row['review'], status,
               ' | '.join(candidates), ' | '.join(c or '-' for c,m in diffs),
               ' | '.join(m or '-' for c,m in diffs)]


if __name__ == '__main__':
    directory = Path(sys.argv[1])
    rows = [r for lang in ('bhojpuri', 'magahi') for r in review(lang, directory)]
    # There is no upstream Maithili reference. Exercise attested source slots.
    probes = ['bAkpatuye', 'ladZikio']
    expected = [['bAkpatu<adj><bmm_emph>'],
                [f'ladZikI<n><f><{num}><{case}><bmm_p3><bmm_emph1>'
                 for num, case in [('pl', 'nom'), ('sg', 'nom'), ('sg', 'obl')]]]
    if list(lookup(directory / 'maithili.lr.bin', probes)) != expected:
        raise ValueError('Maithili variant or partial noun paradigm changed')
    for form, keys in zip(probes, expected):
        outputs = lookup(directory / 'maithili.rl.bin', keys, True)
        if any(form not in fs for fs in outputs):
            raise ValueError(('Maithili generation', form))
    with (REPORTS / 'notation/nominals.tsv').open('w', encoding='utf8', newline='') as stream:
        writer = csv.writer(stream, delimiter='\t', lineterminator='\n')
        writer.writerow('language POS surface WX upstream previous_review result extended_candidates conflicts missing'.split())
        writer.writerows(rows)
    print(Counter((r[0], r[1], r[6]) for r in rows))
    print(Counter((r[0], r[8]) for r in rows if r[6] == 'conflict').most_common(12))
