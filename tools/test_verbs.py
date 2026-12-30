import os
from pathlib import Path
import unittest

from bmm_notation import lexical
from morph_candidates import lookup
from verb_candidates import analyze, index


class VerbTests(unittest.TestCase):
    def test_source_distinctions(self):
        for lang, size in [('bhojpuri',139), ('magahi',133), ('maithili',138)]:
            table = index(lang)
            self.assertEqual(len(table),size)
            for tags, row in table.items():
                key = 'X'+tags
                self.assertEqual(lexical(lexical(key, True)), key)
                if row['honorific_marked']:
                    self.assertEqual(row['person'],'2')
            self.assertEqual({r['source_TAM'] for r in table.values() if r['Hindi_TAM']=='nA'},
                             {'ba','yeke'})
            self.assertEqual({r['category'] for r in table.values() if r['honorific_marked']},
                             {'Future','subj','hE_spl_h'})
            for suffix in ('mood','mood1'):
                key = '<bmm_v><p1><sg><bmm_hE><bmm_hE><bmm_'+suffix+'>'
                self.assertEqual(table[key]['category'], 'Optative'+suffix[4:]+'_Aux_ha')

    @unittest.skipUnless(os.getenv('EXTENDED'), 'requires paired transducers')
    def test_ambiguity_and_generation(self):
        directory = Path(os.environ['EXTENDED'])
        words = ['mAraba','karaba','ke','CI','xyzNONWORD']
        for lang in ['bhojpuri','magahi','maithili']:
            results = list(analyze(directory,lang,words))
            self.assertEqual([r['candidates'] for r in results],
                             list(lookup(directory/(lang+'.lr.bin'),words)))
            self.assertIn('ke<post>',results[2]['candidates'])
            cases = [(r['input'],k) for r in results for k in r['verb_features']]
            self.assertTrue(cases)
            outputs = lookup(directory/(lang+'.rl.bin'),[k for w,k in cases], True)
            for (word,key),forms in zip(cases,outputs,strict=True):
                self.assertIn(word, forms)
            if lang=='maithili':
                rows = list(results[0]['verb_features'].values())
                self.assertEqual({r['category'] for r in rows},{'Gerund_ba','Future'})
                self.assertEqual(sorted(r['possible_slots'][0] for r in rows if r['honorific_marked']),
                                 [3,7,11,15,19,23])


if __name__=='__main__':
    unittest.main()
