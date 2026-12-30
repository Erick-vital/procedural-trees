"""La copa llena mantiene madera, anclajes, plantillas y protecciones."""
import math
import unittest

from treegen.blueprints import load_blueprint, load_instance, resolve_blueprint
from treegen.catalog import contract
from treegen.contracts import ROOT
from treegen.oak_foliage_cards import rooted_panels
from treegen.oak_foliage_central import minimum_radius_below
from treegen.oak_fullness import VERSIONS, _interior, _turn


class FullnessTests(unittest.TestCase):
    def test_mask_independent_views(self):
        self.assertEqual(_interior({(1,1,0),(1,3,0),(2,5,0)}),
                         {(1,1,0),(1,2,0),(1,3,0),(2,5,0)})

    def test_rotation_about_attachment(self):
        group = dict(anchor_m=[2,2,3],center_m=[3,2,3],size_m=[1,2,3],
                     axes=[[1,0,0],[0,1,0],[0,0,1]])
        result = _turn(group,math.pi/2,1.5)
        self.assertEqual(result['center_m'],[2,3.5,3])
        self.assertEqual(result['size_m'],[1.5,3,4.5])
        self.assertEqual(group['center_m'],[3,2,3])

    def test_controls(self):
        for age in ('joven','maduro','centenario'):
            with self.subTest(age=age):
                instance = load_instance(ROOT/f'presets/blueprints/plenitud/{age}.json')
                producer = contract(instance['schema_version']).producer()
                def build(version):
                    recipe = load_blueprint(ROOT/f'blueprints/roble_copa_ancha/{version}.json')
                    return producer.prepare(resolve_blueprint(recipe,dict(instance,blueprint_version=version)))
                version = instance['blueprint_version']
                new, old = build(version),build(VERSIONS[version])
                self.assertEqual(new['wood'],old['wood'])
                self.assertEqual(new['structure'],old['structure'])
                self.assertEqual(new['ledger']['tree_projected_triangles'],old['ledger']['tree_projected_triangles'])
                self.assertLess(new['ledger']['tree_projected_triangles'],7000)
                self.assertGreater(new['ledger']['fullness']['adjusted'],0)
                self.assertNotIn('fullness',old['ledger'])
                for i,(g,previous) in enumerate(zip(new['groups'],old['groups'],strict=True)):
                    for key in ('id','parent_branch_id','parent_t','anchor_m','root_normalized','template_index'):
                        self.assertEqual(g[key],previous[key])
                    self.assertLessEqual(g.get('fullness_scale',1),1.67)
                    cards = new['foliage'][3*i:3*i+3]
                    self.assertEqual(cards,rooted_panels(g,g['template_index']))
                    for k in range(3):
                        anchor = g['center_m'][k]+sum(g['root_normalized'][a]*g['size_m'][a]*g['axes'][a][k] for a in range(3))
                        self.assertAlmostEqual(anchor,g['anchor_m'][k],places=6)
                    if g['role']=='central-upper':
                        self.assertGreaterEqual(min(p[2] for c in cards for p in c['vertices']),6.75)
                self.assertGreaterEqual(min(p[2] for c in new['foliage'] for p in c['vertices']),0)
                end = len(new['groups'])*3
                self.assertEqual(new['foliage'][end:],old['foliage'][end:])
                if age=='maduro':
                    protection = new['central_protection']
                    self.assertGreaterEqual(minimum_radius_below(new['foliage'],protection['maximum_protected_z_m']),
                                            protection['radius_m'])
