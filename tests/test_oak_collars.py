"""Regresión de las uniones principales y del presupuesto de madera."""
import copy
import unittest
from treegen.bark_study import paint
from treegen.branch_structure import dot, sub
from treegen.oak_growth import cross
from treegen.blueprints import load_blueprint, load_instance, resolve_blueprint
from treegen.catalog import contract
from treegen.contracts import ROOT
from treegen.oak_collars import apply, VERSIONS


class CollarTests(unittest.TestCase):
    def setUp(self):
        self.branches = [
            dict(id='trunk',parent_id=None,order=0,points=[[0,0,0],[0,0,3]],radii=[.5,.5],sides=8),
            dict(id='p:0',parent_id='trunk',order=1,points=[[0,0,1],[1,0,1],[2,0,1]],radii=[.2,.18,.15],sides=6)]
        self.result = dict(wood=self.branches,groups=[],ledger=dict(tree_projected_triangles=6975,tree_wood_triangles=5391,
                           family_wood_upper_bound=5415))
        self.meshes = [paint(b,2718) for b in self.branches]

    def test_full_budget(self):
        old = copy.deepcopy(self.meshes[1])
        apply(self.result,self.meshes)
        ledger = self.result['ledger']
        self.assertEqual(ledger['tree_projected_triangles'],6999)
        self.assertEqual(ledger['tree_wood_triangles'],5415)
        self.assertEqual(ledger['collar_triangles'],24)
        mesh = self.meshes[1]
        self.assertAlmostEqual(mesh['collar']['exit'],.5)
        for key in ('vertices','colors','uv'):
            self.assertEqual(mesh[key][:6]+mesh[key][18:],old[key])
        self.assertEqual(len(mesh['smooth']),len(mesh['polygons']))

    def test_protect_contacts_and_limits(self):
        for case in ('budget','wood','leaf','child','vertical'):
            with self.subTest(case=case):
                result = copy.deepcopy(self.result)
                if case=='budget':
                    result['ledger']['tree_projected_triangles'] += 1
                elif case=='wood':
                    result['ledger']['tree_wood_triangles'] += 1
                elif case=='leaf':
                    result['groups'].append(dict(parent_branch_id='p:0',anchor_m=[.8,0,1]))
                elif case=='child':
                    result['wood'].append(dict(parent_id='p:0',points=[[.9,0,1]]))
                else:
                    result['wood'][1]['points'][1] = [0,0,2]
                meshes = copy.deepcopy(self.meshes)
                apply(result,meshes)
                self.assertEqual(meshes,self.meshes)
                self.assertEqual(result['ledger']['collar_triangles'],0)

    def test_three_ages(self):
        for age in ('joven','maduro','centenario'):
            instance = load_instance(ROOT/f'presets/blueprints/uniones/{age}.json')
            producer = contract(instance['schema_version']).producer()
            def model(version):
                bp = load_blueprint(ROOT/f'blueprints/roble_copa_ancha/{version}.json')
                return producer.prepare(resolve_blueprint(bp,dict(instance,blueprint_version=version)))
            version = instance['blueprint_version']
            new, old = model(version), model(VERSIONS[version])
            for key in ('structure','groups','foliage'):
                self.assertEqual(new[key],old[key])
            added = 0
            for m, ref in zip(new['wood'],old['wood'],strict=True):
                if 'collar' not in m:
                    self.assertEqual(m,ref)
                    continue
                n = m['sides']
                for key in ('vertices','uv','colors'):
                    self.assertEqual(m[key][:n]+m[key][3*n:],ref[key])
                # Ambas diagonales posibles deben conservar la orientación lateral.
                for i,face in enumerate(m['polygons'][:3*n]):
                    a,b,c,d = (ref['vertices'][j] for j in ref['polygons'][i%n])
                    normal = cross(sub(b,a),sub(d,a))
                    for j in range(4):
                        a,b,c = (m['vertices'][face[k%4]] for k in (j,j+1,j+2))
                        self.assertGreater(dot(normal,cross(sub(b,a),sub(c,a))),0)
                added += sum(len(f)-2 for f in m['polygons'])-sum(len(f)-2 for f in ref['polygons'])
            self.assertGreater(added,0)
            self.assertEqual(added,new['ledger']['collar_triangles'])
            total = new['ledger']['tree_projected_triangles']
            self.assertEqual(total,old['ledger']['tree_projected_triangles']+added)
            self.assertLess(total,7000)
