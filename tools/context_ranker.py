"""Train a candidate-constrained POS ranker from BMM sentence partitions."""
import argparse
import csv
from collections import Counter, defaultdict
import json
from pathlib import Path
import random
import sys
import unicodedata

from annotation_data import VERSION, LANGS, PROFILE, group_id, partition

MODEL = 'bmm-pos-v1'
POS = {'NN':'n', 'NNP':'n', 'JJ':'adj', 'RB':'adv', 'VM':'bmm_v', 'VAUX':'bmm_v',
       'PSP':'post', 'PRP':'prn', 'CC':'bmm_avy', 'INJ':'bmm_avy'}


def words(tokens):
    return [unicodedata.normalize('NFD', t['surface'].lstrip('\ufeff')) for t in tokens]


def classes(token):
    return tuple(sorted({a['tags'][0] for a in token['candidates']}))


def features(seq, i):
    w = seq[i]
    left = seq[i-1] if i else '<START>'
    right = seq[i+1] if i+1<len(seq) else '<END>'
    return ('bias','w='+w,'suffix='+w[-2:],'L='+left,'R='+right,
            'Lw='+left+' '+w,'wR='+w+' '+right,'LR='+left+' '+right,
            'Lend='+left[-2:],'Rend='+right[-2:])


def records(path):
    with path.open(encoding='utf8') as stream:
        yield from map(json.loads,stream)


def examples(path, lang, split):
    # Pool copies of the same position before looking at labels.
    positions = {}
    for row in records(path):
        tokens = row['tokens']
        seq = words(tokens)
        group = group_id([(None,w) for w in seq])
        if ((row['dataset'],row['profile'],row['language'],row['split'],row['group']) !=
                (VERSION,PROFILE,lang,split,group) or partition(group)!=split
                or row['schema']!=1 or row['script']!='dev' or 'supplemental' in row):
            raise ValueError(f'Wrong partition or profile in {path}')
        for i,t in enumerate(tokens):
            choices = classes(t)
            if len(choices)<2:
                continue
            key = group,i
            if key not in positions:
                positions[key] = (seq[i],choices,features(seq,i),set())
            if positions[key][1]!=choices:
                raise ValueError('Conflicting candidates for repeated context')
            label = POS.get(t['source_pos'])
            if label:
                positions[key][3].add(label)
    counts = Counter(multiple_pos=len(positions))
    usable = []
    for w,choices,x,labels in positions.values():
        if not labels:
            counts['unmapped']+=1
        elif len(labels)>1:
            counts['conflict']+=1
        elif not labels.issubset(choices):
            counts['absent']+=1
        else:
            usable.append((w,choices,x,next(iter(labels))))
    counts['eligible']=len(usable)
    return usable,counts


def scores(weights,choices,x):
    return {p:sum(weights.get(f,{}).get(p,0) for f in x) for p in choices}


def train(data):
    if not data:
        raise ValueError('No usable training contexts')
    weights = defaultdict(Counter)
    totals = defaultdict(Counter)
    last = defaultdict(Counter)
    rng = random.Random(42)
    rows = list(data)
    step = 0
    for _ in range(6):
        rng.shuffle(rows)
        for _,choices,x,label in rows:
            step += 1
            points = scores(weights,choices,x)
            pred = max(sorted(choices), key=points.get)
            if pred==label:
                continue
            for f in x:
                for pos,delta in [(label,1),(pred,-1)]:
                    totals[f][pos]+=(step-last[f][pos])*weights[f][pos]
                    last[f][pos]=step
                    weights[f][pos]+=delta
    # Retain integer sums. Division by the common step count cannot change rank.
    return {f:{p:totals[f][p]+(step+1-last[f][p])*v for p,v in row.items()}
            for f,row in weights.items()}


def evaluate(training, data, weights, errors=None):
    freq = defaultdict(Counter)
    overall = Counter()
    for w,_,_,label in training:
        freq[w][label]+=1
        overall[label]+=1
    result = Counter(baseline_correct=0,context_correct=0,improved=0,regressed=0,tied=0)
    for w,choices,x,label in data:
        counts = freq.get(w,overall)
        base = max(sorted(choices),key=lambda p:counts[p])
        points = scores(weights,choices,x)
        pred = max(sorted(choices),key=points.get)
        if errors is not None and pred!=label:
            errors[w,label,pred,base]+=1
        result['tied']+=list(points.values()).count(points[pred])>1
        result['baseline_correct']+=base==label
        result['context_correct']+=pred==label
        result['improved']+=base!=label and pred==label
        result['regressed']+=base==label and pred!=label
    return result


def rank(row, model):
    if ((model['version'],model['profile'],model['language'])!=(MODEL,row['profile'],row['language'])
            or row['profile']!=PROFILE or row['schema']!=1 or row['script']!='dev'):
        raise ValueError('Model or input profile mismatch')
    seq = words(row['tokens'])
    for i,t in enumerate(row['tokens']):
        choices = classes(t)
        points = scores(model['weights'],choices,features(seq,i))
        levels = {v:j+1 for j,v in enumerate(sorted(set(points.values()),reverse=True))}
        t['pos_ranks'] = {pos:levels[v] for pos,v in points.items()}
    row['ranker']=MODEL
    return row


def experiment(source,target):
    target.mkdir(parents=True,exist_ok=False)
    report = dict(version=MODEL,dataset=VERSION,profile=PROFILE,languages={})
    review = []
    for lang in LANGS:
        training,counts = examples(source/f'{lang}-train.jsonl',lang,'train')
        weights = train(training)
        model = dict(version=MODEL,profile=PROFILE,language=lang,weights=weights)
        (target/f'{lang}.json').write_text(json.dumps(model,sort_keys=True,ensure_ascii=False))
        report['languages'][lang]={'train':counts}
        for split in ('dev','test'):
            data,stats = examples(source/f'{lang}-{split}.jsonl',lang,split)
            errors = Counter() if split=='dev' else None
            stats.update(evaluate(training,data,weights,errors))
            if errors is not None:
                review.extend((lang,n,*key) for key,n in errors.most_common())
            report['languages'][lang][split]=stats
            print(lang,split,dict(stats),flush=True)
    with (target/'development-errors.tsv').open('w',encoding='utf8',newline='') as f:
        writer = csv.writer(f,delimiter='\t',lineterminator='\n')
        writer.writerow(['language','count','surface','corpus_class','context','baseline'])
        writer.writerows(review)
    (target/'metrics.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action',required=True)
    fit = sub.add_parser('train')
    fit.add_argument('source',type=Path)
    fit.add_argument('target',type=Path)
    sub.add_parser('rank').add_argument('model',type=Path)
    args = parser.parse_args()
    if args.action=='train':
        experiment(args.source,args.target)
    else:
        model=json.loads(args.model.read_text())
        for line in sys.stdin:
            print(json.dumps(rank(json.loads(line),model),ensure_ascii=False))
