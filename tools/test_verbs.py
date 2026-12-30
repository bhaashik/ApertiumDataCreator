import os
from pathlib import Path
import unittest

from bmm_notation import lexical
from morph_candidates import lookup
from verb_candidates import analyze, index


class VerbTests(unittest.TestCase):
    def test_source_distinctions(self):
        for lang, size in [('bhojpuri',139), ('magahi',133), ('maithili',139)]:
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

    def test_restored_maithili_feature(self):
        tags = '<bmm_v><bmm_yale><bmm_yA><bmm_emph1>'
        self.assertEqual(index('maithili')[tags]['category'], 'PstPerf_Plus_Aux_e1_yale')
        self.assertEqual(lexical('pahuzca<v><yale><yA><emph1>'), 'pahuzca'+tags)

    @unittest.skipUnless(os.getenv('EXTENDED') and os.getenv('LEGACY'), 'requires both profiles')
    def test_restored_maithili_variants(self):
        # The source has eleven distinct alternatives in the KA slot.
        forms = set('KailahUM KailahuM KayalahUM KayalahuM KailahUz Kailahuz Kailo KailO Kailau Kayanahuz KayanahuM'.split())
        for env in ('LEGACY', 'EXTENDED'):
            directory = Path(os.environ[env])
            for lemma,expected in [('KA', forms), ('pahuzca', {'pahuzcalahUz'})]:
                key = lemma+'<v><yale><yA><emph1>'
                if env == 'EXTENDED':
                    key = lexical(key)
                generated = next(lookup(directory/'maithili.rl.bin', [key], True))
                self.assertTrue(expected.issubset(generated))
                if lemma == 'KA':
                    self.assertEqual(set(generated), forms)
                for analyses in lookup(directory/'maithili.lr.bin', sorted(expected)):
                    self.assertIn(key, analyses)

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
