"""Unit tests and optional paired FST fixtures for both notation profiles."""
import os
from pathlib import Path
import unittest

from bmm_notation import lexical, mapping, translate
from morph_candidates import lookup


class NotationTest(unittest.TestCase):
    def test_order_and_preservation(self):
        examples = {
            'Gara<n><m><sg><3><d>': 'Gara<n><m><sg><nom><bmm_p3>',
            'ke<psp>': 'ke<post>',
            'hama<pn><sg><1><d>': 'hama<prn><p1><sg><nom>',
            'kara<v><m><sg><1><gA><gA>': 'kara<bmm_v><fut><p1><m><sg><bmm_gA><bmm_gA>',
            'kara<v><ba><nA>': 'kara<bmm_v><bmm_ba><bmm_nA>',
            'kara<v><yeke><nA><emph1>': 'kara<bmm_v><inf><bmm_yeke><bmm_nA><bmm_emph1>',
        }
        for original, new in examples.items():
            self.assertEqual(lexical(original), new)
            self.assertEqual(lexical(new, reverse=True), original)

    def test_every_sequence(self):
        forward = mapping('bundles.tsv')
        self.assertEqual(len(forward), 486)
        for tags, extended in forward.items():
            self.assertEqual(mapping('bundles.tsv', True)[extended], tags)

    def test_reject_unknown(self):
        with self.assertRaises(KeyError):
            lexical('kara<v><unmapped>')
        with self.assertRaises(ValueError):
            translate('version https://git-lfs.github.com/spec/v1')

    def test_preserve_xml_and_variant_multiplicity(self):
        rule = '<e><p><l>ZWNJ&amp;</l><r>pn<s n="pn"/><s n="sg"/><s n="1"/><s n="d"/></r></p></e>'
        decl = ''.join(f'    <sdef n="{s}"/>\n' for s in ['pn','sg','1','d'])
        xml = ('<dictionary>\n  <sdefs>\n' + decl + '  </sdefs>\n<pardefs><pardef n="pn">' +
               rule * 2 + '</pardef></pardefs></dictionary>\n')
        extended = translate(xml)
        self.assertEqual(extended.count('pn<s n="prn"/>'), 2)
        self.assertEqual(translate(extended, True), xml)

    @unittest.skipUnless(os.getenv('LEGACY') and os.getenv('EXTENDED'), 'requires both FST directories')
    def test_fsts(self):
        for lang in ('bhojpuri', 'magahi', 'maithili'):
            old = Path(os.environ['LEGACY'])
            new = Path(os.environ['EXTENDED'])
            forms = ['Gara', 'ke', 'ladZikI', 'kalai', 'bAkpatuye', 'caMgelinO', 'karawa']
            before = list(lookup(old / f'{lang}.lr.bin', forms))
            after = list(lookup(new / f'{lang}.lr.bin', forms))
            self.assertIn('Gara<n><m><sg><nom><bmm_p3>', after[0])
            self.assertEqual([sorted(lexical(x) for x in group) for group in before], after)
            keys = sorted({x for group in before for x in group})
            self.assertEqual(list(lookup(old / f'{lang}.rl.bin', keys, True)),
                             list(lookup(new / f'{lang}.rl.bin', [lexical(x) for x in keys], True)))


if __name__ == '__main__':
    unittest.main()
