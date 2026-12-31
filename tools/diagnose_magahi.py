"""Magahi development ablations and aggregate diagnostics of the frozen test result."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import sys

from context_ranker import examples, train, scores, evaluate


def slice_features(rows, indices):
    return [(w,c,tuple(x[i] for i in indices),y) for w,c,x,y in rows]


def run(source, target):
    training,_ = examples(source/'magahi-train.jsonl','magahi','train')
    dev,coverage = examples(source/'magahi-dev.jsonl','magahi','dev')
    counts = defaultdict(Counter)
    prior = Counter()
    for w,_,_,y in training:
        counts[w][y]+=1
        prior[y]+=1
    output = dict(coverage=coverage, models={}, support={}, transitions={})
    for name,idx in [('word',[0,1]),('word_suffix',[0,1,2]),
                     ('no_endings',[0,1,3,4,5,6,7]),('no_pairs',[0,1,2,3,4,8,9]),
                     ('full',range(10))]:
        fit = slice_features(training,idx)
        weights = train(fit)
        output['models'][name] = evaluate(fit,slice_features(dev,idx),weights)
    # Report the original frozen test result separately. Never test ablations here.
    test,_ = examples(source/'magahi-test.jsonl','magahi','test')
    holdout = dict(support={},transitions={})
    describe(test,counts,prior,weights,holdout)
    output['frozen_test'] = holdout
    changes = describe(dev,counts,prior,weights,output)
    save(target,output,changes)


def describe(dev,counts,prior,weights,output):
    changes = []
    for w,c,x,y in dev:
        freq = counts.get(w,prior)
        base = max(c,key=freq.__getitem__)
        points = scores(weights,c,x)
        pred = max(c,key=points.get)
        support = sum(counts.get(w,{}).values())
        bucket = 'unseen' if not support else '1–4' if support<=4 else '5–49' if support<50 else '50+'
        event = ('gain' if pred==y else 'loss') if (base==y)!=(pred==y) else 'same_accuracy'
        output['support'].setdefault(bucket,Counter())[event]+=1
        if event=='same_accuracy':
            continue
        pair = ' / '.join(sorted([base,pred]))
        output['transitions'].setdefault(pair,Counter())[event]+=1
        # Additive margin contributions in the original fitted model.
        gaps = [weights.get(f,{}).get(pred,0)-weights.get(f,{}).get(base,0) for f in x]
        changes.append([event,w,x[3][2:],x[4][2:],y,base,pred,support,
                        json.dumps(dict(sorted(counts.get(w,{}).items()))),sum(gaps[:3]),sum(gaps[3:])])
    return changes


def save(target,output,changes):
    target.mkdir(parents=True,exist_ok=True)
    (target/'diagnosis.json').write_text(json.dumps(output,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
    with (target/'changes.tsv').open('w',encoding='utf8',newline='') as f:
        writer = csv.writer(f,delimiter='\t',lineterminator='\n')
        writer.writerow('change form left right mapped_POS baseline context support training_counts word_margin neighbor_margin'.split())
        writer.writerows(sorted(changes))


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
