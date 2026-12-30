"""Escala, repetibilidad y límites de las muestras de corteza."""
import copy
import unittest

from treegen.bark_study import paint
from treegen.oak_growth_mesh import tube


class BarkTests(unittest.TestCase):
    def setUp(self):
        self.branch = dict(id='p:0', order=1, points=[[0.,0.,0.],[0.,0.,1.],[.5,0.,2.]],
                           radii=[.28,.22,.13],sides=6)

    def test_fixed_geometry(self):
        original = copy.deepcopy(self.branch)
        a = paint(self.branch,2718)
        b = paint(self.branch,2719)
        self.assertEqual(self.branch,original)
        self.assertEqual(a,paint(self.branch,2718))
        for key in ('vertices','smooth','polygons'):
            self.assertEqual(a[key],tube(self.branch)[key])
            self.assertEqual(a[key],b[key])
        self.assertNotEqual(a['uv'],b['uv'])
        self.assertNotEqual(a['colors'],b['colors'])

    def test_scale_and_continuity(self):
        def width(mesh):
            u = [p[0] for p in mesh['uv']]
            return max(u)-min(u)
        big = paint(self.branch,2718)
        small = paint(dict(self.branch,radii=[.05,.04,.03]),2718)
        self.assertLess(width(small),width(big))
        for n in range(3,17):
            m = paint(dict(self.branch,sides=n),2718)
            self.assertTrue(all(0 <= u < 1 and v >= -.08 for u,v in m['uv']))
            if n >= 5:
                self.assertEqual(sorted(u for u,v in m['uv'][:n]),[k/n for k in range(n)])
            self.assertTrue(all(0 < x <= 1 for row in m['colors'] for x in row))
            for face in m['polygons'][:-1]:
                a,b,c,d = (m['uv'][i] for i in face)
                self.assertNotEqual(a[0],b[0])
                self.assertLess(a[1],d[1])
                self.assertGreater((a[0]-b[0])*(d[0]-c[0]),0)

    def test_invalid(self):
        for change in (dict(sides=2),dict(sides=17),dict(radii=[.1]),
                       dict(radii=[.1,float('nan'),.2]),dict(points=[[0,0,0]]*3)):
            with self.assertRaises(ValueError):
                paint(dict(self.branch,**change),2718)
        for seed in (True,-1,2147483647):
            with self.assertRaises(ValueError):
                paint(self.branch,seed)


class BarkRecipeTests(unittest.TestCase):
    def test_new_recipes_preserve_structure_and_foliage(self):
        from treegen.blueprints import load_blueprint, load_instance, resolve_blueprint
        from treegen.catalog import contract
        from treegen.contracts import ROOT
        for age, previous, letter in [('joven','3.2.0','b'), ('maduro','3.8.0','b'), ('centenario','3.7.0','c')]:
            with self.subTest(age=age):
                instance = load_instance(ROOT/f'presets/blueprints/corteza/{age}.json')
                producer = contract(instance['schema_version']).producer()
                def build(version):
                    recipe = load_blueprint(ROOT/f'blueprints/roble_copa_ancha/{version}.json')
                    resolved = resolve_blueprint(recipe,dict(instance,blueprint_version=version))
                    return producer.prepare(resolved)
                version = instance['blueprint_version']
                recipe = load_blueprint(ROOT/f'blueprints/roble_copa_ancha/{version}.json')
                self.assertEqual(recipe['resources']['bark']['path'],f'assets/corteza-roble/v0.1.0/{letter}.png')
                old, new = build(previous), build(version)
                for key in ('structure','foliage','groups','ledger'):
                    self.assertEqual(old[key],new[key])
                self.assertLess(new['ledger']['tree_projected_triangles'],7000)
                self.assertEqual(len(old['wood']),len(new['wood']))
                for a,b in zip(old['wood'],new['wood']):
                    for key in ('vertices','polygons','smooth'):
                        self.assertEqual(a[key],b[key])
                    self.assertNotIn('colors',a)
                    self.assertEqual(len(b['colors']),len(b['vertices']))
                with self.assertRaises(ValueError):
                    producer.check_parameters(recipe['parameters'],dict(recipe,version=previous))
