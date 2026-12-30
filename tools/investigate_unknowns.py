"""Trace the auxiliary matrix and review uncovered tokens using pinned references."""
import csv
import hashlib
import json
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

from recover_candidates import REPORTS, enrich
from unknowns import INPUT, LANGS, records, source, table

UD = {'bhojpuri':'e1aa77066c5f9788137cc2e8bb8acf706106cfed',
      'magahi':'df5c3fd79ec8bc5bcb138b18a40d093a9ac3deba'}


def check(data, oid):
    if hashlib.sha1(b'blob %d\0'%len(data)+data).hexdigest()!=oid:
        raise ValueError('Reference differs from pinned Git object '+oid)


def matrix():
    base = INPUT/'bhojpuri/morphological-paradigms-and-lexicon'
    path = base/'paradigms/lex2.t'
    data = path.read_bytes()
    check(data,'04a57334ca277df56cdf704aa1ca5b7c1fc253f0')
    with ZipFile(base/'paradigms-bho.zip') as z:
        if data!=z.read('paradigms/lex2.t') or data!=next(INPUT.glob('Bho*/bhojpuri/paradigms/lex2.t')).read_bytes():
            raise ValueError('Different matrix copies')
    models = source('bhojpuri',set())[1]
    cells = set()
    words = set()
    with path.open() as f:
        columns = f.readline().split()
        reader = csv.reader(f)
        for (word,) in reader:
            words.add(word)
            for category,model in zip(columns,next(reader),strict=True):
                if model!='NW':
                    cells.add((word,category,model))
    matched = set()
    shared = set()
    primary = base/'lexicon/dict.final.txt'
    check(primary.read_bytes(),'86ca01807fb9f3abef89598b879a7033e6cc4a02')
    with primary.open() as f:
        for row in csv.reader(f):
            if len(row)>=4 and row[0] in words:
                shared.add(row[0])
                if (row[0],row[3],row[2]) in cells:
                    matched.add((row[0],row[3],row[2]))
    stats = dict(sha256=hashlib.sha256(data).hexdigest(),headwords=len(words),
                 also_primary=len(shared),distinct_bindings=len(cells),also_primary_bindings=len(matched))
    rows = []
    for c in columns:
        pairs = [(w,m) for w,k,m in cells if k==c]
        rows.append((c,len(pairs),sum((c,m) in models for w,m in pairs),
                     sum((w,c,m) in matched for w,m in pairs)))
    stats['supported_bindings'] = sum(r[2] for r in rows)
    table(REPORTS/'matrix.tsv','category bindings local_model exact_primary_binding',rows)
    return stats


def norm(s):
    return unicodedata.normalize('NFD',s.lstrip('\ufeff'))


