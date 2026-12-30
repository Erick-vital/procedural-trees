"""Controles de copa, determinismo y conexiones de la nueva receta."""
import copy
import math
import unittest

from treegen.blueprints import ROOT, load_blueprint, load_instance, resolve_blueprint, validate_blueprint
from treegen.language import resolve_response
from treegen.oak_colonization import attractors, colonize, COUNT
from treegen.oak_crown_contract import load_growth_preset
from treegen.oak_growth import sample
from treegen.oak_growth_v5 import generate


class ColonizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.recipe = load_blueprint(ROOT/'blueprints/roble_copa_ancha/3.8.0.json')
        cls.instance = load_instance(ROOT/'presets/blueprints/consolidacion/hibrido.json')
        base = cls.recipe['parameters']['base']
        cls.controls = {k:v for k,v in base.items() if k not in ('preset', 'height_m')}
        cls.original = generate(load_growth_preset(ROOT/base['preset']), 3100, reserve=600)

    def grow(self, **changes):
        result = copy.deepcopy(self.original)
        colonize(result, dict(self.controls, **changes))
        return result

    def test_cloud_geometry(self):
        def cloud(**kw):
            return list(attractors(3100, 12, dict(self.controls, **kw)))
        a = cloud()
        self.assertEqual(len(a), COUNT)
        self.assertEqual(a, cloud())
        self.assertNotEqual(a, list(attractors(11, 12, self.controls)))
        for key, value in [('width', .9), ('depth', 1.12), ('lean', -.14),
                           ('roundness', 1.), ('asymmetry', 0)]:
            self.assertNotEqual(a, cloud(**{key:value}))
        self.assertTrue(all(left[0] < right[0] for left,right in zip(cloud(lean=-.14), cloud(lean=.14))))

    def test_hybrid_and_spatial(self):
        a = self.grow()
        b = self.grow(first_order=1)
        self.assertEqual(a, self.grow())
        self.assertNotEqual(a['branches'], self.grow(pull=.15)['branches'])
        for result, first in [(a,2),(b,1)]:
            stats = result['colonization']
            self.assertGreater(stats['guided'], 0)
            self.assertTrue(0 < stats['consumed'] <= COUNT)
            index = {branch['id']:branch for branch in result['branches']}
            self.assertEqual(len(index), len(self.original['branches']))
            for old in self.original['branches']:
                new = index[old['id']]
                self.assertEqual(len(new['points']),len(old['points']))
                self.assertEqual(new['sides'],old['sides'])
                if old['order'] < first:
                    self.assertEqual(old, new)
                else:
                    root = sample(index[new['parent_id']]['points'], new['parent_t'])[0]
                    self.assertLess(math.dist(root,new['points'][0]), 1e-8)
            self.assertNotEqual(result['branches'],self.original['branches'])
        self.assertNotEqual(a['branches'][1], b['branches'][1])

    def test_control_bounds_and_legacy(self):
        for key, value in [('pull', .8), ('width', 0), ('depth', True), ('lean', float('nan')),
                           ('asymmetry', -.1), ('first_order', 1.5), ('extra', 2)]:
            request = dict(self.instance, overrides={'base':{key:value}})
            with self.assertRaises(ValueError):
                resolve_blueprint(self.recipe, request)
        bad = copy.deepcopy(self.recipe)
        del bad['parameters']['base']['pull']
        with self.assertRaises(ValueError):
            validate_blueprint(bad)
        old = load_blueprint(ROOT/'blueprints/roble_copa_ancha/3.6.0.json')
        old['parameters']['base']['pull'] = .4
        with self.assertRaises(ValueError):
            validate_blueprint(old)

    def test_profiles_and_chat(self):
        for p, first in [('espacial',1),('hibrido',2)]:
            instance = load_instance(ROOT/f'presets/blueprints/consolidacion/{p}.json')
            resolved = resolve_blueprint(self.recipe, instance)
            self.assertEqual(resolved['base_spec']['parameters']['first_order'], first)
        response = dict(profile='hibrido', changes=[dict(path='base.lean',value=-.12)],
                        explanation='Desplazar la copa hacia la izquierda')
        _, result = resolve_response(self.recipe, self.instance['seeds'], response)
        self.assertEqual(result['base_spec']['parameters']['lean'], -.12)
