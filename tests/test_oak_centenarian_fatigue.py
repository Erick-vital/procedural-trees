"""C4: soportes reales, fatiga sectorial y presupuesto sin quitar bare original."""
import copy
from pathlib import Path
import unittest
from treegen.blueprints import load_blueprint,load_instance,resolve_blueprint,validate_blueprint
from treegen.oak_centenarian_production import prepare
from treegen.oak_centenarian_canopy import build as old_build
from treegen.oak_centenarian_fatigue import build,validate_canopy
from treegen.oak_growth_mesh import tube
ROOT=Path(__file__).resolve().parents[1]

class CentenarianFatigueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b=load_blueprint(ROOT/'blueprints/roble_copa_ancha/3.4.0.json')
        cls.instances={s:load_instance(ROOT/f'presets/blueprints/roble-centenario-fatiga/centenario-{s}.json') for s in range(3100,3104)}
        cls.resolved={s:resolve_blueprint(cls.b,i) for s,i in cls.instances.items()}
        cls.data={s:prepare(r) for s,r in cls.resolved.items()}
        cls.old_b=load_blueprint(ROOT/'blueprints/roble_copa_ancha/3.3.0.json')
        cls.old={s:prepare(resolve_blueprint(cls.old_b,{**i,'blueprint_version':'3.3.0'})) for s,i in cls.instances.items()}

    def test_preserves_original_branches_and_adds_exact_supports(self):
        for seed,d in self.data.items():
            old=self.old[seed];n=len(old['wood'])
            self.assertEqual(d['structure']['branches'][:n],old['structure']['branches']);self.assertEqual(d['wood'][:n],old['wood'])
            self.assertEqual(len(d['wood'])-n,9)
            self.assertEqual(sum(len(f)-2 for m in d['wood'][n:] for f in m['polygons']),237)
            self.assertEqual(d['ledger']['tree_projected_triangles'],old['ledger']['tree_projected_triangles']+237)
            parents={b['id'] for b in d['structure']['branches']}
            self.assertTrue(all(b['parent_id'] in parents for b in d['structure']['branches'][n:]))

    def test_true_fatigue_and_active_sectors(self):
        patterns=set()
        for seed,d in self.data.items():
            diagnostics=d['diagnostics'];weak=diagnostics['fatigued_arms'];patterns.add(tuple(weak))
            self.assertIn(len(weak),(1,2));self.assertEqual(len(diagnostics['active_arms']),2)
            self.assertFalse(set(weak)&set(diagnostics['active_arms']))
            for bid in weak:
                old=[g for g in self.old[seed]['groups'] if g['parent_branch_id']==bid or g['parent_branch_id'].startswith(bid+'/')]
                new=[g for g in d['groups'] if g['sector_id']==bid]
                self.assertLess(len(new),len(old)*.35)
                self.assertTrue(all(g['parent_t']<.70 for g in new))
                ids={b['id']:b for b in d['structure']['branches']}
                self.assertTrue(all(ids[g['parent_branch_id']]['order']<4 for g in new))
                self.assertLess(sum(max(g['size_m']) for g in new),sum(max(g['size_m']) for g in old)*.30)
            self.assertGreater(min(diagnostics['sectors'][bid]['groups'] for bid in diagnostics['active_arms']),max(diagnostics['sectors'][bid]['groups'] for bid in weak))
        self.assertGreater(len(patterns),1)

    def test_central_protection_geometry_and_counts(self):
        for d in self.data.values():
            central=[g for g in d['groups'] if g['role']=='central-upper']
            self.assertEqual(len(central),54);self.assertEqual(len(d['groups']),264);self.assertEqual(len(d['foliage']),792)
            self.assertEqual(len({g['id'] for g in d['groups']}),264)
            self.assertLessEqual(max(d['ledger']['axis_quotas'].values()),12)
            self.assertEqual(d['ledger']['family_complete_upper_bound'],6999)
            self.assertLessEqual(d['ledger']['tree_projected_triangles'],6999)
            from treegen.oak_foliage_cards import rooted_panels
            self.assertTrue(all(v[2]>=6.75 for g in central for c in rooted_panels(g,g['template_index']) for v in c['vertices']))
            self.assertGreaterEqual(d['diagnostics']['central_anchor_count'],40)

    def test_reject_mixed_components_parameters_and_tampered_resolution(self):
        for k,v in [('base','oak-growth-centenarian@0.5.0'),('distribution','oak-centenarian-groups@0.1.0'),('representation','oak-centenarian-crossed@0.1.0')]:
            b=copy.deepcopy(self.b);b['components'][k]=v
            with self.assertRaises(ValueError):validate_blueprint(b)
        for k,v in [('tree_groups',265),('branch_id','p:0'),('seed',-1),('core_radius_over_height',False)]:
            with self.subTest(key=k),self.assertRaises(ValueError):validate_canopy({**self.resolved[3100]['canopy_spec'],k:v})
        r=copy.deepcopy(self.resolved[3100]);r['canopy_spec']['tree_groups']=265
        with self.assertRaises(ValueError):prepare(r)
        # Cota de la ruta nueva independiente del techo histórico del bare.
        from treegen.oak_centenarian_fatigue import BASE_WOOD_MAX
        self.assertEqual(BASE_WOOD_MAX+237+1584,6999)

    def test_repeat_and_separate_distribution_seed(self):
        frozen=copy.deepcopy(self.resolved[3100]);self.assertEqual(prepare(frozen),self.data[3100]);self.assertEqual(frozen,self.resolved[3100])
        i=copy.deepcopy(self.instances[3100]);i['seeds']['canopy']=18
        changed=prepare(resolve_blueprint(self.b,i));self.assertEqual(changed['wood'],self.data[3100]['wood']);self.assertNotEqual(changed['groups'],self.data[3100]['groups'])

if __name__=='__main__':unittest.main()
