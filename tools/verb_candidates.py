"""Attach BMM source features to Hindi-extended LR results without ranking."""
import argparse
import csv
from itertools import islice
import json
from pathlib import Path
import sys

from bmm_notation import REGISTRY
from morph_candidates import lookup


def index(language):
    table = {}
    with (REGISTRY/'verb-features.tsv').open(encoding='utf8') as stream:
        for row in csv.DictReader(stream, delimiter='\t'):
            if row['language'] != language:
                continue
            tags = ''.join(f'<{x}>' for x in row['extended'].split())
            if tags in table:
                raise ValueError(f'Ambiguous category for {tags}')
            table[tags] = {
                'category': row['category'],
                'possible_slots': [int(s) for s in row['slots'].split(',')],
                'honorific_marked': row['honorific']=='True',
                **{k: None if row[k]=='-' else row[k]
                   for k in ('source_TAM','Hindi_TAM','person','number','gender')},
            }
    return table


def analyze(directory, language, words):
    table = index(language)
    results = lookup(directory/(language+'.lr.bin'), words)
    for word, candidates in zip(words, results, strict=True):
        features = {}
        for key in candidates:
            tags = key[key.index('<'):]
            if tags.startswith('<bmm_v>'):
                features[key] = table[tags]
        yield {'input':word, 'candidates':candidates, 'verb_features':features}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('language', choices=('bhojpuri','magahi','maithili'))
    args = parser.parse_args()
    while lines := list(islice(sys.stdin, 1024)):
        for record in analyze(args.directory, args.language, [s.rstrip('\r\n') for s in lines]):
            print(json.dumps(record,ensure_ascii=False))
