from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from context_ranker import (MODEL, PROFILE, VERSION, examples, features, group_id,
                            partition, rank, scores, train)


class RankerTests(unittest.TestCase):
    def setUp(self):
        self.group = group_id([(None,'के')])
        self.row = dict(schema=1, dataset=VERSION, profile=PROFILE, language='magahi',
                        script='dev', split=partition(self.group), group=self.group,
                        tokens=[dict(surface='के', source_pos='PSP', selected=None,
                                     candidates=[dict(tags=[p]) for p in ('post','prn','prn')])])
        self.model = dict(version=MODEL, profile=PROFILE, language='magahi',
                          weights={'w=के':{'prn':1,'post':2,'adj':3}})

    def test_preserve_and_ignore_labels(self):
        before = deepcopy(self.row)
        token = rank(self.row,self.model)['tokens'][0]
        self.assertEqual(token.pop('pos_ranks'),{'post':1,'prn':2})
        self.assertEqual(token,before['tokens'][0])
        token['source_pos']='PRP'
        token['annotation']={'decision':'missing'}
        self.assertEqual(rank(self.row,self.model)['tokens'][0]['pos_ranks']['post'],1)
        self.model['weights']={}
        self.assertEqual(rank(self.row,self.model)['tokens'][0]['pos_ranks'],{'prn':1,'post':1})
        token['candidates']=[]
        self.assertEqual(rank(self.row,self.model)['tokens'][0]['pos_ranks'],{})
        self.model['language']='bhojpuri'
        with self.assertRaises(ValueError):
            rank(self.row,self.model)

    def test_context_distinguishes_identical_forms(self):
        rows=[('के',('prn','post'),features([left,'के'],1),y)
              for left,y in [('घर','post'),('आज','prn')]]
        weights=train(rows)
        self.assertEqual(weights,train(rows))
        for _,choices,x,y in rows:
            points=scores(weights,choices,x)
            self.assertGreater(points[y],points[next(p for p in choices if p!=y)])

    def test_duplicates_and_conflicts(self):
        with TemporaryDirectory() as d:
            path=Path(d)/'examples.jsonl'
            def sample(tags):
                with path.open('w') as f:
                    for pos in tags:
                        self.row['tokens'][0]['source_pos']=pos
                        print(json.dumps(self.row),file=f)
                return examples(path,'magahi',self.row['split'])
            self.assertEqual(len(sample(['PSP','PSP',None])[0]),1)
            self.assertEqual(sample(['PRP','PSP'])[1]['conflict'],1)
            self.assertEqual(sample(['JJ'])[1]['absent'],1)
            self.assertEqual(sample(['RP'])[1]['unmapped'],1)
            with self.assertRaises(ValueError):
                examples(path,'magahi','wrong')
