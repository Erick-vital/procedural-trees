"""Controles de S1 sobre la rama de referencia del sauce 1.1.0."""
import copy
import math
import unittest

from treegen.blueprints import ROOT, load_blueprint, load_instance, resolve_blueprint
from treegen.oak_wind import xyz, mix
from treegen.oak_foliage_evaluation import barycentric_uv
from treegen.willow_cascade import prepare, on_strand
from treegen.willow_cascade_evaluation import intervals
from treegen.willow_wind import attributes


def resolve(name='pilot', paint=2718):
    recipe = load_blueprint(ROOT/'blueprints/sauce_colgante/1.1.0.json')
    request = load_instance(ROOT/f'presets/blueprints/sauce-revision/{name}.json')
    request['seeds']['paint'] = paint
    return resolve_blueprint(recipe,request)


class Cascades(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = prepare(resolve())

    def test_reference_and_budget(self):
        for name in ('pilot','control-01','control-02','control-03'):
            data = prepare(resolve(name))
            self.assertEqual(data['projection'],6918)
            for key, count in [('wood',360),('foliage',472),('reference',444)]:
                self.assertEqual(sum(len(m['polygons']) for m in data[key]),count)
            self.assertEqual(len(data['groups']),74)
            self.assertEqual(sum(len(c['vertices'])==6 for c in data['foliage']),14)
            self.assertGreater(min(v[2] for c in data['foliage'] for v in c['vertices']),.05)
            self.assertLess(intervals(data,True)['max_gap_m'],intervals(data,False)['max_gap_m'])

    def test_determinism_and_paint_seed(self):
        self.assertEqual(prepare(resolve()),self.model)
        other = prepare(resolve(paint=2719))
        self.assertEqual(other['wood'],self.model['wood'])
        self.assertEqual(other['groups'],self.model['groups'])
        self.assertNotEqual(other['foliage'],self.model['foliage'])

    def test_stem_invariance(self):
        wood, leaves = attributes(self.model)
        self.assertTrue(all(not any(wood[xyz(v)]) for v in self.model['wood'][0]['vertices'][:6]))
        for c in self.model['foliage']:
            triangle = [tuple(c['vertices'][i])+tuple(c['uv'][i]) for i in c['polygons'][0]]
            weights = barycentric_uv(c['root_uv'],triangle)
            self.assertIsNotNone(weights)
            coeff = mix([leaves[xyz(v[:3])] for v in triangle],weights)
            self.assertLess(math.hypot(*coeff[8:]),1e-5)

    def test_delayed_tip(self):
        wood,_ = attributes(self.model)
        for b,m in zip(self.model['structure']['branches'],self.model['wood']):
            if b['role']=='strand':
                waves = [wood[xyz(v)][4:7] for v in m['vertices'][::b['sides']]]
                self.assertEqual(waves[0],(0.,0.,0.))
                self.assertTrue(all(a[0]<z[0] for a,z in zip(waves,waves[1:])))
                self.assertGreater(abs(waves[1][1]*waves[-1][2]-waves[1][2]*waves[-1][1]),.001)

    def test_invalid_input(self):
        resolved = resolve()
        resolved['parameters']['base']['primary_count'] = 100
        with self.assertRaises(ValueError):
            prepare(resolved)
        data = copy.deepcopy(self.model)
        data['structure']['branches'][1]['points_m'][0][0] += .5
        with self.assertRaises(ValueError):
            attributes(data)
        with self.assertRaises(ValueError):
            on_strand(dict(points_m=[[0,0,0]]*2),.5)