def review(lang, directory, ud):
    with (REPORTS/(lang+'-unknown.tsv')).open() as f:
        counts = {r['WX']:int(r['count'])-int(r['span_positions'])
                  for r in csv.DictReader(f,delimiter='\t') if not int(r['supplemental_readings'])}
    top = sorted(counts,key=lambda w:(-counts[w],w))[:50]
    tags = {w:Counter() for w in top}
    groups = defaultdict(set)
    forms,examples = {},{}
    for rec in enrich(records(directory/(lang+'.jsonl')),lang):
        covered = {j for s in rec['supplemental'] for j in range(s['start'],s['end'])}
        ts = rec['tokens']
        for i,t in enumerate(ts):
            w = t['wx']
            if i in covered or w not in tags or t['status']!='unknown':
                continue
            forms[w] = norm(t['surface'])
            groups[w].add(rec['group'])
            pos = t['source_pos'] or '-'
            tags[w][pos] += 1
            examples.setdefault((w,pos),(t['line'],' '.join(
                '['+a['surface']+']' if j==i else a['surface']
                for j,a in enumerate(ts) if abs(j-i)<=3)))
    tree,up = defaultdict(Counter),defaultdict(set)
    if ud:
        check(ud.read_bytes(),UD[lang])
        for line in ud.read_text().splitlines():
            a = line.split('\t')
            if len(a)==10 and a[0].isdigit():
                tree[norm(a[1])][a[2]+'/'+a[3]] += 1
        with (REPORTS.parents[1]/'apertium'/(lang+'.tsv')).open() as f:
            for r in csv.DictReader(f,delimiter='\t'):
                up[norm(r['surface'])].add(r['upstream_analysis'])
    raw = Counter(norm(w) for w in (INPUT/lang/'raw-text'/(lang+'-all.txt')).read_text().split())
    def histogram(c):
        return ' '.join(f'{p}:{n}' for p,n in c.most_common()) or '-'
    rows = []
    for w in top:
        s = forms[w]
        if sum(tags[w].values())!=counts[w]:
            raise ValueError((w,counts[w],tags[w]))
        line,example = examples[w,tags[w].most_common(1)[0][0]]
        rows.append((w,s,counts[w],len(groups[w]),histogram(tags[w]),raw[s],
                     histogram(tree[s]) if ud else 'NA',(' | '.join(sorted(up[s])) or '-') if ud else 'NA',
                     line,example))
    table(REPORTS/(lang+'-priority.tsv'),'WX surface remaining groups POS raw UD Apertium line context',rows)
    # Match sentences differing in exactly one position. Repeated sentences
    # contribute only once per distinct frame, regardless of annotation.
    frames = defaultdict(set)
    sentences = {tuple(norm(t['surface']) for t in r['tokens']) for r in records(directory/(lang+'.jsonl'))}
    focus = set(forms.values())
    for sentence in sentences:
        if len(sentence)>=5:
            for i,s in enumerate(sentence):
                if s in focus:
                    frames[sentence[:i],sentence[i+1:]].add(s)
    candidates = defaultdict(set)
    for sentence in sentences:
        for i,s in enumerate(sentence):
            frame = sentence[:i],sentence[i+1:]
            if frame in frames and s and all('ऀ'<=c<='ॿ' for c in s):
                for original in frames[frame]-{s}:
                    candidates[original,s].add(frame)
    contrasts = []
    for (s,v),matches in sorted(candidates.items(),key=lambda x:(-len(x[1]),x[0])):
        before,after = min(matches)
        contrasts.append((s,v,len(matches),' '.join((*before[-3:],'[]',*after[:3]))))
    table(REPORTS/(lang+'-contrasts.tsv'),'focus alternative distinct_frames example',contrasts)
    probes = {
        'bhojpuri':'रहे रहले रहल ई इ एगो एकगो होखे होखेला उनका उनकर अइसन ऐसन',
        'magahi':'आउ अउ आउर ई इ सब सभ अपन अपना नञ् नञ नइ नय हथ हथिन शहर सहर',
        'maithili':'छथि छथिन्ह छथिन अछि टा एकटा हुनका हुनकर स सँ सऽ भ भए भऽ'
    }[lang].split()
    variants = defaultdict(Counter)
    attested = defaultdict(set)
    for r in records(directory/(lang+'.jsonl')):
        for token in r['tokens']:
            s = norm(token['surface'])
            if s in probes:
                variants[s][token['source_pos'] or '-'] += 1
                attested[s].update(k['analysis'] for k in token['candidates'])
    table(REPORTS/(lang+'-spellings.tsv'),'surface raw POS_corpus tags baseline_analyses_in_corpus',
          ((s,raw[s],sum(variants[s].values()),histogram(variants[s]),
            ' | '.join(sorted(attested[s])) or '-') for s in probes))
    return dict(remaining=sum(counts.values()),top50=sum(counts[w] for w in top),
                ud_hits=sum(bool(tree[forms[w]]) for w in top) if ud else None,
                apertium_hits=sum(bool(up[forms[w]]) for w in top) if ud else None)


if __name__=='__main__':
    directory,bhtb,mgtb = map(Path,sys.argv[1:])
    result = {'matrix':matrix()}
    for lang,ud in zip(LANGS,(bhtb,mgtb,None),strict=True):
        result[lang] = review(lang,directory,ud)
    (REPORTS/'investigation.json').write_text(json.dumps(result,indent=2)+'\n')
