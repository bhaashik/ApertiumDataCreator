"""Run at repo root with four arguments. See README.md for input paths."""
import re, subprocess, sys, unicodedata, csv
from pathlib import Path
from collections import Counter, defaultdict
sys.path.insert(0,'tools')
from morph_candidates import lookup

local,bho,mag,build=map(Path,sys.argv[1:])
out=Path(__file__).parent
consonants=dict(zip('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह','kKgGfcCjJFtTdDNwWxXnpPbBmyrlvSRsh'))
other=dict(zip('अआइईउऊऋएऐओऔंःँ','aAiIuUqeEoOMHz'))
marks=dict(zip('ािीुूृेैोौ्','AiIuUqeEoO '))
def wx(s):
    s=unicodedata.normalize('NFD',s.replace('\u200b',''))
    result=''
    while s:
        c,s=s[0],s[1:]
        if c in consonants:
            result+=consonants[c]
            if s.startswith('़'):
                result+='Z';s=s[1:]
            if s and s[0] in marks:
                result+=marks[s[0]].strip();s=s[1:]
            else: result+='a'
        else: result+=other.get(c,c)
    return result

def hfst(f,keys):
    res=defaultdict(set)
    lines=subprocess.check_output(['hfst-lookup','-q',mag/f],input=''.join(x+'\n' for x in sorted(keys)),text=True)
    for line in lines.splitlines():
        if line:
            x,y,w=line.split('\t')
            if 'inf' not in w: res[x].add(y)
    return res

def compare(lang,rows,bases):
    xml=(local/(lang+'.dix')).read_text()
    lemmas=set(re.findall(r'lm="([^"]+)"',xml))
    forms=sorted({wx(s) for s,q in rows})
    hits=dict(zip(forms,lookup(local/(lang+'.lr.bin'),forms),strict=True))
    groups=defaultdict(set)
    entries=[]
    for s,q in sorted(rows):
        lemma,tags=q.split('<',1)
        pos=tags.split('>')[0]
        p={'vblex':'v','vbser':'v','vaux':'v','prn':'pn','post':'psp','cnj':'avy','ij':'avy'}.get(pos,pos)
        if pos.startswith('cnj'): p='avy'
        marked={wx(x) for x in bases[lemma]}
        local_l=marked&lemmas
        analyses=hits[wx(s)]
        matches=[a for a in analyses if a.split('<')[0] in marked and a.partition('<')[2].startswith(p+'>')]
        for label,ok in [('total',True),('lemma',local_l),('surface',analyses),('joint',matches)]:
            if ok: groups[label].add((s,q))
        entries.append((s,q,wx(s),' | '.join(sorted(local_l)),len(analyses),' | '.join(matches),' | '.join(analyses)))
    with (out/(lang+'.tsv')).open('w') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(['surface','upstream_analysis','surface_WX','local_lemma_candidates','local_count','same_lemma_and_coarse_POS','all_local_analyses'])
        w.writerows(entries)
    print(lang,'distinct labels',len(bases),'with local lemma',sum(any(wx(x) in lemmas for x in v) for v in bases.values()),'ambiguous bases',sum(len(v)>1 for v in bases.values()))
    for k,g in groups.items():print(k,len(g),len(set(s for s,q in g)),Counter(q.split('<')[1].split('>')[0] for s,q in g))
    print('local ambiguous',sum(len(hits[wx(s)])>1 for s in set(s for s,q in rows)))
    print('unsupported spelling',len(set(s for s,q in rows if re.search('[ऀ-ॿ]',wx(s)))))
    probes=[a for r in entries for a in r[5].split(' | ') if a]
    keys=sorted(set(probes))
    generated=dict(zip(keys,lookup(local/(lang+'.rl.bin'),keys,True),strict=True))
    assert all(r[2] in generated[a] for r in entries for a in r[5].split(' | ') if a)
    print('verified generator keys',len(keys))

exp=subprocess.check_output(['lt-expand',bho/'apertium-bho.bho.dix'],text=True).splitlines()
pairs=set(tuple(x.replace('\\:', '§').split(':')) for x in exp if '__REGEXP__' not in x)
pairs={(s.replace('§',':'),q.replace('§',':')) for s,q in pairs}
print('bho literal rows',sum('__REGEXP__' not in x for x in exp))
compare('bhojpuri',pairs,{q.split('<')[0]:{q.split('<')[0]} for s,q in pairs})
tags={'NounRoot':['n><nom','n><obl','n><nom><pl','n><obl><pl'],'VerbRoot':['v><pp'],'Adjectives':['adj'],'Adverbs':['adv'],'Conjunctions':['cnj'],'Determiners':['det'],'Postposition':['post'],'Interjection':['ij']}
section=''
queries={}
for line in (mag/'apertium-mag.mag.lexd').read_text().splitlines():
    line=line.split('#')[0].strip()
    if line.startswith('LEXICON '): section=line.split()[1]
    elif section in tags and line:
        label=line.split(':')[0]
        if re.fullmatch('[^<> ]+',label):
            for t in tags[section]:queries[label+'<'+t+'>']=section
