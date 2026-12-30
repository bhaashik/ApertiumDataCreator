"""Run with EXTENDED pointing to the verified Hindi-extended FST directory."""
import csv
import os
from pathlib import Path
import unittest

from nominal_pilot import REGISTRY, additions, analyze
from morph_candidates import lookup


class NominalPilotTest(unittest.TestCase):
    def test_scope(self):
        self.assertEqual(len(additions('magahi')), 46)
        self.assertEqual(set(additions('bhojpuri')), {'maxaxa'})
        self.assertFalse(additions('maithili'))

    @unittest.skipUnless(os.getenv('EXTENDED'), 'requires compiled dictionaries')
    def test_all_pilot_pairs(self):
        directory = Path(os.environ['EXTENDED'])
        with (REGISTRY/'nominals.tsv').open(encoding='utf8') as f:
            rows = list(csv.DictReader(f,delimiter='\t'))
        for lang in ['magahi','bhojpuri','maithili']:
            words = [row['WX'] for row in rows if row['language']==lang]
            words += ['Gara','Garana','maxaxa','garana','ladZikio','bAkpatuye','unlistedXYZ']
            base = lookup(directory/(lang+'.lr.bin'),words)
            changes = {}
            for before,after in zip(base,analyze(directory,lang,words),strict=True):
                extra = after['experimental']
                self.assertEqual(sorted(set(before).union(extra)),after['candidates'])
                self.assertFalse(set(before).intersection(extra))
                if extra:
                    self.assertEqual(len(extra),1)
                    changes[after['input']] = next(iter(extra))
            self.assertEqual(set(changes),set(additions(lang)))
            if changes:
                generated = lookup(directory/(lang+'.rl.bin'),list(changes.values()),True)
                for word,forms in zip(changes,generated,strict=True):
                    self.assertNotIn(word,forms)
            if lang=='magahi':
                self.assertEqual(changes['Garana'],'Gara<n><m><pl><nom><bmm_p3>')


if __name__=='__main__':
    unittest.main()
