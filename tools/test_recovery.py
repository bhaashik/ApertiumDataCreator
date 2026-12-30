import unittest
from recover_candidates import enrich
from bmm_notation import lexical


class RecoveryTest(unittest.TestCase):
    def recover(self, lang, words):
        tokens = [dict(wx=w,status='unknown',candidates=[]) for w in words]
        record = next(enrich([dict(tokens=tokens)],lang))
        self.assertTrue(all(t['candidates']==[] for t in tokens))
        for match in record['supplemental']:
            for r in match['candidates']:
                self.assertEqual(lexical(r['legacy']),r['analysis'])
        return record['supplemental']

    def test_dialect_and_number(self):
        base,plural = self.recover('bhojpuri',['loga','logana'])
        self.assertEqual(len(base['candidates']),3)
        self.assertEqual(plural['candidates'][0]['analysis'],'loga<n><m><pl><obl><bmm_p3>')
        self.assertIn('Noun_m/Gara/Garana',plural['candidates'][0]['evidence'][0])

    def test_preserve_overlaps(self):
        result = self.recover('bhojpuri',['eka','xina'])
        self.assertEqual({(r['start'],r['end']) for r in result},{(1,2),(0,2)})

    def test_language_and_boundaries(self):
        self.assertEqual(self.recover('magahi',['Au','I','saba']),[])
        self.assertEqual(self.recover('magahi',['saba','ke'])[0]['wx'],'sabaZWNJke')
        self.assertEqual(self.recover('maithili',['CaWi','BArawa','sarakAra'])[0]['wx'],'BArawa_sarakAra')
        self.assertEqual(self.recover('maithili',['BArawa',None,'sarakAra']),[])
