"""Confirm exported candidates against the original analyzer, without using POS as gold."""
import argparse
from collections import Counter
import json
from pathlib import Path

from review_function_words import query
from sentence_candidates import LANGS, PROFILE


def audit(lang, path, legacy):
    counts = Counter()
    by_word = {}
    groups = set()
    with path.open(encoding='utf8') as records:
        for n, line in enumerate(records,1):
            record = json.loads(line)
            if (record['sentence'],record['language'],record['profile'],record['schema']) != (n,lang,PROFILE,1):
                raise ValueError((lang,n,'header'))
            groups.add(record['group'])
            counts['sentences'] += 1
            for token in record['tokens']:
                counts['tokens'] += 1
                counts[token['status']] += 1
                counts['with_source_pos'] += bool(token['source_pos'])
                readings = token['candidates']
                counts['candidates'] += len(readings)
                counts['multiple_pos'] += len({a['tags'][0] for a in readings})>1
                counts['multiple_lemmas'] += len({a['lemma'] for a in readings})>1
                if token['selected'] is not None:
                    raise ValueError((lang,n,'unexpected selection'))
                word = token['wx']
                if word is None:
                    if readings or token['status'] not in ('script_review','empty'):
                        raise ValueError((lang,n,'unconverted input'))
                    continue
                keys = sorted(a['legacy'] for a in readings)
                if by_word.setdefault(word,keys) != keys:
                    raise ValueError((lang,n,'inconsistent candidates',word))
    for word, expected in query(legacy/f'{lang}.lr.bin',by_word):
        if by_word[word] != expected:
            raise ValueError((lang,word,'legacy mismatch'))
    counts.update(distinct_WX=len(by_word), distinct_sentences=len(groups), mismatches=0)
    return counts


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    parser.add_argument('legacy',type=Path)
    args = parser.parse_args()
    print(json.dumps({lang:audit(lang,args.directory/(lang+'.jsonl'),args.legacy)
                      for lang in LANGS},sort_keys=True,indent=2))
