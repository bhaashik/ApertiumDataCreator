"""Partition baseline candidate records and validate optional contextual annotations."""
import argparse
from collections import Counter
from contextlib import ExitStack
import hashlib
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from bmm_notation import lexical
from sentence_candidates import LANGS, PROFILE, group_id

VERSION = 'bmm-context-v1'
SPLITS = ('train','dev','test')


def partition(group):
    # Same token sequence always goes to the same partition across languages.
    bucket = int(group,16) % 10
    return 'train' if bucket < 8 else 'dev' if bucket == 8 else 'test'


def identity(lang,group,index):
    return f'{VERSION}/{PROFILE}/{lang}/{group}/{index}'


def load_labels(path):
    labels = {}
    if path:
        with path.open(encoding='utf8') as f:
            for line in f:
                row = json.loads(line)
                key = row['id']
                if key in labels:
                    raise ValueError(f'Duplicate annotation {key}')
                labels[key] = row
    return labels


def validate(row, candidates):
    status = row['decision']
    chosen = row['readings']
    if status not in ('accepted','uncertain','missing'):
        raise ValueError('Invalid decision')
    if not isinstance(chosen,list) or bool(chosen)!=(status=='accepted'):
        raise ValueError('Only accepted annotations require one or more readings')
    if len(set(chosen))!=len(chosen) or not set(chosen)<=set(candidates):
        raise ValueError(f'Invalid readings for {row["id"]}')
    return dict(decision=status,readings=sorted(chosen),
                legacy=sorted(candidates[x] for x in chosen))


def write(stream,value):
    stream.write(json.dumps(value,ensure_ascii=False,separators=(',',':'))+'\n')


def prepare(source,target,annotations=None):
    if target.exists():
        raise FileExistsError(target)
    target.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as staging:
        result = Path(staging)/'context'
        result.mkdir()
        export(source,result,load_labels(annotations))
        result.rename(target)


def export(source,target,labels):
    used = set()
    summary = dict(version=VERSION,profile=PROFILE,split='sha256-mod10-8/1/1',languages={})
    with ExitStack() as stack:
        def output(name):
            return stack.enter_context((target/name).open('x',encoding='utf8'))
        pilot = output('pilot.jsonl')
        for lang in LANGS:
            streams = {s:output(f'{lang}-{s}.jsonl') for s in SPLITS}
            counts = {s:Counter() for s in SPLITS}
            summary['languages'][lang]=counts
            seen = {}
            sample = Counter()
            digest = None
            with (source/f'{lang}.jsonl').open(encoding='utf8') as data:
                for n,line in enumerate(data,1):
                    r = json.loads(line)
                    if (r['schema'],r['profile'],r['language'],r['sentence'],r['script'])!=(1,PROFILE,lang,n,'dev') or 'supplemental' in r:
                        raise ValueError(f'Expected baseline record {lang} {n}')
                    if digest is None:
                        digest = r['analyzer_sha256']
                    if digest!=r['analyzer_sha256'] or not re.fullmatch('[0-9a-f]{64}',digest):
                        raise ValueError('Invalid or mixed analyzer hashes')
                    tokens = r['tokens']
                    words = [t['surface'] for t in tokens]
                    group = group_id([(None,w) for w in words])
                    if group!=r['group']:
                        raise ValueError('Inconsistent sentence group')
                    split = partition(group)
                    stats = counts[split]
                    stats['sentences']+=1
                    stats['tokens']+=len(tokens)
                    first = group not in seen
                    stats['groups']+=first
                    r.update(dataset=VERSION,split=split)
                    signature = hashlib.sha256()
                    sampled = False
                    for i,t in enumerate(tokens):
                        if t['selected'] is not None or 'annotation' in t:
                            raise ValueError('Use annotation sidecars to preserve the original candidate list')
                        readings = {a['analysis']:a['legacy'] for a in t['candidates']}
                        if len(readings)!=len(t['candidates']) or any(lexical(x,True)!=y for x,y in readings.items()):
                            raise ValueError('Duplicate or inconsistent candidate')
                        signature.update(json.dumps(sorted(readings)).encode())
                        stats['candidates']+=len(readings)
                        stats['ambiguous']+=len(readings)>1
                        key = identity(lang,group,i)
                        if key in labels:
                            t['annotation']=validate(labels[key],readings)
                            used.add(key)
                            stats['annotated_positions']+=1
                        if (first and split=='train' and not sampled and 4<=len(tokens)<=20
                                and 2<=len(readings)<=8 and key not in labels):
                            kind = ('pos' if len({a['tags'][0] for a in t['candidates']})>1 else
                                    'lemma' if len({a['lemma'] for a in t['candidates']})>1 else 'features')
                            if sample[kind]<10:
                                write(pilot,dict(id=key,language=lang,index=i,surface=words[i],
                                                 context=words,contrast=kind,candidates=sorted(readings),
                                                 decision=None,readings=[]))
                                sample[kind]+=1
                                sampled=True
                    if seen.setdefault(group,signature.digest())!=signature.digest():
                        raise ValueError('Different candidates in identical contexts')
                    write(streams[split],r)
            if not seen:
                raise ValueError(f'Empty input for {lang}')
            summary.setdefault('pilot',{})[lang]=sample
    if used!=labels.keys():
        raise ValueError(f'Unknown annotation IDs: {sorted(labels.keys()-used)[:3]}')
    (target/'manifest.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('target',type=Path,help='New output directory')
    parser.add_argument('--annotations',type=Path)
    args=parser.parse_args()
    prepare(args.source,args.target,args.annotations)
