"""Lossless Hindi-extended v1 profile for the generated WX monodix layout."""
import argparse
import csv
from functools import lru_cache
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / 'reports/notation'
SYMBOL = re.compile(r'<sdef n="([^"]+)"/>')
TAG = re.compile(r'<s n="([^"]+)"/>')
SEQUENCE = re.compile(r'(?:<s n="[^"]+"/>)+')
EXTRA = '    <sdef n="fut"/>\n    <sdef n="inf"/>\n    <sdef n="bmm_p3"/>\n'


@lru_cache(maxsize=None)
def mapping(file, reverse=False):
    with (REGISTRY / file).open(encoding='utf8') as stream:
        rows = csv.DictReader(stream, delimiter='\t')
        pairs = [(r['legacy'], r['extended']) for r in rows]
    result = {}
    for old, new in pairs:
        key, value = tuple(old.split()), tuple(new.split())
        if not key or not value or key in result:
            raise ValueError(f'Invalid or duplicate mapping in {file}')
        result[key] = value
    inverse = {value: key for key, value in result.items()}
    if not result or len(inverse) != len(result):
        raise ValueError(f'Non-bijective mapping in {file}')
    return inverse if reverse else result


def lexical(value, reverse=False):
    """Convert one unescaped lemma<tag> string, preserving the lemma."""
    match = re.fullmatch(r'([^<>]+)((?:<[^<>]+>)+)', value)
    if not match:
        raise ValueError(f'Expected a tagged lexical form, got {value!r}')
    tags = tuple(re.findall(r'<([^<>]+)>', match[2]))
    mapped = mapping('bundles.tsv', reverse)[tags]
    return match[1] + ''.join(f'<{t}>' for t in mapped)


def translate(xml, reverse=False):
    symbols = mapping('symbols.tsv', reverse)
    bundles = mapping('bundles.tsv', reverse)
    if xml.count('  </sdefs>') != 1 or '<pardefs>' not in xml:
        raise ValueError('Expected generated BMM dictionary XML, not an LFS pointer')
    if xml.count('<s ') != len(TAG.findall(xml)) or xml.count('<sdef ') != len(SYMBOL.findall(xml)):
        raise ValueError('Unsupported symbol formatting')
    if reverse:
        if xml.count(EXTRA) != 1:
            raise ValueError('Expected Hindi-extended v1 declarations')
        xml = xml.replace(EXTRA, '')
    elif EXTRA in xml:
        raise ValueError('Already converted')
    xml = SYMBOL.sub(lambda m: '<sdef n="' + symbols[(m[1],)][0] + '"/>', xml)
    if not reverse:
        xml = xml.replace('  </sdefs>', EXTRA + '  </sdefs>')

    def replace(match):
        tags = tuple(TAG.findall(match[0]))
        return ''.join(f'<s n="{t}"/>' for t in bundles[tags])

    xml = SEQUENCE.sub(replace, xml)
    if set(TAG.findall(xml)) - set(SYMBOL.findall(xml)):
        raise ValueError('Undeclared output symbol')
    return xml


def convert(source, target, reverse=False):
    original = source.read_bytes().decode('utf8')
    result = translate(original, reverse)
    if translate(result, not reverse) != original:
        raise ValueError('Round trip failed')
    with target.open('xb') as stream:
        stream.write(result.encode('utf8'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('target', type=Path)
    parser.add_argument('--reverse', action='store_true')
    args = parser.parse_args()
    convert(args.source, args.target, args.reverse)
