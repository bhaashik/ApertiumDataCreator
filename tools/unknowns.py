"""Audit unknown WX tokens and build a separate, corpus-attested recovery layer."""
import argparse
import csv
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

from audit_monodix import INPUT, slots
from bmm_notation import lexical
from review_function_words import query
from sentence_candidates import LANGS
from recover_candidates import pairs


def source(lang, unknown):
    base = INPUT/'Bhojpuri-Magahi-and-Maithili-Linguistic-Resources'/lang
    lex = defaultdict(set)
    with (base/'lexicon.txt').open(encoding='utf-8-sig') as f:
        for row in csv.reader(f):
            if len(row) >= 4 and row[0].strip() in unknown:
                lex[row[0].strip()].add(row[3].strip()+'/'+row[2].strip())
    models = defaultdict(list)
    if lang == 'bhojpuri':
        base = INPUT/lang/'morphological-paradigms-and-lexicon'
    for p in sorted((base/'paradigms').glob('*.p')):
        tags = slots(p.stem)
        rows = [s.strip() for s in p.read_text(encoding='utf-8-sig').splitlines() if s.strip()]
        for i in range(1,len(rows),len(tags)+1):
            for row, features in zip(rows[i+1:i+1+len(tags)],tags):
                for form in row.split('/'):
                    if form.strip() not in ('','-') and features:
                        models[p.stem,rows[i]].append((form.strip(),features))
    return lex,models


def supplement(models, unknown):
    # The auxiliary matrix uses different model names in some columns.
    # Require an exact local binding and an attested output, even for variants.
    path = INPUT/'bhojpuri/morphological-paradigms-and-lexicon/paradigms/lex2.t'
    evidence = defaultdict(set)
    with path.open() as f:
        categories = f.readline().split()
        rows = csv.reader(f)
        for (lemma,) in rows:
            line = rows.line_num+1
            values = next(rows)
            if not re.fullmatch('[a-zA-Z]+',lemma):
                continue
            for category,model in zip(categories,values,strict=True):
                if model == 'NW':
                    continue
                for variant,features in models.get((category,model),()):
                    # Apply only literal suffix replacements with a matching ending.
                    n = 0
                    while n < min(len(model),len(variant)) and model[n]==variant[n]:
                        n += 1
                    if not n or not lemma.endswith(model[n:]):
                        continue
                    word = lemma[:len(lemma)-len(model)+n]+variant[n:]
                    if word in unknown:
                        key = lexical(lemma+''.join('<'+x+'>' for x in features))
                        evidence[word,key].add(f'{line}:{category}/{model}/{variant}')
    return evidence


def compile_check(evidence, target):
    root = ET.Element('dictionary')
    ET.SubElement(root,'alphabet').text = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
    defs = ET.SubElement(root,'sdefs')
    section = ET.SubElement(root,'section',id='main',type='standard')
    lr,rl = defaultdict(set),defaultdict(set)
    symbols = set()
    for word,key in sorted(evidence):
        lr[word].add(key)
        rl[key].add(word)
        lemma,tags = key.split('<',1)
        pair = ET.SubElement(ET.SubElement(section,'e',lm=lemma),'p')
        ET.SubElement(pair,'l').text = word
        right = ET.SubElement(pair,'r')
        right.text = lemma
        for tag in tags[:-1].split('><'):
            symbols.add(tag)
            ET.SubElement(right,'s',n=tag)
    for tag in sorted(symbols):
        ET.SubElement(defs,'sdef',n=tag)
    xml = target/'bhojpuri-lex2.dix'
    ET.ElementTree(root).write(xml,encoding='utf-8',xml_declaration=True)
    for direction,expected in [('lr',lr),('rl',rl)]:
        binary = xml.with_suffix('.'+direction+'.bin')
        subprocess.run(['lt-comp',direction,xml,binary],check=True,stdout=subprocess.DEVNULL)
        for key,actual in query(binary,expected,direction=='rl'):
            if set(actual)!=expected[key]:
                raise ValueError((direction,key,actual))


