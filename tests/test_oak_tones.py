"""Gradación de copa en espacio lineal. Sin desplazamientos ni opacidad nueva."""
import copy
import unittest

from treegen.blueprints import load_blueprint, load_instance, resolve_blueprint
from treegen.catalog import contract
from treegen.contracts import ROOT
from treegen.oak_tones import VERSIONS, apply, pigment


class ToneTests(unittest.TestCase):
    def test_gradient(self):
        for warmth in (-1.,0.,1.):
            inside,tip = pigment(0,warmth),pigment(1,warmth)
            self.assertGreater(tip[1],inside[1])
            self.assertLess(inside[0]/inside[1],tip[0]/tip[1])
            for color in (inside,tip):
                self.assertEqual(color[3],1.)
                self.assertTrue(all(0<c<=1 for c in color))

    def test_limits(self):
        for seed in (-1,True,2147483647):
            with self.assertRaises(ValueError):
                apply({},dict(blueprint_version='3.21.0',paint_seed=seed))
        with self.assertRaises(ValueError):
            apply(dict(groups=[],foliage=[]),dict(blueprint_version='3.21.0',paint_seed=0))

    def test_versions(self):
        for age in ('joven','maduro','centenario'):
            with self.subTest(age=age):
                instance = load_instance(ROOT/f'presets/blueprints/tonos/{age}.json')
                producer = contract(instance['schema_version']).producer()
                def build(version):
                    recipe = load_blueprint(ROOT/f'blueprints/roble_copa_ancha/{version}.json')
                    resolved = resolve_blueprint(recipe,dict(instance,blueprint_version=version))
                    return producer.prepare(resolved)
                version = instance['blueprint_version']
                new,old = build(version),build(VERSIONS[version])
                for key in ('structure','groups','wood'):
                    self.assertEqual(new[key],old[key])
                self.assertEqual(new['ledger']['tree_projected_triangles'],old['ledger']['tree_projected_triangles'])
                cards = copy.deepcopy(new['foliage'])
                colors = [c for card in cards for c in card.pop('colors')]
                self.assertEqual(cards,old['foliage'])
                self.assertEqual(len(colors),4*len(cards))
                self.assertTrue(all(c[3]==1 for c in colors))
                self.assertGreater(max(c[1] for c in colors)-min(c[1] for c in colors),.4)
                apply(old,dict(blueprint_version=version,paint_seed=instance['seeds']['paint']))
                self.assertEqual(old['foliage'],new['foliage'])
                apply(old,dict(blueprint_version=version,paint_seed=instance['seeds']['paint']+1))
                self.assertNotEqual(old['foliage'][0]['colors'],new['foliage'][0]['colors'])
