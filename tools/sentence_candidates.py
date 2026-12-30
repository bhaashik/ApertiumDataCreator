"""Export unranked Hindi-extended v1 candidates as one JSON record per sentence."""
import argparse
from collections import Counter
import csv
import hashlib
from itertools import islice
import json
from pathlib import Path
import re
import sys
import unicodedata

from bmm_notation import ROOT, REGISTRY, lexical
from comparison_wx import dev, wx
from morph_candidates import lookup
from verb_candidates import index

LANGS = ('bhojpuri', 'magahi', 'maithili')
PROFILE = 'hindi-extended-v1'


def corpus(lines, stats):
    """Keep SSF leaf IDs and line numbers, including decimal IDs inside chunks."""
    rows = []
    opened = False
    for number, line in enumerate(lines, 1):
        line = line.rstrip('\r\n').lstrip('\ufeff')
        if line.startswith(('<Sentence', '</Sentence', '<document', '</document')):
            if opened and not line.startswith('</Sentence'):
                stats['missing_close'] += 1
            if line.startswith('</Sentence') and not opened:
                stats['unmatched_close'] += 1
            if rows:
                yield rows
                rows = []
            opened = line.startswith('<Sentence')
            continue
        if not line.strip() or line.strip()=='))' or line.startswith('<'):
            continue
        fields = line.split('\t')
        if len(fields)<2:
            stats['unstructured_lines'] += 1
            if rows:
                yield rows
                rows = []
            yield [(f'raw.{i}', word, '', number)
                   for i, word in enumerate(line.split(), 1)]
            continue
        if fields[1]=='((':
            stats['chunk_headers'] += 1
            continue
        if not opened:
            stats['outside_sentence_rows'] += 1
        # A few Magahi lines contain several ID, word, POS triples.
        while len(fields) >= 6 and fields[0].isdigit() and fields[3].isdigit() and int(fields[3]) == int(fields[0])+1:
            rows.append((*fields[:3], number))
            stats['joined_rows_recovered'] += 1
            fields = fields[3:]
        if not re.fullmatch(r'\d+(\.\d+)*',fields[0]):
            stats['irregular_ids'] += 1
        word, pos = fields[1], fields[2] if len(fields)>2 else ''
        # A shifted word in an otherwise blank record must never become POS.
        if not word:
            shifted = [v for v in fields[2:] if v and not v.startswith('<')]
            if len(shifted)==1 and re.fullmatch('[ऀ-ॿ]+',shifted[0]):
                word, pos = shifted[0], ''
                stats['shifted_rows_recovered'] += 1
        if any(x.strip() for x in fields[4:]):
            stats['extra_columns'] += 1
        rows.append((fields[0], word, pos, number))
    if opened:
        stats['missing_close'] += 1
    if rows:
        yield rows


def plain(lines):
    for n, line in enumerate(lines, 1):
        yield [(str(i), token, '', n) for i, token in enumerate(line.split(), 1)]


def normalize(surface, script):
    text = surface.lstrip('\ufeff')
    if not text:
        return None, 'empty'
    if script == 'wx':
        return text, None
    text = unicodedata.normalize('NFD', text)
    if not re.fullmatch('[ऀ-ॿ]+', text):
        return None, 'script_review'
    word = wx(text)
    if not re.fullmatch('[a-zA-Z]+',word) or dev(word)!=text:
        return None, 'script_review'
    return word, None


def group_id(sentence):
    tokens = [unicodedata.normalize('NFD', row[1].lstrip('\ufeff')) for row in sentence]
    return hashlib.sha256(json.dumps(tokens,ensure_ascii=False).encode()).hexdigest()


def export(directory, lang, sentences, script, stats):
    verbs = index(lang)
    with (REGISTRY/'indeclinables.tsv').open(encoding='utf8') as f:
        indecl = {(r['WX'],r['analysis']):r['source_categories'].split(',')
                  for r in csv.DictReader(f,delimiter='\t') if r['language']==lang}
    binary = directory / (lang+'.lr.bin')
    if 'Gara<n><m><sg><nom><bmm_p3>' not in next(lookup(binary,['Gara'])):
        raise ValueError('Expected a Hindi-extended v1 analyzer')
    digest = hashlib.sha256(binary.read_bytes()).hexdigest()
    seen = set()
    iterator = iter(sentences)
    while batch := list(islice(iterator, 512)):
        forms = {row[1]:normalize(row[1],script) for sentence in batch for row in sentence}
        words = sorted({w for w,_ in forms.values() if w})
        results = dict(zip(words,lookup(binary,words),strict=True)) if words else {}
        for sentence in batch:
            stats['sentences'] += 1
            group = group_id(sentence)
            stats['repeated_sentences'] += group in seen
            seen.add(group)
            tokens = []
            for tid, surface, pos, line in sentence:
                word, status = forms[surface]
                readings = results.get(word,[])
                status = status or ('unknown' if not readings else 'unique' if len(readings)==1 else 'ambiguous')
                stats[status] += 1
                stats['tokens'] += 1
                stats['candidates'] += len(readings)
                candidates = []
                for reading in readings:
                    lemma, tags = reading.split('<',1)
                    candidate = {'analysis':reading, 'legacy':lexical(reading,True),
                                 'lemma':lemma, 'tags':tags[:-1].split('><')}
                    if tags.startswith('bmm_v>'):
                        candidate['verb'] = verbs['<'+tags]
                    if tags.startswith('bmm_avy>'):
                        candidate['categories'] = indecl[word,reading]
                    candidates.append(candidate)
                tokens.append(dict(id=tid,line=line,surface=surface,wx=word,status=status,
                                   source_pos=pos or None,candidates=candidates,selected=None))
            yield dict(schema=1,profile=PROFILE,language=lang,script=script,analyzer_sha256=digest,
                       sentence=stats['sentences'],group=group,tokens=tokens)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    parser.add_argument('language',choices=LANGS)
    parser.add_argument("--recover", action="store_true", help="Attach supplemental readings and two-token spans")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--corpus',action='store_true',help='Use the bundled POS-tagged v1.3 file')
    mode.add_argument('--wx',action='store_true',help='Read pretokenized WX instead of Devanagari')
    args = parser.parse_args()
    stats = Counter()
    stream = sys.stdin
    if args.corpus:
        name = args.language
        stream = (ROOT/'input'/name/'pos-tagged'/f'{name}-pos-tagged-ver-1.3.txt').open(encoding='utf8')
    sentences = corpus(stream,stats) if args.corpus else plain(stream)
    records = export(args.directory,args.language,sentences,"wx" if args.wx else "dev",stats)
    if args.recover:
        from recover_candidates import enrich
        records = enrich(records,args.language)
    for record in records:
        print(json.dumps(record,ensure_ascii=False,separators=(',',':')))
    print(json.dumps(stats,sort_keys=True),file=sys.stderr)
