"""Rebuild v1 tables from audited legacy XML and the source feature slots."""
from collections import defaultdict
from pathlib import Path
import csv
import sys
import xml.etree.ElementTree as ET
from audit_monodix import slots
from bmm_notation import ROOT, REGISTRY, SYMBOL, EXTRA

CORE = {s:s for s in 'n adj adv f m sg pl'.split()}
CORE.update(dict(pn='prn', psp='post', d='nom', o='obl'))
CORE.update({str(i):'p'+str(i) for i in range(1,4)})


def symbol(t):
    return CORE.get(t, 'bmm_'+t)


def extended(tags):
    pos, *rest = tags
    head = [symbol(pos)]
    if pos == 'v':
        if 'gA' in rest:
            head.append('fut')
        if 'yeke' in rest:
            head.append('inf')
    if pos in ('v','pn'):
        rest.sort(key=lambda t: 0 if t in ('1','2','3') else 1)
    mapped = [symbol(t) for t in rest]
    if pos == 'n' and '3' in rest:
        mapped.remove('p3')
        # Place source person after the Hindi noun core and before emphasis.
        mapped.insert(3, 'bmm_p3')
    return head + mapped


def write(name, header, rows):
    with (REGISTRY/name).open('w', encoding='utf8', newline='') as f:
        writer = csv.writer(f, delimiter='\t', lineterminator='\n')
        writer.writerow(header.split())
        writer.writerows(rows)


def build(directory):
    observed = defaultdict(set)
    symbols = defaultdict(set)
    for lang in ['bhojpuri','magahi','maithili']:
        path = directory/(lang+'.dix')
        for tag in SYMBOL.findall(path.read_text(encoding='utf8')):
            symbols[tag].add(lang)
        for _, node in ET.iterparse(path):
            if node.tag == 'pardef':
                category = node.get('n').rsplit('__',1)[1]
                for right in node.findall('e/p/r'):
                    tags = tuple(x.get('n') for x in right.findall('s'))
                    observed[tags].add((lang,category))
                node.clear()
            if node.tag == 'pardefs':
                break
    hindi = ET.parse(ROOT/'examples/apertium-hin.hin.dix.xml')
    reference = {s.get('n') for s in hindi.findall('./sdefs/sdef')}
    output = {symbol(t) for t in symbols} | set(SYMBOL.findall(EXTRA))
    unknown = {t for t in output - reference if not t.startswith('bmm_')}
    if unknown:
        raise ValueError(f'Unexpected Hindi symbols: {unknown}')
    if len(output) != len(symbols) + 3:
        raise ValueError('Symbol collision')
    if len({tuple(extended(t)) for t in observed}) != len(observed):
        raise ValueError('Distinct legacy sequences would merge')
    with_slots = []
    for t in sorted(observed):
        for lang,c in sorted(observed[t]):
            indexes = [str(i) for i,v in enumerate(slots(c),1) if v==t]
            if not indexes:
                raise ValueError((lang,c,t))
            with_slots.append((lang,c,','.join(indexes),' '.join(t),' '.join(extended(t))))
    write('symbols.tsv','legacy extended status declarations',
          ((t,symbol(t),'conditional' if t=='d' else 'Hindi' if t in CORE else 'extension',
            ','.join(sorted(langs))) for t,langs in sorted(symbols.items())))
    write('bundles.tsv','legacy extended',
          ((' '.join(t),' '.join(extended(t))) for t in sorted(observed)))
    write('sources.tsv','language category possible_slots legacy extended',with_slots)
    print(len(symbols), len(output), len(observed), len(with_slots))


if __name__ == '__main__':
    build(Path(sys.argv[1]))
