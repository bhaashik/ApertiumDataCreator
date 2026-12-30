"""Attach optional, unranked corpus evidence without changing baseline readings."""
import csv
from collections import defaultdict
from bmm_notation import ROOT

REPORTS = ROOT/'reports/sentences/recovery'


def load(path):
    by_form = defaultdict(list)
    with path.open() as f:
        for row in csv.DictReader(f,delimiter='\t'):
            candidate = dict(analysis=row['analysis'],legacy=row['legacy'])
            if 'lex2_line:category/model/variant' in row:
                candidate['evidence'] = row['lex2_line:category/model/variant'].split()
            by_form[row['WX']].append(candidate)
    return by_form


def pairs(tokens):
    for i,(a,b) in enumerate(zip(tokens,tokens[1:])):
        if (a['wx'] and b['wx'] and 'unknown' in (a['status'],b['status'])
                and all(sep not in t['wx'] for sep in ('ZWNJ','_') for t in (a,b))):
            for sep in ('ZWNJ','_'):
                yield i,a['wx']+sep+b['wx']


def enrich(records,lang,root=REPORTS):
    singles = load(root/'bhojpuri-lex2.tsv') if lang=='bhojpuri' else {}
    spans = load(root/(lang+'-spans.tsv'))
    for record in records:
        tokens = record['tokens']
        record['supplemental'] = [
            dict(start=i,end=i+1,wx=t['wx'],source='lex2.t',candidates=singles[t['wx']])
            for i,t in enumerate(tokens) if t['status']=='unknown' and t['wx'] in singles]
        record['supplemental'].extend(
            dict(start=i,end=i+2,wx=w,source='monodix',candidates=spans[w])
            for i,w in pairs(tokens) if w in spans)
        yield record
