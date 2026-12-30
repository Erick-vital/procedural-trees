"""A2. Coste total, separación de semillas, ramillas aprobadas y viento."""
from collections import Counter
import json
import math
import unittest

from treegen.birch_clusters import budget, prepare, LAYOUT
from treegen.birch_wind import attributes
from treegen.blueprints import ROOT, load_blueprint, load_instance, resolve_blueprint
from treegen.oak_wind import xyz
from treegen.pine import cross, sub


class BirchClustersTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.recipe = json.loads((ROOT/'configs/verification/birch-clusters.json').read_text())
        cls.source = load_blueprint(ROOT/'blueprints/abedul_pintado/1.0.0.json')
        cls.presets = ROOT/'presets/blueprints/abedul-pintado'
        cls.pilot = cls.build()

    @classmethod
    def build(cls, name='pilot', **changes):
        request = load_instance(cls.presets/(name+'.json'))
        request['seeds'].update(changes)
        return prepare(resolve_blueprint(cls.source,request),cls.recipe)

    def test_four_cases(self):
        for name in ('pilot','control-01','control-02','control-03'):
            data = self.build(name)
            self.assertEqual(data['budget'], dict(wood=4340,groups=435,foliage=2610,triangles=6950,materials=2))
            self.assertEqual(sum(len(m['polygons']) for m in data['wood']+data['foliage']),6950)
            branches = data['structure']['branches']
            self.assertEqual(Counter(b['role'] for b in branches), {k:v[0] for k,v in LAYOUT.items()})
            self.assertEqual(len(set(g['id'] for g in data['groups'])),435)
            self.assertTrue(all(0 < g['anchor_t'] < 1 for g in data['groups']))
            self.assertEqual(len(data['foliage']),1305)
            for mesh in data['wood']+data['foliage']:
                for a,b,c in mesh['polygons']:
                    p,q,r = [mesh['vertices'][i] for i in (a,b,c)]
                    self.assertGreater(math.hypot(*cross(sub(q,p),sub(r,p))),1e-10)
            if name == 'pilot':
                self.assertEqual(data, self.pilot)

    def test_wind(self):
        wood, leaves = attributes(self.pilot)
        self.assertEqual(len(leaves), 1305*4)
        self.assertTrue(all(not any(wood[xyz(v)]) for m in self.pilot['wood'][1:5] for v in m['vertices']))
        self.assertTrue(any(any(v[:7]) for v in leaves.values()))
        bad = dict(self.pilot, groups=self.pilot['groups'][:-1])
        with self.assertRaises(ValueError):
            attributes(bad)

    def test_streams(self):
        changed = self.build(paint=2720)
        self.assertEqual(self.pilot['wood'], changed['wood'])
        self.assertEqual([g['anchor_m'] for g in self.pilot['groups']], [g['anchor_m'] for g in changed['groups']])
        self.assertNotEqual(self.pilot['foliage'],changed['foliage'])
        other = self.build(canopy=203)
        self.assertEqual(self.pilot['wood'],other['wood'])
        self.assertNotEqual(self.pilot['groups'],other['groups'])

    def test_contract(self):
        for key,value in [('height_m',12),('lean_m',-1),('arch_m',math.nan),('pattern','abanico'),
                          ('limits',dict(triangles=7000,materials=2)),('version','1.0.0'),('extra',1)]:
            with self.assertRaises(ValueError):
                budget(dict(self.recipe, **{key:value}))
        resolved = resolve_blueprint(self.source,load_instance(self.presets/'pilot.json'))
        resolved['base_seeds']['structure'] = 0
        with self.assertRaises(ValueError):
            prepare(resolved,self.recipe)
