"""Compare the full verb relation in both compiled BMM profiles."""
import argparse
from collections import Counter, defaultdict
from itertools import islice
import json
from pathlib import Path

from bmm_notation import REGISTRY, mapping
from morph_candidates import lookup
from review_function_words import paths


def tags(parts):
    return ''.join(f'<{t}>' for t in parts)


def run(lang, legacy, extended):
    crosswalk = {tags(a): tags(b) for a,b in mapping('bundles.tsv').items()}
    inverse = {v:k for k,v in crosswalk.items()}

    def convert(key, table):
        start = key.index('<')
        return key[:start] + table[key[start:]]

    forms, keys = {}, {}
    pairs = set()
    counts = Counter()
    sources = defaultdict(set)
    for surface, key, category in paths(extended / (lang+'.dix'), {'bmm_v'}):
        i = forms.setdefault(surface, len(forms))
        j = keys.setdefault(key, len(keys))
        pairs.add((i,j))
        sources[key[key.index('<'):]].add(category)
        counts['xml_paths'] += 1
    counts.update(pairs=len(pairs), bundles=len(sources), categories=len(set.union(*sources.values())))
    print(lang, len(forms),len(keys),dict(counts),flush=True)
    for direction, inputs in [('rl',keys),('lr',forms)]:
        gen = direction=='rl'
        counts[direction+'_inputs'] = len(inputs)
        iterator = iter(inputs)
        matched = 0
        while batch := list(islice(iterator, 40000)):
            old = [convert(k,inverse) for k in batch] if gen else batch
            before = lookup(legacy/f'{lang}.{direction}.bin', old, gen)
            after = lookup(extended/f'{lang}.{direction}.bin', batch, gen)
            for x,a,b in zip(batch,before,after,strict=True):
                expected = set(a) if gen else {convert(k,crosswalk) for k in a}
                if set(b)!=expected or not b:
                    raise ValueError((direction,x,a,b))
                if gen:
                    found = [(forms[w],keys[x]) for w in b]
                else:
                    found = [(forms[x],keys[k]) for k in b if '<bmm_v>' in k]
                if not found or any(p not in pairs for p in found):
                    raise ValueError(('XML mismatch',direction,x,b))
                matched += len(found)
                counts[direction+'_multiple_verb_outputs'] += len(found)>1
                if not gen:
                    counts['lr_also_nonverb'] += len(found)<len(b)
        if matched != len(pairs):
            raise ValueError((direction,matched,len(pairs)))
        print(lang,direction,'OK',flush=True)
    (REGISTRY/f'{lang}-verbs.json').write_text(json.dumps(counts,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lang',choices=['bhojpuri','magahi','maithili'])
    parser.add_argument('legacy',type=Path)
    parser.add_argument('extended',type=Path)
    run(**vars(parser.parse_args()))
