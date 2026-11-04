"""C2: madera bare íntegra, cobertura distal, presupuesto y entradas acotadas."""
import copy
import json
from pathlib import Path
import unittest
from PIL import Image
from treegen.oak_crown_contract import load_growth_preset
from treegen.oak_growth_v5 import generate
from treegen.oak_centenarian_sample import build,validate_sample
from treegen.oak_foliage_cards import prepare_templates
from treegen.oak_crossed_production import validate_resources,PATHS
ROOT=Path(__file__).resolve().parents[1]


class CentenarianSampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=json.loads((ROOT/'configs/oak-foliage/centenarian-sample-v1.json').read_text())
        resources=json.loads((ROOT/'blueprints/roble_copa_ancha/3.0.0.json').read_text())['resources']
        cls.f=validate_resources(resources)
        with Image.open(ROOT/PATHS['foliage']) as image:
            cls.prepared=prepare_templates(cls.f['templates'],image.convert('RGBA'))
        cls.structures={s:generate(load_growth_preset(ROOT/cls.p['preset']),s) for s in range(3100,3104)}
        cls.data={s:build(g,{**cls.p,'seed':s},cls.f['templates'],prepared=cls.prepared) for s,g in cls.structures.items()}

    def test_exact_bare_descendants_and_distal_coverage(self):
        for seed,d in self.data.items():
            expected=[b for b in self.structures[seed]['branches'] if b['id']=='p:0' or b['id'].startswith('p:0/')]
            self.assertEqual(d['wood'],expected)
            self.assertEqual({g['parent_branch_id'] for g in d['groups']},{b['id'] for b in expected})
            self.assertTrue(all(c['distal_t']>.88 for c in d['diagnostics']['axis_coverage'].values()))

    def test_budget_and_sample_scope(self):
        for d in self.data.values():
            l=d['ledger'];self.assertEqual(sum(l['primary_quotas'].values())+l['leader_quota'],264)
            self.assertEqual(l['primary_quotas']['p:0'],len(d['groups']))
            self.assertLess(len(d['groups']),264);self.assertEqual(len(d['foliage']),3*len(d['groups']))
            self.assertLessEqual(l['tree_projected_triangles'],6999);self.assertEqual(l['family_complete_upper_bound'],6999)
            self.assertTrue(all(v[2]>=0 for c in d['foliage'] for v in c['vertices']))
            for g in d['groups']:
                for a in g['axes']:self.assertAlmostEqual(sum(x*x for x in a),1)

    def test_reproducible_immutable_and_seed_separation(self):
        s=copy.deepcopy(self.structures[3100]);p=copy.deepcopy(self.p)
        again=build(s,p,self.f['templates'],prepared=self.prepared)
        self.assertEqual(again,self.data[3100]);self.assertEqual(s,self.structures[3100]);self.assertEqual(p,self.p)
        changed=build(s,{**p,'layout_seed':18},self.f['templates'],prepared=self.prepared)
        self.assertEqual(changed['wood'],again['wood']);self.assertNotEqual(changed['groups'],again['groups'])

    def test_reject_wrong_profile_missing_roots_and_invalid_inputs(self):
        for k,v in [('branch_id','p:1'),('tree_groups',265),('tree_groups',True),('span_over_height',float('nan')),('core_radius_over_height',False),('extra',0),('seed',-1)]:
            with self.subTest(key=k),self.assertRaises(ValueError):validate_sample({**self.p,k:v})
        with self.assertRaises(ValueError):build(self.structures[3100],self.p,self.f['templates'])
        with self.assertRaises(ValueError):build(self.structures[3101],self.p,self.f['templates'],prepared=self.prepared)
        wrong=copy.deepcopy(self.structures[3100]);wrong['preset']['stage']='maduro'
        with self.assertRaises(ValueError):build(wrong,self.p,self.f['templates'],prepared=self.prepared)

if __name__=='__main__':unittest.main()
