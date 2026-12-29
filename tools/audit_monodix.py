"""Compare BMM source templates and CSV bindings to XML and both compiled FSTs."""
import argparse
import csv
import json
from itertools import islice
import os
import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

from morph_candidates import lookup

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'input'
TAM = dict(row.split() for row in (ROOT / 'TAM-Mapping.md').read_text().splitlines()[2:]
           if len(row.split()) == 2)


def feature_tables():
    tables = defaultdict(list)
    for line in next(INPUT.glob('*structured*.md')).read_text().splitlines():
        line = line.strip().replace('\\', '')
        if line.startswith('[[['):
            break
        if line.startswith('[['):
            category = line[2:-2]
        match = re.match(r"<fs\s+af='([^']*)'([^>]*)>", line)
        if not match or ' TO ' in line:
            continue
        fields = (match[1].split(',') + [''] * 8)[1:8]
        fields[-1] = TAM.get(fields[-1], fields[-1])
        for key, value in re.findall(r"(\w+)\s*=\s*'([^']*)'", match[2]):
            if value not in ('', 'n'):
                fields.append(key if value == 'y' else key + '_' + value)
        tables[category].append(tuple(x for x in fields if x not in ('any', '0', '')))
    return tables


TABLE = feature_tables()


def slots(category):
    """Include the reserved positions in .p files, which are absent from the feature table."""
    aliases = {'Post_ptn': 'Post-position', 'Parsarg': 'Post-position',
               'Noun_sh': 'Genitive-Postposition', 'Conjctn': 'Conjunction/Interjection',
               'Intrjctn': 'Conjunction/Interjection'}
    if category == 'PstPerf_Minus_Aux_ila1':
        return TABLE['PstPerf_Minus_Aux_ila'][12:]
    rows = TABLE[aliases.get(category, category.replace('Adj_All', 'Adj_all'))]
    if category.startswith(('Pro_', 'RaRTI_', 'Dexis')):
        rows = rows[::2]  # BMM then Hindi
    if category.startswith('Pro_o_'):
        return [None, rows[0]]
    if category.startswith('Pro_d_a_e'):
        return [rows[0], tuple('pl' if t == 'sg' else t for t in rows[0])]
    if category.startswith('Pro_d_'):
        return rows[:2]
    if category == 'Pro_self' or re.fullmatch('Pro_[uma](_e1?)?', category):
        result = []
        for i, tags in enumerate(rows[:5 if category == 'Pro_self' else 10]):
            result.append(tags)
            if i % 5 == 0:
                result.append(None)
        return result
    if category.startswith('RaRTI_'):
        return rows[:16]
    if category.startswith(('Dexis', 'Pst_Perf_Prtcpl_yala')):
        return rows[:1]
    if category in ('optative_ilA', 'PstPerf_Minus_Aux_ila'):
        return rows[:12]
    if category in ('Future', 'subj'):
        n = 16 if category == 'Future' else 8
        return rows[:n] + [v for tag in rows[n:] for v in (None, None, tag, None)]
    if not rows:
        raise ValueError('Missing features for ' + category)
    return rows


