"""Match UD noun and adjective tokens to the pilot and build the reviewed additions."""
import csv
from collections import defaultdict
from pathlib import Path
import re
import sys
import unicodedata
from bmm_notation import REGISTRY


def tokens(path):
    result = defaultdict(list)
    for line in path.read_text(encoding='utf8').splitlines():
        if line.startswith('# sent_id = '):
            sentence = line.split(' = ',1)[1]
        fields = line.split('\t')
        if len(fields) != 10 or fields[3] not in ('NOUN','ADJ'):
            continue
        key = (unicodedata.normalize('NFD',fields[1]),fields[3].lower())
        result[key].append((sentence,fields[0],fields[2],fields[5],fields[7]))
    return result


def write(name, header, rows):
    with (REGISTRY/name).open('w',encoding='utf8',newline='') as stream:
        writer = csv.writer(stream,delimiter='\t',lineterminator='\n')
        writer.writerow(header.split())
        writer.writerows(rows)


def build(bhtb, mgtb):
    ud = {'bhojpuri':tokens(bhtb), 'magahi':tokens(mgtb)}
    with (REGISTRY/'nominals.tsv').open(encoding='utf8') as stream:
        conflicts = {(r['language'],r['upstream'],r['surface']):r for r in
                     csv.DictReader(stream, delimiter='\t') if r['result']=='conflict'}
    with (REGISTRY/'nominal-evidence.tsv').open(encoding='utf8') as stream:
        evidence = list(csv.DictReader(stream, delimiter='\t'))
    additions, matches = [], set()
    for e in evidence:
        lang, q, form = e['language'], e['upstream'], e['surface']
        r = conflicts[lang,q,form]
        pos = 'noun' if r['POS']=='n' else 'adj'
        hits = ud[lang][unicodedata.normalize('NFD',form),pos]
        matches.update((lang,form,pos,*hit) for hit in hits)
        if lang=='magahi':
            if not (q.endswith('<n><nom><pl>') and e['mag_LR_nom']==e['mag_LR_obl']=='True'):
                raise ValueError(e)
            old = e['local']
            if not re.fullmatch(r'[^<]+<n><[mf]><pl><obl><bmm_p3>', old):
                raise ValueError(old)
            additions.append((lang,form,r['WX'],old,old.replace('<obl>','<nom>'),
                              'Apertium mag b181381 '+q+' (external only)'))
        elif q=='मदद<n><m><sg><nom>':
            ids = [sid for sid,_,lemma,tags,_ in hits if lemma==form and
                   {'Case=Nom','Gender=Masc','Number=Sing'} <= set(tags.split('|'))]
            if not ids:
                raise ValueError('No supporting BHTB token')
            additions.append((lang,form,r['WX'],'maxaxa<n><f><sg><nom><bmm_p3>',
                              'maxaxa<n><m><sg><nom><bmm_p3>',
                              'Apertium bho 91def61 and BHTB '+','.join(ids)+' (duplicate sentence)'))
    if len(additions)!=47:
        raise ValueError('Revisit scope before changing pilot membership')
    write('nominal-pilot.tsv','language surface WX required candidate reference',additions)
    write('ud-nominals.tsv','language surface POS sentence token lemma features relation',sorted(matches))


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
