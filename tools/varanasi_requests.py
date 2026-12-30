"""Build an editable Project Varanasi review workbook. Requires xlsxwriter."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import re
import sys

import xlsxwriter
from audit_monodix import INPUT, TABLE, slots
from audit_varanasi import LANGS, OUT, REV


def topic(c,m):
    if c=='Adv_Time_e1_wai': return 'A'
    if c=='Noun_f_e1': return 'B'
    if m=='COMdZiyA': return 'C'
    if m=='rAwi' and c in ('Noun_f','Noun_f_e'): return 'D'
    if c=='hE_neg': return 'E'
    if c.startswith('Noun'): return 'F'
    if c.startswith(('Adj','Adv')): return 'H'
    return 'G'


questions = {
    'A':'Supply the e1 file and ordered feature structures. Does e1 differ from e, share its forms, or mark a deprecated reference?',
    'B':'Supply this missing model in the complete feminine emph1 file, or identify the intended model and spelling.',
    'C':'Supply the COMdZiyA block and confirm whether the two source spellings of the e category mean the same thing.',
    'D':'Is rAwi a distinct model? Confirm the binding for i-final nouns and provide all four slots.',
    'E':'Supply negative forms of ha for six person/number slots or document the rule for separate negation.',
    'F':'Confirm the noun class, model spelling and suffix rule. If the CSV points to the wrong class, identify the corrected pair.',
    'G':'Does this verb have an irregular block, a shared model or an intentionally unavailable form? Give slot order and restrictions.',
    'H':'Confirm the adjective or adverb model, including emphasis and spelling. Supply the block or corrected binding.',
    'S':'Supply plural oblique emph1 variants for ladZikI or explicitly mark the slot empty. Confirm positions 1–3.'}


def records():
    with (OUT/'groups.tsv').open() as f:
        groups = {(r['language'],r['category'],r['model']):r for r in csv.DictReader(f,delimiter='\t')}
    partial = ('maithili','Noun_f_e1','ladZikI')
    groups[partial] = dict(rows=8095,distinct_lemmas=6448,reason='incomplete_slot')
    hits = defaultdict(list)
    for lang in LANGS:
        repairs = {}
        for line in (INPUT/'repairs'/(lang+'.tsv')).read_text().splitlines():
            if line.startswith('csv\t'):
                _,_,old,new=line.split('\t')
                repairs[old]=new
        lex = next((INPUT/lang/'morphological-paradigms-and-lexicon/lexicon').glob('dict.final*'))
        with lex.open(encoding='utf-8-sig') as stream:
            for i,row in enumerate(csv.reader(repairs.get(s,s) for s in map(str.rstrip,stream)),1):
                lemma,code,m,c=map(str.strip,row[:4])
                key=(lang,'Noun_f_rednt_e' if c=='Noun_f_e_rednt' else c,m)
                if key in groups and lemma:
                    hits[key].append((i,lemma,c,code))
    seq=Counter()
    requests=[]
    details=[]
    for key,r in groups.items():
        lang,c,m=key
        section='S' if key==partial else topic(c,m)
        seq[section]+=1
        uid=f'{section}{seq[section]:03}'
        rows=hits[key]
        if len(rows)!=int(r['rows']) or len(set(x[1] for x in rows))!=int(r['distinct_lemmas']):
            raise ValueError(key)
        if key!=partial and rows[0][:2]!=(int(r['first_csv_record']),r['first_lemma']):
            raise ValueError(key)
        requests.append([uid,lang.title(),c,m,len(rows),int(r['distinct_lemmas']),r['reason'].replace('_',' '),
                         rows[0][0],rows[0][1],questions[section],'Pending','','',''])
        details.extend([uid,lang.title(),i,lemma,raw,m,c,code] for i,lemma,raw,code in rows)
    return sorted(requests),sorted(details)


def features(categories):
    rows=defaultdict(list)
    for i,s in enumerate(next(INPUT.glob('*structured*.md')).read_text().splitlines(),1):
        s=s.strip().replace('\\','')
        if s.startswith('[[['): break
        if s.startswith('[['): c=s[2:-2]
        match=re.match(r"<fs\s+af='[^']*'[^>]*>",s)
        if match and ' TO ' not in s:
            rows[c].append((i,match[0]))
    yield ['Adv_Time_e1_wai','?',None,'Missing. Please supply all rows and reserved positions.','','']
    for c in sorted(categories | {'Adv_Time_e_wai'}):
        if c=='Adv_Time_e1_wai': continue
        if len(rows[c])!=len(TABLE[c]): raise ValueError(c)
        it=iter(rows[c])
        for slot,tags in enumerate(slots(c),1):
            line,fs=next(it) if tags else (None,'Reserved in current reader. Confirm placement.')
            yield [c,slot,line,fs,' '.join(tags or ()),'']
        if next(it,None): raise ValueError(c)


def build(path):
    requests,details=records()
    with xlsxwriter.Workbook(path,{'strings_to_formulas':False,'strings_to_urls':False}) as book:
        title=book.add_format(dict(bg_color='#173451',font_color='white',bold=True,font_size=15,valign='vcenter'))
        head=book.add_format(dict(bg_color='#006F71',font_color='white',bold=True,valign='vcenter'))
        formats=[book.add_format(dict(bg_color=color,valign='vcenter',text_wrap=True,font_color='#163451'))
                 for color in ('#FFFFFF','#EDF5F6','#FFF3CE')]
        def sheet(name,label,headers,widths,data,height,editable=99):
            ws=book.add_worksheet(name)
            ws.hide_gridlines(2)
            ws.freeze_panes(2,2)
            ws.set_tab_color('#006F71')
            ws.set_row(0,32)
            ws.merge_range(0,0,0,len(headers)-1,label,title)
            ws.set_row(1,25)
            ws.write_row(1,0,headers,head)
            for j,w in enumerate(widths): ws.set_column(j,j,w)
            for i,row in enumerate(data,2):
                ws.set_row(i,height)
                for j,value in enumerate(row):
                    ws.write(i,j,value,formats[2 if j>=editable else i%2])
            ws.autofilter(1,0,len(data)+1,len(headers)-1)
            ws.set_landscape()
            ws.fit_to_pages(1,0)
            ws.repeat_rows(0,1)
            return ws
        intro=[
            ['Scope','178 unresolved groups','38,222 CSV rows. S001 covers 8,095 additional records with an incomplete model and must be counted separately.'],
            ['Instructions','Yellow cells','Filter Requests by language and ID. Record decisions in yellow. Give the original path, model, slot and dialect. Attach source files with the same IDs.'],
            ['Files','Original CSVs','Bhojpuri uses lexicon/dict.final.txt. Magahi and Maithili use lexicon/dict.final. Record numbers start at 1 after documented CSV repairs.'],
            ['Source','Project Varanasi','NLPRL, IIT (BHU), Varanasi. CC BY-NC-SA 4.0. Git revision '+REV+'.'],
            ['Features','Local mapping','Line numbers refer to the structured BMM v1.9.0 Markdown. Adv_Time_e_wai is a comparison only. Preserve slash variants, case and explicit empty slots.']]
        for section,q in questions.items():
            selected=[r for r in requests if r[0][0]==section]
            intro.append([section,f'{len(selected)} requests • {sum(r[4] for r in selected):,} rows',q])
        sheet('Guide','Project Varanasi   /   Morphology review',['Topic','Scope','Instructions and questions'],[20,32,92],intro,46)
        ws=sheet('Requests','178 unresolved groups   +   1 incomplete block',
                 ['ID','Language','Category','Model','Rows','Lemmas','Issue','First record','Example','Question','Decision','Correct category / model','Source / dialect','Notes'],
                 [11,15,26,16,10,12,21,15,23,60,22,30,34,45],requests,64,10)
        ws.data_validation(2,10,len(requests)+1,10,dict(validate='list',source=['Pending','Block supplied','Correct binding','Shared model','Intentional gap','Obsolete','Needs review']))
        data=list(features({r[2] for r in requests}))
        sheet('Features','Feature rows and positions   /   Current interpretation',
              ['Category','Slot','Spec line','Local feature structure','Legacy tags','Correction / evidence'],[27,10,13,72,46,45],data,42,5)
        for name,subset in [('Unresolved',False),('Partial',True)]:
            data=[r for r in details if r[0].startswith('S')==subset]
            sheet(name,f'{len(data):,} source records   /   '+name,
                  ['ID','Language','CSV record','Lemma WX','CSV category','Model WX','Audit category','CSV field 2'],
                  [11,16,15,40,29,20,29,15],data,22)


if __name__=='__main__':
    build(Path(sys.argv[1]))
