"""Compare unresolved BMM bindings against a local clone of Project Varanasi."""
from collections import Counter, defaultdict
import csv
import hashlib
import json
from os.path import commonprefix
from pathlib import Path
import subprocess
import sys

from audit_monodix import INPUT, TABLE, slots
from comparison_wx import wx

REV = 'f8e59647f4c12c85461a33b6f5c59e7b46f81d2d'
LANGS = ('bhojpuri','magahi','maithili')
OUT = INPUT.parent/'reports/varanasi'


def git(*args):
    return subprocess.check_output(['git','-C',sys.argv[1],*args]).decode()


def tree(rev):
    return {path:meta.split()[-1] for line in git('ls-tree','-r',rev).splitlines()
            for meta,path in [line.split('\t',1)]}


def verify(path, oid):
    data = path.read_bytes()
    if hashlib.sha1(b'blob %d\0'%len(data)+data).hexdigest()!=oid:
        raise ValueError(f'{path} differs from Project Varanasi')


def blocks(path):
    rows = [s.strip() for s in path.read_text(encoding='utf-8-sig').splitlines() if s.strip()]
    width = len(slots(path.stem))+1
    for i in range(1,len(rows),width):
        yield rows[i], [set(row.split('/'))-{'','-'} for row in rows[i+1:i+width]]


def audit(lang, upstream, gaps):
    local = INPUT/lang/'morphological-paradigms-and-lexicon'
    folder = local if lang=='bhojpuri' else INPUT/'Bhojpuri-Magahi-and-Maithili-Linguistic-Resources'/lang
    lex = local/'lexicon'/('dict.final.txt' if lang=='bhojpuri' else 'dict.final')
    verify(lex,upstream[str(lex.relative_to(INPUT))])
    if lang!='bhojpuri':
        verify(folder/'lexicon.txt',upstream[str(lex.relative_to(INPUT))])
    pdir = folder/'paradigms'
    paths = {Path(k).name:v for k,v in upstream.items() if k.startswith(lang+'/') and k.endswith('.p')}
    if set(paths)!={f.name for f in pdir.glob('*.p')}:
        raise ValueError(f'{lang} paradigm inventory differs')
    headers = defaultdict(set)
    for name,oid in paths.items():
        verify(pdir/name,oid)
        for model,forms in blocks(pdir/name):
            headers[model].add(Path(name).stem)
    repairs = {}
    for line in (INPUT/'repairs'/(lang+'.tsv')).read_text().splitlines():
        if line.startswith('csv\t'):
            _,_,old,new = line.split('\t')
            repairs[old] = new
    groups = {(r['category'],r['model']):r for r in gaps if r['language']==lang}
    saved = json.loads((INPUT.parent/'output/audit'/f'{lang}.json').read_text())
    if {c+'/'+m:int(row['rows']) for (c,m),row in groups.items()} != saved['unresolved']:
        raise ValueError(f'{lang} group list differs from source audit')
    found = defaultdict(list)
    noun = []
    time = defaultdict(Counter)
    with lex.open(encoding='utf-8-sig') as stream:
        reader = csv.reader(repairs.get(s,s) for s in map(str.rstrip,stream))
        for i,row in enumerate(reader,1):
            word,_,model,c = map(str.strip,row[:4])
            if not word:
                continue
            category = {'Noun_f_e_rednt':'Noun_f_rednt_e','Pst_Perf_Prtcpl_yal':'Pst_Perf_Prtcpl_yala'}.get(c,c)
            if (category,model) in groups:
                found[category,model].append((i,word,c))
            if category in ('Adv_Time_e1_wai','Adv_Time_e_wai'):
                time[category][word,model]+=1
            if (category,model)==('Noun_f_e1','ladZikI'):
                noun.append(word)
    stats = dict(paradigms=len(paths),groups=len(groups),rows=0,distinct_bindings=0,
                 shared_time_rows=sum((time['Adv_Time_e1_wai'] & time['Adv_Time_e_wai']).values()))
    for (c,m),r in groups.items():
        rows = found[c,m]
        if (len(rows)!=int(r['rows']) or rows[0][:2]!=(int(r['first_csv_record']),r['first_lemma'])
                or c in headers[m] or (c+'.p' in paths)!=(r['reason']=='missing_model')):
            raise ValueError((lang,c,m))
        count = len({word for _,word,_ in rows})
        stats['rows']+=len(rows)
        stats['distinct_bindings']+=count
        r.update(distinct_lemmas=count,source_categories=' '.join(sorted({raw for _,_,raw in rows})),
                 other_categories_with_model=' '.join(sorted(headers[m])) or '-',
                 feature_rows=len(TABLE.get(c,[])))
    if lang=='maithili':
        stats['noun'] = noun_evidence(pdir,noun)
    return stats


