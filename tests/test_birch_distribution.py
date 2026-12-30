"""Regresión de la muestra A1 frente a las ramas reales de 1.0.0."""
import math
import unittest

from treegen.birch_distribution_evaluation import anchors

from treegen import birch
from treegen.birch_distribution import prepare, PRIMARY, VARIANTS
from treegen.blueprints import ROOT, load_blueprint, load_instance, resolve_blueprint
from treegen.pine import point_on


class DistributionTests(unittest.TestCase):
    def setUp(self):
        self.recipe = load_blueprint(ROOT/'blueprints/abedul_pintado/1.0.0.json')
        self.preset = ROOT/'presets/blueprints/abedul-pintado'

    def resolve(self, name='pilot'):
        return resolve_blueprint(self.recipe, load_instance(self.preset/(name+'.json')))

    def test_four_real_branches(self):
        for name in ('pilot', 'control-01', 'control-02', 'control-03'):
            resolved = self.resolve(name)
            data = prepare(resolved)
            _, wood, groups = birch.build(resolved)
            supports = {b['id']: b for b in wood if b['id'] == PRIMARY or b['parent_id'] == PRIMARY}
            self.assertEqual(list(supports.values()), data['wood'])
            self.assertEqual([g for g in groups if g['support_id'] in supports], data['variants']['actual'])
            self.assertEqual(data['projection']['triangles_max'], 6446)
            self.assertEqual(sum(len(b['mesh']['polygons']) for b in data['wood']), 204)
            for variant in VARIANTS:
                layout = data['variants'][variant]
                self.assertEqual(len(layout), 22)
                for g, original in zip(layout, data['variants']['actual'], strict=True):
                    self.assertEqual(g['id'], original['id'])
                    self.assertEqual(g['uv'], original['uv'])
                    self.assertEqual(len(g['polygons']), 6)
                    self.assertEqual(g['planes'], 3)
                    self.assertTrue(0 < g['anchor_t'] < 1)
                    self.assertEqual(g['origin_m'], point_on(supports[g['support_id']], g['anchor_t']))
                    self.assertTrue(all(math.isfinite(x) for v in g['vertices'] for x in v))

    def test_deterministic_and_distinct(self):
        data = prepare(self.resolve())
        self.assertEqual(prepare(self.resolve()), data)
        tips = [tuple(tuple(g['axis']) for g in groups) for groups in data['variants'].values()]
        self.assertEqual(len(set(tips)), 4)
        for g in data['variants']['pendula']:
            if ':s:' in g['id'] and g['id'].endswith(':g:3'):
                self.assertLess(g['axis'][2], -.9)

    def test_separate_paint(self):
        current = prepare(self.resolve())
        instance = load_instance(self.preset/'pilot.json')
        instance['seeds']['paint'] += 1
        other = prepare(resolve_blueprint(self.recipe, instance))
        self.assertEqual(current['wood'], other['wood'])
        for name in VARIANTS:
            a, b = current['variants'][name], other['variants'][name]
            for field in ('axis', 'origin_m', 'length_m'):
                self.assertEqual([g[field] for g in a], [g[field] for g in b])
            self.assertNotEqual([g['atlas_variant'] for g in a], [g['atlas_variant'] for g in b])

    def test_reject_extrapolation(self):
        data = prepare(self.resolve())
        group = data['variants']['racimos'][-1]
        group['anchor_t'] = 1.001
        with self.assertRaisesRegex(ValueError, 'fuera del soporte'):
            anchors([], [group], {b['id']:b for b in data['wood']}, {}, None)

    def test_tampered_budget(self):
        resolved = self.resolve()
        resolved['limits']['triangles'] = 7000
        with self.assertRaises(ValueError):
            prepare(resolved)
