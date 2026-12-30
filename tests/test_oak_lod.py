"""Propiedades de una familia derivada, sin depender de las entregas del Toshiba."""
import math
import unittest

from treegen.blueprints import ROOT, canonical_hash, load_blueprint, load_instance, resolve_blueprint
from treegen.oak_adaptive import count_triangles
from treegen.oak_adaptive_production import prepare
from treegen.oak_growth import sample
from treegen.oak_lod import derive, knots, LIMITS, DISTANCES
from treegen.oak_wind import mix
from treegen.oak_foliage_evaluation import barycentric_uv


class LodTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        recipe = load_blueprint(ROOT/'blueprints/roble_copa_ancha/4.7.0.json')
        request = load_instance(ROOT/'presets/blueprints/adaptativo/maduro-ramillas.json')
        cls.master = prepare(resolve_blueprint(recipe, request))
        cls.initial = canonical_hash(cls.master)
        cls.levels = list(derive(cls.master, 2718))

    def test_hierarchy_and_budget(self):
        self.assertEqual(DISTANCES, (15,35,65,120))
        self.assertEqual(len(self.levels), 3)
        previous = self.master
        for i, level in enumerate(self.levels, 1):
            self.assertEqual(level['level'], i)
            self.assertLessEqual(level['triangles'], LIMITS[i])
            self.assertEqual(level['triangles'], count_triangles(level['wood']+level['foliage']))
            self.assertEqual(len(level['foliage']), len(level['groups'])*3)
            self.assertLess({g['id'] for g in level['groups']}, {g['id'] for g in previous['groups']})
            index = {b['id']:b for b in level['structure']['branches']}
            for b in list(index.values())[1:]:
                joint = sample(index[b['parent_id']]['points'], b['parent_t'])[0]
                self.assertLess(math.dist(joint, b['points'][0]), 1e-6)
            previous = level

    def test_painted_pivots(self):
        for level in self.levels:
            anchors = {g['id']:g['anchor_m'] for g in level['groups']}
            for card in level['foliage']:
                triangle = [tuple(card['vertices'][i])+tuple(card['uv'][i]) for i in (0,1,3)]
                weights = barycentric_uv(card['root_uv'], triangle)
                self.assertIsNotNone(weights)
                self.assertLess(math.dist(mix(triangle, weights)[:3], anchors[card['source_support_id']]), 1e-6)
                self.assertTrue(all(0 <= v[2] <= 14.28+1e-6 for v in card['vertices']))

    def test_reproduction(self):
        self.assertEqual(canonical_hash(self.master), self.initial)
        self.assertEqual(self.levels, list(derive(self.master, 2718)))

    def test_invalid_master(self):
        for bad in (dict(self.master, version='historical'), dict(self.master, groups=[]),
                    dict(self.master, structure=dict(self.master['structure'],
                         branches=list(reversed(self.master['structure']['branches']))))):
            with self.assertRaises(ValueError):
                list(derive(bad, 2718))
        with self.assertRaises(ValueError):
            list(derive(self.master, True))

    def test_curved_axis(self):
        branch = dict(points=[(0,0,0),(0,1,0),(0,2,0),(1,2,0)], radii=[1.]*4)
        self.assertEqual(knots(branch, 3), [0,2,3])
        with self.assertRaises(ValueError):
            knots(dict(branch, points=[(0,0,0)]*4), 2)
