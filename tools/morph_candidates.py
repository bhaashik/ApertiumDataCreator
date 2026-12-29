"""Exact WX lookup. Each input line produces one JSON object with all distinct candidates."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

RESERVED = re.compile(r'([\\^$/@<>\[\]{}*#+~])')


def lookup(binary, inputs, generation=False):
    """Query already tokenized forms without case folding, ranking or guessing."""
    def unit(value):
        tags = ''
        if generation:
            match = re.search(r'(?:<[^<>]+>)+$', value)
            if match:
                value, tags = value[:match.start()], match.group()
        return '^' + RESERVED.sub(r'\\\1', value) + tags + '$\n'

    # Bilingual mode applies an exact lexical-unit lookup in either direction.
    # It preserves ambiguity and doesn't retokenize punctuation or compounds.
    data = ''.join(unit(value) for value in inputs)
    result = subprocess.run(['lt-proc', '-c', '-b', str(binary)], input=data,
                            encoding='utf-8', capture_output=True, check=True)
    lines = result.stdout.splitlines()
    if len(lines) != len(inputs):
        raise ValueError(f'Expected {len(inputs)} lexical units, received {len(lines)}')
    for line in lines:
        if not line.startswith('^') or not line.endswith('$'):
            raise ValueError(f'Invalid output {line!r}')
        parts = re.split(r'(?<!\\)/', line[1:-1])[1:]
        yield sorted({re.sub(r'\\(.)', r'\1', p) for p in parts if not p.startswith('@')})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('binary', type=Path)
    parser.add_argument('--generate', action='store_true', help='Use an rl FST with lemma<tag> input')
    args = parser.parse_args()
    from itertools import islice
    while batch := list(islice(sys.stdin, 1024)):
        values = [line.rstrip('\n') for line in batch]
        for value, candidates in zip(values, lookup(args.binary, values, args.generate)):
            print(json.dumps({'input': value, 'candidates': candidates}, ensure_ascii=False))