def noun_evidence(pdir,noun):
    [(model,forms)] = blocks(pdir/'Noun_f_e1.p')
    if model!='ladZikI' or len(forms)!=3 or len(slots('Noun_f_e1'))!=4:
        raise ValueError('Review changed Maithili block')
    evidence = dict(model=model,rows=len(noun),distinct_lemmas=len(set(noun)),
                    slot_counts=list(map(len,forms)),missing_features=slots('Noun_f_e1')[3])
    comparisons = {}
    for c in ['Noun_f','Noun_f_e','Noun_f_rednt_e1','Noun_m_e1','Noun_m_rednt_e1']:
        pairs = list(blocks(pdir/(c+'.p')))
        differences = [key for key,f in pairs if f[1]!=f[3]]
        comparisons[c] = dict(models=len(pairs),unequal_plural_sets=differences)
    evidence['other_tables'] = comparisons
    # Apply only the existing second slot using the generator's suffix rule.
    plural = defaultdict(set)
    for v in forms[1]:
        start = len(commonprefix([v,model]))
        for lemma in set(noun):
            word = lemma[:max(0,len(lemma)-len(model)+start)] + v[start:]
            plural[word].add((lemma,v))
    evidence['direct_plural_surfaces'] = len(plural)
    corpus = {}
    matches = defaultdict(Counter)
    for path in ['raw-text/maithili-all.txt','pos-tagged/maithili-pos-tagged-ver-1.3.txt',
                 'chunked/maithili-chunked-ver-1.3.txt']:
        key = 'maithili/'+path
        data = git('show',REV+':'+key)
        tokens = data.split() if path.startswith('raw') else [
            cols[1] for line in data.splitlines() if len(cols:=line.split('\t'))>1]
        counts = Counter(wx(t.lstrip('\ufeff').replace('\u200c','ZWNJ')) for t in tokens)
        for w in counts.keys() & plural.keys():
            matches[w][path.split('/')[0]] = counts[w]
        corpus[path] = {word:counts[word] for word in sorted(set.union(*forms)) if counts[word]}
    with (OUT/'plural-hits.tsv').open('w',newline='') as f:
        writer = csv.writer(f,delimiter='\t',lineterminator='\n')
        writer.writerow(['WX','raw','POS','chunked','lemma/variant'])
        for w,c in sorted(matches.items()):
            writer.writerow([w,c['raw-text'],c['pos-tagged'],c['chunked'],
                             ' '.join(sorted(x+'/'+y for x,y in plural[w]))])
    evidence['exact_model_hits'] = corpus
    evidence['direct_plural_surface_hits'] = len(matches)
    return evidence


def main():
    revisions = git('rev-list',REV).splitlines()
    upstream = tree(REV)
    history = defaultdict(set)
    for rev in revisions:
        for path,oid in tree(rev).items():
            if path.endswith('.p') or Path(path).name.startswith('dict.final'):
                history[path].add(oid)
    if any(path not in upstream or versions!={upstream[path]} for path,versions in history.items()):
        raise ValueError('Review additional historical versions')
    with (INPUT/'repairs/unresolved.tsv').open() as f:
        gaps = list(csv.DictReader(f,delimiter='\t'))
    OUT.mkdir(exist_ok=True)
    stats = dict(revision=REV,commits=len(revisions),historical_paths=len(history))
    for lang in LANGS:
        stats[lang] = audit(lang,upstream,gaps)
    with (OUT/'groups.tsv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=list(gaps[0]),delimiter='\t',lineterminator='\n')
        writer.writeheader()
        writer.writerows(gaps)
    (OUT/'summary.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False)+'\n')


if __name__=='__main__':
    main()