generated=hfst(build/'mag@Dev.autogen.hfst',queries)
rows={(s,q) for q,ss in generated.items() for s in ss}
bases=hfst(build/'.deps/Lat-Dev.hfst',{q.split('<')[0] for s,q in rows})
print('mag queries',len(queries),len(generated),len(rows),'no base',len({q.split('<')[0] for s,q in rows}-bases.keys()))
anal=hfst(build/'mag.automorf.hfst',{s for s,q in rows})
print('roundtrip',sum(q in anal[s] for s,q in rows))
compare('magahi',rows,bases)

# Separate script conversion gaps from morphological mismatches.
for lang in ['bhojpuri','magahi']:
    path=out/(lang+'.tsv')
    with path.open() as f:
        header,*records=csv.reader(f,delimiter='\t')
    with path.open('w') as f:
        writer=csv.writer(f,delimiter='\t',lineterminator='\n')
        writer.writerow(header+['review'])
        counts=Counter()
        for row in records:
            s,q,x,le,n,joint,analyses=row
            if re.search('[ऀ-ॿ]',x): flag='script review'
            elif not int(n): flag='no surface'
            elif not joint: flag='different lemma or POS'
            elif '<n>' not in q: flag='coarse match'
            else:
                required=set(re.findall('<([^>]+)>',q))&{'m','f','sg','pl','nom','obl'}
                required={dict(nom='d',obl='o').get(t,t) for t in required}
                flag='noun features agree' if any(required<=set(re.findall('<([^>]+)>',a)) for a in joint.split(' | ')) else 'noun features differ'
            counts[flag]+=1
            writer.writerow(row+[flag])
    print(lang,counts)
    valid=[r for r in records if not re.search('[ऀ-ॿ]',r[2])]
    print('comparable',len(valid),len({r[0] for r in valid}),len({r[1].split('<')[0] for r in valid}),len({r[1].split('<')[0] for r in valid if r[3]}))
    print('comparable nouns',sum('<n>' in r[1] for r in valid))
    for r in records:
        if '<n>' in r[1] and r[5] and '<pl>' in r[1] and not any('<pl>' in a for a in r[5].split(' | ')):
            print(r[:6]);break

# Reverse probe. Select local headwords that are also accepted surface forms.
import hashlib
vowels=dict(zip('aAiIuUqeEoO','अआइईउऊऋएऐओऔ'))
signs={v:k for k,v in marks.items()}
letters={v:k for k,v in consonants.items()}
def dev(word):
    result=''
    pending=False
    for c in word:
        if pending and c in vowels:
            result+=signs.get(c,'')
            pending=False
        elif pending and c=='Z':
            result+='़'
        else:
            if pending: result+='्'
            pending=c in letters
            result+=letters.get(c,vowels.get(c,{'M':'ं','z':'ँ','H':'ः'}.get(c,c)))
    return result+('्' if pending else '')

for lang in ('bhojpuri','magahi'):
    words=set(re.findall('lm="([a-zA-Z]+)"',(local/(lang+'.dix')).read_text()))
    words=sorted((w for w in words if wx(dev(w))==w and not re.search('[a-zA-Z]',dev(w))),key=lambda x:hashlib.sha256(x.encode()).digest())[:4000]
    words=[w for w,a in zip(words,lookup(local/(lang+'.lr.bin'),words),strict=True) if a][:2000]
    forms=[dev(w) for w in words]
    if lang=='magahi':
        readings=hfst(build/'mag.automorf.hfst',forms)
    else:
        readings=defaultdict(set)
        for s,q in pairs: readings[unicodedata.normalize('NFD',s)].add(q)
    print(lang,len(words),sum(bool(readings[s]) for s in forms))
    with (out/(lang+'-reverse.tsv')).open('w') as f:
        writer=csv.writer(f,delimiter='\t',lineterminator='\n')
        writer.writerow(['WX','surface','upstream_analyses'])
        for w,s in zip(words,forms):writer.writerow([w,s,' | '.join(sorted(readings[s]))])