def audit(directory, lang, strict, exhaustive):
    base = INPUT / 'Bhojpuri-Magahi-and-Maithili-Linguistic-Resources' / lang
    if lang == 'bhojpuri':
        base = INPUT / lang / 'morphological-paradigms-and-lexicon'
    lex = base / ('lexicon/dict.final.txt' if lang == 'bhojpuri' else 'lexicon.txt')
    counts, missing, errors = Counter(), Counter(), Counter()
    examples = {}

    def fail(kind, example):
        errors[kind] += 1
        examples.setdefault(kind, str(example)[:400])

    templates = defaultdict(Counter)
    dialect = Counter()
    incomplete = []
    for path in sorted((base / 'paradigms').glob('*.p')):
        c = path.stem
        tags = slots(c)
        lines = [s.strip() for s in path.read_text(encoding='utf-8-sig').splitlines() if s.strip()]
        if lines[0] != c:
            fail('header', path)
        counts['files'] += 1
        for i in range(1, len(lines), len(tags) + 1):
            model = lines[i]
            forms = lines[i+1:i+1+len(tags)]
            if len(forms) < len(tags):
                incomplete.append([c, model, len(forms), len(tags)])
            for row, features in zip(forms, tags):
                for v in row.split('/'):
                    v = v.strip()
                    if v in ('', '-'):
                        continue
                    if not features:
                        fail('unmapped_slot', (c, model, v))
                        continue
                    templates[c, model][v, features] += 1
                    if '/' in row:
                        dialect[c, model, v, features] += 1

    tree = ET.parse(directory / (lang + '.dix'))
    symbols = {s.get('n') for s in tree.findall('./sdefs/sdef')}
    rules = {}
    for p in tree.findall('./pardefs/pardef'):
        name = p.get('n')
        if name in rules:
            fail('duplicate_definition', name)
        pairs = []
        for pair in p.findall('e/p'):
            tags = tuple(s.get('n') for s in pair.findall('r/s'))
            left = pair.findtext('l')
            if '/' in left or not set(tags) <= symbols:
                fail('invalid_rule', (name, left, tags))
            pairs.append((left, pair.findtext('r'), tags))
        rules[name] = pairs

    remaining = Counter()
    for row in csv.reader(lex.open(encoding='utf-8-sig', newline='')):
        if len(row) < 4:
            fail('malformed_csv', row)
            continue
        lemma, _, model, c = map(str.strip, row[:4])
        if not lemma:
            counts['blank'] += 1
            continue
        c = {'Pst_Perf_Prtcpl_yal': 'Pst_Perf_Prtcpl_yala', 'Noun_f_e_rednt': 'Noun_f_rednt_e'}.get(c, c)
        counts['source'] += 1
        if (c, model) not in templates:
            missing[c + '/' + model] += 1
        else:
            remaining[lemma, c, model] += 1
    for c, m in templates:
        if not remaining[m, c, m]:
            remaining[m, c, m] = 1
            counts['model_only'] += 1

    seen = set()
    analysis, generation = defaultdict(set), defaultdict(set)
    for e in tree.iterfind('./section/e'):
        counts['xml'] += 1
        lemma, stem = e.get('lm'), e.findtext('i')
        name = e.find('par').get('n')
        pattern, c = name.rsplit('__', 1)
        model = pattern.split('#edit')[0].replace('/', '')
        remaining[lemma, c, model] -= 1
        ending = lemma[len(stem):]
        if not lemma.strip() or not lemma.startswith(stem):
            fail('invalid_stem', lemma)
        # Every use of a definition must reconstruct its own lemma. Check
        # the complete suffix relation once per distinct binding.
        if (name, ending) not in seen:
            seen.add((name, ending))
            got = Counter((left, t) for left, right, t in rules[name] if right == ending)
            want = Counter()
            for (v, t), num in templates[c, model].items():
                shared = len(os.path.commonprefix([model, v]))
                cut = len(model) - shared
                want[ending[:max(0, len(ending)-cut)] + v[shared:], t] += num
            if got != want or sum(got.values()) != len(rules[name]):
                fail('binding', (name, ending, list((want-got).items())[:1]))
        if lemma != model:
            continue
        got = Counter((stem + left, t) for left, _, t in rules[name])
        if got != templates[c, model]:
            fail('template', (name, list((templates[c, model]-got).items())[:1]))
        for form, t in got:
            lexical = lemma + ''.join('<' + tag + '>' for tag in t)
            analysis[form].add(lexical)
            generation[lexical].add(form)
    for key, n in remaining.items():
        if n:
            fail('lexicon', (key, n))
    counts.update(templates=len(templates), dialect_forms=sum(dialect.values()),
                  unresolved=sum(missing.values()), incomplete=len(incomplete))
    # Include all other lexical paths to the queried inputs, including
    # homographs and non-model lemmas. Compare entire sets in both directions.
    transitions = {name: [(left, ''.join('<' + tag + '>' for tag in tags))
                          for left, _, tags in pairs] for name, pairs in rules.items()}
    for entry in tree.iterfind('./section/e'):
        lemma, stem = entry.get('lm'), entry.findtext('i')
        for left, suffix in transitions[entry.find('par').get('n')]:
            form = stem + left
            lexical = lemma + suffix
            if exhaustive or form in analysis:
                analysis[form].add(lexical)
            if exhaustive or lexical in generation:
                generation[lexical].add(form)
    if seen and len(seen) != len(rules):
        fail('unreachable_or_inconsistent_definition', (len(seen), len(rules)))
    if not dialect or not counts['source']:
        fail('empty_source', lang)
    for direction, expected in [('lr', analysis), ('rl', generation)]:
        counts[direction + '_inputs'] = len(expected)
        counts[direction + '_ambiguous'] = sum(len(v) > 1 for v in expected.values())
        if not expected or not counts[direction + '_ambiguous']:
            fail('no_ambiguity_test', direction)
        keys = iter(expected)
        while batch := list(islice(keys, 50000)):
            results = lookup(directory / f'{lang}.{direction}.bin', batch, direction == 'rl')
            for key, actual in zip(batch, results, strict=True):
                difference = expected[key].symmetric_difference(actual)
                if difference:
                    fail(direction, (key, sorted(difference)))
    report = dict(counts=counts, errors=errors, examples=examples, unresolved=missing, incomplete=incomplete)
    (directory / f'{lang}.json').write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    print(lang, dict(counts), dict(errors), examples, flush=True)
    if missing or incomplete:
        print('Unresolved source references:', missing.most_common(4), 'Incomplete blocks:', incomplete, flush=True)
    return bool(errors or (strict and (missing or incomplete)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--strict', action='store_true', help='Also fail on missing source material')
    parser.add_argument('--all', action='store_true', help='Check every XML input through both FSTs')
    args = parser.parse_args()
    results = [audit(args.directory, lang, args.strict, args.all) for lang in ('bhojpuri', 'magahi', 'maithili')]
    raise SystemExit(int(any(results)))
