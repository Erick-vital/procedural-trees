"""S3 y S4. Comparar las calidades sobre la misma estructura aprobada."""
from collections import Counter
import json
import unittest

from test_willow_dome import reference
from treegen.blueprints import ROOT
from treegen.willow_dome import prepare as dome
from treegen.willow_layers import budget, prepare
from treegen.willow_wind import layers_attributes


class LayersTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source,cls.recipe = [json.loads((ROOT/f'configs/verification/willow-{name}.json').read_text())
                                 for name in ('dome','layers')]
        cls.pilot = reference('pilot')
        cls.optimized = prepare(cls.pilot,cls.source,cls.recipe,'optimized')
        cls.detail = prepare(cls.pilot,cls.source,cls.recipe,'detail')

    def test_profiles(self):
        for name in ('pilot','control-01','control-02','control-03'):
            for quality,total,wood,folds in [('optimized',6994,2350,168),('detail',11806,4294,996)]:
                with self.subTest(name=name,quality=quality):
                    model = prepare(reference(name),self.source,self.recipe,quality)
                    cards = model['foliage']
                    self.assertEqual(sum(len(m['polygons']) for m in model['wood']),wood)
                    self.assertEqual(sum(len(c['polygons']) for c in cards),total-wood)
                    self.assertEqual(sum(len(c['vertices'])==6 for c in cards),folds)
                    self.assertGreater(min(p[2] for c in cards for p in c['vertices']),.05)
                    self.assertEqual(Counter(c['source_support_id'] for c in cards),
                                     {g['id']:3 for g in model['groups']})
                    counts = Counter(g['parent_branch_id'] for g in model['groups'] if g['role']=='curtain')
                    self.assertEqual(len(counts),84)
                    self.assertEqual(sum(counts.values()),446)
                    self.assertGreater(max(counts.values())-min(counts.values()),2)

    def test_master_and_shared_stations(self):
        old = dome(self.pilot,self.source)
        master = old['structure']['branches']
        for model in (self.optimized,self.detail):
            for b,base in zip(model['structure']['branches'],master,strict=True):
                if base['role'] != 'strand':
                    self.assertEqual(b,base)
                    continue
                self.assertEqual(b['parent_id'],base['parent_id'])
                points = b['points_m']
                self.assertEqual(points[:2],base['points_m'][:2])
                self.assertEqual(points[-1],base['points_m'][-1])
                self.assertTrue(all(x[2]>y[2] for x,y in zip(points,points[1:])))
            self.assertEqual([g for g in model['groups'] if g['role']=='crown'],
                             [g for g in old['groups'] if g['role']=='crown'])
        self.assertLess({g['id'] for g in self.optimized['groups']},{g['id'] for g in self.detail['groups']})
        for model,expected in [(self.optimized,{3:72,4:12}),(self.detail,{7:84})]:
            self.assertEqual(Counter(len(b['points_m']) for b in model['structure']['branches']
                                     if b['role']=='strand'),expected)

    def test_wind_and_reproduction(self):
        for model in (self.optimized,self.detail):
            q = model['quality']
            self.assertEqual(model,prepare(self.pilot,self.source,self.recipe,q))
            wood,leaves = layers_attributes(model,self.recipe)
            self.assertEqual(len(wood),sum(len(m['vertices']) for m in model['wood']))
            self.assertEqual(len(leaves),sum(len(c['vertices']) for c in model['foliage']))
            with self.assertRaises(ValueError):
                layers_attributes(dict(model,groups=model['groups'][:-1]),self.recipe)

    def test_paint_independence(self):
        other = prepare(reference('pilot',2719),self.source,self.recipe,'detail')
        for key in ('structure','groups','wood'):
            self.assertEqual(other[key],self.detail[key])
        self.assertNotEqual(other['foliage'],self.detail['foliage'])

    def test_limits(self):
        for q in ('optimized','detail'):
            for field,n in (('materials',3),('triangles_min',0),('triangles_max',12001)):
                altered = dict(self.recipe,**{q:dict(self.recipe[q],**{field:n})})
                with self.assertRaises(ValueError):
                    budget(altered,q)
        with self.assertRaises(ValueError):
            budget(self.recipe,'unknown')
        with self.assertRaises(ValueError):
            prepare(self.pilot,dict(self.source,version='unknown'),self.recipe,'detail')
