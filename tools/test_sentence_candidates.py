import os
import unittest
from collections import Counter
from pathlib import Path

from morph_candidates import lookup
from sentence_candidates import corpus, export, group_id, normalize, plain


class SentenceTest(unittest.TestCase):
    def test_recover_ssf(self):
        stats = Counter()
        data = ["<Sentence id='1'>", "1\t((\tNP", "1.1\tहम\tPRP", "\t))",
                "2\tके\tPSP\t3\tघर\tNN\t", "<Sentence>", "1\t\t\t\tएहि\t",
                "2\t\tNN", "</Sentence>", "हम घर"]
        rows = list(corpus(data, stats))
        self.assertEqual([r[0] for r in rows[0]], ['1.1','2','3'])
        self.assertEqual(rows[1], [('1','एहि','',7), ('2','','NN',8)])
        self.assertEqual([r[1] for r in rows[2]], ['हम','घर'])
        self.assertEqual(stats['missing_close'],1)
        self.assertEqual(stats['chunk_headers'],1)
        self.assertEqual(stats['joined_rows_recovered'],1)

    def test_normalization(self):
        self.assertEqual(normalize('घर','dev'),('Gara',None))
        self.assertEqual(normalize('आँखन','dev'),('AzKana',None))
        self.assertEqual(normalize('हऽ','dev'),(None,'script_review'))
        self.assertEqual(normalize('ke','dev'),(None,'script_review'))
        self.assertEqual(normalize('ke','wx'),('ke',None))
        self.assertEqual(group_id([('1','बड़ा','JJ',1)]),group_id([('9','बड़ा','NN',4)]))

    @unittest.skipUnless(os.getenv('EXTENDED') and os.getenv('LEGACY'), 'requires compiled profiles')
    def test_candidates(self):
        old, new = Path(os.environ['LEGACY']), Path(os.environ['EXTENDED'])
        for lang in ['bhojpuri','magahi','maithili']:
            stats = Counter()
            records = list(export(new,lang,plain(['के अब के ।','','के अब के ।']),'dev',stats))
            self.assertEqual(stats['repeated_sentences'],1)
            self.assertEqual(records[1]['tokens'],[])
            tokens = records[0]['tokens']
            self.assertEqual([t['surface'] for t in tokens],['के','अब','के','।'])
            self.assertEqual(tokens[0]['candidates'],tokens[2]['candidates'])
            self.assertEqual(tokens[3]['candidates'],[])
            self.assertIsNone(tokens[0]['selected'])
            self.assertEqual(sorted(a['legacy'] for a in tokens[0]['candidates']),
                             next(lookup(old/f'{lang}.lr.bin',['ke'])))
            self.assertIn(['Conjctn','Intrjctn'],[a.get('categories') for a in tokens[1]['candidates']])
        s = [('1','mAraba','NN',3),('2','xyzNONWORD','VM',4)]
        t = next(export(new,'maithili',[s],'wx',Counter()))['tokens']
        self.assertEqual(t[1]['status'],'unknown')
        self.assertEqual(len(t[0]['candidates']),13)
        self.assertEqual({a['verb']['category'] for a in t[0]['candidates']},{'Future','Gerund_ba'})
        with self.assertRaises(ValueError):
            next(export(old,'magahi',[s],'wx',Counter()))


if __name__=='__main__':
    unittest.main()
