"""Check all BMM function-word paths across profiles and probe upstream LR."""
import argparse
import csv
from collections import Counter, defaultdict
from itertools import islice
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from bmm_notation import REGISTRY, lexical
from comparison_wx import dev, wx
from morph_candidates import lookup
from trace_nominals import hfst

POS = {'prn': {'prn'}, 'post': {'post'}, 'adv': {'adv'},
       'bmm_avy': {'cnj', 'cnjsub', 'cnjadv', 'cnjcoo', 'ij', 'inj'}}


def paths(file, classes=POS):
    rules = {}
    root = None
    for event, node in ET.iterparse(file, events=('start', 'end')):
        if event == 'start':
            if node.tag == 'section':
                root = node
        elif node.tag == 'pardef':
            entries = []
            for pair in node.findall('e/p'):
                tags = [s.get('n') for s in pair.findall('r/s')]
                if tags[0] in classes:
                    entries.append((pair.findtext('l'), ''.join(f'<{t}>' for t in tags)))
            if entries:
                rules[node.get('n')] = entries
            node.clear()
        elif root is not None and node.tag == 'e':
            for suffix, tags in rules.get(node.find('par').get('n'), ()):
                category = node.find('par').get('n').rsplit('__', 1)[1]
                yield node.findtext('i') + suffix, node.get('lm') + tags, category
            root.clear()


def query(binary, keys, generation=False):
    iterator = iter(sorted(keys))
    while batch := list(islice(iterator, 10000)):
        yield from zip(batch, lookup(binary, batch, generation), strict=True)


def check(lang, legacy, extended, bho, mag, provenance):
    expected = set()
    origins = defaultdict(set)
    for word, key, category in paths(extended / (lang+'.dix')):
        expected.add((word, key))
        if '<bmm_avy>' in key:
            origins[word, key].add(category)
    print(lang, Counter(tuple(sorted(s)) for s in origins.values()))
    for (word, key), categories in sorted(origins.items()):
        provenance.append([lang, word, key, ','.join(sorted(categories))])
    words = {w for w,k in expected}
    keys = {k for w,k in expected}
    old = legacy / (lang+'.lr.bin')
    new = extended / (lang+'.lr.bin')
    current = dict(query(new, words))
    for w, readings in query(old, words):
        if {lexical(k) for k in readings} != set(current[w]):
            raise ValueError(('analysis', lang, w))
    generators = dict(query(extended/(lang+'.rl.bin'), keys, True))
    for k, forms in query(legacy/(lang+'.rl.bin'), {lexical(k,True) for k in keys}, True):
        if forms != generators[lexical(k)]:
            raise ValueError(('generation', lang, k))
    if expected != {(w,k) for k,forms in generators.items() for w in forms} or expected != {
            (w,k) for w,values in current.items() for k in values if k.split('<',1)[1].split('>')[0] in POS}:
        raise ValueError(('XML relation', lang))
    print(lang, len(words), len(keys), len(expected), sum(len(v)>1 for v in current.values()), flush=True)
    if lang == 'maithili':
        return
    spellings = {w:dev(w) for w in words if re.fullmatch('[a-zA-Z]+',w)
                 and 'ZWNJ' not in w and not re.search('[a-zA-Z]',dev(w)) and wx(dev(w))==w}
    samples = set(spellings.values())
    readings = dict(query(bho,samples)) if lang=='bhojpuri' else hfst(mag,samples)
    counts = Counter()
    for w in sorted(words):
        if w not in spellings:
            counts['script review'] += 1
            continue
        upstream = sorted(readings[spellings[w]])
        local = current[w]
        classes = {x.split('<',1)[1].split('>')[0] for x in local} & POS.keys()
        matches = [p for p in classes if any(t in POS[p] for x in upstream
                                            for t in re.findall('<([^>]+)>',x))]
        status = 'shared class' if matches else 'other analysis' if upstream else 'unrecognized'
        counts[status] += 1
        if upstream:
            yield [lang,w,spellings[w],status,','.join(sorted(matches)) or '-',
                   ' | '.join(local),' | '.join(upstream)]
    print(counts, flush=True)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ['legacy','extended','bho','mag']:
        parser.add_argument(arg,type=Path)
    args = parser.parse_args()
    provenance = []
    rows = [r for l in ('bhojpuri','magahi','maithili') for r in check(l,provenance=provenance,**vars(args))]
    with (REGISTRY/'function-words.tsv').open('w',encoding='utf8',newline='') as stream:
        writer = csv.writer(stream,delimiter='\t',lineterminator='\n')
        writer.writerow('language WX surface result shared_classes local upstream'.split())
        writer.writerows(rows)

    with (REGISTRY/'indeclinables.tsv').open('w',encoding='utf8',newline='') as stream:
        writer = csv.writer(stream,delimiter='\t',lineterminator='\n')
        writer.writerow(['language','WX','analysis','source_categories'])
        writer.writerows(provenance)
