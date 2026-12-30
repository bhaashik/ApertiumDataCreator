"""Opt-in, analysis-only candidate union for Hindi-extended v1."""
import argparse
import csv
from itertools import islice
import json
from pathlib import Path
import sys

from bmm_notation import REGISTRY, lexical
from morph_candidates import lookup


def additions(language):
    with (REGISTRY/'nominal-pilot.tsv').open(encoding='utf8') as stream:
        result = {}
        for row in csv.DictReader(stream, delimiter='\t'):
            if row['language'] != language:
                continue
            key = row['WX']
            if key in result or not row['reference']:
                raise ValueError(row)
            old, new = row['required'], row['candidate']
            for value in (old, new):
                lexical(value, reverse=True)
            if language == 'magahi':
                if '<pl><obl>' not in old or old.replace('<obl>', '<nom>') != new:
                    raise ValueError(row)
            elif (key,old,new) != ('maxaxa','maxaxa<n><f><sg><nom><bmm_p3>',
                                   'maxaxa<n><m><sg><nom><bmm_p3>'):
                raise ValueError(row)
            result[key] = row
    return result


def analyze(directory, language, words):
    table = additions(language)
    binary = directory / (language + '.lr.bin')
    for word, base in zip(words, lookup(binary, words), strict=True):
        row = table.get(word)
        extra = {}
        if row:
            if row['required'] not in base:
                raise ValueError(f'Expected Hindi-extended v1 base reading for {word}')
            if row['candidate'] not in base:
                extra[row['candidate']] = row['reference']
        yield dict(input=word, candidates=sorted(set(base).union(extra)),
                   experimental=extra, dialect=None)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('language', choices=['magahi', 'bhojpuri', 'maithili'])
    args = parser.parse_args()
    while batch := list(islice(sys.stdin, 1024)):
        for result in analyze(args.directory, args.language, [v.rstrip('\r\n') for v in batch]):
            print(json.dumps(result, ensure_ascii=False))
