import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from annotation_data import LANGS, PROFILE, identity, partition, prepare, validate
from sentence_candidates import group_id


class ContextTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.target = self.root/'dataset'
        self.labels = self.root/'labels.jsonl'
        self.group = group_id([(None,'घर')])
        self.key = identity('magahi',self.group,0)
        self.form = 'Gara<n><m><sg><nom><bmm_p3>'
        self.old = 'Gara<n><m><sg><3><d>'
        for lang in LANGS:
            with (self.root/f'{lang}.jsonl').open('w') as f:
                for i in (1,2):
                    token = dict(surface='घर',source_pos='VM',selected=None,
                                 candidates=[dict(analysis=self.form,legacy=self.old)])
                    record = dict(schema=1,profile=PROFILE,script='dev',language=lang,
                                  group=self.group,sentence=i,analyzer_sha256='a'*64,tokens=[token])
                    print(json.dumps(record),file=f)

    def test_label_reused_only_in_language(self):
        self.labels.write_text(json.dumps(dict(id=self.key,decision='accepted',readings=[self.form])))
        prepare(self.root,self.target,self.labels)
        for lang in LANGS:
            path = self.target/f'{lang}-{partition(self.group)}.jsonl'
            rows = [json.loads(x) for x in path.read_text().splitlines()]
            self.assertEqual(len(rows),2)
            for row in rows:
                token = row['tokens'][0]
                self.assertIsNone(token['selected'])
                self.assertEqual('annotation' in token,lang=='magahi')
                if lang=='magahi':
                    self.assertEqual(token['annotation']['legacy'],[self.old])
        with self.assertRaises(FileExistsError):
            prepare(self.root,self.target)

    def test_invalid_sidecars(self):
        for key,decision,readings in [(self.key,'accepted',['VM']),('stale','missing',[]),
                                      (self.key,'accepted',[]),(self.key,'uncertain',[self.form])]:
            self.labels.write_text(json.dumps(dict(id=key,decision=decision,readings=readings)))
            with self.assertRaises(ValueError):
                prepare(self.root,self.target,self.labels)
            self.assertFalse(self.target.exists())

    def test_multiple_acceptable_readings(self):
        forms={self.form:self.old,'Gara<n><m><pl><nom><bmm_p3>':'Gara<n><m><pl><3><d>'}
        result=validate(dict(id=self.key,decision='accepted',readings=list(forms)),forms)
        self.assertEqual(result['legacy'],sorted(forms.values()))

    def test_exclude_corpus_recovery(self):
        path=self.root/'magahi.jsonl'
        record=json.loads(path.read_text().splitlines()[0])
        record['supplemental']=[]
        path.write_text(json.dumps(record))
        with self.assertRaises(ValueError):
            prepare(self.root,self.target)
