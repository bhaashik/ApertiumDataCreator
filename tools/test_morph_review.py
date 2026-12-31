from collections import Counter
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from morph_review import (BASE, LANGS, QUOTA, compare, decision, group_id, identity,
                          lexical, partition, read_sheet, records)


class ReviewTests(unittest.TestCase):
    def test_training_only(self):
        for lang in LANGS:
            items=list(records(BASE/'review'/f'{lang}.jsonl'))
            self.assertEqual(Counter(r['sample'] for r in items),QUOTA)
            self.assertEqual(len({r['group'] for r in items}),len(items))
            for r in items:
                g=group_id([(None,w) for w in r['context']])
                self.assertEqual(partition(g),'train')
                self.assertEqual(identity(lang,g,r['index']),r['id'])
                for a in r['candidates']:
                    self.assertEqual(lexical(a['legacy']),a['analysis'])

    def test_choices(self):
        item=dict(id='x',item='item',context=['के'],index=0,
                  candidates=[dict(analysis=x,legacy=x) for x in ['one','two']])
        a=decision(item,['accepted','2 1','both fit',None,None])
        self.assertEqual(a['readings'],['one','two'])
        for status,note,choice in [('accepted','why','3'),('accepted','why','1 1'),
                                   ('accepted','','1 2'),('missing','',''),('uncertain','why','1')]:
            with self.assertRaises(ValueError):
                decision(item,[status,choice,note,None,None])
        b=decision(item,['uncertain','','needs context',None,None])
        self.assertEqual(compare([item],{'x':a},{'x':b})['counts']['needs_adjudication'],1)
        self.assertEqual(compare([item],{'x':a},{'x':a})['counts']['accepted_agreement'],1)

    @unittest.skipUnless(find_spec('openpyxl'),'requires openpyxl')
    def test_returned_workbooks(self):
        from openpyxl import load_workbook
        with TemporaryDirectory() as tmp:
            for lang in LANGS:
                items=list(records(BASE/'review'/f'{lang}.jsonl'))
                path=BASE/'review'/f'{lang}.xlsx'
                self.assertEqual(read_sheet(path,items),{})
                book=load_workbook(path)
                ws=book['Review']
                for i,item in enumerate(items,3):
                    if item['candidates']:
                        ws.cell(i,5,'accepted')
                        ws.cell(i,6,1)
                    else:
                        ws.cell(i,5,'missing')
                        ws.cell(i,7,'Synthetic test')
                out=Path(tmp)/'sample.xlsx'
                book.save(out)
                self.assertEqual(len(read_sheet(out,items)),120)
                ws['D3']='Edited'
                book.save(out)
                with self.assertRaises(ValueError):
                    read_sheet(out,items)
                book.close()
