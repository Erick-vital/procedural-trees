"""A3 y A4. Geometría del pie, anillos de unión y conservación de la copa."""
import copy
import json
import math
import unittest

from treegen import birch_clusters, birch_joints, birch_wind
from treegen.birch_joint_evaluation import geometry
from treegen.blueprints import ROOT, load_blueprint, load_instance, resolve_blueprint
from treegen.oak_wind import xyz
from treegen.pine import cross, sub


class BirchJointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        matrix = json.loads((ROOT/'configs/verification/birch-v1.json').read_text())
        blueprint = load_blueprint(ROOT/matrix['blueprint'])
        recipe = json.loads((ROOT/'configs/verification/birch-clusters.json').read_text())
        cls.pairs = []
        for item in matrix['cases']:
            resolved = resolve_blueprint(blueprint,load_instance(ROOT/item['instance']))
            source = birch_clusters.prepare(resolved,recipe)
            cls.pairs.append((source,birch_joints.prepare(source)))

    def test_budget_and_closed_base(self):
        for old,new in self.pairs:
            self.assertEqual(new['budget']['triangles'],6992)
            self.assertEqual(sum(len(m['polygons']) for m in new['wood']),4382)
            check = geometry(new)
            self.assertEqual(check['ground_vertices'],33)
            self.assertEqual(check['hidden_rims'],126)
            self.assertEqual(check['main_collars'],18)
            self.assertEqual(old['wood'][0]['vertices'][8:],new['wood'][0]['vertices'][:96])
            self.assertEqual(new['groups'],old['groups'])
            self.assertEqual(new['foliage'],old['foliage'])
            self.assertEqual(new,birch_joints.prepare(old))

    def test_restored_roots_keep_a2_base_and_a3_branches(self):
        for source,prior in self.pairs:
            model = birch_joints.prepare(source, original_roots=True)
            self.assertEqual(model['budget']['triangles'],6878)
            self.assertEqual(model['wood'][:5],source['wood'][:5])
            self.assertEqual(model['wood'][5:],prior['wood'][1:])
            self.assertEqual(model['structure'],source['structure'])
            self.assertEqual(model['foliage'],source['foliage'])
            check = geometry(model)
            self.assertEqual(check['hidden_rims'],126)
            self.assertEqual(check['main_collars'],18)
            original,leaves = birch_wind.attributes(source)
            wood,motion = birch_joints.attributes(source,model)
            self.assertEqual(motion,leaves)
            for mesh in model['wood'][:5]:
                for v in mesh['vertices']:
                    self.assertEqual(wood[xyz(v)],original[xyz(v)])

    def test_no_degeneracy_or_exposed_seams(self):
        for old,new in self.pairs:
            for m in new['wood']:
                for face in m['polygons']:
                    a,b,c = [m['vertices'][j] for j in face]
                    self.assertGreater(math.hypot(*cross(sub(b,a),sub(c,a))),2e-10)
            for a,b in zip(old['wood'][5:],new['wood'][1:],strict=True):
                if 'neck_t' in b:
                    self.assertEqual(a['vertices'][6:],b['vertices'][12:])
                    self.assertTrue(all(0 < t < 1 for t in b['neck_t']))
                else:
                    self.assertEqual(a['vertices'],b['vertices'])

    def test_fixed_base_and_identical_leaf_motion(self):
        source,new = self.pairs[0]
        wood,leaves = birch_joints.attributes(source,new)
        trunk = new['wood'][0]
        self.assertTrue(all(not any(wood[xyz(v)]) for v in trunk['vertices'][trunk['roots']['start']:]))
        self.assertEqual(leaves,birch_wind.attributes(source)[1])

    def test_reject_broken_geometry(self):
        source,new = self.pairs[0]
        for fault in ('missing','below','open'):
            bad = copy.deepcopy(new)
            if fault == 'missing':
                bad['wood'][0]['polygons'].pop()
            elif fault == 'below':
                bad['wood'][0]['vertices'][-1][2] = -.02
            else:
                bad['wood'][1]['vertices'][0][0] += .5
            with self.assertRaises(ValueError):
                geometry(bad)
        with self.assertRaises(ValueError):
            birch_joints.prepare(new)
