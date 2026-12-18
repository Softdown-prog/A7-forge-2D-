import gzip
import json
import unittest
from .auditar import audit
from .gerar import build, SPLITS, forge


class TestLote(unittest.TestCase):
    def test_contract(self):
        files, counts = build()
        self.assertEqual(files, build()[0])
        rows = [json.loads(line) for s in SPLITS for line in
                gzip.decompress(files[s+'.jsonl.gz']).splitlines()]
        self.assertEqual(audit(rows), [271,148,271,271,271,0,0,0,0])
        self.assertEqual({r['track'] for r in rows}, set(forge.PROFILES_FORGE) |
                         {'windows','portugues','matematica'})
        self.assertEqual(len([k for k in counts if k.startswith('programacao/')]),20)
        self.assertEqual({r['id'] for r in rows},
                         {json.loads(x)['id'] for x in files['criterios.jsonl'].splitlines()})
        blind = [json.loads(x) for x in files['perguntas-teste.jsonl'].splitlines()]
        self.assertEqual({r['id'] for r in blind},{r['id'] for r in rows if r['split']=='test'})
        self.assertTrue(all(set(r)=={'id','stage','language','input'} for r in blind))

    def test_dialogue(self):
        files, _ = build()
        for s in SPLITS:
            for line in gzip.decompress(files[s+'.jsonl.gz']).splitlines():
                r = json.loads(line)
                if r['stage']=='portugues':
                    self.assertNotRegex((r['input']+r['target']).replace('A7',''),r'\d')
