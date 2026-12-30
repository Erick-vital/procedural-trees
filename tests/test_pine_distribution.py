"""P1. Ramas de referencia, geometría y presupuesto de los tres candidatos."""
import copy
import json
import math
import unittest

from treegen import pine_painted, pine_distribution as pine
from treegen.blueprints import ROOT, load_blueprint, resolve_blueprint
from treegen.pine import point_on, cross, sub


class PineDistributionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        matrix = json.loads((ROOT/'configs/verification/pine-painted-cards-v1.json').read_text())
        cls.blueprint = load_blueprint(ROOT/matrix['blueprint'])
        cls.cases = []
        for item in matrix['cases']:
            resolved = resolve_blueprint(cls.blueprint,item['instance'])
            cls.cases.append((resolved,pine.prepare(resolved)))

    def test_reference_and_projection(self):
        for resolved,data in self.cases:
            branches,wood,groups = pine_painted.build(resolved)
            supports = {pine.PRIMARY} | {b['id'] for b in branches if b['parent_id']==pine.PRIMARY}
            self.assertEqual(data['wood'],[wood[1]])
            self.assertEqual(data['variants']['actual'],[g for g in groups if g['support_id'] in supports])
            self.assertEqual(data['projection']['total_max'],6350)
            self.assertEqual(len(wood)-1,data['projection']['primaries'])
            self.assertEqual(data['projection']['foliage'],4050)

    def test_supports_and_geometry(self):
        for _,data in self.cases:
            for key in pine.VARIANTS[1:]:
                groups = data['variants'][key]
                self.assertEqual(sum(len(g['polygons']) for g in groups),84)
                self.assertEqual(sum(len(g['polygons']) == 8 for g in groups),0 if key=='abanico' else 6)
                for group in groups:
                    t = group['anchor_t']
                    self.assertTrue(0 < t < 1)
                    self.assertEqual(group['origin_m'],point_on(data['wood'][0],t))
                    self.assertEqual(group['support_id'],pine.PRIMARY)
                    self.assertTrue(all(0 <= x <= 1 for uv in group['uv'] for x in uv))
                    for face in group['polygons']:
                        a,b,c = [group['vertices'][i] for i in face]
                        self.assertGreater(math.hypot(*cross(sub(b,a),sub(c,a))),.0001)

    def test_middle_row_does_not_read_the_lower_spray(self):
        for _,data in self.cases:
            for key in pine.VARIANTS[1:]:
                middle = [g for g in data['variants'][key] if g['atlas_variant']==1]
                self.assertTrue(middle)
                for group in middle:
                    self.assertAlmostEqual(max((1-v)*1254 for _,v in group['uv']),840)
                    self.assertTrue(all((1-v)*1254 >= 840 for g in data['variants'][key]
                                        if g['atlas_variant']==2 for _,v in g['uv']))

    def test_separate_paint_and_repeat(self):
        resolved,sample = self.cases[0]
        self.assertEqual(sample,pine.prepare(resolved))
        changed = copy.deepcopy(resolved['instance_request'])
        changed['seeds']['paint'] += 1
        other = pine.prepare(resolve_blueprint(self.blueprint,changed))
        for key in pine.VARIANTS[1:]:
            a,b = [d['variants'][key] for d in (sample,other)]
            self.assertEqual([g['vertices'] for g in a],[g['vertices'] for g in b])
            self.assertNotEqual([g['uv'] for g in a],[g['uv'] for g in b])

    def test_invalid_recipe(self):
        resolved,_ = self.cases[0]
        for section,key,value in [('limits','materials',1),('budget_upper_bound','wood_triangles',2950)]:
            bad = copy.deepcopy(resolved)
            bad[section][key] = value
            with self.assertRaises(ValueError):
                pine.prepare(bad)
        with self.assertRaises(ValueError):
            list(pine.layout('inexistente'))
