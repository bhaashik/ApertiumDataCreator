"""Trace pilot conflicts to original slots and test upstream directionality."""
import csv
import re
import subprocess
import sys
import unicodedata
from collections import Counter, defaultdict
from os.path import commonprefix
from pathlib import Path

from audit_monodix import INPUT, slots
from bmm_notation import REGISTRY, lexical
from morph_candidates import lookup


def hfst(binary, keys):
    data = subprocess.check_output(['hfst-lookup','-q',binary],
                                   input=''.join(k+'\n' for k in sorted(set(keys))), text=True)
    result = defaultdict(set)
    for line in data.splitlines():
        if line:
            source, target, weight = line.split('\t')
            if 'inf' not in weight:
                result[source].add(target)
    return result


def evidence(lang, lemmas):
    base = INPUT / 'Bhojpuri-Magahi-and-Maithili-Linguistic-Resources' / lang
    lex = base / 'lexicon.txt'
    if lang == 'bhojpuri':
        base = INPUT / lang / 'morphological-paradigms-and-lexicon'
        lex = base / 'lexicon/dict.final.txt'
    wanted = defaultdict(list)
    with lex.open(encoding='utf-8-sig') as stream:
        for i,row in enumerate(csv.reader(stream),1):
            if len(row)>=4 and row[0] in lemmas and row[3].startswith(('Noun_', 'Adj_')):
                wanted[row[3],row[2]].append((row[0],i))
    sources = defaultdict(set)
    for file in (base/'paradigms').glob('*.p'):
        category = file.stem
        if not category.startswith(('Noun_', 'Adj_')):
            continue
        tags = slots(category)
        lines = [(i,s.strip()) for i,s in enumerate(file.read_text(encoding='utf-8-sig').splitlines(),1) if s.strip()]
        for start in range(1,len(lines),len(tags)+1):
            model = lines[start][1]
            for lemma,record in wanted[category,model]:
                for j,(features,(line,variants)) in enumerate(zip(tags,lines[start+1:]),1):
                    if not features:
                        continue
                    key = lemma + ''.join(f'<{t}>' for t in features)
                    for variant in variants.split('/'):
                        variant = variant.strip()
                        if variant in ('','-'):
                            continue
                        shared = len(commonprefix([model,variant]))
                        surface = lemma[:max(0,len(lemma)-len(model)+shared)] + variant[shared:]
                        sources[key,surface].add(f'{record} {category}.p:{line} {model} slot{j} {variant}')
    return sources


def contexts(lang, forms):
    base = INPUT/lang
    raw = (base/'raw-text'/(lang+'-all.txt')).read_text(encoding='utf-8-sig')
    words = re.findall('[ऀ-ॣ०-ॿ]+',unicodedata.normalize('NFD',raw))
    hits = defaultdict(list)
    for i,word in enumerate(words):
        if word in forms:
            hits[word].append(' '.join(words[max(i-3,0):i+4]))
    tagged = defaultdict(Counter)
    prev = ''
    path = base/'pos-tagged'/(lang+'-pos-tagged-ver-1.3.txt')
    for line in path.read_text(encoding='utf8').splitlines():
        fields = line.split('\t')
        if len(fields)<3 or not fields[0].isdigit():
            prev = ''
            continue
        word = unicodedata.normalize('NFD',fields[1].strip('\ufeff'))
        if prev in forms and fields[2]=='PSP':
            tagged[prev]['followed_by_PSP'] += 1
        if word in forms:
            tagged[word][fields[2] or 'untagged'] += 1
        prev = word
    return hits,tagged


def trace(lang, rows, local, upstream):
    candidates = {c for r in rows for c in r['extended_candidates'].split(' | ')}
    sources = evidence(lang,{c.split('<')[0] for c in candidates})
    norm = lambda x: unicodedata.normalize('NFD',x)
    hits,tagged = contexts(lang,{norm(r['surface']) for r in rows})
    if lang=='magahi':
        analyses = hfst(upstream/'mag.automorf.hfst',[r['surface'] for r in rows])
        generators = hfst(upstream/'mag@Dev.autogen.hfst',
                          [r['upstream'].replace('<nom>','<obl>') for r in rows])
    probes = sorted({k.replace('<obl>','<nom>') for k in candidates})
    generated = dict(zip(probes,lookup(local/(lang+'.rl.bin'),probes,True),strict=True))
    for row in rows:
        surface,query = row['surface'],row['upstream']
        key = norm(surface)
        support = []
        for reading in row['extended_candidates'].split(' | '):
            proofs = sources[lexical(reading,True),row['WX']]
            if not proofs:
                raise ValueError((reading,row['WX']))
            support.append(' ; '.join(sorted(proofs)))
        check = ['-']*4
        if lang=='magahi':
            obl = query.replace('<nom>','<obl>')
            forms = generated[row['extended_candidates'].replace('<obl>','<nom>')]
            check = [query in analyses[surface], obl in analyses[surface],
                     surface in generators[obl], ' | '.join(forms)]
        yield [lang,row['POS'],surface,query,row['extended_candidates'],' | '.join(support),
               *check,len(hits[key]),dict(tagged[key]),' | '.join(hits[key][:2]) or '-']


if __name__=='__main__':
    with (REGISTRY/'nominals.tsv').open(encoding='utf8') as f:
        rows = [r for r in csv.DictReader(f,delimiter='\t') if r['result']=='conflict']
    result = []
    for lang in ['magahi','bhojpuri']:
        result.extend(trace(lang,[r for r in rows if r['language']==lang],Path(sys.argv[1]),Path(sys.argv[2])))
    with (REGISTRY/'nominal-evidence.tsv').open('w',encoding='utf8',newline='') as f:
        writer = csv.writer(f,delimiter='\t',lineterminator='\n')
        writer.writerow('language POS surface upstream local source_records mag_LR_nom mag_LR_obl mag_RL_obl local_nom_plural_WX raw_count POS_counts raw_windows'.split())
        writer.writerows(result)
    print(Counter((r[0],*r[6:9]) for r in result))
    # Estimate the reach of a change to the two affected paradigm slots.
    path = INPUT/'Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/magahi/lexicon.txt'
    models = {('Gara','Noun_m'):'m', ('rAwa','Noun_f'):'f'}
    with path.open(encoding='utf-8-sig') as f:
        bindings = sorted({(r[0],models[r[2],r[3]]) for r in csv.reader(f)
                           if len(r)>=4 and (r[2],r[3]) in models and r[0]})
    forms = {}
    for case in ('nom','obl'):
        probes = [f'{lemma}<n><{gender}><pl><{case}><bmm_p3>' for lemma,gender in bindings]
        forms[case] = list(lookup(Path(sys.argv[1])/'magahi.rl.bin', probes, True))
    print('Bindings', Counter(g for lemma,g in bindings))
    print('Distinct lemmas', len({lemma for lemma,g in bindings}))
    print('Bindings with additional oblique spellings',
          sum(bool(set(o)-set(n)) for o,n in zip(forms['obl'], forms['nom'], strict=True)))
