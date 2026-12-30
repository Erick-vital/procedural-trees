"""Continuidad del tronco, suelo, repetibilidad y presupuesto de las raíces."""
from collections import Counter
import copy
import math
import unittest

from treegen.bark_study import paint
from treegen.blueprints import load_blueprint, load_instance, resolve_blueprint
from treegen.catalog import contract
from treegen.contracts import ROOT
from treegen.oak_roots import apply, VERSIONS


class RootTests(unittest.TestCase):
    def sample(self, version, seed, room=600):
        branch = dict(id='trunk', parent_id=None, order=0, sides=8,
                      points=[[0,0,0],[.01,0,.85],[.03,0,2],[.04,0,4]],radii=[1.,.78,.68,.5])
        result = dict(wood=[branch],groups=[],ledger=dict(tree_wood_triangles=5415-room,
                      tree_projected_triangles=6999-room, family_wood_upper_bound=5415))
        mesh = paint(branch,2718)
        original = copy.deepcopy(mesh)
        apply(result,[mesh],version,seed)
        self.assertEqual(result['ledger']['root_triangles'],sum(len(p)-2 for p in mesh['polygons'])
                         -sum(len(p)-2 for p in original['polygons']))
        self.assertLessEqual(result['ledger']['tree_projected_triangles'],6999)
        return mesh

    def check_surface(self,mesh):
        root = mesh['roots']
        v = mesh['vertices']
        self.assertEqual(len(v),len(mesh['colors']))
        self.assertEqual(len(v),len(mesh['uv']))
        self.assertEqual(len(mesh['polygons']),len(mesh['smooth']))
        self.assertTrue(all(p[2]>0 for p in v[:root['base']]))
        self.assertTrue(all(p[2]==0 for p in v[root['base']:]))
        edges = Counter((p[j-1],k) for p in mesh['polygons'] for j,k in enumerate(p))
        self.assertTrue(all(count==edges[b,a]==1 for (a,b),count in edges.items()))
        self.assertEqual(len(v)-len(edges)//2+len(mesh['polygons']),2)
        for k in range(root['start'],root['base']):
            self.assertGreater(v[k][2],v[k+root['width']][2])
        for k in range(root['base'],root['base']+root['width']):
            a = v[k]
            b = v[root['base']+(k+1-root['base'])%root['width']]
            self.assertGreater(a[0]*b[1]-a[1]*b[0],0)
        self.assertTrue(all(math.isfinite(x) for row in mesh['uv'] for x in row))

    def test_seeds_and_budgets(self):
        for version in VERSIONS:
            for seed in range(12):
                for room in (600,200):
                    mesh = self.sample(version,seed,room)
                    self.check_surface(mesh)
                    self.assertEqual(mesh,self.sample(version,seed,room))
            self.assertNotEqual(self.sample(version,0),self.sample(version,1))
            self.assertNotIn('roots',self.sample(version,0,0))

    def test_invalid_seed(self):
        for seed in (True,-1,2147483647):
            with self.assertRaises(ValueError):
                self.sample('3.15.0',seed)

    def test_reference_models(self):
        for age,count in [('joven',3),('maduro',5),('centenario',6)]:
            instance = load_instance(ROOT/f'presets/blueprints/raices/{age}.json')
            producer = contract(instance['schema_version']).producer()
            def prepare(version):
                recipe = load_blueprint(ROOT/f'blueprints/roble_copa_ancha/{version}.json')
                return producer.prepare(resolve_blueprint(recipe,dict(instance,blueprint_version=version)))
            version = instance['blueprint_version']
            new,old = prepare(version),prepare(VERSIONS[version])
            self.assertEqual(new['ledger']['root_count'],count)
            self.assertEqual(new['ledger']['tree_projected_triangles'],
                             old['ledger']['tree_projected_triangles']+new['ledger']['root_triangles'])
            self.assertLess(new['ledger']['tree_projected_triangles'],7000)
            self.check_surface(new['wood'][0])
            self.assertEqual(new['wood'][1:],old['wood'][1:])
            for key in ('foliage','structure','groups'):
                self.assertEqual(new[key],old[key])
