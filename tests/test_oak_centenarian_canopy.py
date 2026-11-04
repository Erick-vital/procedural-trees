"""C3: contrato, cobertura completa, preservación de muestra y determinismo."""
import copy
import json
from pathlib import Path
import unittest
from treegen.blueprints import load_blueprint,load_instance,resolve_blueprint,validate_blueprint,canonical_hash
from treegen.oak_centenarian_production import prepare
from treegen.oak_centenarian_canopy import validate_canopy
ROOT=Path(__file__).resolve().parents[1]

class CentenarianCanopyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b=load_blueprint(ROOT/'blueprints/roble_copa_ancha/3.3.0.json')
        cls.instances={s:load_instance(ROOT/f'presets/blueprints/roble-centenario/centenario-{s}.json') for s in range(3100,3104)}
        cls.resolved={s:resolve_blueprint(cls.b,i) for s,i in cls.instances.items()}
        cls.data={s:prepare(r) for s,r in cls.resolved.items()}

    def test_approved_branch_groups_exact_and_wood_complete(self):
        accepted=json.loads((ROOT/'docs/evidence/roble-centenario/c2/user-acceptance.json').read_text())
        d=self.data[3100];groups=[g for g in d['groups'] if g['parent_branch_id']=='p:0' or g['parent_branch_id'].startswith('p:0/')]
        self.assertEqual(canonical_hash(groups),accepted['approved_groups_sha256'])
        for seed,d in self.data.items():
            from treegen.oak_growth_v5 import generate
            from treegen.oak_crown_contract import load_growth_preset
            from treegen.oak_growth_mesh import tube
            structure=generate(load_growth_preset(ROOT/'presets/oak-growth/0.5.0/centenario.json'),seed)
            self.assertEqual(d['structure'],structure);self.assertEqual(d['wood'],[tube(b) for b in structure['branches']])

    def test_every_axis_distal_group_and_exact_budgets(self):
        for seed,d in self.data.items():
            self.assertEqual(len(d['groups']),264);self.assertEqual(len(d['foliage']),792)
            self.assertEqual({g['parent_branch_id'] for g in d['groups']},{b['id'] for b in d['structure']['branches']})
            self.assertTrue(all(c['distal_t']>.88 for c in d['diagnostics']['axis_coverage'].values()))
            self.assertLessEqual(max(d['ledger']['axis_quotas'].values()),12)
            self.assertEqual(d['ledger']['foliage_triangles'],1584)
            self.assertEqual(d['ledger']['tree_projected_triangles'],{3100:5865,3101:6451,3102:5606,3103:5740}[seed])
            self.assertEqual(self.resolved[seed]['budget_upper_bound']['triangles_max'],6999)

    def test_reject_mixed_components_profiles_and_invalid_parameters(self):
        for key,value in [('base','oak-growth-young@0.5.0'),('distribution','oak-young-chains@0.2.0')]:
            b=copy.deepcopy(self.b);b['components'][key]=value
            with self.assertRaises(ValueError):validate_blueprint(b)
        for k,v in [('tree_groups',265),('branch_id','p:0'),('seed',-1),('span_over_height',float('nan'))]:
            with self.subTest(key=k),self.assertRaises(ValueError):validate_canopy({**self.resolved[3100]['canopy_spec'],k:v})
        i=copy.deepcopy(self.instances[3100]);i['overrides']={'canopy.tree_groups':265}
        with self.assertRaises(ValueError):resolve_blueprint(self.b,i)
        i=copy.deepcopy(self.instances[3100]);i['profile']='joven'
        with self.assertRaises(ValueError):resolve_blueprint(self.b,i)

    def test_determinism_separate_seeds_and_tampered_resolution(self):
        before=copy.deepcopy(self.resolved[3100]);self.assertEqual(prepare(before),self.data[3100]);self.assertEqual(before,self.resolved[3100])
        i=copy.deepcopy(self.instances[3100]);i['seeds']['canopy']=18
        changed=prepare(resolve_blueprint(self.b,i));self.assertEqual(changed['wood'],self.data[3100]['wood']);self.assertNotEqual(changed['groups'],self.data[3100]['groups'])
        before['canopy_spec']['tree_groups']=265
        with self.assertRaises(ValueError):prepare(before)

if __name__=='__main__':unittest.main()