def records(path):
    with path.open() as f:
        for line in f:
            yield json.loads(line)


def table(path,header,rows):
    with path.open('w',newline='') as f:
        writer = csv.writer(f,delimiter='\t',lineterminator='\n')
        writer.writerow(header.split())
        writer.writerows(rows)


def audit(lang, directory, extended, legacy, target):
    unknown,joins = Counter(),Counter()
    surface = {}
    pos = defaultdict(Counter)
    path = directory/(lang+'.jsonl')
    for record in records(path):
        tokens = record['tokens']
        for t in tokens:
            if t['status']=='unknown':
                w = t['wx']
                unknown[w] += 1
                surface.setdefault(w,t['surface'].lstrip('\ufeff'))
                pos[w][t['source_pos'] or '-'] += 1
        joins.update(w for i,w in pairs(tokens))
    lex,models = source(lang,unknown)
    direct = {v for forms in models.values() for v,_ in forms} & unknown.keys()
    if direct:
        raise ValueError(('unrecognized .p variant',direct))
    extra = {}
    if lang=='bhojpuri':
        extra = supplement(models,unknown)
        compile_check(extra,target)
    singles = defaultdict(set)
    for w,key in extra:
        singles[w].add(key)
    lr = lang+'.lr.bin'
    spans = {w:r for w,r in query(extended/lr,joins) if r}
    old = {w:r for w,r in query(legacy/lr,joins) if r}
    if {w:sorted(lexical(k,True) for k in r) for w,r in spans.items()}!=old:
        raise ValueError('span profile mismatch')
    for profile,readings in [(extended,spans),(legacy,old)]:
        required = defaultdict(set)
        for w,keys in readings.items():
            for key in keys:
                required[key].add(w)
        for k,forms in query(profile/(lang+'.rl.bin'),required,True):
            if not required[k].issubset(forms):
                raise ValueError(('missing generation',k))
    covered = Counter()
    for record in records(path):
        tokens = record['tokens']
        indices = {j for i,w in pairs(tokens) if w in spans for j in (i,i+1)}
        covered.update(tokens[j]['wx'] for j in indices if tokens[j]['status']=='unknown')
    table(target/(lang+'-unknown.tsv'),'WX surface count corpus_POS primary_bindings span_positions supplemental_readings',
          ((w,surface[w],n,' '.join(f'{p}:{c}' for p,c in pos[w].most_common()),
            ' '.join(sorted(lex[w])),covered[w],len(singles[w])) for w,n in unknown.most_common()))
    table(target/(lang+'-spans.tsv'),'WX count analysis legacy',
          ((w,joins[w],key,lexical(key,True)) for w in sorted(spans,key=joins.get,reverse=True) for key in spans[w]))
    if extra:
        table(target/'bhojpuri-lex2.tsv','WX analysis legacy lex2_line:category/model/variant',
              ((w,k,lexical(k,True),' '.join(sorted(extra[w,k]))) for w,k in sorted(extra)))
    return dict(unknown=sum(unknown.values()),types=len(unknown),direct_variants=len(direct),
                primary_lemma=sum(unknown[w] for w in lex if lex[w]),
                span_positions=sum(covered.values()),span_types=len(spans),
                supplemental_positions=sum(unknown[w] for w in singles if singles[w]),
                supplemental_pairs=len(extra),supplemental_types=sum(bool(v) for v in singles.values()),
                remaining=sum(n-covered[w] for w,n in unknown.items() if not singles[w]))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('directory','extended','legacy','target'):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    args.target.mkdir(exist_ok=True,parents=True)
    results = {lang:audit(lang,**vars(args)) for lang in LANGS}
    (args.target/'summary.json').write_text(json.dumps(results,indent=2)+'\n')
