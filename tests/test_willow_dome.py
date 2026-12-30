"""Regresión de la arquitectura S2 con la pintura de S1."""
from collections import Counter
import json
import math
import unittest
from treegen.blueprints import ROOT, load_blueprint, load_instance, resolve_blueprint
from treegen.oak_wind import xyz
from treegen.willow_dome import LAYOUT, budget, prepare
from treegen.willow_wind import dome_attributes


def reference(name, paint=2718):
    recipe = load_blueprint(ROOT/'blueprints/sauce_colgante/1.1.0.json')
    request = load_instance(ROOT/f'presets/blueprints/sauce-revision/{name}.json')
    request['seeds']['paint'] = paint
    return resolve_blueprint(recipe,request)


class DomeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.recipe = json.loads((ROOT/'configs/verification/willow-dome.json').read_text())
        cls.model = prepare(reference('pilot'),cls.recipe)

    def test_roles_and_budget(self):
        for name in ('pilot','control-01','control-02','control-03'):
            model = prepare(reference(name),self.recipe)
            axes = model['structure']['branches']
            self.assertEqual(Counter(b['role'] for b in axes), {k:v[0] for k,v in LAYOUT.items()})
            self.assertEqual(sum(len(m['polygons']) for m in model['wood']+model['foliage']),6982)
            self.assertEqual(len(model['groups']),644)
            self.assertEqual(len(model['foliage']),1932)
            self.assertAlmostEqual(max(p[2] for m in model['wood'] for p in m['vertices']),10)
            self.assertGreater(min(p[2] for m in model['foliage'] for p in m['vertices']),.05)
            wood, leaves = dome_attributes(model)
            self.assertEqual(len(leaves),8064)
            for b,m in zip(axes,model['wood'],strict=True):
                if b['role'] == 'root':
                    self.assertTrue(all(not any(wood[xyz(p)]) for p in m['vertices']))

    def test_hierarchy_and_droop(self):
        parents = {}
        tips = []
        for branch in self.model['structure']['branches']:
            role = branch['role']
            if role != 'trunk':
                self.assertEqual(parents[branch['parent_id']],dict(root='trunk',limb='trunk',
                                 fork='limb',strand='fork')[role])
            if role == 'strand':
                heights = [p[2] for p in branch['points_m']]
                self.assertEqual(heights,sorted(heights,reverse=True))
                tips.append(heights[-1])
            parents[branch['id']] = role
        self.assertGreater(max(tips)-min(tips),3.)

    def test_reproduction(self):
        self.assertEqual(self.model,prepare(reference('pilot'),self.recipe))
        changed = prepare(reference('pilot',2719),self.recipe)
        self.assertEqual(changed['structure'],self.model['structure'])
        self.assertEqual(changed['groups'],self.model['groups'])
        self.assertNotEqual(changed['foliage'],self.model['foliage'])

    def test_invalid_parameters(self):
        for radius in (0,100,math.nan,True):
            with self.assertRaises(ValueError):
                budget(dict(self.recipe,structure=dict(self.recipe['structure'],radius_m=radius)))
        with self.assertRaises(ValueError):
            budget(dict(self.recipe,limits={'triangles':7000,'materials':2}))
        with self.assertRaises(ValueError):
            prepare(dict(reference('pilot'),paint_seed=0),self.recipe)
