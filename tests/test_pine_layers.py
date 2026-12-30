"""P2. Regresión del pino adulto y los apoyos del movimiento."""
import json
import math
import unittest

from treegen.blueprints import ROOT, load_blueprint, resolve_blueprint
from treegen import pine_layers, pine_distribution, pine_wind
from treegen.oak_wind import at, xyz
from treegen.pine import cross, sub


class PineLayersTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        matrix = json.loads((ROOT/'configs/verification/pine-painted-cards-v1.json').read_text())
        blueprint = load_blueprint(ROOT/matrix['blueprint'])
        cls.recipe = json.loads((ROOT/'configs/verification/pine-layers.json').read_text())
        cls.cases = []
        for case in matrix['cases']:
            resolved = resolve_blueprint(blueprint,case['instance'])
            cls.cases.append((resolved,pine_layers.prepare(resolved,cls.recipe)))

    def test_budget_and_integrity(self):
        for _,m in self.cases:
            self.assertEqual(m['budget']['triangles'],6750)
            self.assertEqual(len(m['wood']),49)
            self.assertEqual(len(m['foliage']),579)
            self.assertEqual(min(v[2] for v in m['wood'][0]['vertices']),0.)
            self.assertEqual(max(v[2] for v in m['wood'][0]['vertices']),12.)
            self.assertGreater(min(v[2] for g in m['foliage'] for v in g['vertices']),.3)
            for piece in m['wood']+m['foliage']:
                for face in piece['polygons']:
                    a,b,c = [piece['vertices'][j] for j in face]
                    self.assertGreater(math.hypot(*cross(sub(b,a),sub(c,a))),1e-8)

    def test_approved_pattern_and_apex(self):
        for resolved,m in self.cases:
            sample = pine_distribution.prepare(resolved)['variants']['estratificada']
            axes = {b['id']:b for b in m['branches']}
            for i,g in enumerate(m['foliage']):
                b = axes[g['support_id']]
                self.assertLess(math.dist(at(b['knots'],b['points_m'],g['anchor_t']),g['origin_m']),1e-8)
                if i < 3:
                    self.assertIsNone(b['parent_id'])
                elif i < 15:
                    for key in ('group_id','anchor_t','uv','atlas_variant','polygons'):
                        self.assertEqual(g[key],sample[i-3][key])
            for level in range(8):
                floor = [b for b in m['branches'][1:] if b['whorl']==level]
                self.assertEqual(len(floor),6)
                delta = sum(b['points_m'][-1][2]-b['points_m'][0][2] for b in floor)
                if level == 0:
                    self.assertLess(delta,0)
                if level == 7:
                    self.assertGreater(delta,0)

    def test_repeatable_motion_and_fixed_foot(self):
        resolved,m = self.cases[0]
        self.assertEqual(m,pine_layers.prepare(resolved,self.recipe))
        wood,leaves = pine_wind.attributes(m)
        self.assertTrue(all(not any(wood[xyz(v)]) for v in m['wood'][0]['vertices'][:16]))
        for g in m['foliage']:
            coefficients = [leaves[xyz(v)] for v in g['vertices']]
            self.assertEqual(len({c[7] for c in coefficients}),1)
            self.assertGreater(max(c[4] for c in coefficients),0)
            self.assertEqual(len({c[:4] for c in coefficients}),1)

    def test_reject_bad_inputs(self):
        for change in (dict(lower_slope=-1),dict(upper_slope=math.inf),dict(variant='cascada'),
                       dict(limits=dict(triangles=6749,materials=2)),dict(base_scale=1.8)):
            with self.assertRaises(ValueError):
                pine_layers.budget(dict(self.recipe,**change))
        _,m = self.cases[0]
        with self.assertRaises(ValueError):
            pine_wind.attributes(dict(m,foliage=m['foliage'][:-1]))
