"""Create blind review sheets, validate returned labels and compare two reviews."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import random
import re

from annotation_data import LANGS, identity, partition, group_id, validate
from bmm_notation import ROOT, lexical
from comparison_wx import dev, wx
from context_ranker import records, classes, examples

BASE = ROOT/'reports/sentences'
FOCUS = {'magahi':'अब अच्छा साथ कम बाद गरम के तब',
         'bhojpuri':'के खाली आधुनिक असली बन अब उनकर',
         'maithili':'जे ओ लेल क रास मुदा अछि'}
QUOTA = {'pilot':30,'contrast':15,'sparse':15,'verb':15,'nominal':15,
         'function':10,'spelling':10,'unknown':10}
FIELDS = ['Decision','Choices','Reason / evidence','Dialect or region','Missing analysis / correction']
TITLE = ['Item','Target','Sentence • target in brackets','Numbered candidates • Hindi-extended v1',*FIELDS,'Record ID']


def select(folder,lang):
    path=folder/f'{lang}-train.jsonl'
    pilot={r['id']:r for r in records(BASE/'context/pilot.jsonl') if r['language']==lang}
    support=Counter(w for w,_,_,_ in examples(path,lang,'train')[0])
    with (BASE/f'recovery/{lang}-spellings.tsv').open() as f:
        variants={r['surface'] for r in csv.DictReader(f,delimiter='\t')}
    seen=set()
    pool=defaultdict(list)
    for row in records(path):
        group=row['group']
        if group in seen:
            continue
        seen.add(group)
        tokens=row['tokens']
        if not 4<=len(tokens)<=20:
            continue
        context=[t['surface'] for t in tokens]
        for i,t in enumerate(tokens):
            key=identity(lang,group,i)
            surface=context[i].lstrip('\ufeff')
            c=t['candidates']
            tags=classes(t)
            kinds=[]
            if key in pilot:
                if sorted(a['analysis'] for a in c)!=pilot[key]['candidates']:
                    raise ValueError(key)
                kinds.append('pilot')
            if 2<=len(c)<=14:
                if len(tags)>1 and surface in FOCUS[lang].split():
                    kinds.append('contrast')
                if len(tags)>1 and 1<=support[surface]<=4:
                    kinds.append('sparse')
                if sum(a['tags'][0]=='bmm_v' for a in c)>=2:
                    kinds.append('verb')
                if sum(a['tags'][0] in ('n','adj') for a in c)>=2:
                    kinds.append('nominal')
                if {'post','prn','bmm_avy','adv'} & set(tags):
                    kinds.append('function')
            if surface in variants and len(c)<=14 and t['status']!='script_review':
                kinds.append('spelling')
            if t['status']=='unknown':
                kinds.append('unknown')
            for kind in kinds:
                pool[kind].append((group,i,row))
    chosen=[]
    used=set()
    rng=random.Random(713)
    for kind,n in QUOTA.items():
        buckets=defaultdict(list)
        for g,i,row in pool[kind]:
            buckets[row['tokens'][i]['surface'].lstrip('\ufeff')].append((g,i,row))
        for options in buckets.values():
            rng.shuffle(options)
        remaining=n
        while remaining:
            keys=list(buckets)
            rng.shuffle(keys)
            before=remaining
            for w in keys:
                options=buckets[w]
                while options and options[-1][0] in used:
                    options.pop()
                if not options:
                    continue
                g,i,row=options.pop()
                used.add(g)
                t=row['tokens'][i]
                candidates=list(t['candidates'])
                rng.shuffle(candidates)
                chosen.append(dict(id=identity(lang,g,i),language=lang,group=g,index=i,
                    context=[a['surface'] for a in row['tokens']],line=t['line'],
                    sentence=row['sentence'],token=t['id'],wx=t['wx'],sample=kind,candidates=candidates))
                remaining-=1
                if not remaining:
                    break
            if before==remaining:
                raise ValueError((lang,kind,remaining))
    rng.shuffle(chosen)
    for j,r in enumerate(chosen,1):
        r['item']=lang[:3].upper()+f'-{j:03}'
    return chosen


def prompt(r):
    seq=[s.lstrip('\ufeff') for s in r['context']]
    i=r['index']
    word=seq[i]
    seq[i]='【'+word+'】'
    choices='\n'.join(f'{j}. '+a['analysis'] for j,a in enumerate(r['candidates'],1))
    return [r['item'],word,' '.join(seq),choices or 'No standalone analysis']


def detail(r,j,a):
    lemma=a['lemma']
    display=dev(lemma)
    v=a.get('verb',{})
    return [r['item'],j,display if wx(display)==lemma else 'See WX',lemma,
            ' '.join(a['tags']),v.get('category') or ', '.join(a.get('categories',[])),
            v.get('source_TAM'),v.get('Hindi_TAM'),a['legacy']]


def workbook(items,path):
    import xlsxwriter
    with xlsxwriter.Workbook(path,{'strings_to_formulas':False,'strings_to_urls':False}) as book:
        title=book.add_format(dict(bg_color='#142F4D',font_color='white',bold=True,font_size=15,valign='vcenter'))
        header=book.add_format(dict(bg_color='#006D71',font_color='white',bold=True,valign='vcenter'))
        styles=[book.add_format(dict(bg_color=color,text_wrap=True,valign='vcenter',font_size=11,
                                     font_color='#152E48',num_format='@')) for color in ('#F1F7FA','#FFFFFF','#FFF0C2')]
        def sheet(name,label,columns,widths,data,height,edit=()):
            ws=book.add_worksheet(name)
            ws.hide_gridlines(2)
            ws.freeze_panes(2,2 if name!='Guide' else 1)
            ws.merge_range(0,0,0,len(columns)-1,label,title)
            ws.set_row(0,34)
            ws.set_row(1,26)
            ws.write_row(1,0,columns,header)
            for j,width in enumerate(widths):
                ws.set_column(j,j,width)
            for i,row in enumerate(data,2):
                ws.set_row(i,height(row))
                for j,x in enumerate(row):
                    ws.write(i,j,x,styles[2 if j in edit else i%2])
            ws.autofilter(1,0,len(data)+1,len(columns)-1)
            ws.set_landscape()
            ws.fit_to_pages(1,0)
            ws.repeat_rows(0,1)
            return ws
        guide=[
          ['1','Review independently','Save a personal copy. Edit only yellow cells on Review. The marked token appears inside 【 】. Use the whole sentence.'],
          ['2','Read the alternatives','Numbers are local to each row. See Details for WX lemma, possible script rendering, tags and TAM. Order is randomized.'],
          ['3','accepted','Enter candidate numbers in Choices, e.g. 2 or 1 3. Choose all genuinely acceptable readings. Give a reason for multiple choices.'],
          ['4','uncertain','Leave Choices empty. Explain what evidence would disambiguate the form. Use this if context cannot distinguish competing readings.'],
          ['5','missing','No listed reading fits. Leave Choices empty. Describe the gap, including a segmentation or multiword issue where relevant.'],
          ['6','Dialect','Keep the observed spelling. Record variety only if supported. Give evidence for a proposed variant, never infer region from spelling alone.'],
          ['7','Return','Blank decisions mean unfinished. Return the workbook intact. Avoid personal identifiers in notes. See README for slot and agreement guidance.'],
          ['POS','n adj adv prn post','Noun, adjective, adverb, pronoun and postposition. bmm_v is a broad verb. bmm_avy preserves indeclinable ambiguity.'],
          ['Nominal','m f sg pl nom obl','Masculine, feminine, singular, plural, direct and oblique. bmm_p3 preserves a source noun field. Distinguish it from verbal person.'],
          ['Verb','p1 p2 p3 fut inf','First, second, third person, future and infinitive. Source TAM and Hindi mapping remain distinct. Missing attributes are unspecified.'],
          ['Other','bmm_*','hon marks honorific agreement. neg marks negation. Keep emph and emph1 distinct. agr_* concerns the agreement target.'],
          ['Credit','Project Varanasi','NLPRL, IIT (BHU), Varanasi. Derived from v1.3 POS corpora under CC BY-NC-SA 4.0. See accompanying README for source links.']]
        sheet('Guide',items[0]['language'].title()+'   /   Contextual morphology     •     v1',
              ['Step','Topic','Instructions'],[11,30,93],guide,lambda r:48)
        ws=sheet('Review','Decisions     /     Complete yellow fields only',TITLE,
                 [13,17,47,68,16,14,40,22,38,20],[prompt(r)+['']*5+[r['id']] for r in items],
                 lambda row:max(88,sum(18*(1+len(s)//60) for s in row[3].splitlines())+12),range(4,9))
        ws.set_column(9,9,20,None,{'hidden':True})
        ws.data_validation(2,4,len(items)+1,4,dict(validate='list',source=['accepted','uncertain','missing']))
        sheet('Details','Candidate key     /     One row per reading',
              ['Item','Choice','Script hint','WX lemma','Tags','Source category','Source TAM','Hindi TAM','Legacy reading'],
              [13,10,20,20,46,29,15,14,60],[detail(r,j,a) for r in items for j,a in enumerate(r['candidates'],1)],lambda row:54)


def build(source,out):
    for lang in LANGS:
        items=select(source,lang)
        out.mkdir(exist_ok=True,parents=True)
        (out/f'{lang}.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in items))
        workbook(items,out/f'{lang}.xlsx')
        print(lang,len(items),sum(len(r['candidates']) for r in items),sum(not r['candidates'] for r in items))


def decision(item,fields):
    status,choices,reason,dialect,correction=[str(x).strip() if x is not None else '' for x in fields]
    if not any((status,choices,reason,dialect,correction)):
        return None
    options=item['candidates']
    numbers=choices.split()
    if any(not re.fullmatch('[1-9][0-9]*',s) or int(s)>len(options) for s in numbers):
        raise ValueError('Use space-separated numbers from the same row')
    if (status!='accepted' or len(numbers)>1) and not reason:
        raise ValueError('A reason is required for ambiguous, missing or uncertain decisions')
    row=dict(id=item['id'],decision=status,readings=[options[int(s)-1]['analysis'] for s in numbers],
             reason=reason,dialect=dialect,correction=correction)
    validated=validate(row,{a['analysis']:a['legacy'] for a in options})
    row['readings']=validated['readings']
    return row


def read_sheet(path,items):
    from openpyxl import load_workbook
    expected={r['item']:r for r in items}
    book=load_workbook(path,read_only=True)
    result={}
    try:
        rows=book['Review'].iter_rows(values_only=True)
        next(rows)
        if list(next(rows))!=TITLE:
            raise ValueError('Changed columns')
        for row in rows:
            if not any(row):
                continue
            item=expected.pop(row[0],None)
            if item is None or row[9]!=item['id'] or list(row[:4])!=prompt(item):
                raise ValueError(f'{row[0]}: unknown, repeated or edited prompt')
            try:
                label=decision(item,row[4:9])
            except ValueError as exc:
                raise ValueError(f'{row[0]}: {exc}') from exc
            if label:
                result[item['id']]=label
        if expected:
            raise ValueError('Missing item rows')
    finally:
        book.close()
    return result


def compare(items,left,right):
    counts=Counter()
    conflicts=[]
    for item in items:
        a,b=left.get(item['id']),right.get(item['id'])
        if not a or not b:
            counts['incomplete']+=1
            continue
        counts['paired']+=1
        if (a['decision'],a['readings'])==(b['decision'],b['readings']):
            counts['exact_agreement']+=1
            if a['decision']=='accepted':
                counts['accepted_agreement']+=1
                continue
        conflicts.append(dict(item=item['item'],id=item['id'],context=prompt(item)[2],left=a,right=b))
    counts['needs_adjudication']=len(conflicts)
    return dict(counts=counts,review=conflicts)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='action',required=True)
    create=sub.add_parser('build')
    create.add_argument('source',type=Path)
    create.add_argument('out',type=Path)
    check=sub.add_parser('check')
    check.add_argument('manifest',type=Path)
    check.add_argument('workbook',type=Path)
    check.add_argument('out',type=Path)
    check.add_argument('--second',type=Path)
    args=parser.parse_args()
    if args.action=='build':
        if args.out.exists():
            raise FileExistsError(args.out)
        build(args.source,args.out)
        return
    items=list(records(args.manifest))
    first=read_sheet(args.workbook,items)
    if args.second:
        second=read_sheet(args.second,items)
        result=compare(items,first,second)
        print(dict(result['counts']))
        data=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
    else:
        print(len(first),'completed of',len(items))
        data=''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in first.values())
    with args.out.open('x',encoding='utf8') as f:
        f.write(data)


if __name__=='__main__':
    main()
