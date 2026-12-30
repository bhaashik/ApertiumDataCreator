"""Trace BMM verb features and compare UD verb surfaces with Apertium."""
import argparse
from collections import Counter, defaultdict
import csv
import re
import unicodedata

from audit_monodix import TAM, slots
from bmm_notation import REGISTRY, lexical
from comparison_wx import dev, wx
from pathlib import Path
from review_function_words import query
from trace_nominals import hfst


def save(name, header, rows):
    with (REGISTRY/name).open('w', encoding='utf8', newline='') as stream:
        writer = csv.writer(stream, delimiter='\t', lineterminator='\n')
        writer.writerow(header.split())
        writer.writerows(rows)


def registry():
    rows = []
    targets = defaultdict(set)
    with (REGISTRY/'sources.tsv').open(encoding='utf8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            parts = row['legacy'].split()
            if parts[0] != 'v':
                continue
            category = row['category']
            for slot in row['possible_slots'].split(','):
                if slots(category)[int(slot)-1] != tuple(parts):
                    raise ValueError(row)
            key = 'X' + ''.join(f'<{p}>' for p in parts)
            if lexical(key) != 'X' + ''.join(f'<{p}>' for p in row['extended'].split()):
                raise ValueError(row)
            pair = [(a,b) for a,b in zip(parts,parts[1:]) if TAM.get(a)==b]
            if category == 'Root' and parts == ['v']:
                source, target = '-', '-'
            else:
                if len(pair)!=1:
                    raise ValueError(row)
                source,target = pair[0]
                targets[target].add(source)
            def feature(options):
                return next((p for p in parts if p in options), '-')
            rows.append([row['language'],category,row['possible_slots'],source,target,
                         feature(['1','2','3']),feature(['sg','pl']),feature(['m','f']),
                         'hon' in parts,row['legacy'],row['extended']])
    print('many-to-one', {k:sorted(v) for k,v in targets.items() if len(v)>1})
    for lang in ('bhojpuri','magahi','maithili'):
        print(lang,Counter(r[1] for r in rows if r[0]==lang and r[8]))
    save('verb-features.tsv','language category slots source_TAM Hindi_TAM person number gender honorific legacy extended',sorted(rows))


def review(lang, tree, extended, upstream):
    corpus = defaultdict(list)
    for line in tree.read_text(encoding='utf8').splitlines():
        if line.startswith('# sent_id = '):
            sid = line.split(' = ',1)[1]
        fields = line.split('\t')
        if len(fields)==10 and fields[3] in ('VERB','AUX') and fields[0].isdigit():
            form = unicodedata.normalize('NFD',fields[1])
            corpus[form].append((sid,fields[0],fields[3],fields[5]))
    eligible = {s for s in corpus if re.fullmatch('[a-zA-Z]+',wx(s)) and dev(wx(s))==s}
    local = dict(query(extended/(lang+'.lr.bin'),{wx(s) for s in eligible}))
    remote = dict(query(upstream,eligible)) if lang=='bhojpuri' else hfst(upstream,eligible)
    counts = Counter()
    for form in sorted(corpus):
        records = corpus[form]
        v = [a for a in local.get(wx(form),[]) if '<bmm_v>' in a] if form in eligible else []
        u = sorted(a for a in remote.get(form,[]) if re.search('<(v|vblex|vaux|vbser|aux)>',a))
        result = ('script review' if form not in eligible else 'both' if v and u
                  else 'BMM only' if v else 'upstream only' if u else 'neither')
        counts[result] += 1
        features = sorted({r[3] for r in records})
        labels = sorted({r[2] for r in records})
        if 'AUX' in labels:
            counts['auxiliary surfaces'] += 1
            counts['auxiliary with BMM v'] += bool(v)
        if any('Tense=Fut' in f for f in features) and form in eligible:
            counts['UD future'] += 1
            counts['BMM future'] += any('<fut>' in a for a in v)
        yield [lang,form,wx(form) if form in eligible else '-',','.join(labels),
               len(records),' '.join(f'{s}/{i}' for s,i,_,_ in records),
               ' ; '.join(features),result,' | '.join(v) or '-', ' | '.join(u) or '-']
    print(lang,len(corpus),counts)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('extended','bhtb','mgtb','bho_lr','mag_hfst'):
        parser.add_argument(arg,type=Path)
    args = parser.parse_args()
    registry()
    data = list(review('bhojpuri',args.bhtb,args.extended,args.bho_lr))
    data.extend(review('magahi',args.mgtb,args.extended,args.mag_hfst))
    save('verb-surfaces.tsv','language surface WX UD_POS tokens sentence/token UD_features status local upstream',data)
